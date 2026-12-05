package rewards

import (
	"strings"

	"chain"
	"chain/runtime/unsafe"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/policy"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

const (
	maxRounds     = 4
	maxStrategies = 4
	maxProposals  = 12
	maxRevision   = 2_147_483_647
	addressLength = 40 // g1 prefix, 32 payload characters, and six checksum characters.
)

type strategy struct {
	path     string
	identity address
	approved bool
	revision int64
}

type proposal struct {
	strategyIndex     int
	strategyRevision  int64
	transition        types.Transition
	status            string
	reason            string
	committed         int64
	executionRevision int64
}

type round struct {
	snapshot      types.Snapshot
	open          bool
	remaining     int64
	ledger        [types.MaxContributors]int64
	proposals     [maxProposals]proposal
	proposalCount int
}

var (
	// MsgAddPackage initialization runs with the deployer as the previous realm.
	admin         = unsafe.PreviousRealm().Address()
	strategies    [maxStrategies]strategy
	strategyCount int
	rounds        [maxRounds]round
	roundCount    int
)

func requireAdmin(cur realm) {
	caller := cur.Previous()
	if !cur.IsCurrent() || !caller.IsUserCall() || caller.Address() != admin {
		panic("AUTH_ADMIN")
	}
}

func strategyIdentity(cur realm) (string, address) {
	caller := cur.Previous()
	path := caller.PkgPath()
	if !cur.IsCurrent() || !caller.IsCode() || !strings.HasPrefix(path, "gno.land/r/") || len(path) > 256 || strings.Contains(path, "#") || caller.Address() != chain.PackageAddress(path) {
		panic("AUTH_STRATEGY_REALM")
	}
	return path, caller.Address()
}

func strategyIndex(path string) int {
	for i := 0; i < strategyCount; i++ {
		if strategies[i].path == path {
			return i
		}
	}
	return -1
}

func Register(cur realm) {
	path, identity := strategyIdentity(cur)
	if strategyIndex(path) >= 0 {
		panic("ALREADY_REGISTERED")
	}
	if strategyCount == len(strategies) {
		panic("STRATEGY_CAPACITY")
	}
	strategies[strategyCount] = strategy{path: path, identity: identity, revision: 1}
	strategyCount++
}

func SetApproval(cur realm, path string, approved bool) {
	requireAdmin(cur)
	i := strategyIndex(path)
	if i < 0 {
		panic("UNKNOWN_STRATEGY")
	}
	s := &strategies[i]
	if s.approved == approved {
		return
	}
	if s.revision == maxRevision {
		panic("REVISION_CAPACITY")
	}
	s.approved = approved
	s.revision++
}

func OpenRound(cur realm, budget, maxShareBPS int64, first, second address) int {
	requireAdmin(cur)
	if !policy.ValidBudget(budget, maxShareBPS) || !first.IsValid() || !second.IsValid() || first == second {
		panic("INVALID_ROUND")
	}
	if roundCount == len(rounds) {
		panic("ROUND_CAPACITY")
	}
	id := roundCount + 1
	rounds[roundCount] = round{
		snapshot: types.Snapshot{
			RoundID: id, Revision: 1, PolicyVersion: 1, Budget: budget, MaxShareBPS: maxShareBPS,
			Eligible: [types.MaxContributors]address{first, second},
		},
		open: true, remaining: budget,
	}
	roundCount++
	return id
}

func getRound(id int) *round {
	if id < 1 || id > roundCount {
		panic("UNKNOWN_ROUND")
	}
	return &rounds[id-1]
}

func SetShare(cur realm, id int, maxShareBPS int64) {
	requireAdmin(cur)
	r := getRound(id)
	if !r.open || !policy.ValidBudget(r.snapshot.Budget, maxShareBPS) {
		panic("INVALID_POLICY_CHANGE")
	}
	if r.snapshot.MaxShareBPS == maxShareBPS {
		return
	}
	// Reserve one revision for commitment.
	if r.snapshot.Revision >= maxRevision-1 {
		panic("REVISION_CAPACITY")
	}
	r.snapshot.MaxShareBPS = maxShareBPS
	r.snapshot.PolicyVersion++
	r.snapshot.Revision++
}

// Snapshot copies the fixed-size eligibility array along with scalar fields.
func Snapshot(id int) types.Snapshot {
	return getRound(id).snapshot
}

func Submit(cur realm, candidate types.Transition) int {
	path, identity := strategyIdentity(cur)
	i := strategyIndex(path)
	if i < 0 || !strategies[i].approved || strategies[i].identity != identity {
		panic("UNAPPROVED_STRATEGY")
	}
	r := getRound(candidate.RoundID)
	if !r.open {
		panic("ROUND_CLOSED")
	}
	if r.proposalCount == len(r.proposals) {
		panic("PROPOSAL_CAPACITY")
	}
	for _, allocation := range candidate.Allocations {
		recipient := allocation.Recipient
		if recipient != "" && (len(recipient.String()) != addressLength || !recipient.IsValid()) {
			panic("INVALID_RECIPIENT_ADDRESS")
		}
	}
	r.proposals[r.proposalCount] = proposal{
		strategyIndex: i, strategyRevision: strategies[i].revision,
		transition: candidate, status: "PENDING",
	}
	r.proposalCount++
	return r.proposalCount
}

func getProposal(r *round, id int) *proposal {
	if id < 1 || id > r.proposalCount {
		panic("UNKNOWN_PROPOSAL")
	}
	return &r.proposals[id-1]
}

func Execute(cur realm, roundID, proposalID int) string {
	requireAdmin(cur)
	r := getRound(roundID)
	p := getProposal(r, proposalID)
	if p.status != "PENDING" {
		panic("PROPOSAL_FINALIZED")
	}
	if !r.open {
		return reject(p, "ROUND_CLOSED")
	}
	s := strategies[p.strategyIndex]
	if !s.approved {
		return reject(p, "STRATEGY_REVOKED")
	}
	if s.revision != p.strategyRevision {
		return reject(p, "STALE_REGISTRATION")
	}
	credits, code := policy.Validate(r.snapshot, p.transition)
	if code != policy.OK {
		return reject(p, code)
	}
	total := credits[0] + credits[1]
	if total > r.remaining {
		return reject(p, "BUDGET_EXCEEDED")
	}
	// Only this entry point writes the ledger, once for the round.
	r.ledger = credits
	r.remaining -= total
	r.open = false
	r.snapshot.Revision++
	p.status, p.reason = "COMMITTED", policy.OK
	p.committed, p.executionRevision = total, r.snapshot.Revision
	return policy.OK
}

func reject(p *proposal, code string) string {
	p.status, p.reason = "REJECTED", code
	return code
}

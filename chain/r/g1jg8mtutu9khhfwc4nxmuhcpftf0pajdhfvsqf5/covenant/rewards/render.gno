package rewards

import (
	"strconv"
	"strings"
)

func Render(path string) string {
	if path == "" {
		return "# Covenant rewards\n\nAdmin: " + admin.String() + "\n\nRounds: " + strconv.Itoa(roundCount) +
			"\n\nRegistered strategies: " + strconv.Itoa(strategyCount)
	}
	if strategyPath, ok := strings.CutPrefix(path, "strategy/"); ok {
		i := strategyIndex(strategyPath)
		if i < 0 {
			return "UNKNOWN_STRATEGY"
		}
		s := strategies[i]
		return "strategy=" + s.path + " identity=" + s.identity.String() +
			" approved=" + strconv.FormatBool(s.approved) + " revision=" + decimal(s.revision)
	}
	kind, rest, _ := strings.Cut(path, "/")
	roundText, proposalText, _ := strings.Cut(rest, "/")
	roundID, err := strconv.Atoi(roundText)
	if err != nil || roundID < 1 || roundID > roundCount {
		return "UNKNOWN_ROUND"
	}
	r := getRound(roundID)
	switch kind {
	case "round":
		s := r.snapshot
		return "round=" + strconv.Itoa(s.RoundID) + " open=" + strconv.FormatBool(r.open) +
			" revision=" + decimal(s.Revision) + " policy=" + decimal(s.PolicyVersion) +
			" budget=" + decimal(s.Budget) + " remaining=" + decimal(r.remaining) + " max_bps=" + decimal(s.MaxShareBPS) +
			" eligible=" + s.Eligible[0].String() + "," + s.Eligible[1].String() +
			" ledger=" + decimal(r.ledger[0]) + "," + decimal(r.ledger[1])
	case "proposal":
		proposalID, err := strconv.Atoi(proposalText)
		if err != nil || proposalID < 1 || proposalID > r.proposalCount {
			return "UNKNOWN_PROPOSAL"
		}
		p := getProposal(r, proposalID)
		t := p.transition
		return "proposal=" + strconv.Itoa(proposalID) + " round=" + strconv.Itoa(roundID) +
			" strategy=" + strategies[p.strategyIndex].path + " registration=" + decimal(p.strategyRevision) +
			" revision=" + decimal(t.Revision) + " policy=" + decimal(t.PolicyVersion) + " count=" + strconv.Itoa(t.Count) +
			" allocations=" + t.Allocations[0].Recipient.String() + ":" + decimal(t.Allocations[0].Credits) +
			"," + t.Allocations[1].Recipient.String() + ":" + decimal(t.Allocations[1].Credits) +
			" status=" + p.status + " reason=" + p.reason + " committed=" + decimal(p.committed) +
			" execution_revision=" + decimal(p.executionRevision)
	}
	return "UNKNOWN_VIEW"
}

func decimal(value int64) string {
	return strconv.FormatInt(value, 10)
}

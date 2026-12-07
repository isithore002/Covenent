// Package faulty contains controlled validation demonstrations.
package faulty

import (
	"chain/runtime/unsafe"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/sdk"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/registry"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards"
	"gno.land/r/g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f/covenant/grants"
)

var owner = unsafe.PreviousRealm().Address()

func Register(cur realm) {
	requireOwner(cur)
	registry.Register(cross(cur), "1.0.0", "Validation demonstration")
}

func Propose(cur realm, roundID int, scenario string) int {
	requireOwner(cur)
	return rewards.SubmitProposal(cross(cur), candidate(rewards.GetRoundSnapshot(roundID), scenario))
}

func ProposeGrant(cur realm, roundID int, scenario string) int {
	requireOwner(cur)
	return grants.SubmitProposal(cross(cur), candidate(grants.GetRoundSnapshot(roundID), scenario))
}

func candidate(s types.RoundSnapshot, scenario string) types.Transition {
	if scenario == "within_policy" {
		return sdk.Allocate(s, sdk.Equal)
	}
	t := sdk.Candidate(s)
	if scenario == "empty" {
		return t
	}
	first, second := s.Participants[0].Address, s.Participants[1].Address
	if first == "" || second == "" || s.Round.Budget < 10 {
		panic("ERR_FIXTURE_SETUP")
	}
	t.Count = 2
	t.Allocations[0] = types.Allocation{Recipient: first, Credits: s.Round.Budget / 2}
	t.Allocations[1] = types.Allocation{Recipient: second, Credits: s.Round.Budget - t.Allocations[0].Credits}
	switch scenario {
	case "fixed":
		// Both consumers receive the same allocations, even under different caps.
	case "over_budget":
		t.Allocations[0].Credits = s.Round.Budget * 4 / 10
		t.Allocations[1].Credits = s.Round.Budget - t.Allocations[0].Credits + 1
	case "over_limit":
		t.Allocations[0].Credits++
		t.Allocations[1].Credits--
	case "unknown":
		t.Allocations[1].Recipient = address("g1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqluuxe")
	case "invalid_recipient":
		t.Allocations[1].Recipient = address("invalid")
	case "duplicate":
		t.Allocations[1].Recipient = first
	case "negative":
		t.Allocations[1].Credits = -1
	case "zero":
		t.Allocations[1].Credits = 0
	case "stale_round":
		t.RoundRevision--
	case "stale_policy":
		t.PolicyRevision--
	case "oversized":
		t.Count = types.MaxAllocations + 1
	case "max_integer":
		t.Allocations[1].Credits = 1<<63 - 1
	default:
		panic("ERR_UNKNOWN_FIXTURE")
	}
	return t
}

func requireOwner(cur realm) {
	caller := cur.Previous()
	if !cur.IsCurrent() || !caller.IsUserCall() || caller.Address() != owner {
		panic("AUTH_STRATEGY_OWNER")
	}
}

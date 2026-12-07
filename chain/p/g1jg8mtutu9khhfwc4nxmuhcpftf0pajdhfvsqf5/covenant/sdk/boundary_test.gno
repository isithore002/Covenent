package sdk

import (
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/policy"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestAllocationBoundariesAgainstCapacityOracle(t *testing.T) {
	addresses := [types.MaxParticipants]address{
		"g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5", "g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f",
		"g1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqluuxe", "g10l7le72ex4ad3wewtl8gn8jrgzah72pa9ynlq2",
	}
	modes := []string{Equal, Weighted, Milestone}
	budgets := []int64{1, 2, 3, 17, 101, types.MaxCredit - 1, types.MaxCredit}
	shareLimits := []int64{1, 2499, 2500, 3333, 5000, 9999, types.BasisPoints}
	seed := int64(71)
	for i := 0; i < 256; i++ {
		seed = nextSeed(seed)
		budget := budgets[seed%int64(len(budgets))]
		seed = nextSeed(seed)
		bps := shareLimits[seed%int64(len(shareLimits))]
		absolute := budget
		if i%3 == 0 {
			absolute = 1 + budget/4
		}
		s := types.RoundSnapshot{
			Round:  types.Round{ID: 1, Revision: 1, Budget: budget, Remaining: budget, PolicyID: 1},
			Policy: types.Policy{ID: 1, Revision: 1, MaxShareBPS: bps, MaxAllocation: absolute, RequireFull: i%2 == 0},
		}
		for j, who := range addresses {
			seed = nextSeed(seed)
			if seed%7 == 0 {
				continue
			}
			weight := types.MaxScore - seed%3
			if seed%3 == 0 {
				weight = 0
			}
			points := seed % 11
			s.Participants[j] = types.Participant{Address: who, Weight: weight, MilestonePoints: points}
		}
		limit := budget * bps / 10000
		if limit > absolute {
			limit = absolute
		}
		for _, mode := range modes {
			var recipients int64
			for _, p := range s.Participants {
				if p.Address != "" && (mode == Equal || mode == Weighted && p.Weight > 0 ||
					mode == Milestone && p.MilestonePoints > 0) {
					recipients++
				}
			}
			want := recipients * limit
			if want > budget {
				want = budget
			}
			verifyAllocation(t, s, mode, want)
		}
	}
}

func nextSeed(seed int64) int64 {
	return (seed*48271 + 1) % 2_147_483_647
}

func verifyAllocation(t *testing.T, s types.RoundSnapshot, mode string, want int64) {
	transition := Allocate(s, mode)
	if transition != Allocate(s, mode) {
		t.Fatalf("allocation was not deterministic for %s", mode)
	}
	result := policy.Validate(s, s.Policy, transition)
	switch {
	case want == 0:
		if transition.Count != 0 || result.Code != policy.Empty {
			t.Fatalf("expected empty allocation for %s, got %v", mode, result)
		}
	case s.Policy.RequireFull && want < s.Round.Remaining:
		if result.Code != policy.Incomplete || result.Total != 0 {
			t.Fatalf("full policy accepted a partial %s allocation: %v", mode, result)
		}
	default:
		if result.Code != types.OK || result.Total != want {
			t.Fatalf("mode=%s budget=%d cap=%d want=%d got=%v",
				mode, s.Round.Budget, s.Policy.MaxShareBPS, want, result)
		}
	}
}

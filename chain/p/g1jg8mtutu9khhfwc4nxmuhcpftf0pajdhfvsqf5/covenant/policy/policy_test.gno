package policy

import (
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestValidateValid(t *testing.T) {
	s, candidate := fixture()
	credits, code := Validate(s, candidate)
	if code != OK || credits != ([types.MaxContributors]int64{50, 45}) {
		t.Fatalf("code=%s credits=%v", code, credits)
	}
	s.Budget, s.MaxShareBPS = MaxBudget, BasisPoints
	candidate.Count = 1
	candidate.Allocations = [types.MaxContributors]types.Allocation{{Recipient: s.Eligible[0], Credits: MaxBudget}}
	credits, code = Validate(s, candidate)
	if code != OK || credits != ([types.MaxContributors]int64{MaxBudget, 0}) {
		t.Fatalf("max budget code=%s credits=%v", code, credits)
	}
}

func TestValidateRejects(t *testing.T) {
	cases := []struct {
		code string
		edit func(*types.Snapshot, *types.Transition)
	}{
		{"POLICY_BOUNDS", func(s *types.Snapshot, _ *types.Transition) { s.Budget = MaxBudget + 1 }},
		{"ROUND_MISMATCH", func(_ *types.Snapshot, p *types.Transition) { p.RoundID++ }},
		{"STALE_POLICY", func(_ *types.Snapshot, p *types.Transition) { p.PolicyVersion-- }},
		{"STALE_ROUND", func(_ *types.Snapshot, p *types.Transition) { p.Revision-- }},
		{"ALLOCATION_COUNT", func(_ *types.Snapshot, p *types.Transition) { p.Count = 0 }},
		{"ALLOCATION_COUNT", func(_ *types.Snapshot, p *types.Transition) { p.Count = 3 }},
		{"TRAILING_ALLOCATION", func(_ *types.Snapshot, p *types.Transition) { p.Count = 1 }},
		{"NON_POSITIVE_CREDITS", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[0].Credits = 0 }},
		{"NON_POSITIVE_CREDITS", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[0].Credits = -1 << 63 }},
		{"INELIGIBLE_RECIPIENT", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[1].Recipient = "" }},
		{"DUPLICATE_RECIPIENT", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[1].Recipient = p.Allocations[0].Recipient }},
		{"BUDGET_EXCEEDED", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[1].Credits = 51 }},
		{"BUDGET_EXCEEDED", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[1].Credits = 1<<63 - 1 }},
		{"RECIPIENT_LIMIT", func(_ *types.Snapshot, p *types.Transition) { p.Allocations[0].Credits = 61 }},
	}
	for i, tc := range cases {
		s, candidate := fixture()
		tc.edit(&s, &candidate)
		credits, code := Validate(s, candidate)
		if code != tc.code || credits != ([types.MaxContributors]int64{}) {
			t.Errorf("case %d: want %s and zero credits, got %s and %v", i, tc.code, code, credits)
		}
	}
}

func fixture() (types.Snapshot, types.Transition) {
	a := address("g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5")
	b := address("g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f")
	return types.Snapshot{
			RoundID: 1, Revision: 2, PolicyVersion: 3, Budget: 100, MaxShareBPS: 6000,
			Eligible: [types.MaxContributors]address{a, b},
		}, types.Transition{
			RoundID: 1, Revision: 2, PolicyVersion: 3, Count: 2,
			Allocations: [types.MaxContributors]types.Allocation{{Recipient: a, Credits: 50}, {Recipient: b, Credits: 45}},
		}
}

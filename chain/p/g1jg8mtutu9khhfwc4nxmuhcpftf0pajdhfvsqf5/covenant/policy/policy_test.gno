package policy

import (
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestValidateCompleteAndPartial(t *testing.T) {
	s, candidate := fixture()
	result := Validate(s, s.Policy, candidate)
	if result.Code != types.OK || result.Total != 95 || result.Credits[0] != 50 || result.Credits[1] != 45 {
		t.Fatalf("partial result=%v", result)
	}
	s.Policy.RequireFull = true
	result = Validate(s, s.Policy, candidate)
	if result != (types.ValidationResult{Code: Incomplete}) {
		t.Fatalf("full policy accepted partial allocation: %v", result)
	}
	candidate.Allocations[1].Credits = 50
	if result := Validate(s, s.Policy, candidate); result.Code != types.OK || result.Total != 100 {
		t.Fatalf("full result=%v", result)
	}
}

func TestValidateRejects(t *testing.T) {
	cases := []struct {
		code string
		edit func(*types.RoundSnapshot, *types.Transition)
	}{
		{PolicyBounds, func(s *types.RoundSnapshot, _ *types.Transition) { s.Round.Budget = types.MaxCredit + 1 }},
		{PolicyBounds, func(s *types.RoundSnapshot, _ *types.Transition) { s.Round.Remaining = -1 }},
		{PolicyBounds, func(s *types.RoundSnapshot, _ *types.Transition) { s.Policy.MaxShareBPS = 1<<63 - 1 }},
		{PolicyBounds, func(s *types.RoundSnapshot, _ *types.Transition) { s.Policy.MaxShareBPS = -1 << 63 }},
		{WrongRound, func(_ *types.RoundSnapshot, p *types.Transition) { p.RoundID++ }},
		{StalePolicy, func(_ *types.RoundSnapshot, p *types.Transition) { p.PolicyRevision-- }},
		{StaleRevision, func(_ *types.RoundSnapshot, p *types.Transition) { p.RoundRevision-- }},
		{Empty, func(_ *types.RoundSnapshot, p *types.Transition) { p.Count = 0 }},
		{ProposalSize, func(_ *types.RoundSnapshot, p *types.Transition) { p.Count = types.MaxAllocations + 1 }},
		{ProposalSize, func(_ *types.RoundSnapshot, p *types.Transition) { p.Count = -1 }},
		{Malformed, func(_ *types.RoundSnapshot, p *types.Transition) { p.Count = 1 }},
		{InvalidAmount, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[0].Credits = 0 }},
		{InvalidAmount, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[0].Credits = -1 << 63 }},
		{InvalidRecipient, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[1].Recipient = "" }},
		{Ineligible, func(s *types.RoundSnapshot, _ *types.Transition) { s.Participants[1] = types.Participant{} }},
		{Duplicate, func(_ *types.RoundSnapshot, p *types.Transition) {
			p.Allocations[1].Recipient = p.Allocations[0].Recipient
		}},
		{BudgetExceeded, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[1].Credits = 51 }},
		{BudgetExceeded, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[1].Credits = 1<<63 - 1 }},
		{RecipientLimit, func(_ *types.RoundSnapshot, p *types.Transition) { p.Allocations[0].Credits = 61 }},
		{RecipientLimit, func(s *types.RoundSnapshot, _ *types.Transition) { s.Policy.MaxAllocation = 49 }},
	}
	for i, tc := range cases {
		s, candidate := fixture()
		tc.edit(&s, &candidate)
		if result := Validate(s, s.Policy, candidate); result != (types.ValidationResult{Code: tc.code}) {
			t.Errorf("case %d: want %s and zero credits, got %v", i, tc.code, result)
		}
	}
}

func TestBasisPointBounds(t *testing.T) {
	s, candidate := fixture()
	s.Round.Budget, s.Round.Remaining = types.MaxCredit, types.MaxCredit
	s.Policy.MaxShareBPS = types.BasisPoints
	candidate.Count = 1
	candidate.Allocations[1] = types.Allocation{}
	candidate.Allocations[0].Credits = types.MaxCredit
	if result := Validate(s, s.Policy, candidate); result.Total != types.MaxCredit {
		t.Fatalf("maximum product rejected: %v", result)
	}
}

func fixture() (types.RoundSnapshot, types.Transition) {
	a := address("g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5")
	b := address("g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f")
	return types.RoundSnapshot{
			Round:        types.Round{ID: 1, Revision: 2, PolicyID: 1, Budget: 100, Remaining: 100, Status: types.Open},
			Policy:       types.Policy{ID: 1, Revision: 3, MaxAllocation: types.MaxCredit, MaxShareBPS: 6000},
			Participants: [types.MaxParticipants]types.Participant{{Address: a}, {Address: b}},
		}, types.Transition{
			RoundID: 1, RoundRevision: 2, PolicyRevision: 3, Count: 2,
			Allocations: [types.MaxAllocations]types.Allocation{{Recipient: a, Credits: 50}, {Recipient: b, Credits: 45}},
		}
}

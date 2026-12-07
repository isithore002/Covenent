package host

import (
	"strconv"
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestSaturateProposalAndReceiptStore(t *testing.T) {
	var s State
	who := address("g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5")
	policyID := s.CreatePolicy(types.Policy{MaxAllocation: 100, MaxShareBPS: 10000})
	r1, r2 := s.CreateRound(policyID, 100), s.CreateRound(policyID, 100)
	var last types.StrategyMetadata
	for i := 1; i <= MaxApprovals; i++ {
		m := types.StrategyMetadata{Status: types.Active, Reference: types.StrategyReference{
			Path: "gno.land/r/local/candidate" + strconv.Itoa(i), Identity: who, RegistrationRevision: int64(i),
		}}
		s.Approve(m)
		for j := 0; j < MaxPendingPerStrategy; j++ {
			s.Submit(who, m, types.Transition{RoundID: r1})
		}
		if i <= 2 {
			for j := 0; j < MaxPendingPerStrategy; j++ {
				s.Submit(who, m, types.Transition{RoundID: r2})
			}
		}
		last = m
	}
	if s.lastProposal != MaxRecords {
		t.Fatalf("filled %d of %d proposal slots", s.lastProposal, MaxRecords)
	}
	wantPanic(t, types.Capacity, func() { s.Submit(who, last, types.Transition{RoundID: r2}) })
	s.CancelProposal(1)
	s.PruneProposal(1)
	next := s.Submit(who, last, types.Transition{RoundID: r2})
	if next != MaxRecords+1 {
		t.Fatalf("recovered slot reused proposal ID: %d", next)
	}
	wantPanic(t, UnknownProposal, func() { s.GetProposal(1) })
}

func wantPanic(t *testing.T, want string, fn func()) {
	defer func() {
		if got := recover(); got != want {
			t.Errorf("expected panic %s, got %v", want, got)
		}
	}()
	fn()
}

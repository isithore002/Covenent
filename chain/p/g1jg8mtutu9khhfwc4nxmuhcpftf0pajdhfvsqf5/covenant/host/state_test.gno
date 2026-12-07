package host

import (
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestParticipantValueCopy(t *testing.T) {
	var state State
	p := types.Participant{Address: "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5", Weight: 2}
	state.AddParticipant(p)
	p.Weight++
	policyID := state.CreatePolicy(types.Policy{MaxAllocation: 100, MaxShareBPS: types.BasisPoints})
	r := state.CreateRound(policyID, 100)
	snapshot := state.Snapshot(r)
	snapshot.Participants[0].Weight++
	if state.Snapshot(r).Participants[0].Weight != 2 {
		t.Fatal("input or output weight edit changed stored participant")
	}
}

func TestPrepareBalancesOverflowLeavesInputIntact(t *testing.T) {
	who := address("g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5")
	var ledger [MaxBalances]balance
	ledger[0] = balance{recipient: who, credits: 1<<63 - 1}
	people := [types.MaxParticipants]types.Participant{{Address: who}}
	amounts := [types.MaxParticipants]int64{1}
	result, code := prepareBalances(ledger, people, amounts)
	if code != types.Overflow || result != ([MaxBalances]balance{}) || ledger[0].credits != 1<<63-1 {
		t.Fatalf("code=%s input=%v result=%v", code, ledger[0], result)
	}
}

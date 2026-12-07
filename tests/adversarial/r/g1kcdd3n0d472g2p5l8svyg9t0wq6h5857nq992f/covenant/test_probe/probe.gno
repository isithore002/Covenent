package test_probe

import (
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/sdk"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/registry"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards"
)

func Register(cur realm) {
	registry.Register(cross(cur), "1.0.0", "Local copy fixture")
}

func SubmitThenEdit(cur realm, roundID int) int {
	snapshot := rewards.GetRoundSnapshot(roundID)
	candidate := sdk.Allocate(snapshot, sdk.Equal)
	proposalID := rewards.SubmitProposal(cross(cur), candidate)
	candidate.Allocations[0].Credits++
	return proposalID
}

func EditReadbacks(_ realm, roundID, proposalID int) int64 {
	snapshot := rewards.GetRoundSnapshot(roundID)
	snapshot.Participants[0].Weight = 333
	proposal := rewards.GetProposal(proposalID)
	proposal.Transition.Allocations[0].Credits = 444
	return snapshot.Participants[0].Weight + proposal.Transition.Allocations[0].Credits
}

func RequestRemoval(cur realm, who address) {
	rewards.RemoveContributor(cross(cur), who)
}

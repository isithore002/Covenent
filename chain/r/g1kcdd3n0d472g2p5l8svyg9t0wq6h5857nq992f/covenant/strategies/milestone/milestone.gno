package milestone

import (
	"chain/runtime/unsafe"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/sdk"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/registry"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards"
)

var owner = unsafe.PreviousRealm().Address()

func Register(cur realm) {
	requireOwner(cur)
	registry.Register(cross(cur), "1.0.0", "Milestone allocation")
}

func Propose(cur realm, roundID int) int {
	requireOwner(cur)
	snapshot := rewards.GetRoundSnapshot(roundID)
	return rewards.SubmitProposal(cross(cur), sdk.Allocate(snapshot, sdk.Milestone))
}

func requireOwner(cur realm) {
	caller := cur.Previous()
	if !cur.IsCurrent() || !caller.IsUserCall() || caller.Address() != owner {
		panic("AUTH_STRATEGY_OWNER")
	}
}

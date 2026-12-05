package equal

import (
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/policy"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards"
)

func Register(cur realm) {
	rewards.Register(cross(cur))
}

func Propose(cur realm, id int) int {
	s := rewards.Snapshot(id)
	share := s.Budget / types.MaxContributors
	maxShare := s.Budget * s.MaxShareBPS / policy.BasisPoints
	if share > maxShare {
		share = maxShare
	}
	if share == 0 {
		panic("NO_POSITIVE_EQUAL_ALLOCATION")
	}
	t := types.Transition{RoundID: id, Revision: s.Revision, PolicyVersion: s.PolicyVersion, Count: len(s.Eligible)}
	for i, recipient := range s.Eligible {
		t.Allocations[i] = types.Allocation{Recipient: recipient, Credits: share}
	}
	return rewards.Submit(cross(cur), t)
}

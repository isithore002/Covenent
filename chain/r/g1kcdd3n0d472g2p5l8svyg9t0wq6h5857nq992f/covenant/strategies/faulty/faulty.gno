// Package faulty contains controlled Phase 0 fixtures.
package faulty

import (
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards"
)

func Register(cur realm) {
	rewards.Register(cross(cur))
}

// Propose places a valid first entry before an entry exceeding the remainder.
func Propose(cur realm, id int) int {
	s := rewards.Snapshot(id)
	first := s.Budget * 4 / 10
	return rewards.Submit(cross(cur), types.Transition{
		RoundID: id, Revision: s.Revision, PolicyVersion: s.PolicyVersion, Count: 2,
		Allocations: [types.MaxContributors]types.Allocation{
			{Recipient: s.Eligible[0], Credits: first},
			{Recipient: s.Eligible[1], Credits: s.Budget - first + 1},
		},
	})
}

func EditSnapshotCopy(_ realm, id int) address {
	s := rewards.Snapshot(id)
	s.Eligible[0] = s.Eligible[1]
	return s.Eligible[0]
}

func RequestPolicyChange(cur realm, id int, share int64) {
	rewards.SetShare(cross(cur), id, share)
}

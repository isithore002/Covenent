package sdk

import (
	"testing"

	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/policy"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func TestDeterministicGeneratedAllocations(t *testing.T) {
	participants := [types.MaxParticipants]types.Participant{
		{Address: "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5", Weight: 1, MilestonePoints: 3},
		{Address: "g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f", Weight: 3, MilestonePoints: 1},
	}
	modes := [3]string{Equal, Weighted, Milestone}
	caps := [3]int64{3500, 6000, 10000}
	for budget := int64(1); budget <= 21; budget++ {
		for _, bps := range caps {
			s := types.RoundSnapshot{
				Round:        types.Round{ID: 1, Revision: 1, Budget: budget, Remaining: budget, PolicyID: 1},
				Policy:       types.Policy{ID: 1, Revision: 1, MaxShareBPS: bps, MaxAllocation: types.MaxCredit},
				Participants: participants,
			}
			for _, mode := range modes {
				trans := Allocate(s, mode)
				if trans != Allocate(s, mode) {
					t.Fatalf("non-deterministic for %d %d %s", budget, bps, mode)
				}
				capacity := 2 * policy.RecipientLimitFor(budget, s.Policy)
				expected := budget
				if capacity < expected {
					expected = capacity
				}
				if expected == 0 {
					if trans.Count != 0 {
						t.Fatal("zero-capacity configuration produced credits")
					}
					continue
				}
				result := policy.Validate(s, s.Policy, trans)
				if result.Code != types.OK || result.Total != expected {
					t.Fatalf("budget=%d bps=%d mode=%s expected=%d result=%v", budget, bps, mode, expected, result)
				}
			}
		}
	}
}

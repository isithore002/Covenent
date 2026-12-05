package policy

import "gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"

const (
	BasisPoints = 10_000
	MaxBudget   = 1_000_000_000
	OK          = "OK"
)

func ValidBudget(budget, maxShareBPS int64) bool {
	return budget > 0 && budget <= MaxBudget && maxShareBPS > 0 && maxShareBPS <= BasisPoints
}

// Validate places credits into slots ordered by the host's eligibility list.
// Its result is zero on rejection, even if earlier entries passed validation.
func Validate(s types.Snapshot, t types.Transition) ([types.MaxContributors]int64, string) {
	var credits, zero [types.MaxContributors]int64
	if !ValidBudget(s.Budget, s.MaxShareBPS) {
		return zero, "POLICY_BOUNDS"
	}
	if t.RoundID != s.RoundID {
		return zero, "ROUND_MISMATCH"
	}
	if t.PolicyVersion != s.PolicyVersion {
		return zero, "STALE_POLICY"
	}
	if t.Revision != s.Revision {
		return zero, "STALE_ROUND"
	}
	if t.Count < 1 || t.Count > len(t.Allocations) {
		return zero, "ALLOCATION_COUNT"
	}
	maxShare := s.Budget * s.MaxShareBPS / BasisPoints
	remaining := s.Budget
	for i, allocation := range t.Allocations {
		if i >= t.Count {
			if allocation != (types.Allocation{}) {
				return zero, "TRAILING_ALLOCATION"
			}
			continue
		}
		if allocation.Credits <= 0 {
			return zero, "NON_POSITIVE_CREDITS"
		}
		slot := -1
		for j, recipient := range s.Eligible {
			if recipient != "" && recipient == allocation.Recipient {
				slot = j
				break
			}
		}
		if slot < 0 {
			return zero, "INELIGIBLE_RECIPIENT"
		}
		if credits[slot] > 0 {
			return zero, "DUPLICATE_RECIPIENT"
		}
		if allocation.Credits > remaining {
			return zero, "BUDGET_EXCEEDED"
		}
		if allocation.Credits > maxShare {
			return zero, "RECIPIENT_LIMIT"
		}
		credits[slot] = allocation.Credits
		remaining -= allocation.Credits
	}
	return credits, OK
}

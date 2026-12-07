// PKGPATH: gno.land/r/covenanttests/remainder
package remainder

import (
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/sdk"
	"gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types"
)

func main() {
	s := types.RoundSnapshot{
		Round:  types.Round{ID: 1, Revision: 1, PolicyID: 1, Budget: 101, Remaining: 101},
		Policy: types.Policy{ID: 1, Revision: 1, MaxAllocation: 101, MaxShareBPS: 10000},
		Participants: [types.MaxParticipants]types.Participant{
			{Address: "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5"},
			{Address: "g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f"},
		},
	}
	t := sdk.Allocate(s, sdk.Equal)
	println(t.Allocations[0].Credits, t.Allocations[1].Credits)
}

// Output:
// 51 50

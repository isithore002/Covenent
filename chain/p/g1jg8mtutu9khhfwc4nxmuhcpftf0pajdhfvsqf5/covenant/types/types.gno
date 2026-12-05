package types

const MaxContributors = 2

type Snapshot struct {
	RoundID       int
	Revision      int64
	PolicyVersion int64
	Budget        int64
	MaxShareBPS   int64
	Eligible      [MaxContributors]address
}

type Allocation struct {
	Recipient address
	Credits   int64
}

// Transition contains only values. Unused allocation slots must be zero.
type Transition struct {
	RoundID       int
	Revision      int64
	PolicyVersion int64
	Count         int
	Allocations   [MaxContributors]Allocation
}

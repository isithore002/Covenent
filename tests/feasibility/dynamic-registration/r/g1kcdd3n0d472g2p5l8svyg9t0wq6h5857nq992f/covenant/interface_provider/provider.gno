package interface_provider

import (
	"chain/runtime/unsafe"

	"gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/interface_host"
)

type fixedQuote struct {
	credits int64
}

func (q *fixedQuote) Quote() (int64, string) {
	return q.credits, unsafe.CurrentRealm().PkgPath()
}

func Register(cur realm) {
	interface_host.Register(cross(cur), &fixedQuote{credits: 7})
}

package types

import (
	"strings"
	"testing"
)

func TestValidAddressRequiresCanonicalSpelling(t *testing.T) {
	canonical := "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5"
	if !ValidAddress(address(canonical)) {
		t.Fatal("canonical address rejected")
	}
	for _, value := range []string{
		strings.ToUpper(canonical),
		"g1" + strings.ToUpper(canonical[2:]),
		canonical[:len(canonical)-1] + "q",
		canonical[:len(canonical)-1],
	} {
		if ValidAddress(address(value)) {
			t.Errorf("non-canonical address accepted: %q", value)
		}
	}
}

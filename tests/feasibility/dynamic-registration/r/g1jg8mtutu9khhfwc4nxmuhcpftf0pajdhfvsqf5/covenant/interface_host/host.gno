package interface_host

type Quoter interface {
	Quote() (int64, string)
}

var provider Quoter
var registeredPath string

func Register(cur realm, q Quoter) {
	if provider != nil || q == nil || !cur.Previous().IsCode() {
		panic("INVALID_PROVIDER")
	}
	provider = q
	registeredPath = cur.Previous().PkgPath()
}

// ReadQuote reports the context seen by the benign callback and the host.
func ReadQuote(cur realm) (int64, string, string) {
	if provider == nil {
		panic("NO_PROVIDER")
	}
	credits, context := provider.Quote()
	return credits, context, cur.PkgPath()
}

func Render(path string) string {
	return registeredPath
}

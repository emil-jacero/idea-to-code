#!/bin/sh
# A runnable check: what do the Go module proxy, deps.dev and OSV answer for a Go module that exists
# and for one that does not? It needs curl and no key. Run: sh check.sh
UA="library-check-probe/0.1"
REAL="github.com/spf13/cobra"
FAKE="github.com/requestz-auth-helper-9431/nope"
probe() { # label url
  out=$(curl -sS -A "$UA" -o body.tmp -w '%{http_code} %{time_total}s' "$2")
  printf '%s\n  -> HTTP %s\n  body: %s\n' "$1" "$out" "$(head -c 220 body.tmp | tr '\n' ' ')"
}
probe "proxy, real module, list of versions" "https://proxy.golang.org/$REAL/@v/list"
probe "proxy, real module, latest"           "https://proxy.golang.org/$REAL/@latest"
probe "proxy, invented module, latest"       "https://proxy.golang.org/$FAKE/@latest"
probe "proxy, invented module, list"         "https://proxy.golang.org/$FAKE/@v/list"
probe "deps.dev, real module"                "https://api.deps.dev/v3/systems/go/packages/github.com%2Fspf13%2Fcobra"
probe "deps.dev, invented module"            "https://api.deps.dev/v3/systems/go/packages/github.com%2Frequestz-auth-helper-9431%2Fnope"
out=$(curl -sS -A "$UA" -o body.tmp -w '%{http_code} %{time_total}s' -X POST -H 'Content-Type: application/json' \
  -d '{"package":{"name":"golang.org/x/text","ecosystem":"Go"},"version":"0.3.5"}' https://api.osv.dev/v1/query)
printf 'OSV, golang.org/x/text 0.3.5\n  -> HTTP %s\n  body: %s\n' "$out" "$(head -c 220 body.tmp | tr '\n' ' ')"
rm body.tmp

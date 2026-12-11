# The Go module proxy as the registry of Go

## Hypothesis

The Go module proxy answers "not found" for a module that does not exist and gives the versions and the date of the latest version for one that does, with no key, so a script can use it as the registry of Go.

## Setup

Nothing is copied from a repo. The check calls three public services with `curl` and a generic User-Agent: the Go module proxy (`proxy.golang.org`), deps.dev and OSV. The real module is `github.com/spf13/cobra`; the invented one is `github.com/requestz-auth-helper-9431/nope`. Run on 2026-12-10.

## Run

```sh
sh check.sh
```

## Outcome

The output of the run is in `output.txt`.

- The proxy answers HTTP 200 for the real module: `@v/list` gives one version per line, and `@latest` gives JSON with `Version`, `Time` and `Origin.URL` (the source repository).
- The proxy answers HTTP 404 with a body that starts `not found: module` for the invented module, on both paths, after about 1.6 seconds.
- deps.dev answers HTTP 200 for the real Go module and HTTP 404 `package not found` for the invented one.
- OSV answers HTTP 200 with known vulnerabilities for `golang.org/x/text` 0.3.5, with the ecosystem name `Go`.
- No call needed a key.

Hypothesis held. The proxy tells a real module from an invented one by its status code, and gives the release date that the sheet needs.

// Package ui is the management UI of the hosted platform: the page, the start form, and the
// calls to Substrate's Control API, the start server of a sandbox and the hub Inbox.
//
// This file is a compile-only stub of slice S1: every function panics until the slice is built.
package ui

import (
	"net"
	"net/http"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
)

// Config wires the UI to the systems outside it.
type Config struct {
	// Atespace is the Substrate atespace of the install.
	Atespace string
	// Template is the name of the install's actor template, in Atespace.
	Template string
	// Control is a client of Substrate's Control service.
	Control ateapi.ControlClient
	// RouterURL is the base address of atenet-router, which forwards a request to the
	// start server of the actor named in its `ate-target-actor` header.
	RouterURL string
	// RouterClient makes the requests to atenet-router.
	RouterClient *http.Client
	// Plannotator is the `plannotator` command of the hub Inbox.
	Plannotator string
	// SecretsDir is the folder where the install's Kubernetes Secrets are mounted: one file
	// for each token, named `claude_token`, `github_token` and `tailscale_key`.
	SecretsDir string
}

// New returns the UI's HTTP handler: `GET /`, `POST /runs` and `POST /runs/{name}/delete`.
func New(cfg Config) (http.Handler, error) {
	panic("not implemented")
}

// Listen opens the UI's listener on the given port of the loopback address 127.0.0.1.
// Port 0 picks a free port.
func Listen(port int) (net.Listener, error) {
	panic("not implemented")
}

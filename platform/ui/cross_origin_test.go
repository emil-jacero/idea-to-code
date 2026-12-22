// Tests of the refusal of a cross-site request by the management UI (the requirement Only the
// owner reaches the hub Inbox, the sandbox Inboxes and the sessions of the change
// hosted-platform; finding F14 of verify, CWE-352): a page of another origin that the owner
// opens must not start a run with the owner's tokens or delete a run through the UI's forms.
// A browser marks such a request with its Origin header and, in a newer browser, with
// `Sec-Fetch-Site`. The UI is reached through `tailscale serve` at
// https://i2c-hub.<tailnet>:8443/ (platform/hub/entrypoint.py), which passes the Host on.
//
// They use the fakes of ui_test.go: Substrate's Control API, which records each CreateActor
// and DeleteActor call, the fake atenet-router and the fake `plannotator` command.
package ui_test

import (
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
)

// hubHost is the host of the UI on the owner's tailnet, as the browser and the UI see it.
const hubHost = "i2c-hub." + tailnet + ":8443"

// ownOrigin is the origin of the UI's own page.
const ownOrigin = "https://" + hubHost

// browserHeaders are the headers a browser sets on a form post: Origin and Sec-Fetch-Site; an
// empty value is a header the browser does not send.
type browserHeaders struct {
	label     string
	origin    string
	fetchSite string
}

// crossSite are form posts that a page of another origin makes: another site in a new and in
// an older browser, a sandbox of the same tailnet (same site, another origin), a sandboxed frame
// whose origin is null, and fetch metadata with no Origin.
var crossSite = []browserHeaders{
	{"another site", "https://evil.example", "cross-site"},
	{"another site in an older browser", "https://evil.example", ""},
	{"a sandbox of the tailnet", "https://i2c-demo." + tailnet, "same-site"},
	{"a sandboxed frame", "null", "cross-site"},
	{"fetch metadata only", "", "cross-site"},
}

// sameOrigin are form posts of the UI's own page, in a new and in an older browser.
var sameOrigin = []browserHeaders{
	{"the UI's own page", ownOrigin, "same-origin"},
	{"the UI's own page in an older browser", ownOrigin, ""},
}

// postFrom posts a form to the UI with the headers of a browser, at the UI's tailnet host.
func (f *fixture) postFrom(t *testing.T, path string, form url.Values, h browserHeaders) *httptest.ResponseRecorder {
	t.Helper()
	req := httptest.NewRequest(http.MethodPost, path, strings.NewReader(form.Encode()))
	req.Host = hubHost
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	if h.origin != "" {
		req.Header.Set("Origin", h.origin)
	}
	if h.fetchSite != "" {
		req.Header.Set("Sec-Fetch-Site", h.fetchSite)
	}
	rec := httptest.NewRecorder()
	f.handler.ServeHTTP(rec, req)
	return rec
}

// startFormValues is a whole start form of the run `demo`.
func startFormValues() url.Values {
	return url.Values{"name": {runName}, "repo": {repo}, "idea": {idea}}
}

// hasActor tells whether the fake Substrate still holds the actor `i2c-<run>`.
func (f *fixture) hasActor(run string) bool {
	f.control.mu.Lock()
	defer f.control.mu.Unlock()
	_, ok := f.control.actors["i2c-"+run]
	return ok
}

func TestACrossSiteStartIsRefusedWith403(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only (only the owner reaches the
	// sessions: a cross-site start; F14, CWE-352)
	// Fails when: a whole start form posted by a page of another origin (another site, a
	// sandbox of the tailnet, a null origin, or fetch metadata that says cross-site) is
	// answered with another code than 403.
	for _, h := range crossSite {
		t.Run(h.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			rec := f.postFrom(t, "/runs", startFormValues(), h)
			if rec.Code != http.StatusForbidden {
				t.Fatalf("POST /runs from %s = %d, want 403", h.label, rec.Code)
			}
		})
	}
}

func TestACrossSiteStartStartsNothing(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only (a cross-site start starts no
	// run with the owner's tokens; F14)
	// Fails when: a start form posted by a page of another origin calls CreateActor, asks the
	// hub Inbox for a link offer, or sends a start request that holds the owner's tokens.
	for _, h := range crossSite {
		t.Run(h.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.postFrom(t, "/runs", startFormValues(), h)
			f.assertNothingMade(t, "posted from "+h.label)
		})
	}
}

func TestACrossSiteDeleteIsRefusedWith403(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only (a cross-site delete; F14)
	// Fails when: a delete of `demo` with the typed name `demo`, posted by a page of another
	// origin, is answered with another code than 403 (the typed name is the attacker's too).
	for _, h := range crossSite {
		t.Run(h.label, func(t *testing.T) {
			f := twoSandboxes(t)
			rec := f.postFrom(t, "/runs/demo/delete", url.Values{"confirm": {"demo"}}, h)
			if rec.Code != http.StatusForbidden {
				t.Fatalf("POST /runs/demo/delete from %s = %d, want 403", h.label, rec.Code)
			}
		})
	}
}

func TestACrossSiteDeleteKeepsTheActor(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only (a cross-site delete deletes
	// nothing; F14)
	// Fails when: a delete of `demo` with the typed name, posted by a page of another origin,
	// calls Substrate's DeleteActor, or the actor i2c-demo is gone after it.
	for _, h := range crossSite {
		t.Run(h.label, func(t *testing.T) {
			f := twoSandboxes(t)
			f.postFrom(t, "/runs/demo/delete", url.Values{"confirm": {"demo"}}, h)
			if deletes := f.control.deleted(); len(deletes) != 0 || !f.hasActor("demo") {
				t.Fatalf("a delete from %s called DeleteActor %d times (actor kept: %v), want none",
					h.label, len(deletes), f.hasActor("demo"))
			}
		})
	}
}

func TestASameOriginStartStillStartsTheRun(t *testing.T) {
	// Scenario: A run started in the UI reaches the hub Inbox (the other side of the
	// cross-site rule: the UI's own form; F14)
	// Fails when: the start form posted by the UI's own page (Origin https://i2c-hub.<tailnet>
	// :8443, with or without Sec-Fetch-Site same-origin) is not answered 303, or creates no
	// actor or sends no start request.
	for _, h := range sameOrigin {
		t.Run(h.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			rec := f.postFrom(t, "/runs", startFormValues(), h)
			starts := f.waitForStarts()
			if rec.Code != http.StatusSeeOther || len(f.control.created()) != 1 || len(starts) != 1 {
				t.Fatalf("POST /runs from %s = %d with %d CreateActor and %d start requests, want 303, 1 and 1",
					h.label, rec.Code, len(f.control.created()), len(starts))
			}
		})
	}
}

func TestASameOriginDeleteStillDeletesTheActor(t *testing.T) {
	// Scenario: A delete with the typed name removes the sandbox (the other side of the
	// cross-site rule: the UI's own delete form; F14)
	// Fails when: a delete of `demo` with the typed name, posted by the UI's own page, is not
	// answered 303, or the actor i2c-demo stays.
	for _, h := range sameOrigin {
		t.Run(h.label, func(t *testing.T) {
			f := twoSandboxes(t)
			rec := f.postFrom(t, "/runs/demo/delete", url.Values{"confirm": {"demo"}}, h)
			if rec.Code != http.StatusSeeOther || f.hasActor("demo") {
				t.Fatalf("POST /runs/demo/delete from %s = %d (actor kept: %v), want 303 and the actor gone",
					h.label, rec.Code, f.hasActor("demo"))
			}
		})
	}
}

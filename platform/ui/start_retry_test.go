// Tests of the start request that the management UI sends again (fix round 3 of the change
// hosted-platform, finding F106): a new sandbox may not be reachable at once, so the UI sends
// the start request again after a 502, 503 or 504 of the router, and a 409 on a later try counts
// as an accepted start, since an earlier try reached the start server. They use the fakes of
// ui_test.go: the fake atenet-router answers the start requests in the order of its startCodes.
// The UI waits 2 s between two tries, so each test of a second try takes about 2 s.
package ui_test

import (
	"net/http"
	"testing"
)

func TestA409AfterALostAnswerCountsAsStarted(t *testing.T) {
	// Scenario: A 409 after a lost answer counts as started
	// Fails when: the first start request answers 504 and the next one 409, and the start form
	// is answered with the form and an error instead of 303 to `/` (the 409 taken as a refusal).
	f := newFixture(t, http.StatusConflict)
	f.router.startCodes = []int{http.StatusGatewayTimeout, http.StatusConflict}
	rec := f.submit(t)
	if rec.Code != http.StatusSeeOther || rec.Header().Get("Location") != "/" {
		t.Fatalf("POST /runs after a 504 and a 409 = %d to %q with the alert %q, want 303 to \"/\"",
			rec.Code, rec.Header().Get("Location"), alertText(rec.Body.String()))
	}
}

func TestA409OnTheFirstTryIsStillAnError(t *testing.T) {
	// Scenario: A 409 after a lost answer counts as started (the other side: a 409 with no try
	// before it means a start was accepted before this run's request, so it is no start of this
	// run)
	// Fails when: a start whose first and only start request answers 409 is answered with 303,
	// or the form comes back with no error in its alert.
	f := newFixture(t, http.StatusConflict)
	rec := f.submit(t)
	if rec.Code == http.StatusSeeOther {
		t.Fatalf("POST /runs whose first start request answered 409 = 303, want the form with an error")
	}
	if alert := alertText(rec.Body.String()); alert == "" {
		t.Fatalf("the form of a start whose first start request answered 409 has no alert:\n%s", rec.Body.String())
	}
}

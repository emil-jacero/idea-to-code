// Tests of the answers of a delete that does not remove a sandbox (fix round 3 of the change
// hosted-platform): a delete of a sandbox that is gone answers 404, and a delete that Substrate
// refuses answers 502 with Substrate's error and keeps the actor. They use the fakes of
// ui_test.go: Substrate's Control API answers NotFound for an actor it does not hold, and
// refuses every DeleteActor with its refuseDelete.
package ui_test

import (
	"net/http"
	"net/url"
	"strings"
	"testing"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

// deleteRefusal is the message of the fake Substrate when it refuses a delete.
const deleteRefusal = "the service account may not delete actors in i2c-test"

// refusingDeletes is the install of twoSandboxes whose Substrate refuses every DeleteActor with
// deleteRefusal.
func refusingDeletes(t *testing.T) *fixture {
	t.Helper()
	f := twoSandboxes(t)
	f.control.mu.Lock()
	f.control.refuseDelete = status.Error(codes.PermissionDenied, deleteRefusal)
	f.control.mu.Unlock()
	return f
}

func TestADeleteOfASandboxThatIsGoneAnswers404(t *testing.T) {
	// Scenario: A delete of a sandbox that is gone answers 404
	// Fails when: a delete of `demo` with the typed name `demo`, while no actor `i2c-demo`
	// exists, is answered with another code than 404 (a redirect as if it was deleted, or 502).
	f := newFixture(t, http.StatusAccepted)
	f.addActor("other", ateapi.ActorState_ACTOR_STATE_SUSPENDED)
	rec := f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	if rec.Code != http.StatusNotFound {
		t.Fatalf("POST /runs/demo/delete of a sandbox that is gone = %d, want 404: %s",
			rec.Code, alertText(rec.Body.String()))
	}
}

func TestADeleteThatSubstrateRefusesAnswers502WithItsError(t *testing.T) {
	// Scenario: A delete that Substrate refuses answers 502
	// Fails when: a delete of `demo` with the typed name that Substrate refuses is answered with
	// another code than 502, or the page's alert does not hold Substrate's error.
	f := refusingDeletes(t)
	rec := f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	if rec.Code != http.StatusBadGateway {
		t.Fatalf("POST /runs/demo/delete refused by Substrate = %d, want 502", rec.Code)
	}
	if alert := alertText(rec.Body.String()); !strings.Contains(alert, deleteRefusal) {
		t.Fatalf("the alert of a delete refused by Substrate = %q, want Substrate's error %q", alert, deleteRefusal)
	}
}

func TestADeleteThatSubstrateRefusesKeepsTheRow(t *testing.T) {
	// Scenario: A delete that Substrate refuses answers 502 (and the actor stays)
	// Fails when: after Substrate refused the delete of `demo`, the page no longer lists the
	// row of `demo`.
	f := refusingDeletes(t)
	f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	if body := f.page(t); !hasRowOf(body, "demo") {
		t.Fatalf("the row of demo is gone after Substrate refused its delete:\n%s", body)
	}
}

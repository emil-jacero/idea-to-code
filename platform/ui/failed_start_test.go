// Tests of a failed start in the management UI (slice S8 of the change hosted-platform): a taken
// name is refused before anything is made, a refusal of Substrate leaves nothing behind, and a
// sandbox whose start server reports `failed` is listed with its step, its error and a delete
// button. A sandbox whose start server reports `starting` is listed as `running (starting)`,
// and one whose start server does not answer as `running (no status)`. They use the fakes of
// ui_test.go: Substrate's Control API (which can refuse CreateActor), the fake atenet-router
// (which answers GET /status for each actor, or closes the connection with no answer) and the
// fake `plannotator` command, which writes each call to a file.
//
// Plannotator 0.29.49 has no command that withdraws a link offer: `inbox link --offer` makes a
// one-time code that stays open until it is redeemed or for 10 minutes (`inbox link --help`).
// So "no link offer stays open on the hub" is tested as: the UI asks the hub Inbox for no
// offer when Substrate refuses the actor, that is, it makes the offer only after CreateActor
// succeeds.
package ui_test

import (
	"net/http"
	"net/url"
	"os"
	"regexp"
	"strings"
	"testing"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

// substrateRefusal is the message of the fake Substrate when it refuses an actor.
const substrateRefusal = "the atespace i2c-test holds its quota of 20 actors"

// failedError is the error that the fake start server of a failed sandbox reports.
const failedError = "tailscale exited 1: backend error: invalid key"

var alertPattern = regexp.MustCompile(`(?is)<(\w+)\b[^>]*\brole="alert"[^>]*>(.*?)</(\w+)>`)

// alertText returns the text of the page's alert, or "" when it has none.
func alertText(body string) string {
	m := alertPattern.FindStringSubmatch(body)
	if m == nil {
		return ""
	}
	return textOf(m[2])
}

// offerCalls returns each call of the fake plannotator that asks the hub Inbox for a link offer.
func (f *fixture) offerCalls(t *testing.T) []string {
	t.Helper()
	data, err := os.ReadFile(f.plannotator)
	if err != nil && !os.IsNotExist(err) {
		t.Fatalf("read the calls of the fake plannotator: %v", err)
	}
	var out []string
	for _, line := range strings.Split(string(data), "\n") {
		args := strings.Fields(line)
		hasLink, hasOffer := false, false
		for _, arg := range args {
			hasLink = hasLink || arg == "link"
			hasOffer = hasOffer || arg == "--offer"
		}
		if hasLink && hasOffer {
			out = append(out, line)
		}
	}
	return out
}

// routedTo returns every request the fake router took for the actor `i2c-<run>`.
func (f *fixture) routedTo(run string) []routed {
	f.router.mu.Lock()
	defer f.router.mu.Unlock()
	var out []routed
	for _, r := range f.router.requests {
		if r.Target == atespace+"/i2c-"+run {
			out = append(out, r)
		}
	}
	return out
}

// takenStates are the states of an existing sandbox `demo` whose name a new run takes.
var takenStates = []struct {
	label string
	state ateapi.ActorState
}{
	{"running", ateapi.ActorState_ACTOR_STATE_RUNNING},
	{"suspended", ateapi.ActorState_ACTOR_STATE_SUSPENDED},
}

func TestATakenNameShowsThatTheNameIsTaken(t *testing.T) {
	// Scenario: A taken name is refused
	// Fails when: a start with the name of an existing sandbox (running or suspended) is
	// answered with a redirect, or the form comes back without an alert that says the name
	// `demo` is taken.
	for _, tc := range takenStates {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.addActor(runName, tc.state)
			rec := f.submit(t)
			body := rec.Body.String()
			if rec.Code == http.StatusSeeOther {
				t.Fatalf("POST /runs with the taken name %s = 303, want the form with an error", runName)
			}
			startForm(t, body)
			alert := alertText(body)
			if !regexp.MustCompile(`(?i)\btaken\b`).MatchString(alert) || !strings.Contains(alert, runName) {
				t.Fatalf("the alert of a start with the taken name %s = %q, want one that says %s is taken",
					runName, alert, runName)
			}
		})
	}
}

func TestATakenNameCreatesNoActor(t *testing.T) {
	// Scenario: A taken name is refused
	// Fails when: a start with the name of an existing sandbox calls Substrate's CreateActor
	// (the UI must refuse the name before it creates anything), or sends a start request.
	for _, tc := range takenStates {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.addActor(runName, tc.state)
			f.submit(t)
			if creates := f.control.created(); len(creates) != 0 {
				t.Fatalf("a start with the taken name %s called CreateActor %d times, want none",
					runName, len(creates))
			}
			if starts := f.router.starts(); len(starts) != 0 {
				t.Fatalf("a start with the taken name %s sent %d start requests, want none", runName, len(starts))
			}
		})
	}
}

func TestATakenNameMakesNoLinkOffer(t *testing.T) {
	// Scenario: A taken name is refused
	// Fails when: a start with the name of an existing sandbox asks the hub Inbox for a link
	// offer, which would stay open on the hub (the UI must refuse before it creates anything).
	f := newFixture(t, http.StatusAccepted)
	f.addActor(runName, ateapi.ActorState_ACTOR_STATE_RUNNING)
	f.submit(t)
	if offers := f.offerCalls(t); len(offers) != 0 {
		t.Fatalf("a start with the taken name %s made link offers %q, want none", runName, offers)
	}
}

func TestANameThatNoSandboxHoldsIsNotTaken(t *testing.T) {
	// Scenario: A taken name is refused (the rule's other side: only the name a sandbox holds)
	// Fails when: with the sandbox `demo` in the install, a start of a run whose name only
	// looks like it (`dem`, `demo2`) is refused instead of creating its own actor.
	for _, name := range []string{"dem", "demo2"} {
		t.Run(name, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.addActor(runName, ateapi.ActorState_ACTOR_STATE_RUNNING)
			rec := f.submitForm(t, url.Values{"name": {name}})
			if rec.Code != http.StatusSeeOther {
				t.Fatalf("POST /runs with the free name %s = %d, want 303: %s", name, rec.Code, alertText(rec.Body.String()))
			}
			creates := f.control.created()
			if len(creates) != 1 || creates[0].GetActor().GetMetadata().GetName() != "i2c-"+name {
				t.Fatalf("CreateActor calls = %d, want one of i2c-%s", len(creates), name)
			}
		})
	}
}

// refusingFixture is a UI whose Substrate refuses every CreateActor with substrateRefusal.
func refusingFixture(t *testing.T) *fixture {
	t.Helper()
	f := newFixture(t, http.StatusAccepted)
	f.control.mu.Lock()
	f.control.refuseCreate = status.Error(codes.ResourceExhausted, substrateRefusal)
	f.control.mu.Unlock()
	return f
}

func TestARefusalOfSubstrateShowsItsError(t *testing.T) {
	// Scenario: A refusal of Substrate leaves nothing behind
	// Fails when: a start that Substrate refuses is answered with a redirect, or the form
	// comes back without Substrate's error in its alert.
	f := refusingFixture(t)
	rec := f.submit(t)
	body := rec.Body.String()
	if rec.Code == http.StatusSeeOther {
		t.Fatalf("POST /runs refused by Substrate = 303, want the form with Substrate's error")
	}
	startForm(t, body)
	if alert := alertText(body); !strings.Contains(alert, substrateRefusal) {
		t.Fatalf("the alert of a start refused by Substrate = %q, want Substrate's error %q", alert, substrateRefusal)
	}
}

func TestARefusalOfSubstrateLeavesNoLinkOfferOpen(t *testing.T) {
	// Scenario: A refusal of Substrate leaves nothing behind
	// Fails when: the UI asks the hub Inbox for a link offer on a start that Substrate
	// refuses. Plannotator 0.29.49 cannot withdraw an offer, so an offer made before the
	// refusal stays open on the hub for 10 minutes; the offer must come after CreateActor.
	f := refusingFixture(t)
	f.submit(t)
	if offers := f.offerCalls(t); len(offers) != 0 {
		t.Fatalf("a start refused by Substrate made link offers %q, want none", offers)
	}
}

func TestARefusalOfSubstrateLeavesNoActor(t *testing.T) {
	// Scenario: A refusal of Substrate leaves nothing behind
	// Fails when: after a start that Substrate refuses, the page lists a sandbox of the run,
	// or the UI sends a start request.
	f := refusingFixture(t)
	f.submit(t)
	if starts := f.router.starts(); len(starts) != 0 {
		t.Fatalf("a start refused by Substrate sent %d start requests, want none", len(starts))
	}
	if body := f.page(t); hasRowOf(body, runName) {
		t.Fatalf("the page lists %s after Substrate refused its actor:\n%s", runName, body)
	}
}

func TestAStartWithAFreeNameMakesItsOfferAfterTheActor(t *testing.T) {
	// Scenario: A refusal of Substrate leaves nothing behind (the other side: a start that
	// Substrate takes still carries the hub's offer)
	// Fails when: a start that Substrate takes makes no link offer, or sends a start request
	// without the offer the hub Inbox printed.
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	if offers := f.offerCalls(t); len(offers) != 1 {
		t.Fatalf("a started run made %d link offers, want one", len(offers))
	}
	if body := f.startBody(t); body["hub_offer"] != hubOffer {
		t.Fatalf("start request field hub_offer = %v, want %q", body["hub_offer"], hubOffer)
	}
}

// failedSandbox is an install with the running sandbox `demo`, whose start server reports
// `failed` at the step `tailnet`, and the running sandbox `other`, whose start server reports
// `running`.
func failedSandbox(t *testing.T) *fixture {
	t.Helper()
	f := newFixture(t, http.StatusAccepted)
	f.addActor("demo", ateapi.ActorState_ACTOR_STATE_RUNNING)
	f.addActor("other", ateapi.ActorState_ACTOR_STATE_RUNNING)
	f.router.mu.Lock()
	f.router.statuses = map[string]string{
		atespace + "/i2c-demo": `{"phase":"failed","step":"tailnet","error":"` + failedError + `"}`,
	}
	f.router.mu.Unlock()
	return f
}

func TestAFailedStartIsListedAsFailedWithItsStep(t *testing.T) {
	// Scenario: A failed start shows its step
	// Fails when: the row of a sandbox whose start server reports `failed` at the step
	// `tailnet` does not show the state `failed` and the step `tailnet`, or still shows it as
	// `running`.
	f := failedSandbox(t)
	row := textOf(rowOf(t, f.page(t), "demo"))
	for _, word := range []string{"failed", "tailnet"} {
		if !regexp.MustCompile(`(^|\W)` + word + `(\W|$)`).MatchString(row) {
			t.Errorf("the row of demo does not show %s: %q", word, row)
		}
	}
	if regexp.MustCompile(`(^|\s)running(\s|$)`).MatchString(row) {
		t.Errorf("the row of the failed sandbox demo shows the state running: %q", row)
	}
}

func TestAFailedStartShowsItsError(t *testing.T) {
	// Scenario: A failed start shows its step
	// Fails when: the row of a sandbox whose start failed does not show the error that its
	// start server reports.
	f := failedSandbox(t)
	row := textOf(rowOf(t, f.page(t), "demo"))
	if !strings.Contains(row, failedError) {
		t.Fatalf("the row of demo does not show the error %q: %q", failedError, row)
	}
}

func TestAFailedStartHasADeleteButton(t *testing.T) {
	// Scenario: A failed start shows its step
	// Fails when: the row of a sandbox whose start failed has no delete form that posts to
	// `/runs/demo/delete` with the field `confirm` and a button.
	f := failedSandbox(t)
	row := rowOf(t, f.page(t), "demo")
	form := regexp.MustCompile(`(?is)<form\b[^>]*\baction="/runs/demo/delete"[^>]*>.*?</form>`).FindString(row)
	if form == "" {
		t.Fatalf("the row of the failed sandbox demo has no delete form: %s", row)
	}
	if !regexp.MustCompile(`<input\b[^>]*\bname="confirm"`).MatchString(form) ||
		!regexp.MustCompile(`(?i)<button\b`).MatchString(form) {
		t.Fatalf("the delete form of demo has no confirm field or no button: %s", form)
	}
}

func TestARunningStartIsNotListedAsFailed(t *testing.T) {
	// Scenario: A failed start shows its step (the other side: only the sandbox whose start
	// failed)
	// Fails when: the row of the sandbox `other`, whose start server reports `running`, shows
	// `failed`, the step or the error of the sandbox `demo`.
	f := failedSandbox(t)
	row := textOf(rowOf(t, f.page(t), "other"))
	if strings.Contains(row, "failed") || strings.Contains(row, "tailnet") || strings.Contains(row, failedError) {
		t.Fatalf("the row of the running sandbox other shows a failure: %q", row)
	}
}

func TestTheStatusOfARunningSandboxIsAskedThroughTheRouter(t *testing.T) {
	// Scenario: A failed start shows its step
	// Fails when: a page load sends no `GET /status` through the router to a sandbox that
	// Substrate lists as running, so the UI cannot learn that its start failed.
	f := failedSandbox(t)
	f.page(t)
	asked := false
	for _, r := range f.routedTo("demo") {
		asked = asked || (r.Method == http.MethodGet && r.Path == "/status")
	}
	if !asked {
		t.Fatalf("a page load asked no GET /status of the running sandbox demo")
	}
}

func TestNoRequestReachesASandboxThatIsNotRunning(t *testing.T) {
	// Scenario: A failed start shows its step (the rule's edge: a request through the router
	// wakes a suspended actor, so the UI asks only a sandbox that Substrate lists as running)
	// Fails when: a page load sends any request through the router to a sandbox in another
	// state than running.
	states := []ateapi.ActorState{
		ateapi.ActorState_ACTOR_STATE_SUSPENDED, ateapi.ActorState_ACTOR_STATE_SUSPENDING,
		ateapi.ActorState_ACTOR_STATE_RESUMING, ateapi.ActorState_ACTOR_STATE_CRASHED,
		ateapi.ActorState_ACTOR_STATE_DELETING, ateapi.ActorState_ACTOR_STATE_REVERTING,
		ateapi.ActorState_ACTOR_STATE_UNSPECIFIED,
	}
	for _, state := range states {
		t.Run(state.String(), func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.addActor("other", state)
			f.page(t)
			if reqs := f.routedTo("other"); len(reqs) != 0 {
				t.Fatalf("a page load sent %d requests to the sandbox other in the state %s, want none",
					len(reqs), state)
			}
		})
	}
}

// startInProgress is an install with three running sandboxes: `demo`, whose start server
// reports `starting`, `mute`, whose start server does not answer, and `other`, whose start
// server reports `running`.
func startInProgress(t *testing.T) *fixture {
	t.Helper()
	f := newFixture(t, http.StatusAccepted)
	for _, name := range []string{"demo", "mute", "other"} {
		f.addActor(name, ateapi.ActorState_ACTOR_STATE_RUNNING)
	}
	f.router.mu.Lock()
	f.router.statuses = map[string]string{atespace + "/i2c-demo": `{"phase":"starting"}`}
	f.router.silent = map[string]bool{atespace + "/i2c-mute": true}
	f.router.mu.Unlock()
	return f
}

func TestAStartInProgressIsListedAsRunningStarting(t *testing.T) {
	// Scenario: A start in progress is shown
	// Fails when: the row of a running sandbox whose start server reports `starting` does
	// not show `running (starting)`, such as a bare `running` that hides the start under way.
	f := startInProgress(t)
	if row := textOf(rowOf(t, f.page(t), "demo")); !strings.Contains(row, "running (starting)") {
		t.Fatalf("the row of demo, whose start server reports starting = %q, want running (starting)", row)
	}
}

func TestASandboxWhoseStartServerDoesNotAnswerIsListedAsNoStatus(t *testing.T) {
	// Scenario: A start in progress is shown (the requirement also names `running (no status)`)
	// Fails when: the row of a running sandbox whose start server closes the connection with
	// no answer to GET /status does not show `running (no status)`, or the page fails.
	f := startInProgress(t)
	if row := textOf(rowOf(t, f.page(t), "mute")); !strings.Contains(row, "running (no status)") {
		t.Fatalf("the row of mute, whose start server does not answer = %q, want running (no status)", row)
	}
}

func TestARunningStartShowsNeitherStartingNorNoStatus(t *testing.T) {
	// Scenario: A start in progress is shown (the other side: only the sandbox whose start is
	// under way or whose start server is silent)
	// Fails when: the row of the sandbox `other`, whose start server reports `running`, shows
	// `(starting)` or `(no status)` beside its state.
	f := startInProgress(t)
	row := textOf(rowOf(t, f.page(t), "other"))
	if strings.Contains(row, "(starting)") || strings.Contains(row, "(no status)") {
		t.Fatalf("the row of other, whose start server reports running = %q, want no (starting) and no (no status)", row)
	}
}

// oneStatus is an install with the running sandbox `demo`, whose start server answers GET
// /status with the HTTP status code and the body given (code 0: 200).
func oneStatus(t *testing.T, code int, body string) *fixture {
	t.Helper()
	f := newFixture(t, http.StatusAccepted)
	f.addActor("demo", ateapi.ActorState_ACTOR_STATE_RUNNING)
	f.router.mu.Lock()
	f.router.statuses = map[string]string{atespace + "/i2c-demo": body}
	if code != 0 {
		f.router.statusCodes = map[string]int{atespace + "/i2c-demo": code}
	}
	f.router.mu.Unlock()
	return f
}

func TestAWaitingStartIsListedAsRunningStarting(t *testing.T) {
	// Scenario: A start in progress is shown (the requirement names `waiting` beside
	// `starting`)
	// Fails when: the row of a running sandbox whose start server reports the phase `waiting`
	// does not show `running (starting)`, such as a bare `running` or `running (no status)`.
	f := oneStatus(t, 0, `{"phase":"waiting"}`)
	if row := textOf(rowOf(t, f.page(t), "demo")); !strings.Contains(row, "running (starting)") {
		t.Fatalf("the row of demo, whose start server reports waiting = %q, want running (starting)", row)
	}
}

func TestAStatusAnsweredWithAnErrorIsListedAsNoStatus(t *testing.T) {
	// Scenario: A start in progress is shown (the requirement also names an answer with an
	// error as `running (no status)`)
	// Fails when: the row of a running sandbox whose GET /status is answered with an HTTP
	// error (500 with a body that reads `running`, 502 with a text body) does not show
	// `running (no status)`, such as a bare `running` read from the body of the error.
	cases := []struct {
		label string
		code  int
		body  string
	}{
		{"500 with a running body", http.StatusInternalServerError, `{"phase":"running"}`},
		{"502 with a text body", http.StatusBadGateway, "upstream connect error"},
	}
	for _, tc := range cases {
		t.Run(tc.label, func(t *testing.T) {
			f := oneStatus(t, tc.code, tc.body)
			if row := textOf(rowOf(t, f.page(t), "demo")); !strings.Contains(row, "running (no status)") {
				t.Fatalf("the row of demo, whose GET /status is answered %d = %q, want running (no status)", tc.code, row)
			}
		})
	}
}

func TestAStatusWithAnUnreadableBodyIsListedAsNoStatus(t *testing.T) {
	// Scenario: A start in progress is shown (the requirement also names an answer with a body
	// the UI cannot read as `running (no status)`)
	// Fails when: the row of a running sandbox whose GET /status is answered 200 with a body
	// that is no JSON object of a phase (an HTML page, JSON cut off mid-way) does not show
	// `running (no status)`, or the page fails.
	cases := []struct {
		label string
		body  string
	}{
		{"an HTML page", "<html><body>Service Unavailable</body></html>"},
		{"JSON cut off", `{"phase":"star`},
	}
	for _, tc := range cases {
		t.Run(tc.label, func(t *testing.T) {
			f := oneStatus(t, 0, tc.body)
			if row := textOf(rowOf(t, f.page(t), "demo")); !strings.Contains(row, "running (no status)") {
				t.Fatalf("the row of demo, whose GET /status body is %s = %q, want running (no status)", tc.label, row)
			}
		})
	}
}

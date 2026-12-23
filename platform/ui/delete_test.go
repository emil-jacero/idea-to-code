// Tests of the delete of a sandbox in the management UI (slice S5 of the change hosted-platform):
// `POST /runs/{name}/delete` deletes the actor `i2c-<name>` only when the form's `confirm` holds
// the run name, and no other route or action of the UI deletes an actor. They use the fakes of
// ui_test.go: Substrate's Control API, which records each DeleteActor call, the fake
// atenet-router and the fake `plannotator` command.
package ui_test

import (
	"net/http"
	"net/http/httptest"
	"net/url"
	"regexp"
	"strings"
	"testing"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
)

// deleteRun posts the delete form of the run with the given form fields.
func (f *fixture) deleteRun(t *testing.T, run string, form url.Values) *httptest.ResponseRecorder {
	t.Helper()
	req := httptest.NewRequest(http.MethodPost, "/runs/"+run+"/delete", strings.NewReader(form.Encode()))
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	rec := httptest.NewRecorder()
	f.handler.ServeHTTP(rec, req)
	return rec
}

// hasRowOf tells whether the page has a table row whose text holds the run name as a word.
func hasRowOf(body, run string) bool {
	word := regexp.MustCompile(`(^|\s)` + regexp.QuoteMeta(run) + `(\s|$)`)
	for _, row := range rowPattern.FindAllString(body, -1) {
		if word.MatchString(textOf(row)) {
			return true
		}
	}
	return false
}

// refusedDelete is a delete that names a run and types something else than its name.
type refusedDelete struct {
	label string
	run   string     // the run in the path
	form  url.Values // the form, with or without `confirm`
}

// refusedDeletes are the edges of the rule "only when the owner types the run name": no
// confirmation, an empty one, another run, a prefix and a longer name, the actor's name, and
// the name in another case. Each names the run `demo`, except the last, which types `demo` in
// the delete of `other`.
var refusedDeletes = []refusedDelete{
	{"no confirm field", "demo", url.Values{}},
	{"an empty confirm", "demo", url.Values{"confirm": {""}}},
	{"another run's name", "demo", url.Values{"confirm": {"other"}}},
	{"a prefix of the name", "demo", url.Values{"confirm": {"dem"}}},
	{"a longer name", "demo", url.Values{"confirm": {"demo2"}}},
	{"the actor's name", "demo", url.Values{"confirm": {"i2c-demo"}}},
	{"the name in capitals", "demo", url.Values{"confirm": {"DEMO"}}},
	{"the name of another run typed", "other", url.Values{"confirm": {"demo"}}},
}

func TestADeleteWithoutTheTypedNameAnswers400(t *testing.T) {
	// Scenario: A delete without the typed name is refused
	// Fails when: a delete whose `confirm` is missing, empty or not exactly the run name of the
	// path is answered with another code than 400 (a missing route answers 404).
	for _, tc := range refusedDeletes {
		t.Run(tc.label, func(t *testing.T) {
			f := twoSandboxes(t)
			rec := f.deleteRun(t, tc.run, tc.form)
			if rec.Code != http.StatusBadRequest {
				t.Fatalf("POST /runs/%s/delete with %q = %d, want 400", tc.run, tc.form.Encode(), rec.Code)
			}
		})
	}
}

func TestADeleteWithoutTheTypedNameKeepsTheActor(t *testing.T) {
	// Scenario: A delete without the typed name is refused
	// Fails when: a delete whose `confirm` is missing, empty or not exactly the run name of the
	// path calls Substrate's DeleteActor, or the run's row is gone from the list after it.
	for _, tc := range refusedDeletes {
		t.Run(tc.label, func(t *testing.T) {
			f := twoSandboxes(t)
			f.deleteRun(t, tc.run, tc.form)
			if deletes := f.control.deleted(); len(deletes) != 0 {
				t.Fatalf("POST /runs/%s/delete with %q called DeleteActor %d times, want none",
					tc.run, tc.form.Encode(), len(deletes))
			}
			body := f.page(t)
			for _, run := range []string{"demo", "other"} {
				if !hasRowOf(body, run) {
					t.Errorf("the row of %s is gone from the list after a refused delete", run)
				}
			}
		})
	}
}

func TestADeleteWithTheTypedNameAnswersWithARedirectToThePage(t *testing.T) {
	// Scenario: A delete with the typed name removes the sandbox
	// Fails when: a delete of `demo` with the typed name `demo` is not answered with 303 to `/`.
	f := twoSandboxes(t)
	rec := f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	if rec.Code != http.StatusSeeOther || rec.Header().Get("Location") != "/" {
		t.Fatalf("POST /runs/demo/delete = %d to %q, want 303 to \"/\": %s",
			rec.Code, rec.Header().Get("Location"), rec.Body.String())
	}
}

func TestADeleteWithTheTypedNameDeletesTheActorOfTheRun(t *testing.T) {
	// Scenario: A delete with the typed name removes the sandbox
	// Fails when: a delete of `demo` with the typed name `demo` calls Substrate's DeleteActor
	// not exactly once, or not for the actor `i2c-demo` of the install's atespace.
	f := twoSandboxes(t)
	f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	deletes := f.control.deleted()
	if len(deletes) != 1 {
		t.Fatalf("want one DeleteActor call, got %d", len(deletes))
	}
	got := [2]string{deletes[0].GetActor().GetAtespace(), deletes[0].GetActor().GetName()}
	if want := [2]string{atespace, "i2c-demo"}; got != want {
		t.Fatalf("DeleteActor (atespace, name) = %q, want %q", got, want)
	}
}

func TestADeleteWithTheTypedNameRemovesTheRowFromTheList(t *testing.T) {
	// Scenario: A delete with the typed name removes the sandbox
	// Fails when: after a delete of `demo` with the typed name `demo` the page still lists a row
	// of `demo`, or no longer lists the row of the other run `other`.
	f := twoSandboxes(t)
	f.deleteRun(t, "demo", url.Values{"confirm": {"demo"}})
	body := f.page(t)
	if hasRowOf(body, "demo") {
		t.Errorf("the row of demo is still in the list after its delete:\n%s", body)
	}
	if !hasRowOf(body, "other") {
		t.Errorf("the row of other is gone after the delete of demo:\n%s", body)
	}
}

func TestEachRowHasADeleteFormThatAsksForTheRunName(t *testing.T) {
	// Scenario: A delete with the typed name removes the sandbox (assumption: the owner sends
	// the delete from the page, so each row carries the form of the route)
	// Fails when: the row of a sandbox has no form that posts to `/runs/<run>/delete` with a
	// field named `confirm` in it, or its form posts the delete of another run.
	f := twoSandboxes(t)
	body := f.page(t)
	for _, run := range []string{"demo", "other"} {
		row := rowOf(t, body, run)
		form := regexp.MustCompile(`(?is)<form\b[^>]*\baction="/runs/` + regexp.QuoteMeta(run) +
			`/delete"[^>]*>.*?</form>`).FindString(row)
		if form == "" {
			t.Errorf("the row of %s has no form that posts to /runs/%s/delete: %s", run, run, row)
			continue
		}
		if !regexp.MustCompile(`(?i)\bmethod="post"`).MatchString(form) {
			t.Errorf("the delete form of %s does not post: %s", run, form)
		}
		if !regexp.MustCompile(`<input\b[^>]*\bname="confirm"`).MatchString(form) {
			t.Errorf("the delete form of %s has no field named confirm: %s", run, form)
		}
	}
}

func TestNoOtherActionOfTheUIDeletesAnActor(t *testing.T) {
	// Scenario: A delete without the typed name is refused (the rule's other edge: the UI
	// deletes no sandbox by itself)
	// Fails when: a page load, a started run, a start that the start server fails, a start
	// form the UI refuses, a start with a taken name, or a GET of the delete route with the
	// typed name calls Substrate's DeleteActor.
	cases := []struct {
		label     string
		startCode int
		act       func(t *testing.T, f *fixture)
	}{
		{"a page load", http.StatusAccepted, func(t *testing.T, f *fixture) { f.page(t) }},
		{"a started run", http.StatusAccepted, func(t *testing.T, f *fixture) {
			f.submitForm(t, url.Values{"name": {"third"}})
			f.waitForStarts()
		}},
		{"a start that the start server fails", http.StatusInternalServerError, func(t *testing.T, f *fixture) {
			f.submitForm(t, url.Values{"name": {"third"}})
			f.waitForStarts()
		}},
		{"a start form the UI refuses", http.StatusAccepted, func(t *testing.T, f *fixture) {
			f.submitForm(t, url.Values{"name": {"Not A Name"}})
		}},
		{"a start with a taken name", http.StatusAccepted, func(t *testing.T, f *fixture) {
			f.submitForm(t, url.Values{"name": {"demo"}})
		}},
		{"a GET of the delete route", http.StatusAccepted, func(t *testing.T, f *fixture) {
			rec := httptest.NewRecorder()
			f.handler.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/runs/demo/delete?confirm=demo", nil))
		}},
	}
	for _, tc := range cases {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, tc.startCode)
			f.addActor("demo", ateapi.ActorState_ACTOR_STATE_RUNNING)
			f.addActor("other", ateapi.ActorState_ACTOR_STATE_SUSPENDED)
			tc.act(t, f)
			if deletes := f.control.deleted(); len(deletes) != 0 {
				t.Fatalf("%s called DeleteActor %d times, want none", tc.label, len(deletes))
			}
		})
	}
}

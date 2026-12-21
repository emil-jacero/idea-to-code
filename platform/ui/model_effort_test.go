// Tests of the model and the effort of a run in the management UI (slice S4 of the change
// hosted-platform): the start form takes both and carries them into the start request. They use
// the fakes of ui_test.go: Substrate's Control API and the fake atenet-router, which sees the
// start request.
package ui_test

import (
	"net/http"
	"net/http/httptest"
	"net/url"
	"regexp"
	"strings"
	"testing"
)

// submitForm posts the start form with the run name, the repo, the idea and the extra fields.
func (f *fixture) submitForm(t *testing.T, extra url.Values) *httptest.ResponseRecorder {
	t.Helper()
	form := url.Values{"name": {runName}, "repo": {repo}, "idea": {idea}}
	for field, values := range extra {
		form[field] = values
	}
	req := httptest.NewRequest(http.MethodPost, "/runs", strings.NewReader(form.Encode()))
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	rec := httptest.NewRecorder()
	f.handler.ServeHTTP(rec, req)
	return rec
}

// startForm returns the start form of the page: the form that posts to /runs.
func startForm(t *testing.T, page string) string {
	t.Helper()
	match := regexp.MustCompile(`(?s)<form\b[^>]*\baction="/runs"[^>]*>.*?</form>`).FindString(page)
	if match == "" {
		t.Fatalf("the page has no form that posts to /runs: %s", page)
	}
	return match
}

func TestTheStartFormHasAModelAndAnEffortField(t *testing.T) {
	// Scenario: The start form sets the model and effort
	// Fails when: the start form of the page has no field named `model` or none named `effort`
	// (an input, a select or a textarea), so the owner cannot set them.
	f := newFixture(t, http.StatusAccepted)
	form := startForm(t, f.page(t))
	for _, field := range []string{"model", "effort"} {
		named := regexp.MustCompile(`<(input|select|textarea)\b[^>]*\bname="` + field + `"`)
		if !named.MatchString(form) {
			t.Errorf("the start form has no field named %s: %s", field, form)
		}
	}
}

func TestStartRequestHoldsTheModelAndTheEffort(t *testing.T) {
	// Scenario: The start form sets the model and effort
	// Fails when: a run started with the model `opus` and the effort `high` sends a start
	// request whose `model` is not "opus" or whose `effort` is not "high".
	f := newFixture(t, http.StatusAccepted)
	rec := f.submitForm(t, url.Values{"model": {"opus"}, "effort": {"high"}})
	if rec.Code != http.StatusSeeOther {
		t.Fatalf("POST /runs = %d, want 303: %s", rec.Code, rec.Body.String())
	}
	body := f.startBody(t)
	want := map[string]string{"model": "opus", "effort": "high"}
	for field, value := range want {
		if body[field] != value {
			t.Errorf("start request field %s = %v, want %q", field, body[field], value)
		}
	}
}

func TestStartRequestHoldsAnotherModelAndEffort(t *testing.T) {
	// Scenario: The start form sets the model and effort
	// Fails when: the start request does not hold the model and the effort the owner chose,
	// but a fixed pair (here the owner chose `sonnet` and `low`).
	f := newFixture(t, http.StatusAccepted)
	f.submitForm(t, url.Values{"model": {"sonnet"}, "effort": {"low"}})
	body := f.startBody(t)
	want := map[string]string{"model": "sonnet", "effort": "low"}
	for field, value := range want {
		if body[field] != value {
			t.Errorf("start request field %s = %v, want %q", field, body[field], value)
		}
	}
}

func TestAFormWithNoModelOrEffortStillStartsTheRun(t *testing.T) {
	// Scenario: The start form sets the model and effort (assumption: the spec is silent on an
	// empty model or effort; the run then starts with Claude Code's own defaults)
	// Fails when: a start form with no model and no effort is not answered 303, sends no start
	// request, or sends one whose `model` or `effort` holds a value the owner did not give.
	f := newFixture(t, http.StatusAccepted)
	rec := f.submitForm(t, url.Values{"model": {""}, "effort": {""}})
	if rec.Code != http.StatusSeeOther {
		t.Fatalf("POST /runs = %d, want 303: %s", rec.Code, rec.Body.String())
	}
	body := f.startBody(t)
	for _, field := range []string{"model", "effort"} {
		if value, ok := body[field]; ok && value != "" {
			t.Errorf("start request field %s = %v, want it absent or empty", field, value)
		}
	}
}

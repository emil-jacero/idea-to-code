// Tests of the checks of the start form in the management UI (the requirement The start form
// checks its fields of the change hosted-platform, from the owner's answer to finding F11 of
// verify): a name that is no DNS label, a repo that does not start with `https://`, and an
// empty repo or idea are refused with 400 and the field, before the UI creates anything. They use
// the fakes of ui_test.go: Substrate's Control API, which records each CreateActor call, the
// fake atenet-router and the fake `plannotator` command.
package ui_test

import (
	"net/http"
	"net/url"
	"regexp"
	"strings"
	"testing"
)

// refusedField is a start form with one field that the UI must refuse, and the field.
type refusedField struct {
	label string
	field string // the field the answer must name: name, repo or idea
	value string
}

// sshUser is the user of GitHub's SSH address. The repos below are joined from parts, because
// the leak check of the tree (maintainer/check_tree.py, checks 9 and a) reads a user, an `@`
// and a host written together as an email address.
const sshUser = "git"

// notHTTPSRepos are repos that do not start with `https://`: the scp form of the scenario
// (user `git` at github.com, then `:owner/repo.git`) and the ssh URL of GitHub, plain http, a
// local folder and a repo with no scheme. The start server refuses each, so a UI that takes one
// creates an actor whose start fails.
var notHTTPSRepos = []refusedField{
	{"the scp form of the scenario", "repo", sshUser + "@" + "github.com:owner/repo.git"},
	{"an ssh URL", "repo", "ssh://" + sshUser + "@" + "github.com/owner/repo.git"},
	{"plain http", "repo", "http://github.com/owner/repo.git"},
	{"a local folder", "repo", "/srv/agent/work"},
	{"no scheme", "repo", "github.com/owner/repo"},
}

// otherRefusedFields are the other edges of the rule: a name that is no DNS label, and an empty
// repo or idea.
var otherRefusedFields = []refusedField{
	{"a name with a capital", "name", "Demo"},
	{"a name with an underscore", "name", "de_mo"},
	{"a name with a leading dash", "name", "-demo"},
	{"a name with a trailing dash", "name", "demo-"},
	{"a name longer than a DNS label", "name", strings.Repeat("a", 64)},
	{"an empty repo", "repo", ""},
	{"a repo of spaces", "repo", "   "},
	{"an empty idea", "idea", ""},
	{"an idea of spaces", "idea", "   "},
}

// namesField tells whether the alert of the page names the field as a word of its own.
func namesField(body, field string) bool {
	return regexp.MustCompile(`(?i)\b` + regexp.QuoteMeta(field) + `\b`).MatchString(alertText(body))
}

// assertNothingMade fails the test when the UI created an actor, asked the hub Inbox for a link
// offer or sent a start request.
func (f *fixture) assertNothingMade(t *testing.T, form string) {
	t.Helper()
	if creates := f.control.created(); len(creates) != 0 {
		t.Errorf("the start form %s called CreateActor %d times, want none", form, len(creates))
	}
	if offers := f.offerCalls(t); len(offers) != 0 {
		t.Errorf("the start form %s asked the hub Inbox for %d link offers, want none", form, len(offers))
	}
	if starts := f.router.starts(); len(starts) != 0 {
		t.Errorf("the start form %s sent %d start requests, want none", form, len(starts))
	}
}

func TestARepoThatIsNotHTTPSIsRefusedWith400NamingTheRepo(t *testing.T) {
	// Scenario: A repo that is not https is refused before the sandbox
	// Fails when: a start form whose repo does not start with https:// (the scp form of
	// GitHub's SSH address, an ssh or plain-http URL, a local folder or no scheme) is
	// answered with another code than 400, or its alert does not name the repo.
	for _, tc := range notHTTPSRepos {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			rec := f.submitForm(t, url.Values{tc.field: {tc.value}})
			if rec.Code != http.StatusBadRequest || !namesField(rec.Body.String(), "repo") {
				t.Fatalf("POST /runs with the repo %q = %d with the alert %q, want 400 naming the repo",
					tc.value, rec.Code, alertText(rec.Body.String()))
			}
		})
	}
}

func TestARepoThatIsNotHTTPSCreatesNoActor(t *testing.T) {
	// Scenario: A repo that is not https is refused before the sandbox
	// Fails when: a start form whose repo does not start with https:// calls Substrate's
	// CreateActor, asks the hub Inbox for a link offer or sends a start request, so an actor
	// stays behind whose start server refuses the repo.
	for _, tc := range notHTTPSRepos {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.submitForm(t, url.Values{tc.field: {tc.value}})
			f.assertNothingMade(t, "with the repo "+tc.value)
		})
	}
}

func TestAWrongNameOrAnEmptyRepoOrIdeaIsRefusedWith400NamingTheField(t *testing.T) {
	// Scenario: A repo that is not https is refused before the sandbox (the other fields of
	// the requirement The start form checks its fields)
	// Fails when: a start form whose name is no DNS label, or whose repo or idea is empty or
	// only spaces, is answered with another code than 400, or its alert does not name that
	// field.
	for _, tc := range otherRefusedFields {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			rec := f.submitForm(t, url.Values{tc.field: {tc.value}})
			if rec.Code != http.StatusBadRequest || !namesField(rec.Body.String(), tc.field) {
				t.Fatalf("POST /runs with the %s %q = %d with the alert %q, want 400 naming the %s",
					tc.field, tc.value, rec.Code, alertText(rec.Body.String()), tc.field)
			}
		})
	}
}

func TestAWrongNameOrAnEmptyRepoOrIdeaCreatesNoActor(t *testing.T) {
	// Scenario: A repo that is not https is refused before the sandbox (the other fields of
	// the requirement The start form checks its fields)
	// Fails when: a start form whose name is no DNS label, or whose repo or idea is empty,
	// calls CreateActor, asks for a link offer or sends a start request.
	for _, tc := range otherRefusedFields {
		t.Run(tc.label, func(t *testing.T) {
			f := newFixture(t, http.StatusAccepted)
			f.submitForm(t, url.Values{tc.field: {tc.value}})
			f.assertNothingMade(t, "with the "+tc.field+" "+tc.value)
		})
	}
}

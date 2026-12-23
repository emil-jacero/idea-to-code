// Tests of the list of the management UI's page (slice S3 of the change hosted-platform): each
// sandbox of the install with its state, its thread link and its terminal link. They use the
// fakes of ui_test.go: Substrate's Control API and the `plannotator` command of the hub Inbox.
package ui_test

import (
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"testing"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
)

// thread is one thread of `plannotator inbox threads list --json` in Plannotator 0.29.49.
type thread struct {
	ID           string   `json:"id"`
	Name         string   `json:"name"`
	State        string   `json:"state"`
	Project      string   `json:"project"`
	Unread       bool     `json:"unread"`
	Pinned       bool     `json:"pinned"`
	Priority     bool     `json:"priority"`
	SnoozedUntil *string  `json:"snoozed_until"`
	Tags         []string `json:"tags"`
	Questions    int      `json:"questions"`
	ActionItems  int      `json:"action_items"`
	Picked       int      `json:"picked"`
	Messages     int      `json:"messages"`
	LastActivity string   `json:"last_activity"`
	Computer     string   `json:"computer"`
}

type threadList struct {
	Threads []thread       `json:"threads"`
	Total   int            `json:"total"`
	Counts  map[string]int `json:"counts"`
	Next    *int           `json:"next"`
}

func newThread(id, name, computer string) thread {
	return thread{ID: id, Name: name, State: "waiting", Project: strings.TrimPrefix(computer, "i2c-"), Tags: []string{},
		Questions: 1, Messages: 2, LastActivity: "2026-12-21T10:00:00.000Z", Computer: computer}
}

// setThreads makes the fake plannotator print these threads: all of them, or with
// `--computer <name>` the threads of that computer.
func (f *fixture) setThreads(t *testing.T, threads ...thread) {
	t.Helper()
	write := func(file string, list []thread) {
		data, err := json.Marshal(threadList{Threads: list, Total: len(list),
			Counts: map[string]int{"waiting": len(list)}})
		if err != nil {
			t.Fatalf("encode the thread list: %v", err)
		}
		if err := os.WriteFile(filepath.Join(f.dir, file), data, 0o644); err != nil {
			t.Fatalf("write the thread list: %v", err)
		}
	}
	write("threads-all.json", threads)
	byComputer := map[string][]thread{}
	for _, th := range threads {
		byComputer[th.Computer] = append(byComputer[th.Computer], th)
	}
	for computer, list := range byComputer {
		write("threads-"+computer+".json", list)
	}
}

// addActor puts the actor `i2c-<name>` in the fake Substrate, in the given state.
func (f *fixture) addActor(name string, state ateapi.ActorState) {
	f.control.mu.Lock()
	defer f.control.mu.Unlock()
	f.control.actors["i2c-"+name] = &ateapi.Actor{
		Metadata:      &ateapi.ResourceMetadata{Atespace: atespace, Name: "i2c-" + name, Uid: "uid-i2c-" + name},
		ActorTemplate: &ateapi.ObjectRef{Atespace: atespace, Name: template},
		Status:        &ateapi.ActorStatus{State: state},
	}
}

// twoSandboxes is an install with the sandboxes of the runs `demo` (running) and `other`
// (suspended), the thread of each in the hub Inbox, and one thread of the hub itself.
func twoSandboxes(t *testing.T) *fixture {
	t.Helper()
	f := newFixture(t, http.StatusAccepted)
	f.addActor("demo", ateapi.ActorState_ACTOR_STATE_RUNNING)
	f.addActor("other", ateapi.ActorState_ACTOR_STATE_SUSPENDED)
	f.setThreads(t,
		newThread("msg_01HUBTHREAD0000000000000", "A note of the hub", "i2c-hub"),
		newThread("msg_01OTHERTHREAD00000000000", "Plan of other", "i2c-other"),
		newThread("msg_01DEMOTHREAD000000000000", "Plan of demo", "i2c-demo"),
	)
	return f
}

// page answers GET / and returns its body; it fails the test on another code than 200.
func (f *fixture) page(t *testing.T) string {
	t.Helper()
	rec := httptest.NewRecorder()
	f.handler.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/", nil))
	body, _ := io.ReadAll(rec.Body)
	if rec.Code != http.StatusOK {
		t.Fatalf("GET / = %d, want 200: %s", rec.Code, body)
	}
	return string(body)
}

var (
	rowPattern  = regexp.MustCompile(`(?is)<tr\b.*?</tr>`)
	hrefPattern = regexp.MustCompile(`(?i)\bhref="([^"]*)"`)
	tagPattern  = regexp.MustCompile(`<[^>]*>`)
)

// rowOf returns the one table row of the page whose text holds the run name as a word of its
// own; it fails the test when there is none or more than one.
func rowOf(t *testing.T, body, run string) string {
	t.Helper()
	word := regexp.MustCompile(`(^|\s)` + regexp.QuoteMeta(run) + `(\s|$)`)
	var rows []string
	for _, row := range rowPattern.FindAllString(body, -1) {
		if word.MatchString(textOf(row)) {
			rows = append(rows, row)
		}
	}
	if len(rows) != 1 {
		t.Fatalf("want one row of the run %s, got %d; the page is\n%s", run, len(rows), body)
	}
	return rows[0]
}

// textOf is the text of a piece of HTML: its tags made spaces, its entities as written.
func textOf(html string) string {
	return strings.Join(strings.Fields(tagPattern.ReplaceAllString(html, " ")), " ")
}

func hrefs(row string) []string {
	var out []string
	for _, m := range hrefPattern.FindAllStringSubmatch(row, -1) {
		out = append(out, strings.ReplaceAll(m[1], "&amp;", "&"))
	}
	sort.Strings(out)
	return out
}

func TestTheListShowsEachSandboxWithItsState(t *testing.T) {
	// Scenario: The UI lists each sandbox with its links
	// Fails when: the page does not list both sandboxes of the install, each in its own row
	// with its state (`running` for demo, `suspended` for other).
	f := twoSandboxes(t)
	body := f.page(t)
	for run, state := range map[string]string{"demo": "running", "other": "suspended"} {
		row := textOf(rowOf(t, body, run))
		if !regexp.MustCompile(`(^|\s)` + state + `(\s|$)`).MatchString(row) {
			t.Errorf("the row of %s does not show the state %s: %q", run, state, row)
		}
	}
}

func TestEachSandboxHasItsTerminalLink(t *testing.T) {
	// Scenario: The UI lists each sandbox with its links
	// Fails when: the row of a sandbox has no link to its own terminal,
	// https://i2c-<run>.<tailnet>/, or links the terminal of another sandbox.
	f := twoSandboxes(t)
	body := f.page(t)
	for _, run := range []string{"demo", "other"} {
		var terminals []string
		for _, href := range hrefs(rowOf(t, body, run)) {
			if !strings.Contains(href, "#thread=") && strings.Contains(href, "."+tailnet) {
				terminals = append(terminals, href)
			}
		}
		want := "https://i2c-" + run + "." + tailnet + "/"
		if len(terminals) != 1 || terminals[0] != want {
			t.Errorf("the terminal links of the row of %s = %q, want [%q]", run, terminals, want)
		}
	}
}

func TestEachSandboxHasItsThreadLink(t *testing.T) {
	// Scenario: The UI lists each sandbox with its links
	// Fails when: the row of a sandbox has no link to its own thread in the hub Inbox,
	// <Inbox URL>#thread=<id of the thread of the computer i2c-<run>>, or links the thread
	// of another sandbox or of the hub.
	f := twoSandboxes(t)
	body := f.page(t)
	want := map[string]string{
		"demo":  inboxURL + "#thread=msg_01DEMOTHREAD000000000000",
		"other": inboxURL + "#thread=msg_01OTHERTHREAD00000000000",
	}
	for run, link := range want {
		var threads []string
		for _, href := range hrefs(rowOf(t, body, run)) {
			if strings.Contains(href, "#thread=") {
				threads = append(threads, href)
			}
		}
		if len(threads) != 1 || threads[0] != link {
			t.Errorf("the thread links of the row of %s = %q, want [%q]", run, threads, link)
		}
	}
}

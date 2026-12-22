// Tests of the management UI at its seam (slice S1 of the change hosted-platform): Go HTTP
// tests against an in-process fake of Substrate's Control API, a fake atenet-router and a fake
// `plannotator` command. No test reaches a real cluster, tailnet or token.
package ui_test

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"log/slog"
	"net"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/proto"

	"github.com/emil-jacero/idea-to-code/platform/ui"
)

const (
	atespace = "i2c-test"
	template = "i2c-sandbox"

	runName = "demo"
	repo    = "https://github.com/example/demo.git"
	idea    = "Add a page that says hello"

	// The link offer that the fake `plannotator inbox link --offer` prints, in the form of
	// Plannotator 0.29.49 (evidence/08 and evidence/11 of the change).
	hubOffer = "plannotator://link?v=1&id=ibx_hubfake&name=i2c-hub&tailnet=example&secret=fakesecret&code=000000"

	// Fake tokens only: never a real secret.
	claudeToken  = "fake-claude-token-7f3a91"
	githubToken  = "fake-github-token-9c1e42"
	tailscaleKey = "tskey-auth-fake-5b2d63"

	// The owner's tailnet and the hub Inbox's address on it, as the UI's config holds them.
	tailnet  = "example.ts.net"
	inboxURL = "https://i2c-hub.example.ts.net:3939/"
)

var tokens = map[string]string{
	"claude_token":  claudeToken,
	"github_token":  githubToken,
	"tailscale_key": tailscaleKey,
}

// fakeControl is an in-process Substrate Control service that keeps its actors in memory.
type fakeControl struct {
	ateapi.UnimplementedControlServer

	mu      sync.Mutex
	actors  map[string]*ateapi.Actor
	creates []*ateapi.CreateActorRequest
	deletes []*ateapi.DeleteActorRequest // every DeleteActor call, refused ones included
	// refuseCreate, when set, is Substrate's answer to every CreateActor call: the call is
	// recorded and no actor is made.
	refuseCreate error
	// refuseDelete, when set, is Substrate's answer to every DeleteActor call: the call is
	// recorded and the actor stays.
	refuseDelete error
}

func (f *fakeControl) CreateActor(_ context.Context, req *ateapi.CreateActorRequest) (*ateapi.Actor, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.creates = append(f.creates, proto.Clone(req).(*ateapi.CreateActorRequest))
	if f.refuseCreate != nil {
		return nil, f.refuseCreate
	}
	actor := proto.Clone(req.GetActor()).(*ateapi.Actor)
	if actor.GetMetadata() == nil {
		actor.Metadata = &ateapi.ResourceMetadata{}
	}
	name := actor.GetMetadata().GetName()
	if _, taken := f.actors[name]; taken {
		return nil, status.Errorf(codes.AlreadyExists, "actor %q already exists", name)
	}
	actor.Metadata.Uid = "uid-" + name
	actor.Status = &ateapi.ActorStatus{State: ateapi.ActorState_ACTOR_STATE_RUNNING}
	f.actors[name] = actor
	return actor, nil
}

func (f *fakeControl) GetActor(_ context.Context, req *ateapi.GetActorRequest) (*ateapi.Actor, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	actor, ok := f.actors[req.GetActor().GetName()]
	if !ok {
		return nil, status.Errorf(codes.NotFound, "actor %q not found", req.GetActor().GetName())
	}
	return proto.Clone(actor).(*ateapi.Actor), nil
}

func (f *fakeControl) ListActors(_ context.Context, _ *ateapi.ListActorsRequest) (*ateapi.ListActorsResponse, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	resp := &ateapi.ListActorsResponse{}
	for _, actor := range f.actors {
		resp.Actors = append(resp.Actors, proto.Clone(actor).(*ateapi.Actor))
	}
	return resp, nil
}

func (f *fakeControl) DeleteActor(_ context.Context, req *ateapi.DeleteActorRequest) (*ateapi.Actor, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.deletes = append(f.deletes, proto.Clone(req).(*ateapi.DeleteActorRequest))
	if f.refuseDelete != nil {
		return nil, f.refuseDelete
	}
	actor, ok := f.actors[req.GetActor().GetName()]
	if !ok {
		return nil, status.Errorf(codes.NotFound, "actor %q not found", req.GetActor().GetName())
	}
	delete(f.actors, req.GetActor().GetName())
	return actor, nil
}

// deleted returns every DeleteActor call the fake has taken.
func (f *fakeControl) deleted() []*ateapi.DeleteActorRequest {
	f.mu.Lock()
	defer f.mu.Unlock()
	return append([]*ateapi.DeleteActorRequest(nil), f.deletes...)
}

func (f *fakeControl) created() []*ateapi.CreateActorRequest {
	f.mu.Lock()
	defer f.mu.Unlock()
	return append([]*ateapi.CreateActorRequest(nil), f.creates...)
}

// routed is one request that reached the fake atenet-router.
type routed struct {
	Method string
	Path   string
	Target string // the header ate-target-actor
	Body   []byte
}

// fakeRouter stands in for atenet-router and the start server behind it.
type fakeRouter struct {
	startCode int // the answer to POST /start
	// startCodes, when set, holds the answers to the first POST /start requests, in order;
	// each request after them is answered with startCode.
	startCodes []int
	// statuses holds the answer to GET /status of each actor, by its `ate-target-actor`
	// header (`<atespace>/i2c-<run>`); an actor not in it answers `{"phase":"running"}`.
	statuses map[string]string
	// silent holds the actors, by their `ate-target-actor` header, whose start server does not
	// answer GET /status: the fake closes the connection with no answer.
	silent map[string]bool
	// statusCodes holds the HTTP status of the answer to GET /status of each actor, by its
	// `ate-target-actor` header; an actor not in it answers 200. The body is still the one of
	// statuses.
	statusCodes map[string]int

	mu       sync.Mutex
	requests []routed
}

func (f *fakeRouter) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	body, _ := io.ReadAll(r.Body)
	f.mu.Lock()
	f.requests = append(f.requests, routed{r.Method, r.URL.Path, r.Header.Get("ate-target-actor"), body})
	code := f.startCode
	if r.Method == http.MethodPost && r.URL.Path == "/start" && len(f.startCodes) > 0 {
		code, f.startCodes = f.startCodes[0], f.startCodes[1:]
	}
	f.mu.Unlock()
	switch {
	case r.Method == http.MethodPost && r.URL.Path == "/start":
		w.WriteHeader(code)
		if code >= 400 {
			fmt.Fprint(w, "the start server failed")
		}
	case r.Method == http.MethodGet && r.URL.Path == "/readyz":
		w.WriteHeader(http.StatusOK)
	case r.Method == http.MethodGet && r.URL.Path == "/status":
		f.mu.Lock()
		answer, ok := f.statuses[r.Header.Get("ate-target-actor")]
		silent := f.silent[r.Header.Get("ate-target-actor")]
		statusCode, coded := f.statusCodes[r.Header.Get("ate-target-actor")]
		f.mu.Unlock()
		if silent {
			if conn, _, err := http.NewResponseController(w).Hijack(); err == nil {
				_ = conn.Close()
			}
			return
		}
		if !ok {
			answer = `{"phase":"running"}`
		}
		w.Header().Set("Content-Type", "application/json")
		if coded {
			w.WriteHeader(statusCode)
		}
		fmt.Fprint(w, answer)
	default:
		http.NotFound(w, r)
	}
}

func (f *fakeRouter) starts() []routed {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []routed
	for _, r := range f.requests {
		if r.Method == http.MethodPost && r.Path == "/start" {
			out = append(out, r)
		}
	}
	return out
}

// fixture holds one UI wired to its fakes.
type fixture struct {
	handler     http.Handler
	control     *fakeControl
	router      *fakeRouter
	plannotator string // the file where the fake plannotator writes each call
	dir         string // the folder of the fakes, where setThreads writes the thread list
}

// newFixture wires a UI to fresh fakes; the fake router answers POST /start with startCode.
func newFixture(t *testing.T, startCode int) *fixture {
	t.Helper()
	dir := t.TempDir()

	control := &fakeControl{actors: map[string]*ateapi.Actor{}}
	lis, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatalf("listen for the fake Control service: %v", err)
	}
	server := grpc.NewServer()
	ateapi.RegisterControlServer(server, control)
	go func() { _ = server.Serve(lis) }()
	t.Cleanup(server.Stop)
	conn, err := grpc.NewClient("passthrough:///"+lis.Addr().String(),
		grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		t.Fatalf("dial the fake Control service: %v", err)
	}
	t.Cleanup(func() { _ = conn.Close() })

	router := &fakeRouter{startCode: startCode}
	routerServer := httptest.NewServer(router)
	t.Cleanup(routerServer.Close)

	calls := filepath.Join(dir, "plannotator-calls.txt")
	command := filepath.Join(dir, "plannotator")
	// `plannotator inbox threads list --json` prints the thread list of the hub Inbox in the
	// form of Plannotator 0.29.49: every thread of the hub and of its linked computers, or with
	// `--computer <name>` only that computer's threads. setThreads writes the files it prints.
	script := "#!/bin/sh\n" +
		"printf '%s\\n' \"$*\" >> '" + calls + "'\n" +
		"case \"$*\" in\n" +
		"  *link*--offer*) echo '" + hubOffer + "' ;;\n" +
		"  *threads*list*--json*|*--json*threads*list*)\n" +
		"    computer=all; prev=''\n" +
		"    for arg in \"$@\"; do\n" +
		"      [ \"$prev\" = --computer ] && computer=\"$arg\"\n" +
		"      case \"$arg\" in --computer=*) computer=\"${arg#--computer=}\" ;; esac\n" +
		"      prev=\"$arg\"\n" +
		"    done\n" +
		"    if [ -f '" + dir + "'/\"threads-$computer.json\" ]; then cat '" + dir + "'/\"threads-$computer.json\"\n" +
		"    else echo '{\"threads\":[],\"total\":0,\"counts\":{},\"next\":null}'; fi ;;\n" +
		"esac\n" +
		"exit 0\n"
	if err := os.WriteFile(command, []byte(script), 0o755); err != nil {
		t.Fatalf("write the fake plannotator: %v", err)
	}

	secrets := filepath.Join(dir, "secrets")
	if err := os.Mkdir(secrets, 0o700); err != nil {
		t.Fatalf("make the secrets folder: %v", err)
	}
	for name, value := range tokens {
		if err := os.WriteFile(filepath.Join(secrets, name), []byte(value), 0o600); err != nil {
			t.Fatalf("write the secret %s: %v", name, err)
		}
	}

	handler, err := ui.New(ui.Config{
		Atespace:     atespace,
		Template:     template,
		Control:      ateapi.NewControlClient(conn),
		RouterURL:    routerServer.URL,
		RouterClient: routerServer.Client(),
		Plannotator:  command,
		SecretsDir:   secrets,
		Tailnet:      tailnet,
		InboxURL:     inboxURL,
	})
	if err != nil {
		t.Fatalf("ui.New: %v", err)
	}
	return &fixture{handler: handler, control: control, router: router, plannotator: calls, dir: dir}
}

// submit posts the start form with the run name, the repo and the idea.
func (f *fixture) submit(t *testing.T) *httptest.ResponseRecorder {
	t.Helper()
	form := url.Values{"name": {runName}, "repo": {repo}, "idea": {idea}}
	req := httptest.NewRequest(http.MethodPost, "/runs", strings.NewReader(form.Encode()))
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	rec := httptest.NewRecorder()
	f.handler.ServeHTTP(rec, req)
	return rec
}

// waitForStarts waits until the fake router has taken at least one start request, or 10 s
// have passed, so a UI that sends the start request after it answers the form is waited for.
// It then waits a little longer, so a second start request would show too.
func (f *fixture) waitForStarts() []routed {
	deadline := time.Now().Add(10 * time.Second)
	for time.Now().Before(deadline) && len(f.router.starts()) == 0 {
		time.Sleep(20 * time.Millisecond)
	}
	time.Sleep(300 * time.Millisecond)
	return f.router.starts()
}

// startBody decodes the one start request, and fails the test when there is not exactly one.
func (f *fixture) startBody(t *testing.T) map[string]any {
	t.Helper()
	starts := f.waitForStarts()
	if len(starts) != 1 {
		t.Fatalf("want one start request, got %d", len(starts))
	}
	var body map[string]any
	if err := json.Unmarshal(starts[0].Body, &body); err != nil {
		t.Fatalf("the start request is no JSON object: %v: %s", err, starts[0].Body)
	}
	return body
}

// captureLogs sends everything the UI could log (the standard logger, slog's default logger,
// standard output and standard error) to one buffer until the returned function is called.
func captureLogs(t *testing.T) func() string {
	t.Helper()
	reader, writer, err := os.Pipe()
	if err != nil {
		t.Fatalf("pipe: %v", err)
	}
	oldStdout, oldStderr := os.Stdout, os.Stderr
	oldLog := log.Writer()
	oldSlog := slog.Default()
	os.Stdout, os.Stderr = writer, writer
	log.SetOutput(writer)
	slog.SetDefault(slog.New(slog.NewTextHandler(writer, nil)))
	done := make(chan string)
	go func() {
		data, _ := io.ReadAll(reader)
		done <- string(data)
	}()
	var once sync.Once
	var text string
	stop := func() string {
		once.Do(func() {
			os.Stdout, os.Stderr = oldStdout, oldStderr
			log.SetOutput(oldLog)
			slog.SetDefault(oldSlog)
			_ = writer.Close()
			text = <-done
		})
		return text
	}
	t.Cleanup(func() { stop() })
	return stop
}

func TestStartCreatesTheActorNamedAfterTheRun(t *testing.T) {
	// Scenario: A run started in the UI reaches the hub Inbox
	// Fails when: the UI creates no actor, more than one, or an actor not named i2c-demo from
	// the install's actor template in the install's atespace.
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	f.waitForStarts()
	creates := f.control.created()
	if len(creates) != 1 {
		t.Fatalf("want one CreateActor call, got %d", len(creates))
	}
	actor := creates[0].GetActor()
	got := [4]string{
		actor.GetMetadata().GetAtespace(), actor.GetMetadata().GetName(),
		actor.GetActorTemplate().GetAtespace(), actor.GetActorTemplate().GetName(),
	}
	want := [4]string{atespace, "i2c-demo", atespace, template}
	if got != want {
		t.Fatalf("CreateActor (atespace, name, template atespace, template name) = %q, want %q", got, want)
	}
}

func TestStartFormAnswersWithARedirectToThePage(t *testing.T) {
	// Scenario: A run started in the UI reaches the hub Inbox
	// Fails when: the start form is not answered with 303 to `/`.
	f := newFixture(t, http.StatusAccepted)
	rec := f.submit(t)
	if rec.Code != http.StatusSeeOther || rec.Header().Get("Location") != "/" {
		t.Fatalf("POST /runs = %d to %q, want 303 to \"/\"", rec.Code, rec.Header().Get("Location"))
	}
}

func TestStartSendsOneStartRequestToTheNewSandbox(t *testing.T) {
	// Scenario: A run started in the UI reaches the hub Inbox
	// Fails when: the UI sends no start request or more than one, or does not address it to the
	// actor i2c-demo of the install's atespace through the router.
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	starts := f.waitForStarts()
	if len(starts) != 1 {
		t.Fatalf("want one start request, got %d", len(starts))
	}
	if want := atespace + "/i2c-demo"; starts[0].Target != want {
		t.Fatalf("ate-target-actor = %q, want %q", starts[0].Target, want)
	}
}

func TestStartRequestHoldsTheRunAndTheHubOffer(t *testing.T) {
	// Scenario: A run started in the UI reaches the hub Inbox
	// Fails when: the start request lacks the run's name, repo or idea, or holds no link offer
	// made by the hub Inbox (the fake plannotator prints the offer).
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	body := f.startBody(t)
	want := map[string]string{"name": runName, "repo": repo, "idea": idea, "hub_offer": hubOffer}
	for field, value := range want {
		if body[field] != value {
			t.Errorf("start request field %s = %v, want %q", field, body[field], value)
		}
	}
}

func TestStartRequestHoldsTheTokensOfTheSecrets(t *testing.T) {
	// Scenario: Tokens come from the Secrets and are never logged
	// Fails when: a token of the start request is missing or differs from the install's
	// Kubernetes Secret mounted into the pod.
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	body := f.startBody(t)
	for field, value := range tokens {
		if body[field] != value {
			t.Errorf("start request field %s does not hold the token of the secret file %s", field, field)
		}
	}
}

func TestNoLogLineHoldsATokenWhenARunStarts(t *testing.T) {
	// Scenario: Tokens come from the Secrets and are never logged
	// Fails when: the UI writes a token to its log (standard logger, slog, stdout or stderr)
	// while it starts a run that succeeds.
	stop := captureLogs(t)
	f := newFixture(t, http.StatusAccepted)
	f.submit(t)
	f.waitForStarts()
	logged := stop()
	for field, value := range tokens {
		if strings.Contains(logged, value) {
			t.Errorf("the log holds the %s", field)
		}
	}
}

func TestNoLogLineHoldsATokenWhenTheStartRequestFails(t *testing.T) {
	// Scenario: Tokens come from the Secrets and are never logged
	// Fails when: the UI writes a token to its log on the error path, when the start server
	// answers the start request with an error.
	stop := captureLogs(t)
	f := newFixture(t, http.StatusInternalServerError)
	f.submit(t)
	f.waitForStarts()
	logged := stop()
	for field, value := range tokens {
		if strings.Contains(logged, value) {
			t.Errorf("the log holds the %s", field)
		}
	}
}

func TestTheUIListensOnLoopback(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only
	// Fails when: the UI's listener binds an address other than 127.0.0.1.
	lis, err := ui.Listen(0)
	if err != nil {
		t.Fatalf("ui.Listen: %v", err)
	}
	defer lis.Close()
	addr, ok := lis.Addr().(*net.TCPAddr)
	if !ok || !addr.IP.Equal(net.IPv4(127, 0, 0, 1)) {
		t.Fatalf("the UI listens on %v, want 127.0.0.1", lis.Addr())
	}
}

func TestTheUIIsNotReachedOnAnotherAddress(t *testing.T) {
	// Scenario: The UI and the Inboxes listen on loopback only
	// Fails when: a connection to the UI's port on a non-loopback address of the machine is
	// taken, while the same port answers on 127.0.0.1.
	other := nonLoopbackIPv4()
	if other == nil {
		t.Skip("this machine has no non-loopback IPv4 address to dial")
	}
	lis, err := ui.Listen(0)
	if err != nil {
		t.Fatalf("ui.Listen: %v", err)
	}
	defer lis.Close()
	go func() {
		for {
			conn, err := lis.Accept()
			if err != nil {
				return
			}
			_ = conn.Close()
		}
	}()
	port := lis.Addr().(*net.TCPAddr).Port
	inside, err := net.DialTimeout("tcp", net.JoinHostPort("127.0.0.1", fmt.Sprint(port)), 2*time.Second)
	if err != nil {
		t.Fatalf("the UI does not answer on 127.0.0.1:%d: %v", port, err)
	}
	_ = inside.Close()
	outside, err := net.DialTimeout("tcp", net.JoinHostPort(other.String(), fmt.Sprint(port)), 2*time.Second)
	if err == nil {
		_ = outside.Close()
		t.Fatalf("the UI answers on %s:%d, want loopback only", other, port)
	}
}

// nonLoopbackIPv4 returns an IPv4 address of this machine that is not loopback, or nil.
func nonLoopbackIPv4() net.IP {
	addrs, err := net.InterfaceAddrs()
	if err != nil {
		return nil
	}
	for _, a := range addrs {
		if ipnet, ok := a.(*net.IPNet); ok {
			if ip := ipnet.IP.To4(); ip != nil && !ip.IsLoopback() && !ip.IsLinkLocalUnicast() {
				return ip
			}
		}
	}
	return nil
}

// Package ui is the management UI of the hosted platform: the page, the start form, and the
// calls to Substrate's Control API, the start server of a sandbox and the hub Inbox.
package ui

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"html/template"
	"io"
	"log/slog"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"
	"google.golang.org/protobuf/proto"
)

// sandboxPrefix starts the name of each sandbox: the actor and the tailnet host of the run
// `demo` are `i2c-demo`.
const sandboxPrefix = "i2c-"

// statusTimeout bounds each GET /status to a start server, so a page load stays fast.
const statusTimeout = 3 * time.Second

// The files of Config.SecretsDir, one for each token.
const (
	secretClaude    = "claude_token"
	secretGitHub    = "github_token"
	secretTailscale = "tailscale_key"
)

// runName is the form of a run name: a DNS label that still fits `i2c-<name>` in 63 bytes.
var runName = regexp.MustCompile(`^[a-z0-9]([-a-z0-9]{0,52}[a-z0-9])?$`)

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
	// EgressPolicyFile is the JSON file of the egress policy of each sandbox: its `rules` in the
	// form of Substrate's EgressPolicy. A new actor does not inherit the policy of its
	// template and Substrate gives an actor with no policy no egress, so the UI creates this
	// policy for each actor it creates. Empty means no policy is created.
	EgressPolicyFile string
	// Tailnet is the DNS name of the owner's tailnet, such as `example.ts.net`. The terminal
	// link of the run `demo` is `https://i2c-demo.<Tailnet>/`.
	Tailnet string
	// InboxURL is the address of the hub Inbox on the tailnet, such as
	// `https://i2c-hub.example.ts.net:3939/`. The thread link of a run is
	// `<InboxURL>#thread=<thread id>`.
	InboxURL string
}

type server struct {
	cfg    Config
	page   *template.Template
	egress *ateapi.EgressPolicy
}

// New returns the UI's HTTP handler: `GET /`, `POST /runs` and `POST /runs/{name}/delete`.
// A post from another origin is refused with 403.
func New(cfg Config) (http.Handler, error) {
	switch {
	case cfg.Atespace == "":
		return nil, errors.New("the config holds no atespace")
	case cfg.Template == "":
		return nil, errors.New("the config holds no actor template")
	case cfg.Control == nil:
		return nil, errors.New("the config holds no Control client")
	case cfg.RouterURL == "":
		return nil, errors.New("the config holds no router address")
	case cfg.Plannotator == "":
		return nil, errors.New("the config holds no plannotator command")
	case cfg.SecretsDir == "":
		return nil, errors.New("the config holds no secrets folder")
	}
	if cfg.RouterClient == nil {
		cfg.RouterClient = &http.Client{Timeout: 30 * time.Second}
	}
	page, err := template.New("page").Parse(pageHTML)
	if err != nil {
		return nil, err
	}
	s := &server{cfg: cfg, page: page}
	if cfg.EgressPolicyFile != "" {
		data, err := os.ReadFile(cfg.EgressPolicyFile)
		if err != nil {
			return nil, fmt.Errorf("the egress policy is not readable: %w", err)
		}
		s.egress = &ateapi.EgressPolicy{}
		if err := protojson.Unmarshal(data, s.egress); err != nil {
			return nil, fmt.Errorf("the egress policy is not valid: %w", err)
		}
	}
	mux := http.NewServeMux()
	mux.HandleFunc("GET /{$}", s.handleIndex)
	mux.HandleFunc("POST /runs", s.handleStart)
	mux.HandleFunc("POST /runs/{name}/delete", s.handleDelete)
	// A form post from another origin is refused with 403 before a handler runs (CWE-352): the
	// standard library compares the Origin and Sec-Fetch-Site headers of the browser.
	return http.NewCrossOriginProtection().Handler(mux), nil
}

// Listen opens the UI's listener on the given port of the loopback address 127.0.0.1.
// Port 0 picks a free port.
func Listen(port int) (net.Listener, error) {
	return net.Listen("tcp", net.JoinHostPort("127.0.0.1", strconv.Itoa(port)))
}

type sandbox struct {
	Name     string
	State    string
	Terminal string // https://i2c-<name>.<Tailnet>/, empty when the config holds no tailnet
	Thread   string // <InboxURL>#thread=<id>, empty when the run has no thread yet
	// Start is what the sandbox's start server reports, asked only of a running sandbox: "" when
	// it reports `running` or was not asked, `starting` while the start is under way (also
	// `waiting`), `failed` with Step and Error, and `no status` when the answer did not come.
	Start string
	Step  string
	Error string
}

type pageData struct {
	Sandboxes []sandbox
	Error     string
	Name      string
	Repo      string
	Idea      string
	Model     string
	Effort    string
}

func (s *server) render(w http.ResponseWriter, r *http.Request, code int, data pageData) {
	list, err := s.sandboxes(r.Context())
	if err != nil && data.Error == "" {
		data.Error = "Substrate could not list the sandboxes: " + err.Error()
	}
	data.Sandboxes = list
	var buf bytes.Buffer
	if err := s.page.Execute(&buf, data); err != nil {
		slog.Error("render the page", "error", err)
		http.Error(w, "the page failed", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.WriteHeader(code)
	_, _ = w.Write(buf.Bytes())
}

// sandboxes lists the actors of the install's atespace that are named for a run.
func (s *server) sandboxes(ctx context.Context) ([]sandbox, error) {
	ctx, cancel := context.WithTimeout(ctx, 15*time.Second)
	defer cancel()
	resp, err := s.cfg.Control.ListActors(ctx, &ateapi.ListActorsRequest{Atespace: s.cfg.Atespace})
	if err != nil {
		return nil, err
	}
	threads := s.threadIDs(ctx)
	var out []sandbox
	for _, actor := range resp.GetActors() {
		name, ok := strings.CutPrefix(actor.GetMetadata().GetName(), sandboxPrefix)
		if !ok {
			continue
		}
		state := strings.ToLower(strings.TrimPrefix(actor.GetStatus().GetState().String(), "ACTOR_STATE_"))
		box := sandbox{Name: name, State: state}
		if s.cfg.Tailnet != "" {
			box.Terminal = "https://" + sandboxPrefix + name + "." + s.cfg.Tailnet + "/"
		}
		if id := threads[sandboxPrefix+name]; id != "" && s.cfg.InboxURL != "" {
			box.Thread = s.cfg.InboxURL + "#thread=" + id
		}
		out = append(out, box)
	}
	s.startStatuses(ctx, out)
	sort.Slice(out, func(i, j int) bool { return out[i].Name < out[j].Name })
	return out, nil
}

// startStatuses asks the start server of each running sandbox for its status, all at once, each
// call bounded by statusTimeout so a slow sandbox cannot hold the page. The UI never deletes an
// actor on what it reads here: a failed start only shows in the row, with its delete form. It
// asks no sandbox in another state, because a request through the router wakes a suspended actor.
func (s *server) startStatuses(ctx context.Context, boxes []sandbox) {
	var wg sync.WaitGroup
	for i := range boxes {
		if boxes[i].State != "running" {
			continue
		}
		wg.Add(1)
		go func(box *sandbox) {
			defer wg.Done()
			s.startStatus(ctx, box)
		}(&boxes[i])
	}
	wg.Wait()
}

// startStatus sets the Start, Step and Error of one running sandbox from its GET /status.
func (s *server) startStatus(ctx context.Context, box *sandbox) {
	ctx, cancel := context.WithTimeout(ctx, statusTimeout)
	defer cancel()
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, strings.TrimRight(s.cfg.RouterURL, "/")+"/status", nil)
	if err != nil {
		box.Start = "no status"
		return
	}
	req.Header.Set("ate-target-actor", s.cfg.Atespace+"/"+sandboxPrefix+box.Name)
	resp, err := s.cfg.RouterClient.Do(req)
	if err != nil {
		box.Start = "no status"
		return
	}
	defer resp.Body.Close()
	var got struct {
		Phase string `json:"phase"`
		Step  string `json:"step"`
		Error string `json:"error"`
	}
	if resp.StatusCode != http.StatusOK || json.NewDecoder(io.LimitReader(resp.Body, 1<<16)).Decode(&got) != nil {
		box.Start = "no status"
		return
	}
	switch got.Phase {
	case "failed":
		box.Start, box.Step, box.Error = "failed", got.Step, got.Error
	case "starting", "waiting":
		box.Start = "starting"
	}
}

// threadIDs maps the name of each computer of the hub Inbox to the id of its thread: the one
// that was active last when a run has several. A failure of the Inbox leaves the threads out,
// and the page still lists the sandboxes.
func (s *server) threadIDs(ctx context.Context) map[string]string {
	ids := map[string]string{}
	if s.cfg.InboxURL == "" {
		return ids
	}
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	// --all reads every page: the list holds 20 threads by default, so a busy hub would
	// hide the thread of a run.
	var stdout bytes.Buffer
	cmd := exec.CommandContext(ctx, s.cfg.Plannotator, "inbox", "threads", "list", "--json", "--all")
	cmd.Stdout = &stdout
	if err := cmd.Run(); err != nil {
		slog.Error("list the threads of the hub Inbox", "error", err.Error())
		return ids
	}
	var list struct {
		Threads []struct {
			ID           string `json:"id"`
			Computer     string `json:"computer"`
			LastActivity string `json:"last_activity"`
		} `json:"threads"`
	}
	if err := json.Unmarshal(stdout.Bytes(), &list); err != nil {
		slog.Error("read the threads of the hub Inbox", "error", err.Error())
		return ids
	}
	last := map[string]string{}
	for _, th := range list.Threads {
		if th.Computer == "" || th.ID == "" {
			continue
		}
		if _, seen := ids[th.Computer]; !seen || th.LastActivity > last[th.Computer] {
			ids[th.Computer], last[th.Computer] = th.ID, th.LastActivity
		}
	}
	return ids
}

func (s *server) handleIndex(w http.ResponseWriter, r *http.Request) {
	s.render(w, r, http.StatusOK, pageData{})
}

func (s *server) handleStart(w http.ResponseWriter, r *http.Request) {
	if err := r.ParseForm(); err != nil {
		http.Error(w, "the form is not readable", http.StatusBadRequest)
		return
	}
	data := pageData{
		Name: strings.TrimSpace(r.PostFormValue("name")),
		Repo: strings.TrimSpace(r.PostFormValue("repo")),
		Idea: strings.TrimSpace(r.PostFormValue("idea")),
		// The model and the effort are optional: empty, Claude Code uses its own defaults.
		Model:  strings.TrimSpace(r.PostFormValue("model")),
		Effort: strings.TrimSpace(r.PostFormValue("effort")),
	}
	switch {
	case !runName.MatchString(data.Name):
		data.Error = "The name must be lower case letters, digits and dashes, and start and end with a letter or a digit."
	case data.Repo == "":
		data.Error = "The repo is missing."
	case !strings.HasPrefix(data.Repo, "https://"):
		data.Error = "The repo must be an https:// URL."
	case data.Idea == "":
		data.Error = "The idea is missing."
	}
	if data.Error != "" {
		s.render(w, r, http.StatusBadRequest, data)
		return
	}
	if err := s.startRun(r.Context(), data.Name, data.Repo, data.Idea, data.Model, data.Effort); err != nil {
		slog.Error("start a run", "run", data.Name, "error", err.Error())
		data.Error = "The run did not start: " + err.Error()
		var taken errTaken
		if errors.As(err, &taken) {
			data.Error = err.Error()
		}
		s.render(w, r, http.StatusBadGateway, data)
		return
	}
	http.Redirect(w, r, "/", http.StatusSeeOther)
}

// handleDelete deletes the actor `i2c-<name>` only when the form's `confirm` is exactly the run
// name of the path. A delete with anything else answers 400 and deletes nothing, and the page
// shows why. A run that is gone answers 404, and a Substrate that refuses the delete 502, each
// with the page. A delete leaves the run's thread in the hub Inbox: it is the run state.
func (s *server) handleDelete(w http.ResponseWriter, r *http.Request) {
	name := r.PathValue("name")
	if err := r.ParseForm(); err != nil {
		http.Error(w, "the form is not readable", http.StatusBadRequest)
		return
	}
	if !runName.MatchString(name) || r.PostFormValue("confirm") != name {
		s.render(w, r, http.StatusBadRequest, pageData{
			Error: "The sandbox " + name + " was not deleted: type its name exactly to confirm."})
		return
	}
	ctx, cancel := context.WithTimeout(r.Context(), 30*time.Second)
	defer cancel()
	_, err := s.cfg.Control.DeleteActor(ctx, &ateapi.DeleteActorRequest{
		Actor: &ateapi.ObjectRef{Atespace: s.cfg.Atespace, Name: sandboxPrefix + name}})
	switch {
	case status.Code(err) == codes.NotFound:
		s.render(w, r, http.StatusNotFound, pageData{Error: "The sandbox " + name + " does not exist."})
		return
	case err != nil:
		slog.Error("delete a run", "run", name, "error", err.Error())
		s.render(w, r, http.StatusBadGateway, pageData{Error: "Substrate refused the delete of " + name + ": " + err.Error()})
		return
	}
	http.Redirect(w, r, "/", http.StatusSeeOther)
}

// startRun refuses a taken name, creates the actor `i2c-<name>`, makes the link offer of the hub
// Inbox and sends the start server the one start request. The order leaves nothing behind when
// a step before the offer fails: Plannotator cannot withdraw an offer, which stays open for 10
// minutes, so the offer comes after the actor exists. When a step after CreateActor fails, the
// actor stays and the page lists it with its delete button.
func (s *server) startRun(ctx context.Context, name, repo, idea, model, effort string) error {
	actor := sandboxPrefix + name
	if err := s.checkFree(ctx, name); err != nil {
		return err
	}
	tokens := map[string]string{}
	for _, file := range []string{secretClaude, secretGitHub, secretTailscale} {
		value, err := s.secret(file)
		if err != nil {
			return err
		}
		tokens[file] = value
	}
	if err := s.createActor(ctx, actor); err != nil {
		return err
	}
	offer, err := s.linkOffer(ctx)
	if err != nil {
		return fmt.Errorf("%w (the sandbox %s exists: delete it)", err, name)
	}
	body := map[string]string{"name": name, "repo": repo, "idea": idea, "model": model, "effort": effort,
		"hub_offer": offer}
	for field, value := range tokens {
		body[field] = value
	}
	if err := s.sendStart(ctx, actor, body); err != nil {
		return fmt.Errorf("%w (the sandbox %s exists: delete it)", err, name)
	}
	return nil
}

// errTaken is the error of a run name that a sandbox holds, in any state.
type errTaken string

func (e errTaken) Error() string { return "The name " + string(e) + " is taken by a sandbox." }

// checkFree lists the actors and refuses the name of a sandbox `i2c-<name>` in any state.
func (s *server) checkFree(ctx context.Context, name string) error {
	ctx, cancel := context.WithTimeout(ctx, 15*time.Second)
	defer cancel()
	resp, err := s.cfg.Control.ListActors(ctx, &ateapi.ListActorsRequest{Atespace: s.cfg.Atespace})
	if err != nil {
		return fmt.Errorf("Substrate could not list the sandboxes: %w", err)
	}
	for _, actor := range resp.GetActors() {
		if actor.GetMetadata().GetName() == sandboxPrefix+name {
			return errTaken(name)
		}
	}
	return nil
}

// secret reads one token from the mounted Kubernetes Secret. Its errors name the file, never
// the value.
func (s *server) secret(file string) (string, error) {
	data, err := os.ReadFile(filepath.Join(s.cfg.SecretsDir, file))
	if err != nil {
		return "", fmt.Errorf("the secret %s is not readable", file)
	}
	value := strings.TrimSpace(string(data))
	if value == "" {
		return "", fmt.Errorf("the secret %s is empty", file)
	}
	return value, nil
}

// linkOffer asks the hub Inbox for a link offer that a sandbox redeems.
func (s *server) linkOffer(ctx context.Context) (string, error) {
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, s.cfg.Plannotator, "inbox", "link", "--offer", "--tailscale")
	var stdout bytes.Buffer
	cmd.Stdout = &stdout
	if err := cmd.Run(); err != nil {
		return "", fmt.Errorf("the hub Inbox gave no link offer: %w", err)
	}
	for _, line := range strings.Split(stdout.String(), "\n") {
		if line = strings.TrimSpace(line); strings.HasPrefix(line, "plannotator://") {
			return line, nil
		}
	}
	return "", errors.New("the hub Inbox gave no link offer")
}

func (s *server) createActor(ctx context.Context, actor string) error {
	ctx, cancel := context.WithTimeout(ctx, 30*time.Second)
	defer cancel()
	_, err := s.cfg.Control.CreateActor(ctx, &ateapi.CreateActorRequest{Actor: &ateapi.Actor{
		Metadata:      &ateapi.ResourceMetadata{Atespace: s.cfg.Atespace, Name: actor},
		ActorTemplate: &ateapi.ObjectRef{Atespace: s.cfg.Atespace, Name: s.cfg.Template},
	}})
	if err != nil {
		return fmt.Errorf("Substrate refused the actor: %w", err)
	}
	if s.egress == nil {
		return nil
	}
	policy := proto.Clone(s.egress).(*ateapi.EgressPolicy)
	policy.Metadata = &ateapi.ResourceMetadata{Atespace: s.cfg.Atespace, Name: "default"}
	_, err = s.cfg.Control.CreateActorEgressPolicy(ctx, &ateapi.CreateActorEgressPolicyRequest{
		Actor:        &ateapi.ObjectRef{Atespace: s.cfg.Atespace, Name: actor},
		EgressPolicy: policy,
	})
	if err != nil {
		return fmt.Errorf("Substrate refused the egress policy: %w (the sandbox %s exists: delete it)", err, strings.TrimPrefix(actor, sandboxPrefix))
	}
	return nil
}

// sendStart posts the start request through atenet-router. A new actor may need a moment
// before the router reaches it, so a transport error and a 502, 503 or 504 are tried again.
// A 409 on a later try counts as an accepted start (an earlier try got through); a 409 on the first try is an error.
func (s *server) sendStart(ctx context.Context, actor string, body map[string]string) error {
	payload, err := json.Marshal(body)
	if err != nil {
		return err
	}
	const attempts = 10
	var last error
	for attempt := 0; attempt < attempts; attempt++ {
		if attempt > 0 {
			select {
			case <-ctx.Done():
				return ctx.Err()
			case <-time.After(2 * time.Second):
			}
		}
		req, err := http.NewRequestWithContext(ctx, http.MethodPost,
			strings.TrimRight(s.cfg.RouterURL, "/")+"/start", bytes.NewReader(payload))
		if err != nil {
			return err
		}
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("ate-target-actor", s.cfg.Atespace+"/"+actor)
		resp, err := s.cfg.RouterClient.Do(req)
		if err != nil {
			last = errors.New("the start request did not reach the router")
			continue
		}
		answer, _ := io.ReadAll(io.LimitReader(resp.Body, 200))
		_ = resp.Body.Close()
		if resp.StatusCode == http.StatusAccepted {
			return nil
		}
		if resp.StatusCode == http.StatusConflict && attempt > 0 {
			// An earlier try reached the start server, whose answer was lost: the start was accepted.
			return nil
		}
		last = fmt.Errorf("the start server answered %d: %s", resp.StatusCode, strings.TrimSpace(string(answer)))
		switch resp.StatusCode {
		case http.StatusBadGateway, http.StatusServiceUnavailable, http.StatusGatewayTimeout:
			continue
		}
		return last
	}
	return last
}

const pageHTML = `<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Idea to Code</title></head>
<body>
<h1>Runs</h1>
{{if .Error}}<p role="alert">{{.Error}}</p>{{end}}
<table>
<tr><th>Run</th><th>State</th><th>Thread</th><th>Terminal</th><th>Delete</th></tr>
{{range .Sandboxes}}<tr><td>{{.Name}}</td><td>{{if eq .Start "failed"}}failed: step {{.Step}}: {{.Error}}{{else}}{{.State}}{{if .Start}} ({{.Start}}){{end}}{{end}}</td><td>{{if .Thread}}<a href="{{.Thread}}">Thread</a>{{end}}</td><td>{{if .Terminal}}<a href="{{.Terminal}}">Terminal</a>{{end}}</td><td><form method="post" action="/runs/{{.Name}}/delete"><input name="confirm" placeholder="type {{.Name}}" required autocomplete="off"> <button type="submit">Delete</button></form></td></tr>
{{else}}<tr><td colspan="5">No sandboxes yet.</td></tr>
{{end}}</table>
<h2>Start a run</h2>
<form method="post" action="/runs">
<p><label>Name <input name="name" value="{{.Name}}" required></label></p>
<p><label>Repo <input name="repo" value="{{.Repo}}" required></label></p>
<p><label>Idea <textarea name="idea" required>{{.Idea}}</textarea></label></p>
<p><label>Model <input name="model" value="{{.Model}}" placeholder="default"></label></p>
<p><label>Effort <input name="effort" value="{{.Effort}}" placeholder="default"></label></p>
<p><button type="submit">Start</button></p>
</form>
</body>
</html>
`

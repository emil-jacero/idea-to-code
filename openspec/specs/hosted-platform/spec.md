# hosted-platform Specification

## Purpose

TBD - created by archiving change hosted-platform. Update Purpose after archive.

## Requirements

### Requirement: Start a run from the management UI
When the owner submits a run's name, repo and idea, the management UI SHALL create a Substrate actor named `i2c-<name>` from the install's actor template, make a link offer on the hub Inbox, and send the new sandbox's start server one start request with the run's settings, the offer and the install's tokens.

#### Scenario: A run started in the UI reaches the hub Inbox
- **WHEN** the owner submits the start form with the name `demo`, a repo and an idea
- **THEN** the UI creates the actor `i2c-demo` and sends one start request that holds the name, the repo, the idea and a link offer of the hub, and the run's thread appears in the hub Inbox

### Requirement: The start server starts the run
On a start request, the start server SHALL run its steps in order: set the hostname `i2c-<name>`, join the tailnet, open the sandbox's Inbox, redeem the hub's offer, clone the repo, and start one `claude --bg` session named after the run with the idea.

#### Scenario: Each sandbox is named after its run
- **WHEN** the start server takes a start request with the name `demo`
- **THEN** it runs the steps hostname, tailnet, Inbox, link, clone and session in that order, and the sandbox's hostname, its tailnet host and its Inbox are named `i2c-demo`

### Requirement: The start server takes one start request
The start server SHALL listen on port 80, answer `GET /readyz` with 200, take `POST /start` once, and report its phase on `GET /status` as `waiting`, `starting`, `running` or `failed` with the failed step and its error. A start request that lacks a field, holds a field that is not text, or whose name is no DNS label or whose repo does not start with `https://`, SHALL be refused with 400 and the name of the field, and a second start request SHALL be refused with 409.

#### Scenario: Before a start the server waits
- **WHEN** the start server runs and has taken no start request
- **THEN** `GET /readyz` answers 200 and `GET /status` reports `waiting`

#### Scenario: After the last step the run is running
- **WHEN** every step of an accepted start has succeeded
- **THEN** `GET /status` reports `running`

#### Scenario: A missing field is refused with its name
- **WHEN** the start server takes a start request with no `repo`
- **THEN** it answers 400 with the field name `repo` and starts nothing

#### Scenario: A second start is refused
- **WHEN** the start server takes a start request after one was accepted
- **THEN** it answers 409 and starts nothing

#### Scenario: A failed step shows in the status
- **WHEN** a step of the start fails, such as the clone of the repo
- **THEN** `GET /status` reports `failed` with the step `clone` and the tool's error, and the steps after it do not run

### Requirement: Only the owner reaches the hub Inbox, the sandbox Inboxes and the sessions
Every listener of the platform (the management UI, the hub Inbox, each sandbox's Inbox and each web terminal) SHALL bind loopback only and reach the owner's tailnet only through `tailscale serve`. The generated manifests SHALL hold no Service of type LoadBalancer or NodePort and no Ingress for the hub.

#### Scenario: The UI and the Inboxes listen on loopback only
- **WHEN** the hub and a sandbox have started
- **THEN** the UI, the hub Inbox, the sandbox Inbox and the web terminal each bind `127.0.0.1`, and each is published by `tailscale serve`

#### Scenario: The hub has no public Service
- **WHEN** `install.py render` writes the manifests of an install
- **THEN** no manifest holds a Service of type LoadBalancer or NodePort, or an Ingress

### Requirement: Secrets reach a sandbox
The tokens of an install (the Claude Code token, the GitHub token and the Tailscale auth key) SHALL reach a sandbox only in its start request, read by the UI from the install's Kubernetes Secrets. The UI and the start server SHALL log no token, the start server SHALL keep the tokens only in the environment of the processes it starts, and no generated file and no actor template SHALL hold a token. `install.py apply` SHALL read the secrets only from a secrets file outside any git checkout.

#### Scenario: Tokens come from the Secrets and are never logged
- **WHEN** the UI starts a run
- **THEN** the start request holds the tokens of the install's Kubernetes Secrets, and no log line of the UI or of the start server holds a token

#### Scenario: No generated file holds a secret
- **WHEN** `install.py render` writes the files of an install whose secrets file holds known values
- **THEN** no file it wrote holds any of those values

#### Scenario: A secrets file inside a git checkout is refused
- **WHEN** `install.py apply` is called with a secrets file inside a git checkout
- **THEN** it exits 1, names the file, and applies nothing

### Requirement: The install configuration of the platform
An install SHALL be described by one config file in the form of `platform/config.example.yaml`. `install.py check` SHALL exit 0 on a valid config, and exit 1 on a config with an unknown or a missing key, with one line for each fault that names the key.

#### Scenario: The example config passes the check
- **WHEN** `install.py check --config platform/config.example.yaml` runs
- **THEN** it exits 0

#### Scenario: An unknown or a missing key fails with its name
- **WHEN** `install.py check` runs on a config with the unknown key `regoin` and without the key `tailnet`
- **THEN** it exits 1 and prints one line that names `regoin` and one that names `tailnet`

### Requirement: The install command
`install.py` SHALL take the subcommands `check`, `render`, `cluster` and `apply`. It SHALL exit 0 when the subcommand is done, 1 when the config, the secrets file or the files beside the config are wrong or `HCLOUD_TOKEN` is missing, 2 on a wrong call, and 3 when an outside tool (hcloud, talosctl, helm, kubectl, git or go) fails, naming the tool and its last lines of output.

#### Scenario: A wrong call
- **WHEN** `install.py` runs with a subcommand that does not exist
- **THEN** it exits 2 and prints its usage

#### Scenario: An outside tool fails
- **WHEN** `install.py apply` runs and helm exits with an error
- **THEN** `install.py` exits 3 and names `helm` with the last lines of its output

### Requirement: The cluster runs Talos on Hetzner Cloud
`install.py cluster` SHALL create the servers of the install on Hetzner Cloud from a Talos image, behind a Hetzner load balancer for the Kubernetes API, and bootstrap Talos with Kubernetes 1.36 or later, and `install.py render` SHALL write Talos machine configs that pass `talosctl validate --mode cloud`.

#### Scenario: The machine configs validate for the cloud
- **WHEN** `install.py render` writes the Talos machine configs of the example config
- **THEN** each passes `talosctl validate --mode cloud`

### Requirement: Snapshots go to Hetzner Object Storage
The Substrate install SHALL keep its snapshots in the install's Hetzner Object Storage bucket, through Substrate's S3 backend with the install's endpoint and path-style addressing.

#### Scenario: The Substrate values point at the bucket
- **WHEN** `install.py render` writes the Substrate values of the example config
- **THEN** they set the S3 backend, the config's endpoint and bucket, and path-style addressing, and hold no key

### Requirement: The images pin their tools
The sandbox image SHALL hold pinned versions of Claude Code, the idea-to-code plugin, Plannotator, OpenSpec, git, gh, Tailscale, ttyd and python3 with PyYAML, and the hub image the same pinned Plannotator and Tailscale. Each tool SHALL report its pinned version, and a session SHALL start in the sandbox image with no prompt or dialog.

#### Scenario: The sandbox image reports the pinned versions
- **WHEN** the image test runs `plannotator --version` and `claude --version` in the built sandbox image
- **THEN** each prints the version that the image pins

#### Scenario: A session starts with no prompt
- **WHEN** the image test starts `claude --bg` in the built image with a fake token
- **THEN** the session starts with no trust, onboarding or terms dialog, and the plugin's skills are loaded

### Requirement: A web terminal for each run
Each sandbox SHALL serve a web terminal (ttyd) on `claude agents` in the run's folder, bound to loopback and published by `tailscale serve`. The management UI SHALL list each sandbox of the install with its state, a link to its thread in the hub Inbox and a link to its terminal.

#### Scenario: The terminal opens the run's sessions
- **WHEN** a run has started
- **THEN** the start server runs ttyd on loopback with `claude agents` in the run's folder, and publishes it with `tailscale serve`

#### Scenario: The UI lists each sandbox with its links
- **WHEN** the owner opens the UI with two sandboxes in the install
- **THEN** the page lists both, each with its state, its thread link and its terminal link

### Requirement: The install command guards its own files
`install.py render` SHALL refuse an output folder inside a git checkout, because its Talos files hold the cluster's secrets. `install.py cluster` SHALL read the Hetzner token from `HCLOUD_TOKEN`, and SHALL refuse to run when `kubeconfig` or `talosconfig` already sits beside the config. Each refusal exits 1 and changes nothing.

#### Scenario: Render refuses an output folder inside git
- **WHEN** `install.py render` runs with an output folder inside a git checkout
- **THEN** it exits 1, names the folder and writes nothing

#### Scenario: Cluster refuses to run twice
- **WHEN** `install.py cluster` runs and `kubeconfig` already sits beside the config
- **THEN** it exits 1 and creates nothing on Hetzner

### Requirement: The start form checks its fields
The UI SHALL refuse a start form whose name is no DNS label, whose repo does not start with `https://`, or whose repo or idea is empty, with 400 and the field, before it creates anything.

#### Scenario: A repo that is not https is refused before the sandbox
- **WHEN** the owner submits the start form with the repo `ssh://github.com/owner/repo.git`
- **THEN** the UI answers 400 naming the repo, and no actor is created

### Requirement: The start server checks the body of a start request
The start server SHALL refuse with 400, before it reads the body, a start request whose length is no number, is negative or is over 1 MiB, and SHALL refuse with 400 a body that is not one JSON object.

#### Scenario: A negative length is refused
- **WHEN** the start server takes a start request with `Content-Length: -1`
- **THEN** it answers 400 and starts nothing

### Requirement: Other sites cannot act for the owner
The management UI SHALL refuse a POST that comes from another site with 403 and change nothing, and each web terminal SHALL refuse a WebSocket from another origin, so a page the owner opens cannot start, delete or type into a run.

#### Scenario: A cross-site start is refused
- **WHEN** a page of another site posts the start form to the UI
- **THEN** the UI answers 403 and creates no actor

#### Scenario: A same-origin start still works
- **WHEN** the owner posts the start form from the UI's own page
- **THEN** the run starts as before

### Requirement: Apply can run again
`install.py apply` SHALL treat an object that already exists as done, so a second run goes through; it SHALL leave an existing atespace and actor template as they are.

#### Scenario: A second apply goes through
- **WHEN** `install.py apply` runs a second time on the same cluster
- **THEN** it exits 0 and leaves the existing actor template as it is

### Requirement: The UI sends the start request again until the sandbox answers
A new sandbox may not be reachable at once, so the UI SHALL send the start request again, up to 10 times 2 seconds apart, on a network error or a 502, 503 or 504; it SHALL count a 409 on a later try as an accepted start, since an earlier try reached the start server.

#### Scenario: A 409 after a lost answer counts as started
- **WHEN** the first start request answers 504 and the next one answers 409
- **THEN** the UI shows the run as started and no error

### Requirement: Each step of a start has a time limit
The start server SHALL fail a step that passes its time limit (3 minutes for joining the tailnet, 2 minutes for each other step, the clone included) and report `failed` with that step, and `install.py` SHALL end an outside tool that passes its limit with exit 3 naming the tool.

#### Scenario: A clone that hangs fails the run
- **WHEN** the clone of a start runs past its limit
- **THEN** the start server reports `failed` with the step `clone`

### Requirement: Cluster waits for new Talos nodes
`install.py cluster` SHALL run `talosctl bootstrap` and `talosctl kubeconfig` again, up to 60 times 10 seconds apart, while talosctl fails on a connection that is refused, timed out, unreachable, reset or closed early, or on a service that is not yet available, and SHALL stop at once with exit 3 on any other failure of talosctl.

#### Scenario: A node that is still booting is waited for
- **WHEN** `talosctl bootstrap` first fails with a refused connection and then succeeds
- **THEN** `cluster` goes on and exits 0

#### Scenario: Another talosctl failure stops at once
- **WHEN** `talosctl bootstrap` fails with an error that is none of the kinds this requirement waits on, such as a quota error
- **THEN** `cluster` exits 3 naming talosctl, with no second try

### Requirement: A sandbox reaches only the hosts a run needs
The UI SHALL give each new sandbox an egress policy that allows HTTPS only to Tailscale, Let's Encrypt, the Anthropic API and GitHub, and denies every other host, so a run clones only from GitHub and installs no package from a registry.

#### Scenario: The policy names only the allowed hosts
- **WHEN** `install.py render` writes the egress policy of the sandboxes
- **THEN** it allows port 443 to the Tailscale, Let's Encrypt, Anthropic API and GitHub hosts and to no other host

### Requirement: The cluster's keys are readable by the owner only
`install.py render` SHALL write the Talos folder with mode 0700 and each Talos file with mode 0600, and `install.py cluster` SHALL create `kubeconfig` and `talosconfig` with mode 0600 from their first byte, so that no other user can read them at any moment.

#### Scenario: Render keeps the Talos files private
- **WHEN** `install.py render` writes the Talos files
- **THEN** the Talos folder has mode 0700 and each file in it mode 0600

### Requirement: The page shows a start in progress
The UI SHALL list a running sandbox whose start server reports `waiting` or `starting` as `running (starting)`, and one whose start server does not answer, answers with an error, or answers with a body it cannot read as `running (no status)`.

#### Scenario: A start in progress is shown
- **WHEN** the start server of a running sandbox reports `starting`
- **THEN** the UI lists the sandbox as `running (starting)`

### Requirement: Model and effort of a run
The start form SHALL take a model and an effort for the run, and the start server SHALL start the session with them. Both are optional: a run without them starts its session with Claude Code's defaults.

#### Scenario: The start form sets the model and effort
- **WHEN** the owner starts a run with the model `opus` and the effort `high`
- **THEN** the start request holds them, and the session starts with `--model opus --effort high`

### Requirement: Run state survives suspend, resume and the end of a sandbox
The management UI SHALL delete a sandbox only when the owner confirms the delete by typing its run name, SHALL delete no sandbox by itself, and SHALL answer 404 for a sandbox that is gone and 502 with Substrate's error when Substrate refuses the delete.

#### Scenario: A delete without the typed name is refused
- **WHEN** the owner sends a delete of `demo` with no confirmation or another name
- **THEN** the UI answers 400 and the actor stays

#### Scenario: A delete with the typed name removes the sandbox
- **WHEN** the owner sends a delete of `demo` with the typed name `demo`
- **THEN** the UI deletes the actor `i2c-demo` and its row is gone from the list

#### Scenario: A delete of a sandbox that is gone answers 404
- **WHEN** the owner sends a delete of `demo` with the typed name `demo` and no actor `i2c-demo` exists
- **THEN** the UI answers 404

#### Scenario: A delete that Substrate refuses answers 502
- **WHEN** Substrate refuses the delete of `i2c-demo`
- **THEN** the UI answers 502 with Substrate's error and the actor stays

### Requirement: A failed start leaves a clear state
The UI SHALL refuse a run name that a sandbox of the install already holds before it creates anything, SHALL leave nothing behind when Substrate refuses the actor, and SHALL show a sandbox whose start failed as `failed` with the step and its error, with a delete button.

#### Scenario: A taken name is refused
- **WHEN** the owner starts a run with the name of an existing sandbox
- **THEN** the form shows that the name is taken, and no actor is created

#### Scenario: A refusal of Substrate leaves nothing behind
- **WHEN** Substrate refuses to create the actor
- **THEN** the form shows Substrate's error, no link offer stays open on the hub, and no actor exists

#### Scenario: A failed start shows its step
- **WHEN** the start server of a new sandbox reports `failed` at the step `tailnet`
- **THEN** the UI lists the sandbox as `failed` with the step `tailnet` and its error, and a delete button

### Requirement: The images are published with each release
The release workflow SHALL build the sandbox image and the hub image and push them to GitHub's container registry under `emil-jacero`, tagged with the version of the release and pinned by digest in the install's rendered files. A pull request SHALL build both images without pushing.

#### Scenario: A pull request builds both images
- **WHEN** CI runs on a pull request
- **THEN** both images are built and none is pushed

#### Scenario: A release pushes both images
- **WHEN** the release workflow makes the release 0.18.0
- **THEN** `idea-to-code-sandbox:0.18.0` and `idea-to-code-hub:0.18.0` are pushed to GitHub's container registry

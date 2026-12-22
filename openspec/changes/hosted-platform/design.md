## Context

idea-to-code assumes one machine: one home folder, one Plannotator Inbox on loopback, and every Claude Code session beside it. This change makes it deployable on Kubernetes as one person's install: one sandbox per run on agent-substrate/substrate (gVisor class), a hub Inbox, and a management UI, all reached only over the owner's tailnet. The plugin itself does not change: each sandbox runs the unmodified plugin with its own local Inbox, and Plannotator's linked machines join every sandbox Inbox to the hub.

```
 owner (laptop or phone, on the tailnet)
    |  tailscale serve only
    v
 +---------------------------- hub pod -----------------------------+
 |  management UI (Go, loopback) --plannotator CLI--> hub Inbox      |
 +-----------|-----------------------------------^-------------------+
             | gRPC Control API                  | linked machines (tailnet, DERP)
             v  + HTTP through atenet-router     |
 +---------------------- Substrate (gVisor) -----|-------------------+
 |  sandbox i2c-<run>: start server -> tailscaled, Inbox, ttyd,      |
 |                     git clone, claude --bg "<idea>"               |
 +-------------------------------------------------------------------+
        snapshots --> Hetzner Object Storage (S3, path style)
 cluster: Talos on Hetzner Cloud, built and applied by platform/install.py
```

The research and the runnable checks behind this design are in `evidence/`:

- `evidence/01-substrate/README.md`: Substrate's API, isolation, egress and limits; no exec call, environment only on the template.
- `evidence/02-claude-code-in-containers/README.md` and `evidence/12-unattended-claude-bg/README.md`: Claude Code in a container, the one-year token, and the presets an unattended `claude --bg` needs.
- `evidence/05-subscription-terms/README.md`: the owner's own subscription on hosted, unmodified Claude Code is allowed; intermediating credentials is not (why claudemanager is dropped).
- `evidence/04-plannotator-hosting/README.md`, `evidence/08-plannotator-remote-agents/README.md`, `evidence/10-plannotator-spawn/README.md`: the Inbox binds loopback; linked machines give one view.
- `evidence/07-hetzner-infra/README.md`, `evidence/13-substrate-s3-and-talos-hcloud/README.md`: Talos on Hetzner, Substrate's S3 backend.
- `evidence/09-tailscale-in-substrate/README.md`, `evidence/11-tailscale-substrate-check/README.md`: Tailscale in a gVisor actor, linked Inboxes, suspend and resume on another worker.
- `evidence/14-claude-bg-container-check/README.md`: `claude --bg` starts on the token alone in a container.
- `evidence/15-hetzner-s3-check/README.md`: Hetzner Object Storage and the S3 calls Substrate makes.
- `evidence/16-library-checks/`: the sheets of the Go libraries.

## Goals / Non-Goals

**Goals:**

- One install per person, from this repo and one config file, on Hetzner Cloud with Talos.
- A run starts from the management UI in its own sandbox and shows up as a thread in the hub Inbox.
- The owner reads and types into a run's session through a web terminal on the tailnet.
- Nothing of the platform is reachable outside the owner's tailnet; tokens never land in a file or a log.

**Non-Goals:**

- A Kubernetes controller or a Run resource; automatic suspend and resume; starting runs from the Inbox; Remote Control; a shared multi-user install; the microVM class; cold-boot recovery of a sandbox.

## Decisions

The decisions of this change, with their reasons and the options not chosen, are in `decisions.md`.

## Risks / Trade-offs

- `TS_ASSUME_NETWORK_UP_FOR_TEST` is a setting named for tests; a Tailscale release may change it. → Tailscale is pinned in both images, and a bump reruns the check of `evidence/11-tailscale-substrate-check/`.
- The tokens rest in the memory of each sandbox and so in its snapshots in Object Storage. → The owner accepted this; the bucket is the owner's own, and no token is in a file, a template or a log.
- The UI reads the output of the `plannotator` command line, which changes often. → Plannotator is pinned in both images; the UI tests hold the output form of the pinned version.
- A `claude --bg` session that waits unattached for an hour may be stopped by its supervisor; the conversation stays on disk. → Not handled in this change; a reply through the Inbox resumes the conversation.
- A cold boot of a sandbox (Substrate restores the files but not the memory) leaves its run stopped. → Not handled in this change; the UI shows the sandbox's state.
- Hetzner Object Storage answered some calls with 403 soon after new keys were made. → See `evidence/15-hetzner-s3-check/README.md`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| Cluster files | `install.py check` and `install.py render`, validating the generated files: `talosctl validate --mode cloud` on each machine config, and a structural check of each manifest and values file | A wrong key in the config, a Talos config that does not validate, a public Service, a secret in a generated file, the order of outside-tool calls with stand-ins for hcloud, talosctl, helm and kubectl | Anything only a real Hetzner project shows: quotas, the image upload, the add-ons starting; proven once by a manual bring-up | Hetzner Cloud, Talos, Helm charts (stand-ins) |
| Sandbox image | A container test of the built image with a fake token | A broken build, a tool at the wrong version, a missing preset that would show a prompt, the plugin's skills not loaded | The real token and the real Claude service; one manual run | Claude service (not called) |
| Release publish | The CI workflow builds both images on each pull request without pushing, and `actionlint` | A broken Dockerfile or workflow before a release | The push itself, which is the release tag event | GitHub's container registry (not called) |
| Sandbox start | Script tests of the start server with stand-ins for tailscale, tailscaled, plannotator, git, ttyd and claude | The order of the steps, the settings each gets (the Tailscale workarounds, the proxy, the hostname, the model and effort), the start request's errors and the status phases | Whether the real tools behave as the stand-ins do; rests on the checks in `evidence/11-tailscale-substrate-check/` and `evidence/14-claude-bg-container-check/`, and a manual run | Tailscale, Plannotator, GitHub, Claude service (stand-ins) |
| Hub pod | Through the Cluster files row (its manifests) and the Management UI row (the UI in the pod) | What those rows catch | A pod that does not start on a real cluster | none of its own |
| Management UI | Go HTTP tests against an in-process fake of Substrate's Control API, a fake router and a fake `plannotator` command | Each page and form, the exact actor and start request it sends, the list with its links, the delete confirmation, the error states, that no token is logged | Substrate's real answers and timings; an API drift shows only in a manual run | Substrate, hub Inbox (fakes) |

## Interface sheet

Settled at Program design.

### Cluster files

`python3 platform/install.py <subcommand>`; one install config (no secrets) in the form of `platform/config.example.yaml`, and a separate secrets file kept outside any git checkout.

| Subcommand | Does |
| --- | --- |
| `check --config <file>` | Validates the config; one line per fault, naming the key |
| `render --config <file> --out <dir>` | Writes every generated file: Talos machine configs, hcloud user data, Helm values (hcloud cloud controller and storage driver), `substrate/storage-values.yaml` (the S3 snapshot settings, which `apply` turns into `ate-setup` flags and a sidecar patch), the hub manifests, the Substrate worker pool, actor template and egress policy. No network |
| `cluster --config <file>` | Creates the Hetzner servers from the Talos image and bootstraps Talos; writes `kubeconfig` and `talosconfig` beside the config |
| `apply --config <file> --secrets <file>` | Renders, then installs Substrate v1.1.0 from its own installer (a git checkout of the tag and `ate-setup` with go; Substrate has no chart) and puts the S3 snapshot settings on its sidecars, runs helm and kubectl apply, and creates the install's Kubernetes Secrets from the secrets file |

- Exit codes: 0 done; 1 the config or the secrets file is wrong (each fault on its own line), or the secrets file or the out folder is inside a git checkout, or `cluster` finds HCLOUD_TOKEN unset or a `kubeconfig` or `talosconfig` already beside the config; 2 a wrong call (usage printed); 3 an outside tool failed (hcloud, talosctl, helm, kubectl, git or go), with its name and its last lines.
- Hides: the Talos and hcloud command lines, the chart names and versions, the image digests, the manifests.

### Sandbox image

- `ghcr.io/emil-jacero/idea-to-code-sandbox:<version>`; runs as a non-root user; its entrypoint is the start server on port 80.
- Holds pinned Claude Code, the idea-to-code plugin (seeded), Plannotator, OpenSpec, git, gh, Tailscale, ttyd, and python3 with PyYAML. `claude --version` and `plannotator --version` print the pinned versions.
- Hides: the install steps and the presets of `<home>/.claude.json` and the settings file.

### Release publish

- Not an interface: the CI and release workflow files. The release pushes `idea-to-code-sandbox:<version>` and `idea-to-code-hub:<version>` to GitHub's container registry.

### Sandbox start

The start server, HTTP on port 80, reached only through Substrate's router with the header `ate-target-actor: <atespace>/i2c-<name>`.

| Route | Input | Results |
| --- | --- | --- |
| `GET /readyz` | none | 200 while the server runs (Substrate's wakeup probe) |
| `POST /start` | JSON: `name`, `repo`, `idea`, `model`, `effort`, `hub_offer`, `claude_token`, `github_token`, `tailscale_key` | 202 accepted; 400 with the name of a missing field; 409 when a start was accepted before |
| `GET /status` | none | 200 JSON: `phase` (`waiting`, `starting`, `running`, `failed`), and for `failed` the `step` and its `error` |

- Steps, in order: `hostname`, `tailnet` (tailscaled in userspace mode, `tailscale up` with the auth key), `inbox` (`plannotator inbox --open --tailscale`), `link` (redeem `hub_offer`), `clone`, `terminal` (ttyd on loopback, `tailscale serve`), `session` (`claude --bg --name <name>` with the model, the effort and the idea).
- Only one start per sandbox; the golden snapshot is taken before it, so no two sandboxes share a node key.
- Tokens stay in the environment of the processes it starts; no file and no log line holds one. The start server binds all interfaces on port 80 so that Substrate's router reaches it inside the cluster; every other listener of the sandbox binds loopback.
- Hides: the Tailscale workarounds (`TS_ASSUME_NETWORK_UP_FOR_TEST=1`, `https_proxy` to tailscaled's outbound proxy), the Claude presets, the link redeem.

### Hub pod

- Not an interface of its own: its manifests are rendered by the Cluster files part, and it runs `ghcr.io/emil-jacero/idea-to-code-hub:<version>` with the hub Inbox, Tailscale and the management UI.

### Management UI

A Go program in the hub pod; listens on `127.0.0.1`, published by `tailscale serve`.

| Route | Input | Results |
| --- | --- | --- |
| `GET /` | none | The page: each sandbox of the install with its state (`running`, `suspended`, `failed` with step and error), its thread link and its terminal link, and the start form |
| `POST /runs` | Form: `name`, `repo`, `idea`, `model`, `effort` | 303 to `/`; or the form again with the error: the name is taken, Substrate's error |
| `POST /runs/{name}/delete` | Form: `confirm` | 303 to `/` after the actor is deleted; 400 when `confirm` is not the run name |

- Calls out: Substrate's `Control` service (CreateActor, GetActor, ListActors, DeleteActor) over gRPC with a projected ServiceAccount token; the start server through `atenet-router` with the router-client bundle; the hub Inbox through `plannotator inbox` on loopback (the thread list and a link offer).
- Order: the name check, then CreateActor, then the link offer, then the start request. A Substrate refusal makes no offer, because Plannotator 0.29.49 has no call that withdraws an offer.
- Reads the tokens from the install's Kubernetes Secrets, mounted into the pod; logs no token.
- Hides: gRPC, the router, Plannotator's command line, the naming `i2c-<name>`.

## Libraries

Settled at Program design.

- go go.ate.dev/substrate v1.1.0 (source github.com/agent-substrate/substrate; its go.mod declares the module path go.ate.dev/substrate), new (only its package `api/ateapi/v1`), sheet `evidence/16-library-checks/github-com-agent-substrate-substrate/sheet.md`
- go google.golang.org/grpc v1.86.0, new, sheet `evidence/16-library-checks/google-golang-org-grpc/sheet.md`
- go google.golang.org/protobuf v1.36.12, new, sheet `evidence/16-library-checks/google-golang-org-protobuf/sheet.md`
- go github.com/aws/aws-sdk-go-v2 v1.41.7, with its modules config v1.32.17, feature/s3/manager v1.22.10 and service/s3 v1.101.0 (and their indirect requires), used only by the evidence check `evidence/15-hetzner-s3-check` and shipped in no image, not checked (an evidence check, not part of the platform)
- go golang.org/x/net v0.62.0, golang.org/x/sys v0.49.0, golang.org/x/text v0.43.0 and google.golang.org/genproto/googleapis/rpc v0.0.0-20261019180522-ce908d29299b, indirect, known, pulled in by grpc (in `platform/ui/go.mod`), no sheet of their own
- go github.com/golang/protobuf v1.5.4, github.com/google/go-cmp v0.7.0 and gonum.org/v1/gonum v0.17.0, indirect, known, modules that `platform/ui/go.sum` lists for the module graph of the UI (none is imported by the UI's code), no sheet of their own
- ttyd 1.7.7 (binary in the sandbox image): not checked, a binary outside the registries the check reads
- Claude Code, Plannotator 0.29.49, OpenSpec, gh, Tailscale 1.106.6 (binaries in the images): not checked, binaries outside the registries the check reads
- talosctl and Talos v1.14.8, the hcloud cloud controller and storage driver charts, the Substrate v1.1.0 installer (`ate-setup`, run from a git checkout of the tag; Substrate has no chart): not checked, binaries and charts outside the registries the check reads

## Docs

Settled at Slices and tests.

### New

- How to deploy an install (the config, the secrets file, `install.py check`, `cluster`, `apply`, the first run, what reaches the tailnet), in `platform/README.md`.
- That idea-to-code can run hosted on Kubernetes, with a pointer to `platform/README.md`, in `README.md`.

### Changed

- What idea-to-code needs to run (search: `Dependencies`, `plannotator`), in `README.md`.

### Retired

none

### Removed

none

## Slices

### S1: Start one run from the management UI
Delivers: A run started in the UI reaches the hub Inbox; Each sandbox is named after its run; Before a start the server waits; After the last step the run is running; A missing field is refused with its name; A second start is refused; The UI and the Inboxes listen on loopback only; The hub has no public Service; Tokens come from the Secrets and are never logged; The example config passes the check; A wrong call; The sandbox image reports the pinned versions; A session starts with no prompt
Seam: Cluster files; Sandbox image; Sandbox start; Management UI
May affect: none
Depends on: none
Done when: on a cluster with Substrate, a run started in the UI shows its thread in the hub Inbox, and the tests of the four rows pass.
Evidence: evidence/11-tailscale-substrate-check/README.md (Tailscale, linked Inboxes and suspend in a gVisor actor, outside tool); evidence/14-claude-bg-container-check/README.md (an unattended claude --bg in a container, outside tool); evidence/01-substrate/README.md (Substrate's API and routing, outside tool)

### S2: Build the cluster on Hetzner
Delivers: The machine configs validate for the cloud; The Substrate values point at the bucket; An outside tool fails
Seam: Cluster files
May affect: none
Depends on: S1
Done when: `install.py render` writes Talos configs that pass `talosctl validate --mode cloud` and Substrate values for the bucket, and `install.py cluster` calls hcloud and talosctl in order with stand-ins.
Evidence: evidence/13-substrate-s3-and-talos-hcloud/README.md (Talos on Hetzner and Substrate's S3 backend, outside tool); evidence/15-hetzner-s3-check/README.md (the S3 calls on Hetzner Object Storage, outside tool)

### S3: Web terminal for each run
Delivers: The terminal opens the run's sessions; The UI lists each sandbox with its links
Seam: Sandbox image; Sandbox start; Management UI
May affect: none
Depends on: S1
Done when: the start server runs ttyd on loopback behind `tailscale serve`, and the UI lists each sandbox with its thread and terminal links.
Evidence: evidence/12-unattended-claude-bg/README.md (claude agents and the background sessions, outside tool)

### S4: Model and effort of a run
Delivers: The start form sets the model and effort
Seam: Management UI; Sandbox start
May affect: none
Depends on: S1
Done when: a run started with a model and an effort starts its session with both.
Evidence: none

### S5: Delete only on the typed name
Delivers: A delete without the typed name is refused; A delete with the typed name removes the sandbox
Seam: Management UI
May affect: none
Depends on: S1
Done when: the UI deletes an actor only when the typed name matches the run.
Evidence: none

### S6: Guard the install files
Delivers: An unknown or a missing key fails with its name; No generated file holds a secret; A secrets file inside a git checkout is refused
Seam: Cluster files
May affect: none
Depends on: S1
Done when: `install.py check` names each wrong key, `render` writes no secret value, and `apply` refuses a secrets file inside a git checkout.
Evidence: none

### S7: Publish the images with each release
Delivers: A pull request builds both images; A release pushes both images; A pull request that breaks an image
Seam: Release publish
May affect: maintainer/test_ci_workflow.py; maintainer/test_release_workflow.py
Depends on: S1
Done when: CI builds both images on a pull request without pushing, and the release workflow pushes both tagged with the release version.
Evidence: none

### S8: A failed start leaves a clear state
Delivers: A taken name is refused; A refusal of Substrate leaves nothing behind; A failed step shows in the status; A failed start shows its step
Seam: Management UI; Sandbox start
May affect: none
Depends on: S1; S5
Done when: a taken name or a Substrate refusal leaves nothing behind, and a failed start shows its step and error with a delete button.
Evidence: none

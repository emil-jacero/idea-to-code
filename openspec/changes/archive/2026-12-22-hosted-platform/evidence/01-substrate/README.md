# Evidence 01: agent-substrate/substrate as a host for a Claude Code session

Research date: 2026-12-21. Sources: GitHub API (read-only `gh api`), raw repo files read through the API, and the repo's own docs. Nothing was cloned or run. Citations are `https://github.com/agent-substrate/substrate/blob/main/<path>` unless a full URL is given. Anything not found in a primary source is marked `not settled`.

Source commit: the places `blob/main/<path>` of this note, with their line numbers, are those of `agent-substrate/substrate` at commit `6a1ae7c539e9280124dd001422422a39f1132a7a`, the newest commit of its default branch (`main`) when this note was committed (16:40 UTC on 2026-12-21). To read a place again, use `blob/6a1ae7c539e9280124dd001422422a39f1132a7a/<path>`.

## Summary

1. Agent Substrate (`agent-substrate/substrate`, Apache-2.0, Go, v1.1.0 released 2026-12-15) is a Kubernetes-native runtime that runs stateful "actors" in gVisor or Cloud Hypervisor microVM sandboxes and suspends or resumes them by snapshot onto a pool of warm worker pods.
2. It has a gRPC control API (`ateapi`), CRDs (`WorkerPool`, `SandboxConfig`), and an `atelet` node DaemonSet, and it runs an arbitrary OCI image per actor; plain Linux containers are explicitly unsupported.
3. The shipped Claude Code example is a headless loop (`claude --print` on a timer), not an interactive session. The control API has no exec, PTY or stream RPC. Inbound traffic reaches an actor only through `atenet-router` with an authenticated caller.
4. Egress is default-deny with an allowlist, and credentials can be injected at the gateway so the sandbox never holds them. That fits the owner's security needs well.
5. Maturity is mixed: 1.0 declared, but the Helm chart is marked "Preview, for new installs only", the repo has 1121 open issues and 369 open PRs, and it needs Kubernetes 1.36+ and Linux 6.7+ nodes.

Verdict on "can it host Claude Code for this flow": partly. It can host a Claude Code process with a persistent filesystem, git and egress allowlists, and suspend/resume. As shipped it has no interactive terminal, no session API, and no browser-facing ingress for a Plannotator UI, so the owner would build those layers, and the cluster requirements are strict.

## 1. What it is, who maintains it, licence, maturity

- Description and self-positioning: "Zero-trust sandboxing for millions of agents on Kubernetes" and "a low-opinion runtime, not an agent SDK." Source: README `https://github.com/agent-substrate/substrate/blob/main/README.md`, section "What is Agent Substrate?".
- Licence: Apache-2.0 (GitHub repo API `repos/agent-substrate/substrate` field `license.spdx_id`; `LICENSE` at root; `GOVERNANCE.md` says "an Apache-2.0 open-source project").
- Language: Go (repo API `language`). Repo created 2026-05-13, last push 2026-12-19 (repo API `created_at`, `pushed_at`).
- Popularity at check time: 9193 stars, 1055 forks, 1121 open issues plus PRs (repo API `stargazers_count`, `forks_count`, `open_issues_count`). Split by search API: 752 open issues, 369 open PRs.
- Releases (releases API `repos/agent-substrate/substrate/releases`): v0.0.0 2026-05-19, v0.1.0 2026-09-10, v0.2.0 2026-09-25, v0.3.0 2026-09-30, v0.4.0 2026-10-08, v0.5.0 2026-10-14, v0.6.0 2026-10-22, v1.0.0-rc.1 2026-10-29, v1.0.0 2026-11-05, v1.0.1 2026-11-20, v1.1.0-rc.1 2026-12-08, v1.1.0-rc.2 2026-12-10, v1.1.0-rc.3 2026-12-11, v1.1.0 2026-12-15.
- Status: README section "Status and compatibility" states "Agent Substrate has reached 1.0" and promises API and config compatibility within a major version. Source: README.
- Maintainers: `MAINTAINERS.md` table lists maintainers, most listed as Google affiliated (for example Taahir Ahmed, Benjamin Elder, Bowei Du, Haven Xia, Julian Gutierrez Oschmann). Source: `https://github.com/agent-substrate/substrate/blob/main/MAINTAINERS.md`, lines 5 to 14. Top contributors by the contributors API: BenTheElder 200, HavenXia 120, juli4n 105, thockin 65, zoez7 61.
- Community: Google Group `ate-dev`, CNCF Slack channels `#substrate-users` and `#substrate-dev`, weekly meeting. Source: README "Community".
- CNCF status: the repo carries the topic `cncf` (repo API `topics`), but no project-status document was found. `not settled` whether it is a CNCF project.
- Contribution rule that matters for the owner: every PR must link an issue labelled `ready-for-pr`, or it is closed without review. Source: README "Contributing". Also every commit needs a DCO sign-off (`GOVERNANCE.md`, "Default" tier).

## 2. Architecture

- Components and their roles: `cmd/ateapi` (control-plane gRPC), `cmd/atelet` (node DaemonSet that supervises worker pods and snapshots), `cmd/atecontroller` (reconciles `WorkerPool` CRDs into Deployments), `cmd/atenet` (routing and proxy sidecars), `cmd/ateworker-gvisor` and `cmd/ateworker-microvm` (in-pod helpers that run `runsc` or Cloud Hypervisor), `cmd/kubectl-ate` (CLI). Source: README "Tour / Commands"; `docs/concepts/architecture.md`.
- Isolation: gVisor (`runsc`) or Kata Containers on Cloud Hypervisor (KVM microVM). "Plain Linux containers are not supported." Sources: README "Security Model"; `docs/security/security.md` line 61 ("A linux container is not sufficient or supported"); `docs/reference/sandbox-classes.md` "Summary of Differences".
- Sandbox classes: `gvisor` needs a standard Linux node; `microvm` needs `/dev/kvm`, requested as the `ate.dev/kvm` device resource. Source: `docs/reference/sandbox-classes.md`. The default `sandboxClasses` at install is `gvisor,microvm`. Source: `docs/guides/operator-install.md` configuration table.
- CRDs (group `ate.dev`): `WorkerPool`, `SandboxConfig` (cluster-scoped), and the sandbox config for each class. Source: `charts/substrate/templates/ate.dev_workerpools.yaml`, `ate.dev_sandboxconfigs.yaml`, and `api/infra/k8s/ate/v1/workerpool_types.go`, `sandboxconfig_types.go`.
- Non-CRD resources (managed through the gRPC API and `kubectl ate`, not Kubernetes): `Actor`, `ActorTemplate`, `Atespace`, `EgressPolicy`, `Tag` (snapshot tag), `ExternalVolume` (preview), `AccessPolicy`. Sources: `api/ateapi/v1/ateapi.proto` (service `Control`, lines 25 to 383); `docs/concepts/architecture.md` "Personas" (ActorTemplates "are managed through the substrate API (`kubectl-ate`), not through Kubernetes").
- Lifecycle: create actor from a template (its golden snapshot is taken on the template's first run), `SuspendActor` and `ResumeActor`, `RevertActor`, `DeleteActor`; the `WorkerService` RPCs (`RequestActorSuspend`, `ReportActorSnapshotState`) run from worker to control plane. Sources: `ateapi.proto` lines 27 to 63 and 3694 to 3800; `docs/concepts/architecture.md` "Decoupling the Actor Lifecycle from Workers".
- Persistence: full RAM and filesystem snapshot on suspend. Filesystem state of `durableDir` volumes is restored with its mode. Snapshots go to an object store (`SNAPSHOT_LOCATION`, GCS on GKE or RustFS on kind). Sources: README "Performance & Multiplexing" item 2; `docs/reference/api-guide.md` section 2 "volumes" (`durableDir`); `docs/guides/operator-install.md` "Snapshot storage". Caveat from architecture: node-local copies are ephemeral, and an asynchronous suspend can lose state if the node dies before upload. Source: `docs/concepts/architecture.md` "Trade-offs".
- Warm pools: `WorkerPool` runs standby worker pods that are pre-started; actors are assigned to a free worker on resume. Source: `docs/concepts/architecture.md` "Decoupling the Actor Lifecycle"; README "Performance & Multiplexing" (oversubscription 10x to 30x in the demo).
- Latency claims: "resume in less than 500ms, with more than 500 activations per second" (README). These are self-reported, not independently measured here; `not settled`.
- Control plane auth and authorization: mTLS (SPIFFE) or OIDC JWT, with per-atespace authorization through an embedded OpenFGA model. Sources: `docs/concepts/architecture.md` "Trade-offs" (second paragraph); `docs/guides/authentication.md`; `cmd/ateapi/internal/authz/model.fga`.

## 3. Image model

- An actor runs an OCI image pinned by digest. The `Container` message has `string image` ("the OCI image reference the container runs", pinned by digest). Source: `api/ateapi/v1/ateapi.proto` lines 1830 to 1837.
- `command` and `args` behave as Kubernetes `command` and `args` against the image's `ENTRYPOINT` and `CMD`. Source: `docs/reference/api-guide.md` "Container Fields" (lines around 340 to 348).
- Environment: literal `value` entries only. No `valueFrom` or `envFrom`, and no `$(VAR)` interpolation. Source: `docs/reference/api-guide.md` line 218.
- Resources: `resources.limits` only (`cpuMillicores`, `memoryBytes`). There is no `requests` field. Source: `docs/reference/api-guide.md` lines 207 to 216.
- The shipped Claude Code image is `node:20-slim` plus `apt install ca-certificates curl` and `npm install -g @anthropic-ai/claude-code@latest`. Source: `demos/claude-code-multiplex/workload/Dockerfile`. It does not install git, gh or python3. Those would have to be added to the image by the owner; the Dockerfile is the only evidence of how the image is built, and nothing shows that git or gh work inside a sandbox (`not settled`).
- Capabilities: ambient capabilities are not supported. Low ports are allowed. Source: `docs/reference/api-guide.md` "Container Capabilities" and the lines after it.
- GPUs: `not settled` for this flow (out of scope).

## 4. Networking

- Default-deny: no inbound path except through the ingress router (`atenet-router`), no actor-to-actor or control-plane access. Source: README "Security Model", bullet "Default-deny networking"; `docs/security/security.md` line 96.
- Outbound: TCP is redirected to the egress gateway (`atenet-egress`), which applies an `EgressPolicy`. HTTP(S) is allowed under rules. TLS whose SNI matches a `tls_passthrough` rule is relayed without inspection. Any other TCP is blocked. Non-TCP traffic is dropped by nftables. DNS is answered only for hostnames in the policy, otherwise NXDOMAIN. Source: `docs/guides/egress-traffic.md` (TCP table and the DNS paragraph); `api/ateapi/v1/ateapi.proto` `TlsPassthroughRule` (line 940).
- Implication for the flow: `api.anthropic.com:443` and `github.com:443` over HTTPS can use `tls_passthrough` rules. The demo does exactly this for `api.anthropic.com:443`. Source: `cmd/ate-setup/internal/demos/claudemultiplex/claudemultiplex.go`, the `anthropicEgress` variable. SSH (git over ssh, port 22) is blocked, so git must use HTTPS. Source: `docs/guides/egress-traffic.md` "Any other TCP".
- Per-actor egress is possible only for destinations allowed in the policy. Github's own API and git over HTTPS are not separately documented as tested.
- Other egress for the Claude Code process (for example telemetry hosts or the npm registry if used at runtime): `not settled`, since every destination needs a policy rule.
- Ingress: the router requires a client identity (mTLS, or a projected service-account token under `ate-target-actor`). Browsers cannot send custom headers or client certs. The documented path for a browser is `kubectl ate proxy actor <name> -a <atespace> <port>`, which the docs call "for local development and demos". In production they expect a user-controlled reverse proxy that authenticates to `atenet-router`. Sources: `docs/reference/api-guide.md` "Workload Connectivity" (lines 220 to 266); `docs/security/threat-model.md` mentions ingress.
- Port forwarding: `kubectl ate proxy actor ... 9090:9090` maps a local port to an actor port. Source: `docs/reference/api-guide.md` lines 252 to 255.
- Timeouts for the data path: request headers 10 s, response 5 min by default (configurable with `--route-timeout`), idle connection 5 min; long streams are supported. Source: `docs/guides/dataplane-timeouts.md` lines 11 to 20.
- Relevance to Plannotator: its web UI would need a browser route through `kubectl ate proxy` (dev only) or an owner-built reverse proxy that sets `ate-target-actor`. `not settled` whether WebSockets used by Plannotator survive that path in production; the proxy doc mentions WebSocket support only for the dev path (`api-guide.md` line 262).

## 5. Interaction

- Control API: no exec, PTY, attach, log-stream or port-forward RPC is in `ateapi.proto` (the `Control` service lists CRUD and lifecycle RPCs only, lines 25 to 383). Source: `api/ateapi/v1/ateapi.proto`.
- Command execution in the sandbox is therefore done by the workload itself. The sandbox demo runs a Go HTTP server with `POST /process`, which runs each command with `os/exec` (`exec.CommandContext`). It has no authorization and the README says not to deploy it. Sources: `demos/sandbox/main.go` lines 45 to 80; `demos/sandbox/README.md` "Security Disclaimer".
- Interactive REPL: the sandbox demo client is a CLI REPL that sends each line as `sh -c` to `/process`. Each command gets a fresh subprocess, so `cd` and shell variables reset while files persist. Source: `demos/sandbox/README.md` and `demos/sandbox/client/main.go` lines 146 and 165 to 169. This is not a PTY.
- Long-running processes: the Claude Code demo runs `claude --print "$TASK"` in a `while true` loop with a sleep, and the idle window lets substrate suspend the actor. Source: `demos/claude-code-multiplex/workload/run.sh`. The demo README says "a resumed agent runs `claude --print` in a loop". So the shipped pattern is headless, not a long-lived interactive session.
- SDKs: the repo has Go gRPC stubs only (`api/ateapi/v1/ateapi.pb.go`) and `kubectl-ate`. No Python, TypeScript or other SDK was found in the tree (tree listing via git trees API). The API is protobuf and gRPC, so other languages could be generated; `not settled` whether the project publishes non-Go clients.
- SDK-level timeouts for the control API: `not settled`.

## 6. Secrets

- Sandboxes hold no credentials by design: "Actors never hold actor identity JWTs/certs, API keys, or cloud tokens." Source: README "Security Model", bullet "Zero credentials in the sandbox".
- Mechanism: the egress gateway injects a credential into an approved outbound request. The credential comes from a credential provider, and the reference provider reads Kubernetes Secrets (`cmd/credential-provider/kubernetes-secrets`). The actor sends a placeholder header, which the gateway replaces. Sources: `docs/guides/egress-credential-injection.md` ("How it works"); README "Quickstart" IMPORTANT note (namespace policy is default-deny until granted).
- Fit for a GitHub token: a `replaceHeaders` rule can put a GitHub token on `Authorization` for `api.github.com`, but git over HTTPS needs basic auth through the header, which is not confirmed in the docs. `not settled`.
- Fit for an Anthropic key: Claude Code sends `x-api-key`, not a header the docs name, and the demo does not use injection. The demo substitutes `ANTHROPIC_API_KEY` into the actor template at deploy time (README "How to Run" step 1, and `claudemultiplex.go` `renderValues`). Because env values are literal, the key appears to be stored in the template object, which an actor can likely read in its environment. `not settled`, and this is a risk to check before use.
- Actor-facing identities: SystemInfo volumes deliver `actorMetadata` and `trustBundle` as files. Source: `docs/reference/api-guide.md` "SystemInfo Volumes" (lines 269 to 330).

## 7. Multi-tenancy, auth, RBAC

- Tenancy unit: the atespace (namespace-like grouping). Per-atespace access policies and an embedded OpenFGA model. Sources: `ateapi.proto` `AccessPolicy` RPCs (lines 349 to 383); `cmd/ateapi/internal/authz/model.fga`; `docs/guides/authorization.md`.
- Trust model: "Substrate treats every actor as untrusted and mutually hostile." Source: README "Security Model".
- Limits: "Per-Actor ingress/egress ... not currently supported"; "Multiple Substrate installations inside a single Kubernetes cluster ... not currently supported"; "attaching multiple Kubernetes clusters ... not supported." Source: `docs/security/security.md` lines 71 to 74.
- Kubernetes RBAC: `ate-api-client` role examples and `kubectl ate` token files. Source: `docs/guides/authentication.md` lines 32 to 121.

## 8. UI or dashboard

- The repo ships a dashboard for the Claude Code multiplex demo: a static `index.html` and a Go server `server.go` that reads state over gRPC and pod logs over client-go. Sources: `demos/claude-code-multiplex/ui/index.html`, `demos/claude-code-multiplex/ui/server.go`; demo README "Start the dashboard".
- The `kubectl ate` CLI is the operator UI. No general-purpose web console was found (`not settled` for the site, which is a Hugo docs site, `site/`).
- A separate UI can drive the gRPC `Control` API; the demo dashboard is the example.

## 9. Claude Code, Anthropic and coding agents

- README "Framework Agnostic & Compatibility": "Claude Code, Codex, and Antigravity: High-density, stateful coding environments that keep system and filesystem state across sessions while isolating untrusted code execution." Source: README.
- Demo: "Claude Code Multiplex" (`demos/claude-code-multiplex/README.md`): three Claude Code agents (`luna`, `mars`, `orion`) on two worker pods, with an egress policy for `api.anthropic.com:443`. Sources: that README; `cmd/ate-setup/internal/demos/claudemultiplex/claudemultiplex.go`.
- Sandbox demo labelled "Antigravity" in the README, which is a shell sandbox and not Claude Code. Source: README "Demos" item 2.
- Google affiliation: `ai-on-gke/substrate-gke` installer and `google/ax` (Agent Executor) are named as ecosystem projects. Source: README "Ecosystem & Examples" and "GKE Quickstart".
- Anthropic's own involvement in the repo: none found. `not settled`.

## 10. Install requirements

- Kubernetes: 1.36 or later; 1.35 and earlier do not work. Source: `docs/guides/operator-install.md` "Cluster requirements" (lines 16 to 37). The README says the project aims to support the latest stable Kubernetes and the one before it. Source: README "Supported Kubernetes Releases".
- Certificates: needs `certificates.k8s.io` PodCertificateRequest and ClusterTrustBundle (v1 on 1.37+; on 1.36 it is beta and needs `--runtime-config=certificates.k8s.io/v1beta1=true`). Source: `docs/guides/operator-install.md` lines 18 to 35.
- Nodes: Linux 6.7 or later (or 6.6.23 or later on 6.6). Source: `docs/guides/operator-install.md` line 23. Overlayfs `lowerdir+` needed. Source: same file, lines 23 to 25.
- Large-scale host tuning: `net.ipv4.neigh.default.gc_thresh*` for more than about 1000 sandboxes. Source: README "Quickstart", step 1.
- Install methods: `ate-setup` CLI (`go run ./cmd/ate-setup deploy ate-system`), kustomize under `manifests/ate-install/` (base, kind, components), and a Helm chart under `charts/substrate`. Sources: README "Quickstart" and "GKE Quickstart"; repo tree.
- Helm chart maturity: `charts/substrate/Chart.yaml` description: "Preview, for new installs only." Chart version 0.1.0. Source: `charts/substrate/Chart.yaml`.
- Platforms: kind (scripted, `hack/create-kind-cluster.sh`) and GKE (`ai-on-gke/substrate-gke`). Sources: README; `docs/guides/operator-install.md`.
- k3s, Talos, EKS, AKS: `not settled`. No doc was found naming them. I did not read the `.github/workflows/` files, so I cannot say what CI covers.
- RuntimeClass: `not settled`. The sandbox asset cache doc (`docs/concepts/sandbox-asset-cache.md`, title and summary from the README) describes a node caching sandbox binaries it needs; I did not read it, so whether a RuntimeClass or a node-level `runsc` install is required is unverified.
- Preview gates: `docs/reference/preview-gates.md` lists features behind `ATE_PREVIEW` (for example `ActorIPv6`, `ExternalVolumes`). Not read in full.

## 11. Relation to kubernetes-sigs/agent-sandbox

- kubernetes-sigs/agent-sandbox exists (Apache-2.0, 4966 stars, description "agent-sandbox enables easy management of isolated, stateful, singleton workloads"). Source: GitHub repo API `repos/kubernetes-sigs/agent-sandbox`.
- Only relation found in the substrate repo: `site/README.md` line 121 links to "Agent Sandbox" (`https://agent-sandbox.sigs.k8s.io/`) for the visual theme of the docs site. Source: `https://github.com/agent-substrate/substrate/blob/main/site/README.md`.
- No code import, CRD, or `agent-sandbox` API group was found in the substrate tree (code search for `agent-sandbox` returns only `site/README.md`; the search index may be incomplete). Conclusion: `not settled` whether there is an architectural link, but the evidence says the two are separate projects, and substrate's CRDs are in `ate.dev`, not the agent-sandbox group.

## 12. Gaps and risks for the owner's use

1. No interactive session. A Claude Code interactive REPL or a PTY over the API does not exist. The owner must build an exec or terminal layer, for example a sandboxed HTTP or WebSocket server like the demo's `/process` (which has no auth and is marked not for production), and secure it.
2. Plannotator needs a browser route. Browsers cannot present the router's client cert or headers. Production needs an owner-run reverse proxy that authenticates to `atenet-router`. Not built here.
3. Cluster strictness. Kubernetes 1.36+ and Linux 6.7+ nodes, and `/dev/kvm` for microVMs. Managed k8s on the owner's target platform is `not settled`.
4. Maturity. Helm chart is Preview, the repo is about four months old (created 2026-05-13), and it has 1121 open issues and PRs. Upgrades are documented (`docs/guides/upgrade.md`), but the breaking-change log in v1.1.0 is long.
5. Git and gh inside a sandbox are untested in the sources. Git needs HTTPS egress, and gh needs `api.github.com` plus credentials. Both are `not settled`.
6. Credential handling: the demo places the Anthropic key in a template at deploy time. Injection is the designed route, but Claude Code's own auth header is `not settled` for injection.
7. Long-running persistence: snapshots are in an object store; an asynchronous suspend can lose state on node failure (`docs/concepts/architecture.md` "Trade-offs"). The owner should expect this for a session that holds un-pushed git work, so commit and push before suspend.
8. Operational knobs are constrained: the environment is literal only, there is no `requests` field, and per-actor ingress and egress proxies are not supported.
9. Scope: "Substrate is a low-opinion runtime, not an agent SDK." The owner gets isolation and lifecycle, not a coding-agent session manager. The idea-to-code flow's own run state would have to live in a durable volume.

## Sources list

- README: https://github.com/agent-substrate/substrate/blob/main/README.md
- Architecture: https://github.com/agent-substrate/substrate/blob/main/docs/concepts/architecture.md
- Security: https://github.com/agent-substrate/substrate/blob/main/docs/security/security.md
- Operator install: https://github.com/agent-substrate/substrate/blob/main/docs/guides/operator-install.md
- Sandbox classes: https://github.com/agent-substrate/substrate/blob/main/docs/reference/sandbox-classes.md
- API guide: https://github.com/agent-substrate/substrate/blob/main/docs/reference/api-guide.md
- Egress traffic: https://github.com/agent-substrate/substrate/blob/main/docs/guides/egress-traffic.md
- Credential injection: https://github.com/agent-substrate/substrate/blob/main/docs/guides/egress-credential-injection.md
- Dataplane timeouts: https://github.com/agent-substrate/substrate/blob/main/docs/guides/dataplane-timeouts.md
- Proto: https://github.com/agent-substrate/substrate/blob/main/api/ateapi/v1/ateapi.proto
- Claude Code demo: https://github.com/agent-substrate/substrate/blob/main/demos/claude-code-multiplex/README.md , https://github.com/agent-substrate/substrate/blob/main/demos/claude-code-multiplex/workload/run.sh , https://github.com/agent-substrate/substrate/blob/main/demos/claude-code-multiplex/workload/Dockerfile
- Sandbox demo: https://github.com/agent-substrate/substrate/blob/main/demos/sandbox/main.go
- Maintainers and governance: https://github.com/agent-substrate/substrate/blob/main/MAINTAINERS.md , https://github.com/agent-substrate/substrate/blob/main/GOVERNANCE.md
- Chart: https://github.com/agent-substrate/substrate/blob/main/charts/substrate/Chart.yaml
- Releases: https://github.com/agent-substrate/substrate/releases (API `repos/agent-substrate/substrate/releases`)
- v1.1.0 notes: https://github.com/agent-substrate/substrate/releases/tag/v1.1.0
- agent-sandbox: https://github.com/kubernetes-sigs/agent-sandbox

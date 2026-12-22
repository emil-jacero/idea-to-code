# Landscape: sandboxes, hosted Claude Code, and session UIs (as of 2026-12-21)

## Summary

1. Kubernetes-native sandboxing has a Kubernetes SIG project: `kubernetes-sigs/agent-sandbox` (Apache-2.0, v1.0.15 released 2026-12-17). It gives a `Sandbox` CRD, templates, warm pools and claims, and delegates the isolation boundary to a RuntimeClass (gVisor, Kata). It is an orchestrator, not a runtime or an agent.
2. Anthropic now offers a path where the owner runs only the tool execution: Managed Agents "self-hosted sandboxes" (beta). A worker on the owner's cluster polls a queue, runs the agent's bash and file tools, and Anthropic keeps the agent loop. Tool inputs and outputs still pass through Anthropic. The full self-hosted service is a separate, access-gated option.
3. Claude Code's own remote options are Claude Code on the web (Anthropic-hosted by default) and self-hosted environments (public beta, Team and Enterprise only). Remote Control keeps the session on the owner's machine. The Agent SDK is the library to build a custom runner or UI on.
4. For a single owner on a home cluster, the plausible sets are: (a) agent-sandbox plus your own runner and UI, or (b) Managed Agents self-hosted sandboxes with your own UI. Coder is the mature self-hosted all-in-one but heavier. Many session-UI projects are desktop-local and do not drive remote sandboxes.
5. Several candidates are weaker than they look: Daytona's repository is archived (core moved private, June 2026), Vibe Kanban is sunsetting (April 2026), and the Kubernetes-native UIs found are young (0 to 379 stars). Items marked `not settled` were not verified from a primary source.

Scope note: Agent Substrate (`agent-substrate/substrate`) is researched by another run. It appears here only as the peer project named in the agent-sandbox scope doc.

---

## A. Kubernetes sandbox runtimes for agents

| Option | Maturity (primary evidence) | Licence | Isolation | Persistence | Client exec | Arbitrary image |
|---|---|---|---|---|---|---|
| kubernetes-sigs/agent-sandbox | SIG Apps subproject; v1.0.15 released 2026-12-17; 4,966 stars; K8s 1.25+ (1.29+ recommended) [1][2] | Apache-2.0 [1] | Delegated to RuntimeClass (gVisor, Kata) [3] | `Sandbox` is a single pod with stable identity and persistent storage; pause and resume supported [3] | Python SDK `sandbox.commands.run(...)`; `sandboxd` for in-sandbox exec and files; HTTP and gRPC via sandbox-router [4][5][6] | Yes, the pod runs the image in the SandboxTemplate; examples include claude-code-sandbox, firecracker-sandbox, aio-sandbox [7][8] |
| gVisor (`runsc`) | Mature, Google-run | Apache-2.0 [9] | User-space kernel; set up via containerd `runsc` handler and a RuntimeClass [10] | n/a (runtime) | n/a | Yes, as a RuntimeClass handler. Production caveats are in its guide; kubeadm clusters may need extra work [10] |
| Kata Containers | Open Infrastructure Foundation project; containerd integration [11] | Apache-2.0 [12] | VM per pod; hypervisors QEMU, Cloud-Hypervisor, Firecracker [11] | n/a (runtime) | n/a | Yes, via RuntimeClass [3] (RuntimeClass setup details not fetched) |
| Firecracker | VMM only, not an orchestrator; Kata and Flintlock integrate it [13] | Apache-2.0 [13] | Minimal-device microVM under KVM [13] | n/a | n/a | Not a Kubernetes option by itself; `not settled` for direct use |
| E2B (self-hosted runtime) | Runtime behind E2B Cloud; "Embed" runs the full stack on one node, Docker Compose or `kubectl apply -k` [14][15] | Apache-2.0 [14] | Firecracker microVMs, resume from snapshot [14] | Pause and resume from snapshot [14] | E2B SDK against the node's API [15] | Templates are built from images (template builder in the runtime) [14] |
| Daytona | Repository archived; "no longer maintained", core moved to a private codebase as of June 2026 [16] | Licence file referenced in README; GitHub API reports no SPDX licence [16] | Not re-verified | Sandboxes survive pause; stopped sandboxes deleted after 30 days, per Daytona's Managed Agents guide [17] | `sb.process.exec` and `sb.fs.upload_file` in the orchestrator guide [17] | Snapshots built from a Dockerfile [17] |
| Coder (workspaces) | Active; repository pushed 2026-12-21; 17,693 stars [18] | AGPL-3.0 [18] | Workspaces on EC2, Kubernetes pods, Docker, etc. [18] | Workspaces stop when idle; chat history in Coder database [18][19] | Workspace connection (Wireguard tunnel) [18][19] | Templates in Terraform; any image the template uses [18] |
| devpod | Client-only, "works with any cloud, kubernetes or localhost" [20] | MPL-2.0 [20] | Depends on provider | Depends on provider | IDE and SSH | Devcontainer based [20]. Not an agent-session runtime. Last push in the API snapshot: 2025-11-14 [20] |
| OpenHands | Active; 95,990 stars; agent backends on Docker, VMs or Canvas [21][22] | MIT [21] | Docker container per conversation (Option 3 in README) [22] | Docker volume for state [22] | Agent Server API inside container [22] | Docker sandbox image [22]. Kubernetes support `not settled` |
| Moyai (BerriAI) | Young: 379 stars, pushed 2026-12-21; self-hosted; Helm chart; Kubernetes "portable" default and Firecracker "fast-sandbox" option [23] | MIT [23] | Pod per sandbox; or Firecracker microVM slots [23] | Checkpoint storage (local or configured) [23] | Control plane runs ACP harness inside runner [23] | Yes, via OpenSandbox pods or StatefulSet warm endpoints [23] |

Notes on A:
- agent-sandbox says it "delegates low-level container isolation" to runtimes and does not implement isolation itself [3].
- The Python client describes four connectivity modes: gateway, tunnel (`kubectl port-forward`), in-cluster, and direct URL [6].
- Sandbox names, warm pool claims, and the controller flags are documented in the repo's `docs/` folder [5].

---

## B. Hosted and remote Claude Code

| Option | What it is | Where it runs | Self-hostable? | Plan or access | Evidence |
|---|---|---|---|---|---|
| Claude Code on the web | Browser, phone or desktop start of a Claude Code session | Anthropic-managed cloud VM by default; your org's self-hosted environment when routed there [24] | Via self-hosted environments only (below) | Pro, Max, Ultra, Team, Enterprise [24] | [24] |
| Remote Control | Continue a session that runs on your own machine from claude.ai/code or the mobile app [25] | Your machine; filesystem and MCP servers stay local [25] | Yes, it is your own machine | Pro, Max, Ultra [25] | [25] |
| Self-hosted environments (Claude Code on the web) | Runners in your network execute cloud sessions; Anthropic's control plane queues them [26] | Your network; runners poll `api.anthropic.com` outbound; no inbound from Anthropic [26] | Yes, the execution plane. Control plane and claude.ai stay with Anthropic [26] | Public beta; Team and Enterprise only; off by default; Owner enables it [26] | [26] |
| Claude Agent SDK | Library (Python and TypeScript) that runs the Claude Code binary in a process you operate [27] | Any process you run | Yes, by design [27] | API key auth; third-party claude.ai login not allowed [27] | [27] |
| Managed Agents (cloud) | Hosted agent harness; sessions in an Anthropic-managed sandbox [28] | Anthropic | No | Beta, header `managed-agents-2026-04-01`; not ZDR- or HIPAA-eligible [28] | [28] |
| Managed Agents self-hosted sandboxes | Worker on your infrastructure runs the agent's bash and file tools; Anthropic runs the agent loop [29] | Your cluster (Helm chart `cma-sandboxes` for Kubernetes) [29][30] | Partly: sandboxes yes, service no [29] | Beta [29] | [29][30] |
| Managed Agents self-hosted (full service) | Your server, PostgreSQL 16+ database, your workers [30] | Your infrastructure | Yes; you run and secure the server [30] | Request access through the Anthropic account team [30] | [30] |
| claude-code-action | GitHub Action that runs Claude Code on PRs and issues [31] | GitHub runner you control [31] | Page says it "executes entirely on your own GitHub runner" (a GitHub-hosted or self-hosted runner you control); running outside GitHub is `not settled` | API key, Bedrock, Vertex AI, Microsoft Foundry [31] | [31] |

Constraints that matter for the design:
- Self-hosted sandboxes support `memory_store` resources only. A session with a `file` or `github_repository` resource is rejected with 400 [29]. Files for a session must be staged another way [29].
- Self-hosted sandboxes: "Tool inputs and outputs still flow to Managed Agents on Anthropic's side" [29].
- Self-hosted environments: session content, prompts, responses and tool results go to `api.anthropic.com` [26].
- Managed Agents is not eligible for ZDR, except self-hosted under the legacy ZDR path [28][29].

---

## C. Web UIs that manage many Claude Code sessions

| Project | Form | Licence | Maturity signal (primary metadata) | Drives remote sandboxes? |
|---|---|---|---|---|
| Vibe Kanban (BloopAI) | Kanban UI for coding agents | Apache-2.0 [32] | Sunsetting: announced 2026-04-10; hosted services end after 30 days; community-maintained open source continues [33] | Only through its remote service, which is ending. Not a path [33] |
| opcode (formerly Claudia) | Desktop GUI and toolkit for Claude Code, custom agents, sessions [34] | AGPL-3.0 [34] | 22,504 stars; pushed 2026-11-06 [34] | Local only. Not settled whether it targets remote sandboxes |
| claude-squad | Terminal app managing several agents in separate workspaces [35] | AGPL-3.0 [35] | 9,006 stars; pushed 2026-11-13 [35] | Local terminal. No remote sandbox path shown |
| CloudCLI (siteboon/claudecodeui) | Web UI for Claude Code, OpenCode, Cursor CLI, Codex [36] | AGPL-3.0 [36] | 15,086 stars; pushed 2026-12-18 [36] | README not fetched. Sandbox mode `not settled` |
| Coder Agents | Self-hosted chat interface and API that delegates work to agents in your Coder deployment [18][19] | AGPL-3.0 (Coder) [18] | Documented under Coder v2.40; beta or GA `not settled` [19] | Yes. Loop runs in the control plane; tools reach a workspace over Coder's connection; no LLM keys in workspaces [19] |
| Moyai (BerriAI) | Self-hosted coding-agent server with a web front end; Claude Code, Codex and ACP harnesses in Kubernetes sandboxes [23] | MIT [23] | Young: 379 stars, pushed 2026-12-21 [23] | Yes: sandboxes on Kubernetes, with a desktop view ("Computer") [23] |
| sandbox-operator (andrewrothstein) | Runs agent CLIs as per-user Kubernetes sandboxes reached from a browser (README not fetched) [37] | MIT [37] | 0 stars; pushed 2026-09-13 [37] | Yes, per its description; `not settled` beyond that |
| cullenmcdermott/sandbox | Terminal UI on agent-sandbox running Claude and OpenCode in pods [38] | MIT [38] | 0 stars; pushed 2026-12-19 [38] | Yes, pods on a cluster; terminal only |
| Conductor (Mac app) | Parallel sessions in git worktrees; closed source | `not settled` | Secondary sources only; not verified | `not settled` |
| Crystal | Replaced by Nimbalyst per secondary sources | `not settled` | `not settled` (no primary source fetched) | `not settled` |

No Kubernetes-native session UI with a clear maturity signal was found in primary sources. The closest candidates (Moyai, sandbox-operator, LiteLLM Agent Platform) are young or not verified. The LiteLLM Agent Platform item came only from a secondary article [39] and is `not settled`.

---

## D. Exposing a web app from inside a sandbox (like the Plannotator UI)

| Option | Mechanism | Evidence |
|---|---|---|
| agent-sandbox | Sandbox pod gets a Service; the sandbox-router reverse-proxies HTTP and gRPC to pod port `X-Sandbox-Port` (default 8888). Routing by `X-Sandbox-ID` and namespace. External ingress via Gateway API. Pluggable authorization is listed in the router's scope [4][5][40] | [4][40] |
| agent-sandbox (tunnel) | `kubectl port-forward` to the router service for local dev [6] | [6] |
| Moyai | Sets `MOYAI_PUBLIC_URL` so runners can reach the server; sandbox desktop view served to the chat [23] | [23] |
| Claude Managed Agents self-hosted sandboxes | Only shell and file tools run on the worker; web tools and MCP tools are dispatched by Anthropic, per Daytona's guide [17]. How a sandbox port is exposed to a browser is `not settled` for Managed Agents [29] | [17][29] |
| E2B | Port exposure is in the "Sandbox public URL" page; the fetched docs page only names `allowPublicTraffic`, fixed at create time [41]. The public URL format is `not settled` (page not fetched) | [41] |
| Daytona | Preview URLs `not settled` (the integration guide does not mention them) [17] | [17] |

For a Plannotator-style UI, the practical pattern from this evidence: run the web server on a fixed port in the sandbox, reach it through the cluster's router or Service (agent-sandbox), and use port-forward or a Gateway for the owner's browser. Access control is then the owner's job. Public exposure per sandbox is `not settled` for most options.

---

## Comparison for one owner on a home or small cluster

| Path | Infra the owner runs | Fit for a single owner | Main risk |
|---|---|---|---|
| Claude Code on the web (Anthropic cloud) | None | Fast, no cluster. Tool execution and conversation are not in the owner's network [24] | Not self-hosted; repository access via GitHub [24] |
| Remote Control | One always-on machine | Keeps everything local; works from phone or browser [25] | One machine, not per-session isolation [25] |
| Managed Agents self-hosted sandboxes + own UI | Cluster with worker (Helm chart) | Matches "sandboxes on my cluster" with Anthropic keeping the loop [29][30] | Beta; no repo or file resources; tool I/O transits Anthropic [29] |
| agent-sandbox + own runner (Claude Code via Agent SDK) + own UI | Cluster, agent-sandbox, RuntimeClass (gVisor or Kata) | Most control; Apache-2.0; K8s-native [1][3]; you build the runner and UI | Most build work; no packaged session UI |
| Coder | Coder server plus workspaces | Mature self-hosted UI and sessions; AGPL [18][19] | Heavier; AGPL; Coder Agents maturity `not settled` |
| E2B self-hosted (Embed) | One Kubernetes node or Compose host | Same SDK as E2B Cloud; Apache-2.0 [14][15] | Need to build the agent runner and UI |

---

## Sources

[1] https://github.com/kubernetes-sigs/agent-sandbox (repo metadata via `gh api`; Apache-2.0; pushed 2026-12-19; 4,966 stars)
[2] https://github.com/kubernetes-sigs/agent-sandbox/releases/tag/v1.0.15 (published 2026-12-17)
[3] https://github.com/kubernetes-sigs/agent-sandbox (README: scope, installation, extensions, RuntimeClass note)
[4] https://github.com/kubernetes-sigs/agent-sandbox/tree/main/sandbox-router (router README: request contract, `X-Sandbox-Port` default 8888)
[5] https://github.com/kubernetes-sigs/agent-sandbox/blob/main/docs/scope-and-layering.md (owns, layers, sandboxd, related projects)
[6] https://github.com/kubernetes-sigs/agent-sandbox/tree/main/clients/python/agentic-sandbox-client (client README: four connectivity modes)
[7] https://github.com/kubernetes-sigs/agent-sandbox/tree/main/examples (example directories)
[8] https://github.com/kubernetes-sigs/agent-sandbox/blob/main/docs/python_sdk_reference.md (SandboxClient, `commands.run`, cleanup policies)
[9] https://github.com/google/gvisor (metadata: Apache-2.0; the GitHub URL redirects to gvisor/gvisor)
[10] https://gvisor.dev/docs/user_guide/containerd/quick_start/ (runsc handler, RuntimeClass, containerd 2.0 minimum)
[11] https://katacontainers.io/ (QEMU, Cloud-Hypervisor, Firecracker; containerd and CRI)
[12] https://github.com/kata-containers/kata-containers (metadata: Apache-2.0)
[13] https://github.com/firecracker-microvm/firecracker/blob/main/README.md (VMM, microVMs, Apache-2.0; integrated via Kata and Flintlock)
[14] https://github.com/e2b-dev/runtime (README: Firecracker microVMs, snapshot resume, Apache-2.0; repo name in API metadata is e2b-dev/runtime)
[15] https://github.com/e2b-dev/runtime/tree/main/embed (E2B Embed: Docker Compose, Terraform, Kubernetes `kubectl apply -k`)
[16] https://github.com/daytonaio/daytona (README: "no longer maintained", June 2026 move to private codebase; metadata archived: true)
[17] https://www.daytona.io/docs/en/guides/claude/claude-managed-agents (Daytona as self-hosted sandbox for Managed Agents; exec, persistence, 30-day deletion)
[18] https://github.com/coder/coder (metadata: AGPL-3.0; README: workspaces on EC2, Kubernetes, Docker; Coder Agents)
[19] https://coder.com/docs/ai-coder/agents (Coder Agents: loop in control plane, providers, chat in database)
[20] https://github.com/loft-sh/devpod (metadata: MPL-2.0; description)
[21] https://github.com/OpenHands/OpenHands (metadata: MIT)
[22] https://github.com/OpenHands/OpenHands (README: Option 2 and 3, Docker sandboxes, Agent Canvas)
[23] https://github.com/BerriAI/moyai (README and metadata: MIT; Helm chart; portable and Firecracker modes; MOYAI_PUBLIC_URL; Computer view)
[24] https://code.claude.com/docs/en/claude-code-on-the-web (cloud sessions; default Anthropic infra; plans; self-hosted environment routing)
[25] https://code.claude.com/docs/en/remote-control (Remote Control: local execution; claude.ai/code and mobile; plans)
[26] https://code.claude.com/docs/en/self-hosted-environments (public beta; Team and Enterprise; runners; outbound-only; what stays on your infra)
[27] https://code.claude.com/docs/en/agent-sdk/overview (Agent SDK: Python and TypeScript; runs Claude Code; API-key rule)
[28] https://platform.claude.com/docs/en/managed-agents/overview (Managed Agents: beta; environments; ZDR and HIPAA not eligible)
[29] https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes (self-hosted sandboxes: worker polls queue; tool I/O flows to Anthropic; memory_store only; Helm chart for Kubernetes)
[30] https://platform.claude.com/docs/en/managed-agents/self-hosted (self-hosted Managed Agents: server, PostgreSQL 16+, access via account team; license link)
[31] https://github.com/anthropics/claude-code-action (MIT per metadata; runs on the user's runner; providers)
[32] https://github.com/BloopAI/vibe-kanban (metadata: Apache-2.0; README notes sunsetting)
[33] https://www.vibekanban.com/blog/shutdown (dated 2026-04-10; 30-day remote window; community open source continues)
[34] https://github.com/winfunc/opcode (metadata: AGPL-3.0; 22,504 stars; pushed 2026-11-06; README)
[35] https://github.com/smtg-ai/claude-squad (README and metadata: AGPL-3.0; 9,006 stars; pushed 2026-11-13)
[36] https://github.com/siteboon/claudecodeui (metadata: AGPL-3.0; 15,086 stars; pushed 2026-12-18)
[37] https://github.com/andrewrothstein/sandbox-operator (metadata: MIT; 0 stars; pushed 2026-09-13)
[38] https://github.com/cullenmcdermott/sandbox (metadata: MIT; 0 stars; pushed 2026-12-19)
[39] Secondary only, not a primary source: https://www.marktechpost.com/2026/05/16/meet-litellm-agent-platform-a-kubernetes-based-self-hosted-infrastructure-layer-for-isolated-agent-sandboxes-and-persistent-session-management-in-production/ (not settled)
[40] https://github.com/kubernetes-sigs/agent-sandbox/blob/main/docs/configuration.md (controller configuration; router and Service behaviour)
[41] https://docs.e2b.dev/sandbox/internet-access (allowPublicTraffic is create-time only; linked public-URL page not fetched)

## Gaps (not settled)

- Coder Agents GA or beta status and whether its workspaces run on Kubernetes pods in production.
- E2B and Daytona public URL mechanics for a sandbox port.
- Managed Agents: how a self-hosted sandbox exposes an HTTP port to the owner's browser.
- Whether a single owner on a Pro or Max plan can use self-hosted environments (documented as Team and Enterprise only [26]).
- OpenHands on Kubernetes; devpod status after its last push in the API snapshot.
- Conductor, Crystal and LiteLLM Agent Platform: only secondary sources were found.

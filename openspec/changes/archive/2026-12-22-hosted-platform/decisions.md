# Decisions

The context tool printed this file from the log. Do not edit it: the next print writes it again.

## Least confident

### Where do the platform's files live in the repo?

> One platform/ folder at the root

**Doubt:** The plugin installs by cloning this repo, so every plugin user also gets platform/ in their plugin cache, and the tree check or agy validate may object to a Go module and Dockerfiles in the tree.

### Which side makes the link offer between a sandbox and the hub?

> The hub offers, the sandbox redeems

**Doubt:** Check 11 only tried the sandbox offering and the hub redeeming; a redeem from inside a userspace-mode sandbox through its outbound proxy is untried.

### How does the UI reach the hub Inbox?

> The plannotator CLI on loopback (inbox call, threads list, link --offer)

**Doubt:** The UI parses the CLI's output, which Plannotator changes often (about 12 releases in 5 days), so each pin bump may break the session list.

### How does tailscaled run inside a sandbox?

> Userspace mode, started after the golden snapshot, with TS_ASSUME_NETWORK_UP_FOR_TEST=1, its outbound proxy for plannotator via lowercase https_proxy, and DERP hosts on the egress allowlist

**Doubt:** TS_ASSUME_NETWORK_UP_FOR_TEST is named for tests and may change or vanish in a Tailscale release, so the pinned Tailscale cannot be bumped without rerunning check 11.

### When does the UI make the link offer of a new run?

> After CreateActor succeeds

**Doubt:** An offer is still open for up to 10 minutes when the link offer is made and the start request then fails; the actor stays for the owner's delete.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| How do several people use the platform? | One install per person | owner |
| What should the first change of this run deliver? | End-to-end tracer | owner |
| Where do you start a new run: the management UI or the Inbox? | The management UI | owner |
| Does the first change build its own management UI? | A small UI in the first change | agent |
| Keep the seven checks and guards the writers added beyond the spec? | Keep all seven | owner |
| S1 asked for a first run on a real Substrate cluster; how do we cover it? | A manual first run before merge | owner |
| Keep the four behaviours that round 1's security fixes and the build added beyond the spec, and write them into the spec? | Keep all four | owner |
| Keep the time limit on each step of a run's start, and write it into the spec? | Keep the limits | owner |
| How should the UI's retry of the start request work? | Retry, 409 counts as started | owner |
| Keep the delete's answers 404 (the run is gone) and 502 (Substrate refused), and write them into the spec? | Keep both | owner |
| Keep the retry of talosctl while new Talos nodes boot, and write it into the spec? | Keep it, write it in the spec | owner |
| Fix the README sentence that says an install needs only this repo and one config file? | Fix it | owner |
| Fix the design line that says every listener of a sandbox binds loopback? | Fix it | owner |
| The sandbox image writes a two-line shell wrapper for `hostname`; the repo's rule says scripts are Python. What should happen? | Make it a Python shim | owner |
| Each sandbox can reach only Tailscale, Let's Encrypt, the Anthropic API and GitHub. Keep that allow-list as it is? | Keep, write it down | owner |
| Keep the other two behaviours (owner-only file modes on the Talos files, kubeconfig and talosconfig; and the status words `running (starting)` and `running (no status)` on the page), and write them into the spec? | Keep both | owner |
| Five findings are rule readings that earlier passes judged the other way. Keep them, or fix them? | Keep them | owner |
| After this fix round, run the next verify pass on the fix commits only? | Scoped to the fix commits | owner |
| Fix the two spec sentences I wrote too narrowly in round 5? | Fix both | owner |
| Also make `cluster` create the kubeconfig and talosconfig owner-only from the start? | Fix it in this round | owner |
| Run the pass after this round scoped to the round's commits again? | Scoped again | owner |

### How do several people use the platform?

> One install per person

**Why:** 

**Not chosen:**

- One shared install: Needs a Plannotator per user, separate credentials per user, login and permissions between users: a much larger build

---

### What should the first change of this run deliver?

> End-to-end tracer

**Why:** 

**Not chosen:**

- Foundation first: The shared Inbox, the riskiest part, comes in a later change, so a bad surprise there comes late

---

### Where do you start a new run: the management UI or the Inbox?

> The management UI

**Why:** 

**Not chosen:**

- The Inbox, with a warm spare: A controller must always keep a spare sandbox linked, and no own UI comes in the first change

---

### Does the first change build its own management UI?

> A small UI in the first change

**Why:** The owner chose to start runs from the management UI. That question said the first change then builds a small UI (a start form with model and effort, a list of sessions with their threads, terminal links), so it replaces the earlier no-own-UI answer.

**Not chosen:**

- Plannotator and Remote Control first: Overlaps Plannotator

---

### Keep the seven checks and guards the writers added beyond the spec?

> Keep all seven

**Why:** 

**Not chosen:**

- Remove what the spec does not ask: Loses the secret guard on render, the rerun guard and a reachable API endpoint for Talos; SSH repos would still fail later, at the clone

---

### S1 asked for a first run on a real Substrate cluster; how do we cover it?

> A manual first run before merge

**Why:** 

**Not chosen:**

- Accept the stand-ins for now: The first proof on a real cluster comes after merge

---

### Keep the four behaviours that round 1's security fixes and the build added beyond the spec, and write them into the spec?

> Keep all four

**Why:** 

**Not chosen:**

- Remove what the spec does not ask: Removes the cross-site and terminal protections, which the security review found missing, and a rerun of apply would fail at the first object that exists

---

### Keep the time limit on each step of a run's start, and write it into the spec?

> Keep the limits

**Why:** 

**Not chosen:**

- Remove the limits: A hung step leaves the run in starting forever, with no error to read

---

### How should the UI's retry of the start request work?

> Retry, 409 counts as started

**Why:** 

**Not chosen:**

- One try, no retry: A start right after the sandbox is created often fails because its server is not up yet
- Keep as it is: Leaves the bug: a run that started can be shown as not started

---

### Keep the delete's answers 404 (the run is gone) and 502 (Substrate refused), and write them into the spec?

> Keep both

**Why:** 

**Not chosen:**

- Remove them: A failed delete would look like a success or a generic error

---

### Keep the retry of talosctl while new Talos nodes boot, and write it into the spec?

> Keep it, write it in the spec

**Why:** 

**Not chosen:**

- Keep it as is: The finding stays open in the record as kept, and goes to the debt log
- Remove the retry: `cluster` fails while the servers boot, and you run it again by hand

---

### Fix the README sentence that says an install needs only this repo and one config file?

> Fix it

**Why:** 

**Not chosen:**

- Keep it: A reader of the README misses the secrets file until the guide

---

### Fix the design line that says every listener of a sandbox binds loopback?

> Fix it

**Why:** 

**Not chosen:**

- Keep it: The design states a security property the code does not have

---

### The sandbox image writes a two-line shell wrapper for `hostname`; the repo's rule says scripts are Python. What should happen?

> Make it a Python shim

**Why:** 

**Not chosen:**

- Exempt in-image wrappers: The rule gets a second exemption
- Keep it as is: The finding stays open as kept and goes to the debt log

---

### Each sandbox can reach only Tailscale, Let's Encrypt, the Anthropic API and GitHub. Keep that allow-list as it is?

> Keep, write it down

**Why:** 

**Not chosen:**

- Add a host list to the config: A new config key, tests and docs: one more fix round and pass
- Allow all egress: Drops the sandboxing of the network

---

### Keep the other two behaviours (owner-only file modes on the Talos files, kubeconfig and talosconfig; and the status words `running (starting)` and `running (no status)` on the page), and write them into the spec?

> Keep both

**Why:** 

**Not chosen:**

- Remove both: The cluster keys become readable by other users of your machine, and the page hides a start in progress

---

### Five findings are rule readings that earlier passes judged the other way. Keep them, or fix them?

> Keep them

**Why:** 

**Not chosen:**

- Fix them: One more round and pass, which may find more of the same kind

---

### After this fix round, run the next verify pass on the fix commits only?

> Scoped to the fix commits

**Why:** 

**Not chosen:**

- Full, as the tool picks: Likely finds more old behaviour, and another round

---

### Fix the two spec sentences I wrote too narrowly in round 5?

> Fix both

**Why:** 

**Not chosen:**

- Keep both: The spec stays partly wrong; both go to the debt log

---

### Also make `cluster` create the kubeconfig and talosconfig owner-only from the start?

> Fix it in this round

**Why:** 

**Not chosen:**

- Debt log: The window stays until someone picks it up

---

### Run the pass after this round scoped to the round's commits again?

> Scoped again

**Why:** 

**Not chosen:**

- Full: About 25 minutes, and likely more old behaviour noticed for the first time

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| Only the owner reaches the hub Inbox, the sandbox Inboxes and the sessions | security | The Inbox holds every message and token of the runs and can start agents, so a wrong access check hands the owner's repos and subscription to anyone who reaches it. | agent |
| Secrets reach a sandbox | security | The Claude subscription token, the GitHub token and the Tailscale key are handled by the platform, and a leak gives away the owner's account, code or network. | agent |
| Run state survives suspend, resume and the end of a sandbox | lost-data | The run log, the Claude conversation and the working tree live in the sandbox, so a lost snapshot or volume loses the decisions and unpushed work of a run. | agent |
| The install configuration of the platform | public-contract | Every person who deploys their own install from this repo relies on the form of its configuration file, so a change of a key breaks their deploys. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the hub Inbox that you open run? | A hub pod in the cluster | owner |
| Which tool builds and manages the Hetzner cluster? | Talos | owner |
| Where should the Tailscale-in-sandbox check run? | A local kind cluster | owner |
| How does a sandbox get access to GitHub? | A fine-grained token as a secret | owner |
| How do you read and type into a session directly? | Web terminal over the tailnet | owner |
| What language is the management UI written in? | Go | owner |
| How do sandboxes join your tailnet? | A reusable auth key of yours | owner |
| How does a person get the sandbox image? | Published by this repo | owner |
| Where does the management UI run? | In the hub pod, beside the hub Inbox | agent |
| Where does each person's own install config and secrets live? | What if we make this into a k8s controller instead, which manages the UI, plannotator and other configs. Then we can make use of k8s secrets to store our secrets. | owner |
| How does the cluster get its workloads after Talos builds it? | An apply script | owner |
| Where are the sandbox snapshots stored? | Hetzner Object Storage | owner |
| Where do the secrets of an install live? | Kubernetes Secrets, created by the apply script from a local file kept out of git | agent |
| How do the Claude and GitHub tokens reach a sandbox? | Plain environment now | owner |
| What made you pick no controller yet? | It complicates things more than we need. I want to follow YAGNI and build only what is needed. And later we might build a controller | owner |
| What are the parts of the first change? | Six parts: cluster files and script; workload apply script; sandbox image and its release publish; sandbox start script; hub pod; management UI | agent |
| Test seam of the sandbox image | A container test of the built image with a fake token | agent |
| Test seam of the release publish of the image | The workflow builds the image on every pull request without pushing, and a lint of the workflow file | agent |
| Test seam of the cluster files: where do their tests go? | Validate the generated files | owner |
| Test seam of the sandbox start: where do its tests go? | Script tests with stand-ins | owner |
| Test seam of the management UI: where do its tests go? | HTTP tests with fake Substrate and Inbox | owner |
| Test seam of the hub pod | Proven through the cluster-files row (its manifests are validated) and the UI row (the UI in the pod) | agent |
| Gap check: who proves that only the owner reaches the Inboxes, the terminals and the UI? | New scenarios in three rows: the start script serves the terminal and the Inbox on loopback only, behind tailscale serve (script tests); the UI listens on loopback only (UI tests); the manifests expose no LoadBalancer, NodePort or Ingress for the hub (file validation) | agent |
| Gap check: who proves how secrets reach a sandbox? | New scenarios: the UI builds the sandbox request with the tokens from its Kubernetes Secrets and logs none of them (UI tests); no generated or committed file holds a secret value, and the apply script reads secrets only from the local untracked file (file validation) | agent |
| Gap check: who proves that run state survives suspend, resume and the end of a sandbox? | A UI scenario that a sandbox is deleted only on the owner's explicit delete; snapshot survival itself is not proven by a test of this change | agent |
| Gap check: who proves the form of the install configuration? | File validation: the example config of the repo passes the check, and a config with an unknown or missing key fails with its name | agent |
| Gap check: who proves that Plannotator is bound to one version and each sandbox is told apart in the hub? | The image test checks that plannotator and claude report the pinned versions; the start-script tests check that each sandbox sets its own hostname from the run | agent |
| Which architecture decisions should become decision records? | Hub Inbox as a pod in the cluster; Workloads by an apply script; Sandbox image published by this repo; Snapshots in Hetzner Object Storage | owner |
| Which new terms should go into the glossary? | Sandbox; Hub Inbox; Management UI | owner |
| How does tailscaled run inside a sandbox? | Userspace mode, started after the golden snapshot, with TS_ASSUME_NETWORK_UP_FOR_TEST=1, its outbound proxy for plannotator via lowercase https_proxy, and DERP hosts on the egress allowlist | agent |
| Should the platform be a Kubernetes controller with a Run resource? | No controller yet | owner |
| Should `install.py apply` install Substrate itself, as your earlier answer (an apply script for the workloads) asks? | apply installs Substrate | owner |
| May `install.py apply` need Go and git on your machine, to run Substrate's own installer? | Yes: Go and git | owner |
| ADR-007 says a rebuilt cluster can resume its runs. It cannot: Substrate keeps its run records in its own database inside the cluster. Fix the ADR? | Fix both sentences | owner |

### Where does the hub Inbox that you open run?

> A hub pod in the cluster

**Why:** 

**Not chosen:**

- Your laptop's Inbox: When the laptop is off, the hub is off. Starts and replies wait until it is back, which breaks working while you are away

---

### Which tool builds and manages the Hetzner cluster?

> Talos

**Why:** 

**Note:** i want the declarative nature of Talos Linux

**Not chosen:**

- hetzner-k3s: A one-maintainer project. The node OS is general-purpose Linux, which needs patching

---

### Where should the Tailscale-in-sandbox check run?

> A local kind cluster

**Why:** 

**Not chosen:**

- A small Hetzner cluster: Needs a Hetzner API token from you and costs a few euros. It waits for the cluster-tool answer

---

### How does a sandbox get access to GitHub?

> A fine-grained token as a secret

**Why:** 

**Not chosen:**

- Injected at the egress gateway: Untested with gh, which checks for a login inside the sandbox; more setup

---

### How do you read and type into a session directly?

> Web terminal over the tailnet

**Why:** 

**Not chosen:**

- Remote Control, sign-in copied: Your sign-in file is copied into every sandbox, and the risk of logouts on refresh is untested
- Plannotator only, for now: No direct view of a session until a later change

---

### What language is the management UI written in?

> Go

**Why:** 

**Not chosen:**

- Python: Needs grpcio and stubs generated from Substrate's API definition, with no official Python client, and a heavier image

---

### How do sandboxes join your tailnet?

> A reusable auth key of yours

**Why:** 

**Not chosen:**

- An OAuth client with tags: Sandboxes are tagged machines with no owner, so each sandbox's Plannotator needs a setting naming you; untested

---

### How does a person get the sandbox image?

> Published by this repo

**Why:** 

**Not chosen:**

- Built by each person: Every person builds and hosts their own image, and the versions they get can drift

---

### Where does the management UI run?

> In the hub pod, beside the hub Inbox

**Why:** The UI must read the hub's threads to match sessions to threads, and Plannotator serves those calls only on loopback (evidence/08); sharing the pod also shares the hub's tailnet identity, so tailscale serve limits the UI to the owner.

**Not chosen:**

- In its own pod: Plannotator answers agent calls only from loopback, so a separate pod cannot list the hub's threads

---

### Where does each person's own install config and secrets live?

> What if we make this into a k8s controller instead, which manages the UI, plannotator and other configs. Then we can make use of k8s secrets to store our secrets.

**Why:** 

**Note:** This is a tangent on the plan but i am willing to do that if we can piggyback on k8s more

**Not chosen:**

- A private config repo of their own: One more repo per person, plus an age key to keep safe
- A local folder, secrets by hand: Not reproducible: a rebuilt cluster needs every secret typed again, and nothing records what the install holds

---

### How does the cluster get its workloads after Talos builds it?

> An apply script

**Why:** 

**Note:** Keep it simple for now, while we build and itterate

**Not chosen:**

- GitOps with Flux: One more system in the cluster to learn and to keep running

---

### Where are the sandbox snapshots stored?

> Hetzner Object Storage

**Why:** 

**Not chosen:**

- An S3 store inside the cluster: Snapshots live and die with that volume and the cluster; one more stateful service to run and back up

---

### Where do the secrets of an install live?

> Kubernetes Secrets, created by the apply script from a local file kept out of git

**Why:** The owner asked to store secrets as Kubernetes Secrets and chose an apply script to keep things simple; the apply script reads a local file that never enters this public repo.

**Not chosen:**

- SOPS-encrypted files in a private config repo: The owner asked to lean on Kubernetes Secrets and to keep it simple

---

### How do the Claude and GitHub tokens reach a sandbox?

> Plain environment now

**Why:** 

**Not chosen:**

- Injected at the gateway: Untested: whether Claude Code and gh accept a placeholder token and the swap works on every call needs another check before the plan

---

### What made you pick no controller yet?

> It complicates things more than we need. I want to follow YAGNI and build only what is needed. And later we might build a controller

**Why:** 

---

### What are the parts of the first change?

> Six parts: cluster files and script; workload apply script; sandbox image and its release publish; sandbox start script; hub pod; management UI

**Why:** They follow the owner's answers: Talos with an apply script, a published image, per-sandbox Inbox linked over Tailscale to a hub pod, runs started from a Go UI that calls Substrate directly, tokens as plain env, snapshots in Hetzner Object Storage.

**Not chosen:**

- Fewer parts with a controller: The owner chose no controller (YAGNI)

---

### Test seam of the sandbox image

> A container test of the built image with a fake token

**Why:** Container check 14 proved this seam: build, presets, seeded plugins, PyYAML import and no startup prompt are all visible with a fake token in under a minute; the real-token run stays a manual step.

**Not chosen:**

- Only inside a full cluster test: Slow, and needs Substrate

---

### Test seam of the release publish of the image

> The workflow builds the image on every pull request without pushing, and a lint of the workflow file

**Why:** It catches a broken Dockerfile or workflow before a release; the push itself is release-please's tag event and needs no test of its own.

**Not chosen:**

- Test only on a real release: A broken publish shows only at release time

---

### Test seam of the cluster files: where do their tests go?

> Validate the generated files

**Why:** 

**Not chosen:**

- A real Hetzner smoke test: Misses nothing at build time, but it needs a Hetzner token in CI, costs money and takes about 20 minutes per run

---

### Test seam of the sandbox start: where do its tests go?

> Script tests with stand-ins

**Why:** 

**Not chosen:**

- A kind cluster with Substrate: Needs your Tailscale key and Claude token in the test, takes about 15 minutes, and cannot run in CI without your secrets

---

### Test seam of the management UI: where do its tests go?

> HTTP tests with fake Substrate and Inbox

**Why:** 

**Not chosen:**

- Tests on a kind cluster with Substrate: Slow, and needs the secrets above for anything past creating the sandbox

---

### Test seam of the hub pod

> Proven through the cluster-files row (its manifests are validated) and the UI row (the UI in the pod)

**Why:** The hub pod is manifests plus the pinned Plannotator and the UI, so it is a part inside other parts and has no seam of its own.

**Not chosen:**

- A seam of its own: The hub pod holds no code of its own beyond its manifests and the pinned Plannotator

---

### Gap check: who proves that only the owner reaches the Inboxes, the terminals and the UI?

> New scenarios in three rows: the start script serves the terminal and the Inbox on loopback only, behind tailscale serve (script tests); the UI listens on loopback only (UI tests); the manifests expose no LoadBalancer, NodePort or Ingress for the hub (file validation)

**Why:** Tailscale's owner check is outside the repo, but each thing the platform opens must reach the tailnet only through tailscale serve, and each row can see that.

**Not chosen:**

- Not proven by a test: Leaves the security mark unguarded

---

### Gap check: who proves how secrets reach a sandbox?

> New scenarios: the UI builds the sandbox request with the tokens from its Kubernetes Secrets and logs none of them (UI tests); no generated or committed file holds a secret value, and the apply script reads secrets only from the local untracked file (file validation)

**Why:** Those are the two places where the platform handles a secret; the storage of tokens inside Substrate and its snapshots is the owner's accepted trade-off.

**Not chosen:**

- Not proven by a test: Leaves the security mark unguarded

---

### Gap check: who proves that run state survives suspend, resume and the end of a sandbox?

> A UI scenario that a sandbox is deleted only on the owner's explicit delete; snapshot survival itself is not proven by a test of this change

**Why:** The first change has no automatic suspend; Substrate's restore and Hetzner's storage were proven by checks 11 and 15, and the one thing this change can lose is a sandbox deleted by mistake.

**Not chosen:**

- A kind and Hetzner end-to-end test: Needs the owner's secrets and a real bucket in every run

---

### Gap check: who proves the form of the install configuration?

> File validation: the example config of the repo passes the check, and a config with an unknown or missing key fails with its name

**Why:** The install config is the public contract that every person's install relies on.

**Not chosen:**

- Not proven by a test: A key change would break installs silently

---

### Gap check: who proves that Plannotator is bound to one version and each sandbox is told apart in the hub?

> The image test checks that plannotator and claude report the pinned versions; the start-script tests check that each sandbox sets its own hostname from the run

**Why:** Binding Plannotator to one version was the owner's first want, and check 11 found every sandbox Inbox named actor.

**Not chosen:**

- Not proven by a test: The binding the owner asked for would drift unseen

---

### Which architecture decisions should become decision records?

> Hub Inbox as a pod in the cluster; Workloads by an apply script; Sandbox image published by this repo; Snapshots in Hetzner Object Storage

**Note:** The owner gave no note.

**Not picked:**

- Talos Linux for the cluster
- No controller yet
- Tokens as plain sandbox environment
- Fine-grained GitHub token per install
- Sandboxes join the tailnet with your reusable key
- Web terminal over the tailnet
- Go for the management UI
- Tailscale check on local kind
- The three test seams

---

### Which new terms should go into the glossary?

> Sandbox; Hub Inbox; Management UI

**Note:** The owner gave no note.

**Not picked:**

- Install

---

### How does tailscaled run inside a sandbox?

> Userspace mode, started after the golden snapshot, with TS_ASSUME_NETWORK_UP_FOR_TEST=1, its outbound proxy for plannotator via lowercase https_proxy, and DERP hosts on the egress allowlist

**Why:** The runnable check proved join, serve, link and suspend recovery with exactly these settings (evidence/11); no other setup worked under gVisor's link-local network.

---

### Should the platform be a Kubernetes controller with a Run resource?

> No controller yet

**Why:** It complicates things more than needed now; build only what is needed (YAGNI), and a controller may come later.

**Not chosen:**

- A Run resource with a controller: A new resource type is a public contract with its own versioning; the controller adds code to the first change
- Run and hub resources: A larger first change that overlaps the apply script you chose to keep things simple

---

### Should `install.py apply` install Substrate itself, as your earlier answer (an apply script for the workloads) asks?

> apply installs Substrate

**Why:** 

**Not chosen:**

- Substrate stays a manual step: Your earlier answer and ADR-005 change: the spec, the design and the ADR then name Substrate as a prerequisite you install by hand

---

### May `install.py apply` need Go and git on your machine, to run Substrate's own installer?

> Yes: Go and git

**Why:** 

**Not chosen:**

- No: kubectl only: Fragile: every Substrate release can change those steps, and we would own a copy of its installer
- Keep Substrate manual after all: Goes back on your answer of today; the spec, the ADR and the design must name Substrate as a manual prerequisite

---

### ADR-007 says a rebuilt cluster can resume its runs. It cannot: Substrate keeps its run records in its own database inside the cluster. Fix the ADR?

> Fix both sentences

**Why:** 

**Not chosen:**

- Add an outside database now: New design work, a database to run and pay for; well beyond this change

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| How does a new sandbox get its run's settings and tokens? | The UI posts them to the sandbox | owner |
| Which Go client does the management UI use to call Substrate? | Substrate's own Go package | owner |
| Which web terminal runs in each sandbox? | ttyd | owner |
| Which language for the install command and the sandbox start server? | Python | owner |
| Does the hub pod run the sandbox image? | A small hub image of its own | agent |
| How do the Go tests of the UI run? | go test, called by a maintainer test file and a setup-go step in CI | agent |
| How are sandboxes and their hosts named? | i2c-<run name> for the actor and the tailnet host | agent |
| Where do the platform's files live in the repo? | One platform/ folder at the root | agent |
| Which side makes the link offer between a sandbox and the hub? | The hub offers, the sandbox redeems | agent |
| How does the UI reach the hub Inbox? | The plannotator CLI on loopback (inbox call, threads list, link --offer) | agent |
| Keep Python for scripts as a rule of the repo? | As a rule of the repo | owner |
| Which new terms should go into the glossary? | Start server | owner |
| When does the UI make the link offer of a new run? | After CreateActor succeeds | agent |

### How does a new sandbox get its run's settings and tokens?

> The UI posts them to the sandbox

**Why:** 

**Not chosen:**

- One template per run: The UI writes a template per run with your tokens in it as plain values that Substrate's API can read back, and every run boots cold

---

### Which Go client does the management UI use to call Substrate?

> Substrate's own Go package

**Why:** 

**Not chosen:**

- Own stubs from the proto file: A code generator in the build and about 17,000 generated lines to keep in step by hand
- Own code with no gRPC library: gRPC over HTTP/2 with protobuf encoding written by hand, roughly 1,500 lines, for four calls

---

### Which web terminal runs in each sandbox?

> ttyd

**Why:** 

**Not chosen:**

- GoTTY (sorenisanerd fork): A fork of an abandoned project, about 2,600 stars
- Own terminal server: A pty and WebSocket server plus a browser terminal, roughly 400 lines and a vendored xterm.js

---

### Which language for the install command and the sandbox start server?

> Python

**Why:** 

**Not chosen:**

- Bash: A new test tool (bats) and a shell lint, and an HTTP start server is awkward in Bash

---

### Does the hub pod run the sandbox image?

> A small hub image of its own

**Why:** The hub needs only the pinned Plannotator, Tailscale and the UI binary; the same release workflow builds both images with the same pins.

**Not chosen:**

- The sandbox image: Ships Claude Code, OpenSpec and the plugin into a pod that never runs them

---

### How do the Go tests of the UI run?

> go test, called by a maintainer test file and a setup-go step in CI

**Why:** python3 maintainer/run_tests.py stays the one test command; like check d, the file skips without go locally and fails without it when CI is set.

**Not chosen:**

- A separate CI job only: The repo's one test command would then miss the UI tests

---

### How are sandboxes and their hosts named?

> i2c-<run name> for the actor and the tailnet host

**Why:** Check 11 found every sandbox Inbox named actor; one name from the run tells them apart in the hub, the tailnet and Substrate.

**Not chosen:**

- A random id: A random id cannot be matched to a thread by eye in the hub or in the tailnet list

---

### Where do the platform's files live in the repo?

> One platform/ folder at the root

**Why:** One folder keeps the platform apart from the plugin's skills and maintainer tools; its Python tests stay in maintainer/ so run_tests.py finds them.

**Not chosen:**

- Spread over deploy/, images/ and ui/ at the root: Three new top-level folders beside the plugin's own, harder to tell apart from the plugin

---

### Which side makes the link offer between a sandbox and the hub?

> The hub offers, the sandbox redeems

**Why:** The UI makes the offer before it calls the sandbox and sends it in the start request, so one call carries everything; check 11 showed the link works both ways.

**Not chosen:**

- The sandbox offers, the hub redeems: The UI would have to wait for the sandbox to join the tailnet and read its offer back before it can redeem

---

### How does the UI reach the hub Inbox?

> The plannotator CLI on loopback (inbox call, threads list, link --offer)

**Why:** context-send already relies on the CLI; the routes are local-only either way, and the UI shares the hub pod's loopback.

**Not chosen:**

- Plannotator's HTTP agent routes directly: Undocumented routes that change between releases; the CLI is the contract the plugin already uses

---

### Keep Python for scripts as a rule of the repo?

> As a rule of the repo

**Why:** 

**Not chosen:**

- For this change only: A later change may bring a Bash script and a second test tool

---

### Which new terms should go into the glossary?

> Start server

**Note:** The owner gave no note.

---

### When does the UI make the link offer of a new run?

> After CreateActor succeeds

**Why:** Plannotator 0.29.49 has no call that withdraws an offer (an offer lapses after 10 minutes), so only an offer made after Substrate accepts the actor leaves no open offer on a refusal, as the spec asks.

**Not chosen:**

- Before CreateActor, withdrawn on a refusal

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | S1 Start one run from the management UI (tracer; Seam: Cluster files; Sandbox image; Sandbox start; Management UI; depends on none): a run started in the UI gets its sandbox named i2c-<run> and its thread in the hub Inbox; the UI and Inboxes listen on loopback behind tailscale serve; the hub has no LoadBalancer, NodePort or Ingress; tokens reach the sandbox only in the start request and are never logged; the example config passes the check; the image reports the pinned Plannotator and Claude Code versions. S2 Build the cluster on Hetzner (Cluster files; S1): install.py cluster builds Talos on Hetzner; Substrate keeps snapshots in Hetzner Object Storage. S3 Web terminal (Sandbox image; Sandbox start; Management UI; S1): ttyd on claude agents behind tailscale serve; the UI lists each sandbox with its thread and terminal links. S4 Model and effort (Management UI; Sandbox start; S1). S5 Delete only on the typed name (Management UI; S1). S6 Guard the install files (Cluster files; S1): unknown or missing key fails with its name; apply refuses a secrets file inside a git checkout; no generated file holds a secret. S7 Publish the images with each release (Release publish; S1): pull requests build both images without push; a release pushes them tagged with the plugin version. S8 Start failures show in the UI (Management UI; Sandbox start; S1, S5): a failed start shows its step and error with a delete button; a taken name or a Substrate refusal leaves nothing behind. | agent |
| What must the docs learn from the change? | New: platform/README.md, the install guide (config, secrets file, cluster, apply, first run); README.md, a section that points to it. Changed: README.md dependencies (search: Dependencies, plannotator). Retired: none. Removed: none. | agent |
| What of the evidence goes into the public change folder? | Each note and the own files of each check, scrubbed of the tailnet name, tailnet addresses and local paths; downloads, logs, login links and the kubeconfig stay in the run folder | agent |
| Do the Go tests of the UI count as test files of the repo? | Add platform/**/*_test.go to repo.commands.test_files | agent |

### How is the change cut into slices?

> S1 Start one run from the management UI (tracer; Seam: Cluster files; Sandbox image; Sandbox start; Management UI; depends on none): a run started in the UI gets its sandbox named i2c-<run> and its thread in the hub Inbox; the UI and Inboxes listen on loopback behind tailscale serve; the hub has no LoadBalancer, NodePort or Ingress; tokens reach the sandbox only in the start request and are never logged; the example config passes the check; the image reports the pinned Plannotator and Claude Code versions. S2 Build the cluster on Hetzner (Cluster files; S1): install.py cluster builds Talos on Hetzner; Substrate keeps snapshots in Hetzner Object Storage. S3 Web terminal (Sandbox image; Sandbox start; Management UI; S1): ttyd on claude agents behind tailscale serve; the UI lists each sandbox with its thread and terminal links. S4 Model and effort (Management UI; Sandbox start; S1). S5 Delete only on the typed name (Management UI; S1). S6 Guard the install files (Cluster files; S1): unknown or missing key fails with its name; apply refuses a secrets file inside a git checkout; no generated file holds a secret. S7 Publish the images with each release (Release publish; S1): pull requests build both images without push; a release pushes them tagged with the plugin version. S8 Start failures show in the UI (Management UI; Sandbox start; S1, S5): a failed start shows its step and error with a delete button; a taken name or a Substrate refusal leaves nothing behind.

**Why:** S1 crosses every layer (install files, both images, the start server, the UI, Substrate and the hub Inbox) with the least behaviour, on any Substrate cluster such as local kind; Hetzner, the terminal, settings, delete, guards, publishing and failure display each add one capability after it.

**Not chosen:**

- Foundation first: cluster and images in S1, the UI later: S1 would not cross the UI, the start server and the Inbox link, so the hardest seams would be met last

---

### What must the docs learn from the change?

> New: platform/README.md, the install guide (config, secrets file, cluster, apply, first run); README.md, a section that points to it. Changed: README.md dependencies (search: Dependencies, plannotator). Retired: none. Removed: none.

**Why:** The platform is new and public: a person who deploys it reads one guide; the plugin's own docs change only where they list what idea-to-code needs.

---

### What of the evidence goes into the public change folder?

> Each note and the own files of each check, scrubbed of the tailnet name, tailnet addresses and local paths; downloads, logs, login links and the kubeconfig stay in the run folder

**Why:** The repo is public and the plugin installs by cloning it; each check's README names how to fetch its downloads again, so the checks stay reproducible.

**Not chosen:**

- Every file of each evidence folder: About 790 MB of downloaded binaries and source in a public repo, and logs and links that name the owner's tailnet and machine

---

### Do the Go tests of the UI count as test files of the repo?

> Add platform/**/*_test.go to repo.commands.test_files

**Why:** The test lock and the tests commit cover only files that match a pattern; the Go tests of the management UI are tests of the change like the Python ones.

**Not chosen:**

- Keep only maintainer/test_*.py: The Go tests would fall outside the tests commit and the test lock, so a code writer could change them unseen

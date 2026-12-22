## Why

idea-to-code runs on one machine today: one home folder, one Plannotator Inbox on loopback, and every Claude Code session beside it. A run stops when the laptop sleeps, and runs share one machine with no isolation between them. The owner wants runs that go on while they are away, each run sandboxed from day one, one Inbox to read and answer every run from any device, and a way to read and type into a session directly. Anyone who works the same way should be able to deploy the same thing for themselves.

## What Changes

- A hosted platform in a new `platform/` folder of this repo: one person's install on a Kubernetes cluster, with one sandbox per run on agent-substrate/substrate (gVisor class), a hub Inbox, and a management UI.
- `platform/install.py`: checks an install config, renders every generated file, builds a Talos cluster on Hetzner Cloud, and applies the workloads (Hetzner's cloud controller and storage driver, Substrate v1.1.0, installed from its own installer and never through a chart, with snapshots in Hetzner Object Storage, the hub pod) with the install's Kubernetes Secrets.
- A sandbox image with pinned Claude Code, the idea-to-code plugin, Plannotator, OpenSpec, git, gh, Tailscale and ttyd, and a start server inside it that joins the owner's tailnet, opens the sandbox's Inbox, links it to the hub, clones the repo and starts `claude --bg` on the idea.
- A hub image with the pinned Plannotator, Tailscale and the management UI, a Go program that starts runs in new sandboxes, lists them with their threads and terminal links, and deletes a sandbox only on the owner's typed confirmation.
- Everything the platform opens is reached only over the owner's tailnet through `tailscale serve`; nothing is exposed by a public Service.
- The release workflow publishes both images to GitHub's container registry with the plugin's version; CI builds them on every pull request without pushing, and runs the Go tests of the UI.

Out of scope: a Kubernetes controller or a Run resource (no controller yet), automatic suspend and resume of idle runs, starting runs from the Inbox, Claude Code Remote Control, one install shared by several people, claudemanager or any rotation of subscriptions, GitOps, the microVM sandbox class, and cold-boot recovery of a sandbox.

## User stories

- As an owner, I want to start a run from a web page on my tailnet, so that it goes on while my laptop is off.
- As an owner, I want each run in its own sandbox, so that one run cannot touch another.
- As an owner, I want one Inbox that shows the threads of every run, so that I answer all of them in one place, also from my phone.
- As an owner, I want a terminal on a run's session in the browser, so that I can read and type into it directly when the Inbox is not enough.
- As an owner, I want to choose the model and the effort of a run when I start it, so that each run gets what it needs.
- As a person who works the same way, I want to deploy my own install from this repo with one config file, so that I run the platform with my own subscription and tokens.

## Capabilities

### New Capabilities

- `hosted-platform`: one person's install of idea-to-code on Kubernetes: the install command and its config, the sandbox and hub images, the start server, the management UI, and how runs, tokens and access are handled.

### Modified Capabilities

- `plugin-release`: CI also builds the two images without pushing, with the Go toolchain for the UI tests; the release also publishes the images.

## Impact

- New folder `platform/`; new test files `maintainer/test_platform_*.py`; changes to `.github/workflows/ci.yml` and `.github/workflows/release.yml`.
- New public artifacts: `ghcr.io/emil-jacero/idea-to-code-sandbox` and `ghcr.io/emil-jacero/idea-to-code-hub`.
- New Go module with three libraries (Substrate's API package, grpc, protobuf); new pinned binaries in the images and in CI (talosctl).
- The plugin's cache now holds `platform/` too, because the plugin installs from this repo.
- New docs: `platform/README.md`, and a pointer to it in `README.md`.

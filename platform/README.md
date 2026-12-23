# The hosted platform

This folder runs idea-to-code hosted on Kubernetes, as one person's install. Each run gets its
own sandbox on [Substrate](https://github.com/agent-substrate/substrate) (gVisor class). A hub
Inbox shows the threads of every run, and a management UI starts runs and lists them with a
thread link and a terminal link. The plugin itself does not change: each sandbox runs the
unmodified plugin with its own Inbox, and Plannotator's linked machines join every sandbox Inbox
to the hub.

An install is one cluster on Hetzner Cloud (Talos), one config file and one secrets file. The
platform uses your own Claude subscription and your own tokens; it is for one person, not for a
shared install.

```text
 you (laptop or phone, on your tailnet)
    |  tailscale serve only
    v
 hub pod: management UI (loopback) + hub Inbox
    |  Substrate's Control API and router          ^ linked Inboxes
    v                                              |
 Substrate (gVisor): one sandbox per run, i2c-<run>
    snapshots go to Hetzner Object Storage
```

What is here: `install.py` (checks the config, renders the generated files, builds the cluster,
applies the workloads), `config.example.yaml`, `sandbox/` (the sandbox image and its start
server), `hub/` (the hub image) and `ui/` (the management UI, a Go program).

## What you need

- A Hetzner Cloud project with an API token, and a Hetzner Object Storage bucket with an access
  key and a secret key. Make the bucket beforehand: nothing creates it.
- A Hetzner snapshot of the Talos v1.14.8 image for hcloud. Make it by Talos's own guide:
  <https://docs.siderolabs.com/talos/v1.14/platform-specific-installations/cloud-platforms/hetzner>.
  Its ID is the config key `hetzner.talos_image`.
- A tailnet (Tailscale), with a reusable auth key. The hub and every sandbox join it.
- A Claude subscription, and its one-year token from `claude setup-token`.
- A GitHub token that can clone the repos your runs use.
- On your machine: `python3` with PyYAML, `hcloud`, `talosctl`, `helm`, `kubectl`, `git` and
  `go`, and the `kubectl ate` plugin that comes with Substrate. `apply` uses `git` and `go` to
  install Substrate from its own installer (section 5).
- The two images of a release of this repo, `ghcr.io/emil-jacero/idea-to-code-sandbox` and
  `ghcr.io/emil-jacero/idea-to-code-hub`, each tagged with the plugin's version. Substrate runs
  an image only by its digest, so the config pins each image by digest. The release passes its
  version into the sandbox image as the plugin version, so a sandbox of that image installs the
  plugin of the same release.

## 1. The config

Copy `config.example.yaml` to a place of your own and set each key. It holds no secret.

| Key | What it is |
| --- | --- |
| `name` | The name of the install; also the Kubernetes namespace of the hub pod, and the label of the Hetzner servers |
| `tailnet` | The name of your tailnet |
| `atespace` | The Substrate atespace that holds the sandboxes; also the namespace of the worker pool |
| `images.sandbox`, `images.hub` | The two images, pinned by digest (`name@sha256:...`) |
| `worker_replicas` | How many warm worker pods Substrate keeps |
| `hetzner.location`, `server_type`, `control_planes`, `workers` | Where the servers go, and how many |
| `hetzner.talos_image` | The ID of the Hetzner snapshot of the Talos image; every server boots from it |
| `storage.endpoint`, `region`, `bucket` | Hetzner Object Storage, where Substrate keeps the snapshots |

Then check it. One line names each fault with its key:

```bash
python3 platform/install.py check --config <your config>
```

Exit codes of every subcommand: 0 done; 1 the config or the secrets file is wrong, or a file that
must stay private is inside a git checkout; `cluster` also exits 1 when `HCLOUD_TOKEN` is unset
or when `kubeconfig` or `talosconfig` already stands beside the config; 2 a wrong call; 3 an
outside tool (hcloud, talosctl, helm, kubectl, git or go) failed, named with its last lines of
output.

## 2. The secrets file

A YAML file with six keys, kept outside any git checkout. `apply` refuses a secrets file inside
one, and exits 1.

| Key | What it is |
| --- | --- |
| `claude_token` | The one-year Claude token from `claude setup-token` |
| `github_token` | The GitHub token the sandboxes clone with |
| `tailscale_key` | The reusable Tailscale auth key |
| `hcloud_token` | The Hetzner Cloud API token, for the cloud controller and the storage driver |
| `s3_access_key`, `s3_secret_key` | The key pair of the Object Storage bucket |

The tokens reach the cluster only as Kubernetes Secrets, and a sandbox only in its start request.
No generated file, no template and no log line holds one.

## 3. Render the files (optional)

```bash
python3 platform/install.py render --config <your config> --out <a folder outside git>
```

`render` writes every generated file with no network call: the Talos machine configs, the Helm
values, the Substrate settings for the bucket, the hub manifests, the worker pool, the actor
template and the egress policy. The Talos configs hold the cluster's own secrets (its CA keys),
so the `--out` folder must be outside any git checkout. `render` refuses one inside, and exits 1.
Use it to read what `cluster` and `apply` will send.

## 4. Build the cluster

```bash
HCLOUD_TOKEN=<the Hetzner token> python3 platform/install.py cluster --config <your config>
```

`cluster` reads the Hetzner token from the environment variable `HCLOUD_TOKEN`. It makes a load
balancer for the Kubernetes API, creates the control planes and workers from the Talos image,
bootstraps Talos, and writes `kubeconfig` and `talosconfig` beside the config. Both are secrets:
keep them private. If either file is already there, `cluster` stops and overwrites nothing. A new node
needs time to start: `cluster` waits for it, trying `talosctl bootstrap` and `talosctl kubeconfig`
again, up to 60 tries 10 seconds apart, while the connection is refused, times out, is unreachable,
reset or closed early, or the service is not yet available. Each try can itself take up to
talosctl's own timeout, so the wait can run longer than 10 minutes.

**A failed `cluster` run leaves what it made.** The load balancer and the servers stay in your
Hetzner project, and cost money. `install.py` gives all of them the label `cluster=<name>`
(`name` is the key of your config); the load balancer is called `<name>-api` and the servers
`<name>-cp-1`, `<name>-w-1` and so on. Find them and remove them before you run `cluster` again:

```bash
hcloud server list --selector cluster=<name>
hcloud load-balancer list --selector cluster=<name>
hcloud server delete <each server>
hcloud load-balancer delete <name>-api
```

## 5. Substrate

Substrate v1.1.0 has no Helm chart. `apply` installs it for you, with Substrate's own installer:
it fetches a shallow `git` checkout of the tag v1.1.0 and runs Substrate's `ate-setup` with `go`
(see its install guide:
<https://github.com/agent-substrate/substrate/blob/main/docs/guides/operator-install.md>). So
`git` and `go` must be on your machine, and the cluster needs Kubernetes 1.36 or later. Only the
gVisor class is installed.

`apply` also puts the S3 snapshot settings (the backend, the endpoint, the region, path-style
addressing, and the key pair as a reference to the Secret `i2c-s3` in `ate-system`) on the
`objectstore-plugin` sidecars of Substrate's `atelet` and `ate-api-server`. The bucket does not go
on the sidecars: it reaches Substrate as the `--snapshot-location` of `ate-setup`. Nothing is done
by hand. `install.py render` writes the same settings in `substrate/storage-values.yaml` of the out
folder, so you can read them first.

## 6. Apply the workloads

```bash
python3 platform/install.py apply --config <your config> --secrets <your secrets file>
```

`apply` renders the files, then creates the Kubernetes Secrets (the tokens go to `kubectl` on its
standard input, so no file holds one), installs Hetzner's cloud controller and storage driver with
Helm, and applies the namespaces, the Substrate worker pool, the atespace, the sandbox actor
template and the hub pod. It uses the `kubeconfig` that `cluster` wrote beside the config, else
your own `KUBECONFIG`.

A second run is safe, but it does not update everything. It applies again the Secrets, the Helm
releases, the namespaces, the worker pool and the hub pod, and changes what differs. It skips the
atespace and the sandbox actor template when they exist (`kubectl ate create` finds them there),
so a changed `images.sandbox` digest does not reach the template that is already there. To run a
new sandbox image, the actor template must be recreated: remove the old one with `kubectl ate`
(see its help for the delete command), then run `apply` again. A sandbox that was made from the
old template keeps the old image.

## 7. The first run

The hub joins your tailnet as `i2c-hub`:

- The management UI is at `https://i2c-hub.<your tailnet>:8443/`.
- The hub Inbox is at `https://i2c-hub.<your tailnet>:3939/`.

On the UI page, fill the start form: a name, the repo, the idea, the model and the effort. A
sandbox reaches only Tailscale, Let's Encrypt, the Anthropic API and GitHub: a run clones only from
GitHub, and installs no package from npm, PyPI or another registry. The UI
creates the sandbox `i2c-<name>`, asks the hub Inbox for a link offer, and sends the start request
with the offer as `hub_offer`. A new sandbox may not answer at once, so the UI sends the start
request again, up to 10 times, 2 seconds apart; a 409 on a later try counts as started. The
sandbox then runs its steps in this order: it sets its hostname, joins the tailnet as
`i2c-<name>`, opens its Inbox, redeems the link offer (step `link`, which links its Inbox to the
hub), clones the repo, opens a web terminal and starts `claude --bg` on the idea. Each step has a
time limit: 3 minutes for the tailnet join, 2 minutes for each other step. The run's thread shows
in the hub Inbox. The page lists each run with its state (`running`, `suspended`, or `failed` with
the step and its error), a thread link and a terminal link. A failed `link` step is a fault of
the sandbox's own step, not of the UI.

A run is deleted only by typing its name in the delete form; any other text is refused. A delete answers 404 for a sandbox that is gone and 502 with Substrate's error when Substrate refuses it.

## What reaches the tailnet

Everything a person reaches is reached only over your tailnet, through `tailscale serve`. Each
listener of that kind (the UI, the hub Inbox, each sandbox's Inbox and web terminal) binds
loopback. One more listener is not on the tailnet: each sandbox's start server, on port 80, which
Substrate's router reaches inside the cluster to send the start request.  The UI refuses a cross-site post with 403 and a repo that does not start
with `https://`, before it makes any sandbox, and the web terminal checks the origin of its
WebSocket. The hub
pod has no Service, no Ingress and no host port, and nothing uses Tailscale funnel, so nothing is
on the public internet. A sandbox's outbound traffic is limited by its egress policy to the hosts
Tailscale, Claude Code and git over HTTPS need (`install.py render` writes it as
`egress-policy.json`).

## What the repo does not test

The repo's tests use stand-ins for Hetzner, Talos, Helm, Substrate, Tailscale, Plannotator, GitHub
and the Claude service. These need a manual first run on your own cluster:

- A real Substrate cluster: Substrate's real answers and timings, and a sandbox that suspends and
  resumes.
- The hostname under gVisor: that a sandbox takes the hostname `i2c-<name>`.
- The egress host list: that the hosts in the egress policy are all that a run needs. A run that
  fails to reach a host shows as a failed step.
- The real token and the real Claude service.

## Known limits

A sandbox that restarts from a cold boot leaves its run stopped, and a `claude --bg` session that
waits unattached for an hour may be stopped by its supervisor. A reply through the Inbox resumes
the conversation. There is no automatic suspend and resume, and no way to start a run from the
Inbox.

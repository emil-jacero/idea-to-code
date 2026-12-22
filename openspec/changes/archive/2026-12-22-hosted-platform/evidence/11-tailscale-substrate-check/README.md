# Tailscale and Plannotator linked machines in a Substrate gVisor actor

## Hypothesis

Tailscale in userspace-networking mode runs inside an agent-substrate gVisor actor behind its default-deny egress, two Plannotator Inboxes in two actors link over the tailnet, and after a suspend and resume of one actor tailscaled and the link recover by themselves.

## Setup

Downloaded (all under `vendor/`):
- `vendor/substrate/`: github.com/agent-substrate/substrate at tag v1.1.0 (hack/create-kind-cluster.sh, ate-setup, kubectl-ate source, docs). Built `ate-setup` and `kubectl-ate` from it into `bin/`. Install used the prebuilt images ghcr.io/agent-substrate/substrate/*:v1.1.0, gVisor class only.
- `vendor/plannotator-0.29.49/`: release asset `plannotator-linux-x64` of backnotprop/plannotator v0.29.49 (sha256 matched the published .sha256), plus `vendor/plannotator-info/` (install.sh, DERP map, inbox-machines.md and inbox-foundation.md at v0.29.49).
- Tailscale 1.106.6 static build (pkgs.tailscale.com), fetched during the image build.

Own files (`check/`): env.sh, create-cluster.sh (3 nodes: 1 control plane + 2 workers, own variant of the vendor script), install-substrate.sh, pool.yaml, template.yaml, egress-policy.yaml, provision.sh, x.sh (runs a command in an actor), image/ (Dockerfile, cmdserver.py = throwaway command server, entry.sh, ts-start.sh). Logs: cluster-create.log, install.log, image-build*.log, resume-poll.txt, suspend-before.txt, tailscaled-*-tail.log. LOGIN.md holds the phase 1 URLs.

Side effects outside the folder: docker images, the kind cluster, the `kind-registry` container, and `<home>/.cache/ate-setup/installs/kind-proto-hosted-platform.yaml` (ate-setup writes an install record). The last three were removed at cleanup. The images `localhost:5001/ts-actor` stay in the docker store.

## Run

Kept in the repo: this note and the own files of `check/`. The downloads (`vendor/`, `bin/`, the Plannotator binary of `check/image/`), the logs, `LOGIN.md` and the kubeconfig stayed out: about 790 MB, and the logs name the owner's tailnet. The Setup above says how to fetch the downloads again.


```
check/create-cluster.sh          # kind proto-hosted-platform, 3 nodes, registry on :5001
check/install-substrate.sh       # ate-setup deploy ate-system --sandbox-classes=gvisor --image-repo ghcr.io/agent-substrate/substrate --image-tag v1.1.0 ...
cd check/image && docker build -t localhost:5001/ts-actor:v3 . && docker push localhost:5001/ts-actor:v3
# put the pushed digest in check/template.yaml (Substrate requires image@sha256:...)
check/provision.sh               # pool, atespace ts-proto, template, actors hub-test and sandbox-test, egress policy, kubectl ate proxy on 18001/18002
echo 'ts-start.sh; setsid nohup tailscale up --hostname=hub-test-proto --accept-dns=false --reset >/data/tailscale/up.log 2>&1 </dev/null &' | check/x.sh hub     # same for sandbox; login URL is in up.log
# owner approves URLs; then in each actor:
export PLANNOTATOR_INBOX_PORT=3939; plannotator inbox --open --tailscale
# sandbox: plannotator inbox link --offer --tailscale   (prints plannotator://link?... )
# hub:     https_proxy=http://localhost:1055 plannotator inbox link '<that link>'
# sandbox: plannotator inbox call send_message '{"subject":"...","body":"..."}'
# hub:     plannotator inbox threads list
kubectl cordon <node of sandbox's worker>; kubectl ate suspend actor sandbox-test -a ts-proto --mode=sync
kubectl delete pod <free worker pod on that node>; sleep 120; kubectl ate resume actor sandbox-test -a ts-proto
tailscale logout (both); kind delete cluster --name proto-hosted-platform; docker rm -f kind-registry
```

Egress policy: one `tls_passthrough` rule, port 443: `*.tailscale.com`, controlplane/login/log.tailscale.com, log.tailscale.io, api.tailscale.com, acme-v02.api.letsencrypt.org, r10/r11 o+i .lencr.org. A wildcard covers only one label, so the Let's Encrypt hosts are listed.

## Outcome

Join: works, with workarounds.
- Egress: https to controlplane.tailscale.com and derp1f.tailscale.com answered 200; https to example.com and github.com failed ("Could not resolve host", DNS is denied for hosts not on the list); http://controlplane.tailscale.com (port 80) gave 403, and Tailscale falls back to 443. `tailscale debug ts2021` completed the noise handshake.
- Surprise 1 (gVisor): the actor's only interface is eth0 169.254.17.2/30. tailscaled's network monitor logs `v4=false v6=false`, treats the network as down and never contacts control; `tailscale up` hangs silently. Fixed by `TS_ASSUME_NETWORK_UP_FOR_TEST=1` on tailscaled (an env var named for tests, in tailscaled 1.106.6).
- Surprise 2: HTTP_PROXY/HTTPS_PROXY must not be set for tailscaled (it proxies through itself and hangs) but must be set for the Inbox processes, lowercase `https_proxy` as well as upper case: plannotator's link redeem timed out to `sandbox-test-proto...:8443` until `https_proxy=http://localhost:1055` was set. This proxy is tailscaled's `--outbound-http-proxy-listen`, needed because userspace mode gives ordinary processes no route to tailnet addresses.
- Surprise 3: the sandbox's first registration long-poll (open about 30 minutes while waiting for approval) was cut: `register request: Post .../machine/register: unexpected EOF`, node back to NeedsLogin, a second login URL was needed. hub-test's identical long-poll survived. Cause unknown (possibly an idle limit of the egress path); approve login URLs soon after printing.
- Both nodes `Running` as the owner's untagged nodes (hub-test-proto and sandbox-test-proto, each with a tailnet address). No peer had a direct path: every peer shows a DERP relay (mostly hel, one ams), `tailscale ping` between the two says `via DERP(hel) in 32ms`, "direct connection not established" (UDP is dropped, as expected). Only the DERP hosts reached through `*.tailscale.com` were needed; no extra host beyond the list above was observed missing, and tailscale serve got its certificates (the Let's Encrypt hosts were allowlisted; I did not test without them).

Serve: `plannotator inbox --open --tailscale` published `https://<host>.<tailnet>.ts.net:3939/` via `tailscale serve` in both actors. A plain `plannotator inbox --tailscale` refuses on a fresh data dir ("Inbox is off"); `--open` switches it on. The door for linking is on port 8443.

Link: works. `link --offer --tailscale` on sandbox, redeem on hub: "Linked actor (ibx_...), both ways." Both Inboxes name themselves `actor` (hostname of the gVisor actor), which is confusing in a list. `plannotator inbox call send_message` works without a Claude session; hub's `threads list` showed sandbox's thread "proto hello from sandbox-test" (project `root · actor`).

Suspend and resume (sandbox-test, MEMORY snapshot, durableDir at /data):
- Suspend `--mode=sync`: 1.4 s. Resume: 0.5 s. Resume landed on the other kind node: worker pod ...pvwdm on proto-hosted-platform-worker before, ...22fpp on proto-hosted-platform-worker2 after (forced by cordoning the node and deleting the free pod there; Substrate has no node selector for this).
- While suspended the hub listed the link `offline ... (failed: The operation timed out.)`.
- After resume: tailscaled was the same process (pid 8, restored from memory), same node key (the same nodekey) and same IP, no new login. Status was `Running` at once; `tailscale status --json` health showed "network is down" for as long as polled (about 40 s, stale warning; traffic worked). The hub's link to sandbox turned `online, both ways` about 30 s after resume (resume 13:43:32 UTC, online at 13:44:03). A message sent from sandbox after resume appeared in hub's thread list, and `tailscale ping` still went via DERP(hel).
- Not tested: a cold boot where memory is not restored (entry.sh would start tailscaled from the saved state file; untried), a longer suspend than 2 minutes, node key expiry.

Cleanup: `tailscale logout` in both ("Logged out."), cluster `proto-hosted-platform` deleted, `kind-registry` container removed, the ate-setup record file removed.

Partly held: join, serve, link and suspend/resume recovery (on the other worker, same node key, link back online in about 30 s) all worked, but only with TS_ASSUME_NETWORK_UP_FOR_TEST=1 on tailscaled, a lowercase https_proxy for plannotator, and a second login URL after the first registration long-poll was cut.

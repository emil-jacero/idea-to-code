# 09: Tailscale inside a Substrate actor (gVisor, no inbound TCP/UDP)

Source commits: the places of this note read from the default branch are those of `tailscale/tailscale` at commit `3b4da2449cb98b2c13f0ea47604e39775be7f83d` and of `agent-substrate/substrate` at commit `6a1ae7c539e9280124dd001422422a39f1132a7a`, the newest commit of each default branch (`main`) when this note was committed (16:40 UTC on 2026-12-21). Read a `raw.githubusercontent.com/<repo>/main/<path>` place at that commit instead of `main`.

Summary:
1. Tailscale's own docs and source say the control plane and DERP both fall back to TCP 443 with TLS, so a TCP-443-only path is plausible.
2. Userspace networking (`--tun=userspace-networking`) needs no TUN device, and Tailscale's Kubernetes operator uses `TS_USERSPACE` with `serve`-style HTTPS, so `tailscale serve` in userspace mode is plausible but not documented as such.
3. Substrate drops all UDP, so STUN and direct WireGuard fail and every tailnet packet goes through DERP. That is slower but workable. No public report of Tailscale under runsc was found.
4. Ephemeral nodes are removed 30 to 60 minutes after last activity, so a multi-hour suspend would lose an ephemeral node. A non-ephemeral tagged node has key expiry disabled by default.
5. Plannotator's door checks the owner login, and a tagged machine has no owner, so it needs `inboxTailscaleAllow`. Headscale names are not covered by Plannotator's docs.

Verdict: **Plausible, not settled.** Join and HTTPS serve over outbound TCP 443 is supported by the documented design. Four things need a spike inside a real actor before the plan can rely on it: (a) tailscaled surviving gVisor checkpoint/restore with DERP reconnect, (b) `tailscale serve` in userspace mode accepting the Plannotator port, (c) the tagged-node owner check end to end, (d) the egress allowlist for the DERP host set. Headscale is not a settled alternative.

---

## 1. Hosts and ports tailscaled needs

- Coordination (control plane): `controlplane.tailscale.com`, `login.tailscale.com`, `console.tailscale.com`, `log.tailscale.com`, all on TCP 443, with TCP 80 optional. Source: https://tailscale.com/kb/1082/firewall-ports ("Coordination servers (TCP 443, and optionally TCP 80)"). The page names `log.tailscale.com`, not `log.tailscale.io`.
- DERP relays: `derp1-all.tailscale.com` through `derp28-all.tailscale.com` (as of Aug 2025, may grow), TCP 443. Same source, "DERP relay servers (TCP 443)". The current DERP map is at `https://controlplane.tailscale.com/derpmap/default`.
- STUN: UDP 3478, sent only to DERP servers. Peer-to-peer WireGuard: UDP 41641 by default. Same source.
- Port 80: used for the first control attempt and captive-portal checks. Same source says the client "will fall back to using HTTPS on port 443" if port 80 does not answer, and "It is not mandatory to permit these connections."
- Control protocol choice in code: `dialHostOpt` builds a port-80 URL and a port-443 URL. The order is pq-https on 443, then http on 80, then https on 443 (`control/controlhttp/client.go`, lines 307-347 per the fetched copy; line numbers may be off by one). `TS_FORCE_NOISE_443` (line 195) forces 443. Source: https://raw.githubusercontent.com/tailscale/tailscale/main/control/controlhttp/client.go
- DERP over TLS 443 with SNI: `dialNode()` uses port `443` by default and `tlsClient()` sets `tlsConf.ServerName = c.tlsServerName(node)`, which is the node's hostname (the `derpN` name). The client does a TLS handshake, then an HTTP `Upgrade: DERP` to `https://<host>/derp`. Port 80 is only used for `http://` URLs, which are a debug knob (`TS_DEBUG_USE_DERP_HTTP`). Source: https://raw.githubusercontent.com/tailscale/tailscale/main/derp/derphttp/derphttp_client.go (function names; the fetched copy had no line numbers).
- DERP as fallback: "DERP is used when other connection types aren't possible due to hard NAT, firewalls" (https://tailscale.com/kb/1232/derp-servers).
- Does it work with only TCP 443 to an SNI allowlist and no UDP? The firewall page does not say this in those words. It says "Most of the time, you don't need to open any firewall ports" and that traffic goes via DERP when direct paths fail. Taken with the code above, the join path is TCP 443 only. **Not settled** as a documented guarantee. Test needed.

## 2. Userspace networking and `tailscale serve`

- Userspace mode "lets you run Tailscale where you don't have access to create a VPN tunnel device." It is "primarily for serverless environments." Source: https://tailscale.com/kb/1112/userspace-networking. That page does not mention NET_ADMIN and does not say whether `/dev/net/tun` is required, so the cap question is answered by the code:
- `tailscaled` flag `--tun`: "use \"userspace-networking\" (beta) to not use TUN" (`cmd/tailscaled/tailscaled.go` line 216). `onlyNetstack = name == "userspace-networking"` and `netns.SetEnabled(!onlyNetstack)` (lines 922-923). With that name, no kernel TUN is created. Source: https://raw.githubusercontent.com/tailscale/tailscale/main/cmd/tailscaled/tailscaled.go (grep of the file via `gh api repos/tailscale/tailscale/contents/...`). **Settled from source:** userspace mode does not open `/dev/net/tun`. Whether it needs NET_ADMIN for anything else (for example netns) is not settled from the fetched pages.
- `tailscale serve`: "By default, the device's Tailscale daemon terminates the HTTPS connection." The HTTPS certificate is provisioned automatically. Source: https://tailscale.com/kb/1242/tailscale-serve. The page lists no userspace limitation except macOS file serving.
- Userspace serve is used in practice: issue 18916 reports TLS handshake latency with the Kubernetes operator's Ingress and says the reporter tested "`TS_USERSPACE` both true and false." Source: https://github.com/tailscale/tailscale/issues/18916. That is evidence that serve HTTPS works in userspace mode, not a Tailscale statement.
- Allowed serve ports: `ipn/serve.go` line 88 says "There is no implicit port 443. It must contain a colon." No allowed list was found, so Plannotator's 8443 to 8450 range is **not settled**. Source: https://raw.githubusercontent.com/tailscale/tailscale/main/ipn/serve.go
- Inbound over DERP: serve listens on the tailnet, and tailnet peers reach the node through DERP and WireGuard. The actor opens the connection outbound, so it needs no Substrate ingress (this is an inference from the design; see the Substrate architecture below).

## 3. Known reports under gVisor (runsc)

- No Tailscale-staff issue about running tailscaled inside a gVisor runsc sandbox was found. Searched `repo:tailscale/tailscale gVisor` and `runsc` via `gh api search/issues`. The gVisor hits are about the netstack library Tailscale uses (issues 22104, 21651, 18916), not running in a sandbox.
- Issue 18916 (open, March 2026): `tailscale serve` HTTPS handshakes take about 490 to 550 ms at 22 ms RTT, blamed on Nagle in gVisor netstack. A Tailscale-side reply disputed the Nagle cause and asked for captures. No fix. Source: https://github.com/tailscale/tailscale/issues/18916
- Substrate itself runs under gVisor and uses its checkpoint/restore: "Suspend and resume use gVisor's native checkpoint/restore of the sandboxed process tree." Source: https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/concepts/architecture.md
- Third-party report: Kordal/bot-dot issue 68 describes a bot under gVisor where Tailscale must rejoin after a stop/start, and proposes `--overlay2=none` for rootfs persistence. Not a Tailscale source; treat as a lead only. https://github.com/Kordal/bot-dot/issues/68

## 4. Node identity: keys, auth keys, ephemeral removal

- Ephemeral nodes: "Ephemeral devices are auto-removed anywhere normally from 30 to 60 minutes after the last activity." "They are immediately removed from your network if you run `tailscale logout`." Source: https://tailscale.com/kb/1111/ephemeral-nodes. This is the exact window the docs give; the page says it "may change."
- Consequence: an ephemeral actor suspended for hours will be removed. On resume, its restored state holds a node key that the control plane no longer knows. **Not settled** whether tailscaled re-registers with the same key or needs a fresh auth key. Test needed.
- Auth keys: 1 to 90 days expiry, default 90 days. Reusable, Ephemeral, Pre-approved, and Tags are optional flags. "When used with an auth key, the device assumes the identity of the auth key's tags." Source: https://tailscale.com/kb/1085/auth-keys
- Key expiry: user devices default to 180 days (admin can set 1 to 180). "Key expiry for tagged devices is disabled by default." Source: https://tailscale.com/kb/1028/key-expiry. So a tagged, non-ephemeral node does not expire during a multi-hour suspend.
- Ephemeral tagged keys are documented ("consider using an ephemeral tagged auth key"), and an ephemeral node that stays four hours or more stops counting against ephemeral minutes. Source: https://tailscale.com/kb/1111/ephemeral-nodes.
- Recommended identity for a long-suspend actor: a non-ephemeral tagged node, keys persisted in the actor's state directory. Inference from the sources above, not a Tailscale recommendation.
- OAuth clients: not researched in the fetched pages; **not settled**.

## 5. Ownership and Plannotator's door

- Door check (from https://raw.githubusercontent.com/backnotprop/plannotator/main/docs/agent-guides/inbox-foundation.md, the "Over your tailnet" bullet): "every request on that listener must carry `Tailscale-User-Login` equal to the login that owns this machine." The owner is read from `tailscale status --json` (`Self.UserID` to `User[id].LoginName`), read at each publish. Another login gets `403 tailnet_identity_refused`; a tagged peer (no identity headers) gets `403 tailnet_identity_required`.
- Tagged machines: "A machine Tailscale names no owner for (a tagged machine, or an untagged one whose owner it does not report) names its owner in config.json `inboxTailscaleAllow`: publishing is refused, with the reason, until it names someone." On a machine that has an owner, the key is ignored and stderr logs "`inboxTailscaleAllow` in config.json is ignored" (same file).
- So a sandbox node joined with a tagged auth key can publish a door only if its config names the owner in `inboxTailscaleAllow`. Then the door would admit requests carrying the owner's login. Whether the hub's requests carry that header depends on Tailscale serve adding identity headers, which the serve page does not state. Tagged-node ACLs are not researched. **Not settled**; test with a real tagged node.
- Linking itself is the owner's action: "Linking and Unlink are the owner's, from this computer or their other devices over the tailnet." Source: https://raw.githubusercontent.com/backnotprop/plannotator/main/docs/agent-guides/inbox-machines.md

## 6. Alternatives

- Headscale: Plannotator's machines doc accepts "A `<machine>.<tailnet>.ts.net` name over https" and says the door "never accepts another host or an IP for this." It does not mention Headscale or other MagicDNS names. **Not settled** whether a Headscale name would pass. Headscale itself: HTTPS serve needs `dns.certificates` (ACME DNS-01) with a public domain, from PR #3554; the default `base_domain` is private-use. Source: https://github.com/juanfont/headscale/pull/3554 and https://github.com/juanfont/headscale/blob/main/docs/ref/configuration-options.md. Whether that PR shipped in a release was not checked.
- Loopback link: Plannotator takes plain `http://` loopback "only from this same computer." Two Inboxes in one sandbox would link, but that does not reach the owner's hub on another machine. A header-free TCP forward through Substrate is not usable: Substrate ingress is HTTP CONNECT through `atenet-router` with an mTLS client certificate, and inbound raw TCP is not described. Source: https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/reference/api-guide.md and architecture.md. The Plannotator doc's WSL section is untested per the doc itself.

## 7. Gaps and risks

- Substrate egress: only HTTPS by TLS SNI passthrough to allowlisted hosts; "An HTTP rule alone MUST NOT authorize TLS"; other TCP "Blocked"; other UDP "rejected by nftables." Source: https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/guides/egress-traffic.md. Consequences: no STUN, no direct WireGuard, no port 80 control attempt unless an HTTP rule allows it (the 80-to-443 fallback then carries it). The DERP host set (derp1 to derp28, may grow) needs a wildcard or an allowlist of all hosts. Passthrough is "per connection."
- DNS: a hostname not allowed gets `NXDOMAIN`; "The actor sees a denied name as an ordinary resolver failure." MagicDNS names (`*.ts.net`) must resolve through the sandbox relay; not verified.
- Suspend and resume: a gVisor checkpoint restores the process tree, so tailscaled's TCP sockets to DERP are dead on resume. Reconnect behavior after restore is **not settled**. Resume on a new worker IP: "The actor now has an active Worker IP." Source: architecture.md. WireGuard endpoints change; DERP covers the relay.
- Latency: every tailnet packet relays through DERP, and the handshake delay issue (18916) is open.
- The Plannotator doc does not say what happens to the door when the node re-registers under a new key after expiry or removal.
- Not tested: nothing was run (no clone, no run, per the brief).

## Next step (proposed)

A spike in a real Substrate actor: start tailscaled with `--tun=userspace-networking`, auth with a tagged, non-ephemeral key, allow only `controlplane.tailscale.com`, `login.tailscale.com`, and the DERP hosts over SNI, run `tailscale serve --bg --https=8443 http://127.0.0.1:<port>`, then suspend and resume the actor and check the node key, the DERP reconnect and the door.

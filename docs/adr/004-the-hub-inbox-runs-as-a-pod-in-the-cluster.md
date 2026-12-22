# ADR-004: The hub Inbox runs as a pod in the cluster

Status: Accepted
Date: 2026-12-21

In the context of the hosted platform, where each sandbox runs its own Plannotator Inbox linked to one hub Inbox, facing an owner who wants runs to go on and to take answers while they are away, we decided for a hub Inbox that runs as a pod in the cluster and neglected the Inbox on the owner's laptop, to achieve a hub that is always on and pinned to the platform's Plannotator version, accepting one more pod that joins the owner's tailnet as the owner's own machine.

## Context and Problem Statement

Each sandbox holds one run, its Claude session and its own Inbox, because Plannotator's Inbox binds loopback and serves its agent routes only there. Plannotator's linked machines join many Inboxes into one view. One Inbox must be the hub that the owner opens from a laptop or a phone and that the management UI reads to match sessions to threads. Where does that hub run?

## Decision Drivers

* Availability: starts and replies must work while the owner's laptop is off.
* Version binding: the hub runs the same pinned Plannotator as the sandboxes.
* Access: only the owner reaches the hub, through the tailnet.

## Considered Options

* A hub pod in the cluster
* The owner's laptop Inbox

## Decision Outcome

Chosen option: "A hub pod in the cluster", because it stays on while the owner is away and runs the platform's pinned Plannotator, and the laptop's Inbox can still link to it. A laptop hub is off whenever the laptop is, so starts and replies wait for it.

### Consequences

* Good, because the owner reads and answers every thread from any device on the tailnet at any time.
* Good, because the management UI can run in the same pod and read the hub's threads on loopback.
* Bad, because one more pod runs, and it joins the tailnet with the owner's identity.
* Bad, because the hub keeps its data on a volume of the cluster (a PersistentVolumeClaim), and that volume goes with the cluster; this is why ADR-007 keeps snapshots outside it.

### Confirmation

The validation of the generated manifests shows a hub Deployment with the pinned Plannotator image and no LoadBalancer, NodePort or Ingress for it; the hub reaches the tailnet only through `tailscale serve`.

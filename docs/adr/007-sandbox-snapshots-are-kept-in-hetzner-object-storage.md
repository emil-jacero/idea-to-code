# ADR-007: Sandbox snapshots are kept in Hetzner Object Storage

Status: Accepted
Date: 2026-12-21

In the context of Substrate suspending and resuming the sandboxes of an install on Hetzner, facing snapshots that hold a run's unpushed work and its decisions, we decided for Hetzner Object Storage and neglected an S3 store inside the cluster, to achieve snapshots that outlive a rebuilt cluster with no store of our own for them in the cluster, accepting an outside service with its own keys and a store whose behaviour the project does not control.

## Context and Problem Statement

When Substrate suspends a sandbox it saves the sandbox's memory and files as a snapshot. Substrate stores snapshots only in Google Cloud Storage or an S3-compatible store; it has no disk or volume option. A lost snapshot loses a run's unpushed work. Where are the snapshots of an install kept?

## Decision Drivers

* Durability: snapshots survive a rebuilt or lost cluster.
* Operability: no snapshot store to run and back up inside the cluster.
* Compatibility with the S3 calls that Substrate makes.
* One provider: the cluster runs on Hetzner Cloud, so storage at the same provider adds no second account, credentials or bill.

## Considered Options

* Hetzner Object Storage
* An S3 store inside the cluster (RustFS or MinIO on a Hetzner volume)
* Google Cloud Storage

## Decision Outcome

Chosen option: "Hetzner Object Storage", because it is managed outside the cluster in the same provider and region, so snapshots survive a rebuilt cluster. A store inside the cluster needs no outside keys, but its snapshots live and die with its volume and the cluster, and it is one more stateful service to run. Google Cloud Storage is the other store Substrate supports, but it breaks the driver of one provider: it is in another provider, with a second account and its own credentials and cost, and it adds a cross-provider path for every snapshot.

### Consequences

* Good, because the snapshots outlive the cluster, and no snapshot store runs in the cluster. Substrate's own PostgreSQL and the hub's volume stay in the cluster.
* Bad, because a rebuilt cluster cannot resume the runs it held: Substrate keeps the records that tie a run to its snapshots in its own PostgreSQL inside the cluster, and `install.py` does not move it outside, so those records are lost with the cluster. An outside database is a later decision.
* Bad, because the install needs Object Storage keys from the owner, set as Kubernetes Secrets.
* Bad, because the store is outside the project's control: a runnable check found every call Substrate needs supported, but new keys got scattered refusals (403) for the first minutes and worked fully hours later, so a fresh install should wait before its first snapshot.

### Confirmation

The validation of the generated files shows Substrate configured with `ATE_STORAGE_BACKEND=s3`, the Hetzner endpoint and path-style addressing; the runnable check of the change's evidence proves the S3 calls Substrate makes.

# ADR-005: Workloads reach the cluster by an apply script

Status: Accepted
Date: 2026-12-21

In the context of an install of the hosted platform, after Talos has built its cluster, facing an owner who wants to build and iterate with as little to run as possible, we decided for one apply script that runs helm and kubectl from the install's config and neglected GitOps with Flux, to achieve nothing extra running in the cluster and one command to learn, accepting drift that nothing corrects and a rerun by hand after each change.

## Context and Problem Statement

After Talos builds the cluster, its workloads go on it: Hetzner's cloud controller and storage driver, Substrate, the hub pod with the management UI, and the Kubernetes Secrets of the install. They can be applied by a script, or kept in step with a git repo by a GitOps tool that runs in the cluster. How does an install get and change its workloads?

## Decision Drivers

* Simplicity of operation while the platform is built and changed often ("Keep it simple for now, while we build and itterate").
* No personal config or secret in this public repo.
* A later move to a controller or GitOps stays open.

## Considered Options

* An apply script
* GitOps with Flux

## Decision Outcome

Chosen option: "An apply script", because it adds no system to the cluster and the owner asked to keep things simple while the platform changes. Flux would correct drift and decrypt SOPS secrets itself, but it is one more system to learn and keep running before the platform needs it.

### Consequences

* Good, because an install is one script and one local config file, and nothing runs in the cluster to manage it.
* Good, because the script creates the Kubernetes Secrets from a local untracked file, so no secret enters git.
* Bad, because drift in the cluster is not corrected; a change means running the script again by hand.
* Bad, because there is no record in git of what an install applied, beyond the person's own config file.

### Confirmation

The tests validate the files the script generates from the example config, and a review checks that no workload of the platform is applied by any other route.

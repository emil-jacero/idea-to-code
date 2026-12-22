# Hetzner cluster for Substrate without Terraform

Researched 2026-12-21 from primary sources only. Nothing cloned or run.

## Summary

1. Hetzner Cloud VMs have no nested virtualization, so no /dev/kvm there. Substrate's `microvm` class needs /dev/kvm, so on Cloud VMs only `gvisor` is possible (gVisor systrap works without KVM).
2. For `microvm` the node must be a Hetzner Robot dedicated (bare metal) server. Hetzner lists KVM as supported on bare metal; /dev/kvm on a specific Robot server is not settled.
3. Simplest reproducible path for one person: hetzner-k3s (one YAML, one CLI, MIT, no Terraform), with k3s v1.37.4+k3s1 available. Its support for kube-apiserver feature gates and runtime-config is not settled, so the Substrate prerequisites must be checked before choosing it.
4. Talos Linux is the most declarative option (machine config files in git, talosctl). Talos 1.14 supports Kubernetes 1.33 to 1.37. Its kernel version and feature-gate knobs are not settled from the sources read.
5. Snapshot storage: Substrate's in-tree object-store plugin serves only gs:// (GCS) and s3:// (S3). Hetzner Object Storage is S3-compatible, but using it with Substrate is not settled.

## Comparison

| Candidate | Licence | Latest release (date) | Declared as | Kubernetes it can install (sources) | Node OS / kernel | Feature gates / runtime-config | Terraform | Fit for one person |
|---|---|---|---|---|---|---|---|---|
| hetzner-k3s | MIT ([repo](https://github.com/vitobotta/hetzner-k3s)) | v2.28.0 (2026-12-13) ([release](https://api.github.com/repos/vitobotta/hetzner-k3s/releases/latest)) | one YAML (`k3s_version`, networking, nodepools) ([README](https://github.com/vitobotta/hetzner-k3s)) | k3s; v1.37.4+k3s1 released 2026-12-16 ([k3s releases](https://api.github.com/repos/k3s-io/k3s/releases)) | not settled (README does not name the image) | not settled; README shows no apiserver/feature-gate keys | No | High |
| Talos Linux + talosctl | MPL-2.0 ([repo](https://github.com/siderolabs/talos)) | v1.14.8 (2026-12-09) ([release](https://api.github.com/repos/siderolabs/talos/releases/latest)) | talosctl gen config, patches, per-node machine configs ([Hetzner guide](https://docs.siderolabs.com/talos/latest/platform-specific-installations/cloud-platforms/hetzner)) | Talos 1.14 supports K8s 1.33 to 1.37 ([support matrix](https://docs.siderolabs.com/talos/latest/getting-started/support-matrix)) | Talos kernel version not settled | not settled from read sources (Talos machine config is expected to hold apiserver/kubelet args; not verified) | No | Medium-high; image upload step needed |
| k0s + k0sctl | k0sctl licence NOASSERTION in GitHub API; k0s not read | k0sctl v0.35.0 (2026-12-09) ([release](https://api.github.com/repos/k0sproject/k0sctl/releases/latest)) | k0sctl.yaml host list | not settled | not settled (system-requirements page points to a separate Linux page not read) | not settled | No | Not evaluated in depth |
| RKE2 | Apache-2.0 ([repo](https://github.com/rancher/rke2)) | v1.37.4+rke2r1 (2026-12-17) ([release](https://api.github.com/repos/rancher/rke2/releases/latest)) | config.yaml on each node | 1.37 released; Kubernetes support per release, not read | RHEL 10 and others; kernel minimum not stated ([requirements](https://docs.rke2.io/install/requirements)) | not settled (config page not read) | No | Needs a VM bootstrap; not Hetzner-specific |
| Cluster API Provider Hetzner (CAPH) | Apache-2.0 ([repo](https://github.com/syself/cluster-api-provider-hetzner)) | v1.1.15 (2026-12-09) ([release](https://api.github.com/repos/syself/cluster-api-provider-hetzner/releases/latest)) | CAPI manifests, needs a management cluster | not read | not read | not read | No | Lower: a management cluster adds a moving part |
| kube-hetzner | MIT ([repo](https://github.com/mysticaltech/terraform-hcloud-kube-hetzner)) | v3.4.0 (2026-12-19) ([release](https://api.github.com/repos/mysticaltech/terraform-hcloud-kube-hetzner/releases/latest)) | Terraform module | not read | not read | not read | Yes | Excluded by the owner |
| Pulumi (hcloud provider) | Apache-2.0 ([repo](https://github.com/pulumi/pulumi-hcloud)) | pulumi-hcloud v1.45.0 (2026-12-18) ([release](https://api.github.com/repos/pulumi/pulumi-hcloud/releases/latest)) | general-purpose code (not Terraform) | Provider only; cluster bootstrap not read | not read | not read | No | Possible, but code instead of files |
| OpenTofu | MPL-2.0 (not checked) | not checked | HCL | not applicable | not applicable | not applicable | Terraform-alike | Excluded by the owner |
| Claudie | not checked | not checked | not checked | not checked | not checked | not checked | not checked | not researched |

## Substrate requirements (what the cluster must meet)

- Kubernetes 1.36 or later. On 1.36 enable the ClusterTrustBundle, ClusterTrustBundleProjection and PodCertificateRequest feature gates on the control plane and every kubelet, and set `--runtime-config=certificates.k8s.io/v1beta1=true` on kube-apiserver. On 1.37 and later these are on by default. Source: https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/guides/operator-install.md (read through `gh api repos/agent-substrate/substrate/contents/docs/guides/operator-install.md`).
- Worker nodes on Linux 6.7 or later, or 6.6.23 or later on the 6.6 line. Same source.
- Runtime: `gvisor` (runsc, standard Linux node) or `microvm` (Kata Containers on Cloud Hypervisor, needs /dev/kvm exposed as the `ate.dev/kvm` device resource). Source: https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/reference/sandbox-classes.md (repo path docs/reference/sandbox-classes.md).
- Default `sandboxClasses` is `gvisor,microvm` ([operator-install](https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/guides/operator-install.md), settings table).
- Snapshot location: `--snapshot-location` is an object-storage URI, currently documented as `gs://`; the in-tree asset plugin serves only `gs://` on GCS and `s3://` on S3 ([api-guide](https://raw.githubusercontent.com/agent-substrate/substrate/main/docs/reference/api-guide.md), asset section).
- Latest Substrate release: v1.1.0 (2026-12-15) ([release](https://api.github.com/repos/agent-substrate/substrate/releases/latest)). The install guide's example image tag is v0.4.1; the version to pin is not settled.

## Hetzner hardware facts

- Cloud VMs: "No, this is not possible on cloud server" for nested virtualization. Last changed 2026-12-16. Source: https://docs.hetzner.com/cloud/servers/faq/ . The FAQ does not split shared/dedicated vCPU or x86/Arm, so it applies to all cloud server types as written. KVM on cloud VMs is therefore not available.
- Consequence: `microvm` is not possible on Hetzner Cloud. `gvisor` can run there. gVisor systrap "is a better choice when running inside a VM, or on a machine without virtualization support" and is the default since mid-2023; KVM platform needs KVM ("runs best on bare-metal setups"). Source: https://gvisor.dev/docs/architecture_guide/platforms/
- Robot dedicated servers: Hetzner's bare-metal comparison lists "Virtualization: Supports KVM, Proxmox VE, Docker, VMware, etc." Source: https://docs.hetzner.com/managed/managed-server/managed-vs-bare-metal-server/ (seen as a search snippet, not fetched in full). Whether a given Robot server exposes /dev/kvm is not settled; test on the chosen model. Robot offers IPMI, a KVM console (free for 3 hours, booked in Robot) and vKVM for install ([KVM console](https://docs.hetzner.com/robot/dedicated-server/maintenance/kvm-console/), [IPMI](https://docs.hetzner.com/robot/dedicated-server/maintenance/ipmi/)).

## Talos on Hetzner (step sketch)

Source: https://docs.siderolabs.com/talos/latest/platform-specific-installations/cloud-platforms/hetzner (Talos v1.14.8)

1. Upload an image: Hetzner's public Talos image with schematic `ce4c980550dd2ab1b17bbf2b08801c7eb59418eafe8f279833297925d67c7515`, or write a Talos raw image from Image Factory to a snapshot using rescue mode, Packer or `hcloud-upload-image`.
2. `hcloud load-balancer create` for the control plane (TCP 6443), targets by label.
3. `talosctl gen config <cluster> https://<lb>:6443 --with-examples=false --with-docs=false` (32 KB user-data limit), then `talosctl validate --mode cloud`.
4. `hcloud server create` for three control plane nodes and workers, with `--user-data-from-file`.
5. `talosctl bootstrap`, `talosctl kubeconfig .`.
6. Enable `cluster.externalCloudProvider` and install the hcloud CCM.
Not covered in that page: CSI driver and private networking beyond the load balancer network zone.

## Hetzner add-ons (all candidates)

- hcloud cloud-controller-manager: v1.39.3, 2026-11-06, Apache-2.0 ([repo](https://github.com/hetznercloud/hcloud-cloud-controller-manager)). Gives node lifecycle and Hetzner load balancers for Services.
- CSI driver: v2.25.0, 2026-12-04, MIT ([repo](https://github.com/hetznercloud/csi-driver)). Volumes for PVCs.
- Load balancer, private network, firewall: Hetzner Cloud resources; hetzner-k3s configures private networking and firewalls by default ([README](https://github.com/vitobotta/hetzner-k3s)).
- Tailscale operator for owner access: not researched; not settled.

## Recommendation (simplicity for one person)

1. hetzner-k3s, if the Substrate prerequisites can be met: one YAML in git, one `create` command, CCM and CSI included. Risks: k3s feature-gate and runtime-config handling is not documented in the sources read; pinning `k3s_version: v1.37.4+k3s1` avoids the 1.36 gate work; gVisor only (no microVM on Cloud VMs).
2. Talos on Hetzner Cloud: most declarative, all config in files; a Talos node upgrade is `talosctl upgrade`. Risks: image upload step, Talos kernel version not verified against the 6.7 requirement, feature-gate path not verified, one more tool to learn.
3. RKE2 or k0s on plain Ubuntu VMs: more manual; not chosen.

Both 1 and 2 run gVisor only on Cloud VMs. microVM needs a Robot server.

## Not settled

- Whether hetzner-k3s or Talos can set the 1.36 feature gates and apiserver runtime-config (not found in sources read).
- Talos kernel version (must be at least 6.7 for Substrate); not found in sources read.
- Whether a Hetzner Robot server model exposes /dev/kvm.
- Whether Substrate works with Hetzner Object Storage (S3 API) as `--snapshot-location`.
- Claudie, OpenTofu details, CAPH internals, Tailscale operator.
- Whether the hetzner-k3s image is Ubuntu or other.

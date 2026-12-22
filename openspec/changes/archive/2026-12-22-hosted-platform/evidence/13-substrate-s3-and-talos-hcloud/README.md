# Evidence 13: Substrate on S3-compatible storage, and Talos on Hetzner Cloud

## Summary

1. Substrate v1.1.0 has two snapshot backends in code, GCS and S3 (`ATE_STORAGE_BACKEND=gcs|s3`). There is no filesystem or PVC backend. An S3-compatible endpoint is set by `AWS_ENDPOINT_URL` and `AWS_S3_USE_PATH_STYLE` on the two object-store sidecars, so Hetzner Object Storage or MinIO is plausible but not tested by anything I read.
2. Hetzner documents S3 endpoints (`fsn1`, `nbg1`, `hel1`.your-objectstorage.com) and limits, but its public docs do not confirm the `CopyObject` and `UploadPartCopy` calls Substrate uses for tag snapshots, nor the region value to sign with. Both are `not settled`.
3. For Talos on Hetzner, the v1.12 Siderolabs guide gives the flow: a Talos raw image (Image Factory or the Hetzner public ISO) turned into a snapshot, then `talosctl gen config`, `hcloud server create --user-data-from-file`, and bootstrap. Talos v1.14.8 defaults to Kubernetes 1.37.1, so 1.37 means the Talos 1.14 line.
4. Cloud-controller-manager and CSI are installed with Helm charts from `https://charts.hetzner.cloud`, after the machine config sets `cluster.externalCloudProvider.enabled: true`.
5. Upgrades are `talosctl upgrade --image ghcr.io/siderolabs/installer:<ver>` per node (control plane one at a time), and `talosctl upgrade-k8s --to <ver>` for Kubernetes, which is a separate step.

Repo reference used throughout: `agent-substrate/substrate` at tag `v1.1.0`, read with `gh api`. Paths below are relative to that tree.

---

## A. Substrate: snapshot store on S3-compatible storage

**Short answer:** Yes, through the S3 backend. Substrate has no in-cluster store or filesystem option of its own; any S3 API endpoint works if the sidecars are configured for it. Hetzner Object Storage is a candidate, but two calls it needs are not confirmed by Hetzner's docs.

### A1. Backend selection and credentials

- `pkg/objectstorage/env.go` (v1.1.0, lines 27-30): `UsesS3()` is true only when `ATE_STORAGE_BACKEND == "s3"`. Any other value selects GCS, which is the default.
- `pkg/objectstorage/env.go` (lines 34-49): `NewS3ClientFromEnv` calls `config.LoadDefaultConfig`, so it uses the standard AWS environment (`AWS_REGION`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_ENDPOINT_URL`, and so on). Path-style addressing is on only when `AWS_S3_USE_PATH_STYLE=true`. The comment says these variables "have to be set on every pod that uses this client".
- `cmd/objectstore-plugin/main.go`: the binary serves the node plugin (atelet's sidecar) and the control plugin (ate-api-server's sidecar). `newObjectStore` builds the S3 client from the same env. The asset URL scheme is `s3` when S3 is selected (`assetScheme()`).
- `cmd/objectstore-plugin/README.md`: "`ATE_STORAGE_BACKEND` picks GCS, the default, or S3." S3 has no per-actor credential exchange: "S3 ignores the field and transfers with the pod's own credentials."
- `internal/objectstore/s3.go`: `Copy` does `HeadObject`, then `CopyObject` below 5 GiB, and `UploadPartCopy` multipart (1 GiB parts) at or above 5 GiB. `Delete` is `DeleteObject`. `List` is `ListObjectsV2`.

### A2. Where it is set in the install (v1.1.0)

- `manifests/ate-install/atelet.yaml` lines 224-230 and `manifests/ate-install/ate-api-server.yaml` lines 148-156: the base manifests set `ATE_STORAGE_BACKEND` to `"gcs"` on the `objectstore-plugin` sidecar. The comment says "s3" with the `AWS_*` variables selects S3, and atelet and ate-api-server each exit if the variable is set on them directly.
- `manifests/ate-install/kind/atelet/kustomization.yaml` and `manifests/ate-install/kind/ate-api-server/kustomization.yaml`: the kind overlay patches the `objectstore-plugin` initContainer with `ATE_STORAGE_BACKEND=s3`, `AWS_REGION=us-east-1`, `AWS_ENDPOINT_URL=http://rustfs.ate-system.svc:9000`, `AWS_S3_USE_PATH_STYLE=true`, and `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` as literal values (`TODO: use a secret`). This is the only S3 example in the tree.
- `manifests/ate-install/kind/rustfs.yaml`: the kind overlay's in-cluster S3 is RustFS (`rustfs/rustfs:1.0.3`), not MinIO. A Job uses `aws s3api create-bucket --bucket ate-snapshots`.
- `docs/concepts/architecture.md` line 396 (Storage Mover): "`ATE_STORAGE_BACKEND` on the sidecar (unset or `gcs`, or `s3` with the `AWS_*` variables) selects which." Atelet and ate-api-server hold no storage settings of their own.
- `docs/guides/operator-install.md` lines 334-344 and 357-383: the settings table has `storage.bucketName` (`BUCKET_NAME`), `storage.snapshotLocation` (`SNAPSHOT_LOCATION`), and `storage.transferGSAName`. None of these is an S3 endpoint, credential, or backend setting. The examples and the GCS transfer service account text are all GCS. Kind gets `gs://<bucket>/` by default (`cmd/ate-setup/internal/config/load.go` line 385), while the kind plugin uses S3. That means the `gs://` scheme in the snapshot location does not select the backend.
- `docs/reference/api-guide.md` line 493 and `internal/resources/validate.go` lines 289-300: `ValidateSnapshotLocation` checks the path segments and the bucket, and "does not restrict the scheme or the bucket: the storage layer uses only the host (bucket) and path". So `s3://bucket/prefix/` should pass validation. No S3 example of `--snapshot-location` appears in the docs.
- `api/infra/k8s/ate/v1/sandboxconfig_types.go` lines 36-45: "The in-tree plugin serves only its storage backend's scheme: `gs://` on GCS, `s3://` on S3", for sandbox asset URLs.
- `charts/substrate` does not exist at v1.1.0. The top-level directories are `cmd`, `internal`, `manifests`, `docs`, `pkg`, `api`, and others. Install is `ate-setup` (flags and env, config file `docs/examples/substrate-install.yaml`, which has only `storage.bucketName` and `snapshotLocation` set to `gs://`) plus kustomize overlays under `manifests/ate-install/`. So "Helm values" are not the mechanism at this version.

### A3. What the plugin needs (for Hetzner or MinIO)

| Setting | Where | Value for Hetzner (by analogy with the kind overlay) |
|---|---|---|
| `ATE_STORAGE_BACKEND` | `objectstore-plugin` sidecar env on atelet and ate-api-server | `s3` |
| `AWS_ENDPOINT_URL` | same | `https://fsn1.your-objectstorage.com` (or nbg1, hel1) |
| `AWS_S3_USE_PATH_STYLE` | same | `true` (kind uses it; Hetzner's path-style support is `not settled`) |
| `AWS_REGION` | same | kind uses `us-east-1`; Hetzner's required value is `not settled` |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | same | Hetzner key pair from the Console; put in a Secret, not literals |
| bucket | `storage.bucketName` / `SNAPSHOT_LOCATION` | a bucket created in advance (`ate-setup` does not create it for non-GCP) |

Nothing in the tree creates the bucket for a non-kind, non-GKE install. `docs/guides/node-storage.md` is about the node snapshot directory on local disk (`/var/lib/ate/snapshots`); it describes a local cache, not a snapshot store, and says nothing about S3.

### A4. Hetzner Object Storage (docs.hetzner.com)

- Overview (https://docs.hetzner.com/storage/object-storage/overview/): S3-compatible; locations and endpoints `fsn1.your-objectstorage.com` (Falkenstein), `nbg1.your-objectstorage.com` (Nuremberg), `hel1.your-objectstorage.com` (Helsinki). Limits: 5 GB per object in one PUT and per multipart part, 10,000 parts per upload, 5 TB per object, 8 kB metadata. Access keys are created in the Hetzner Console; by default a key pair covers every bucket in the project. The page says "Objects are immutable".
- The overview does not state support for `CopyObject` or `UploadPartCopy`. Substrate's tag snapshots use these (`internal/objectstore/s3.go`, `Copy`). A search summary of third-party write-ups says Hetzner publishes a list of unsupported exceptions and that ListObjects works, but I could not fetch that list.
- The S3 tools page (`docs.hetzner.com/storage/object-storage/getting-started/using-s3-tools/`) returned 404 when fetched. The region value to sign requests with is therefore `not settled`.
- Consequence: a test against a real bucket is needed for `CopyObject` and `UploadPartCopy` (a tag copy of a snapshot of 5 GiB or more is the critical case) and for the region value. Path-style addressing is `not settled` for Hetzner; the kind path (RustFS) uses path style, and the Substrate Go client sets it only when the env var is `true`.

### A5. Verdict for A

- In-cluster MinIO: plausible by the same mechanism as RustFS (`AWS_ENDPOINT_URL` to the in-cluster Service, path style on). `not settled` beyond the kind example, since no MinIO setup is in the tree.
- Filesystem or PVC: not supported. No backend in `pkg/objectstorage/env.go` or `cmd/objectstore-plugin/main.go` uses a local path.
- Hetzner: `s3` backend with `AWS_ENDPOINT_URL=https://fsn1.your-objectstorage.com` and path style, with the Hetzner-specific items above `not settled` until tested.
- Credentials are plain env vars in the sidecar spec. The Substrate install has no Secret-based S3 credential path in the tree (the kind overlay uses literals with a TODO).
- Substrate does not install any object store for you on a non-kind cluster, so Hetzner Object Storage would be an external dependency.

---

## B. Talos on Hetzner Cloud, declarative and without Terraform

Sources for this section are Siderolabs' Hetzner guide (the v1.12 page, since the v1.14 path returned 404), Talos release metadata (v1.14.8), the talosctl source at v1.14.8, the Hetzner CCM and CSI charts, and the talhelper repo. Items not checked are marked `not settled`.

### B1. Getting the Talos image into Hetzner

- Guide (https://docs.siderolabs.com/talos/v1.12/platform-specific-installations/cloud-platforms/hetzner), covering Talos v1.12.12: three options.
  - Hetzner's public ISO, schematic `ce4c980550dd2ab1b17bbf2b08801c7eb59418eafe8f279833297925d67c7515` (Hetzner plus qemu-guest-agent). Hetzner updates it on a best-effort basis.
  - Image Factory raw image, `https://factory.talos.dev/image/<schematic>/<talos-version>/hcloud-amd64.raw.xz`. The guide's example uses schematic `376567988ad370138ad8b2698212367b8edcb69b5fd68c80be1f2ec7d603b4ba` and v1.12.12. Then make a snapshot one of three ways: rescue mode (`wget` then `xz -d -c | dd of=/dev/sda`, shut down, snapshot in the console), Packer (`packer init .`, `packer build .`, with `HCLOUD_TOKEN`), or `hcloud-upload-image upload --image-path hcloud-$TALOS_IMAGE_ARCH.raw.xz --architecture $HCLOUD_SERVER_ARCH --compression xz`.
- The Image Factory domain (`www.imagefactory.talos.dev`) did not resolve; the page at `factory.talos.dev` describes schematics and models (repo `siderolabs/image-factory` README). The exact v1.14 hcloud URL form is `not settled`; I inferred it from the v1.12 example.
- Snapshot IDs are then passed to `hcloud server create --image <id>`.

### B2. Files that describe the cluster

- `talosctl gen config <cluster> https://<LB>:6443 --with-examples=false --with-docs=false` writes `controlplane.yaml`, `worker.yaml`, `talosconfig`. The guide notes that without these two flags, user data can exceed Hetzner's 32 KB limit (siderolabs/talos issue 8805, cited by the guide).
- `talosctl validate --config <file> --mode cloud`.
- Machine config patch (guide, section 6): `cluster.externalCloudProvider.enabled: true`, applied with `talosctl patch machineconfig --patch-file patch.yaml --nodes <ips>`.
- Hetzner load balancer for the API (`hcloud load-balancer create`, `add-service` on 6443, `add-target --label-selector 'type=controlplane'`).
- `hcloud server create --type cx22 --image $IMAGE_ID --label 'type=controlplane' --user-data-from-file controlplane.yaml`, workers the same with `type=worker` and `worker.yaml`.
- Bootstrap: `talosctl --talosconfig talosconfig config endpoint/node <cp1>`, `talosctl bootstrap`, `talosctl kubeconfig .`.
- Talhelper (github.com/budimanjojo/talhelper): `talhelper genconfig` generates the Talos configs from a `talconfig.yaml`; `talhelper gensecret` creates the secrets file. Its guide describes `talhelper gencommand apply | bash`, `upgrade`, and `upgrade-k8s` (`docs/docs/guides.md` lines 385-386, 411, at commit `a40a7695187e3c35a9353a5984709d1d85660f79`, the newest commit of the default branch of `budimanjojo/talhelper` when this note was committed (16:40 UTC on 2026-12-21)). Supported Talos minors include v1.14 (`docs/docs/reference/supported-version.md`). Talhelper is a helper and is not required; the same flow works with raw `talosctl gen config` files. Omni was not researched: `not settled`.

### B3. Cloud-controller-manager and CSI

- CCM (github.com/hetznercloud/hcloud-cloud-controller-manager, `chart/README.md`): `helm repo add hcloud https://charts.hetzner.cloud`, then `helm install hccm hcloud/hcloud-cloud-controller-manager -n kube-system`. Add `--set networking.enabled=true` for private networking. The rendered manifest `deploy/ccm.yaml` runs with `--cloud-provider=hcloud`.
- CSI (github.com/hetznercloud/csi-driver): create a Secret `kubectl -n kube-system create secret generic hcloud --from-literal=token=<API token>` (`docs/kubernetes/guides/quickstart.md`), then `helm install hcloud-csi hcloud/hcloud-csi -n kube-system` (`chart/README.md`). The CSI driver requires Kubernetes 1.19 or newer. Its chart README's upgrade example uses `hcloud/csi-driver` as the chart name, which does not match the install line. Check the chart name before using it.
- Whether the CCM reads the same `hcloud` Secret (its `token` key) was not verified in `deploy/ccm.yaml`: `not settled`.
- Talos inline manifests for CCM or CSI were not researched: `not settled`. The Helm route is the one the sources document.
- The Siderolabs guide does not cover kubelet `nodeIP` settings or a Hetzner private network (`not settled`).

### B4. Setting Kubernetes 1.37

- Talos v1.14.8 (GitHub release, 2026-12-09) ships kube-apiserver, controller-manager, scheduler, proxy, and kubelet at v1.37.1 (release notes).
- `pkg/machinery/constants/constants.go` at tag `v1.14.8`, line 381: `DefaultKubernetesVersion = "1.37.1"`; `SupportedKubernetesVersions = 6` (line 384).
- Talos v1.13.14 defaults to Kubernetes v1.36.3 (release notes), so 1.37 means the Talos 1.14 line.
- The Siderolabs support matrix I fetched (v1.12 docs) lists Kubernetes up to 1.35 for Talos 1.12. That page predates 1.14, so it is stale for this question.
- Setting the version: `talosctl upgrade-k8s --to 1.37.1`, or leave the default at a fresh install (talhelper config has its own `kubernetesVersion`, not verified).

### B5. Upgrades

- OS upgrade: `talosctl upgrade --nodes <ip> --image ghcr.io/siderolabs/installer:v1.14.8` (the v1.12 page uses the form `--nodes 10.20.30.40 --image ghcr.io/siderolabs/installer:v1.12.12`). `--stage` is for a file held open during upgrade. The `--preserve` flag is not on the page I read: `not settled`.
- Ordering (v1.12 upgrade page): step through each intermediate minor at its latest patch; Talos keeps one control plane node upgrading at a time by checking etcd quorum; upgrading every node at once is "not recommended"; match talosctl to the running cluster version.
- Kubernetes upgrade is separate: since Talos v1.0, an OS upgrade does not upgrade Kubernetes. `talosctl upgrade-k8s` source (`cmd/talosctl/cmd/talos/upgrade-k8s.go` at tag v1.14.8, lines 65-78): `--to` defaults to `constants.DefaultKubernetesVersion`, `--from`, `--endpoint`, `--dry-run` (show the plan without upgrading), `--pre-pull-images`, `--upgrade-kubelet`, and per-component image overrides.
- Talhelper can generate these commands with `talhelper gencommand upgrade` and `upgrade-k8s`.

### B6. Not settled

- Talos v1.14 Hetzner guide text (only the v1.12 page was read).
- The exact Image Factory URL form for v1.14.8.
- Whether the CCM reads the `hcloud` Secret and which key.
- Omni as an alternative.
- Inline-manifest CCM or CSI installs.
- kubelet nodeIP on Hetzner and the private network setup.
- Whether Hetzner's public ISO schematic includes the hcloud platform for v1.14.

---

## Sources

Substrate (agent-substrate/substrate, tag v1.1.0):
- internal/objectstore/s3.go (Copy, CopyObject, UploadPartCopy, Delete)
- pkg/objectstorage/env.go lines 27-49
- cmd/objectstore-plugin/README.md, main.go
- manifests/ate-install/atelet.yaml lines 179-230
- manifests/ate-install/ate-api-server.yaml lines 148-156
- manifests/ate-install/kind/atelet/kustomization.yaml, kind/ate-api-server/kustomization.yaml, kind/rustfs.yaml
- cmd/ate-setup/internal/config/load.go line 385
- internal/resources/validate.go lines 289-320
- api/infra/k8s/ate/v1/sandboxconfig_types.go lines 36-45
- docs/concepts/architecture.md line 396
- docs/guides/operator-install.md lines 334-383
- docs/reference/api-guide.md line 493
- docs/examples/substrate-install.yaml

Hetzner:
- https://docs.hetzner.com/storage/object-storage/overview/
- https://docs.hetzner.com/storage/object-storage/faq/s3-credentials/ (listed by search, not read)

Talos and Kubernetes:
- https://docs.siderolabs.com/talos/v1.12/platform-specific-installations/cloud-platforms/hetzner
- https://docs.siderolabs.com/talos/v1.12/configure-your-talos-cluster/lifecycle-management/upgrading-talos
- https://docs.siderolabs.com/talos/v1.12/getting-started/support-matrix
- https://github.com/siderolabs/talos/releases/tag/v1.14.8
- siderolabs/talos at tag v1.14.8: pkg/machinery/constants/constants.go line 381, cmd/talosctl/cmd/talos/upgrade-k8s.go lines 65-78
- github.com/siderolabs/image-factory (README)
- github.com/budimanjojo/talhelper (README, docs/docs/guides.md, docs/docs/reference/supported-version.md)
- github.com/hetznercloud/hcloud-cloud-controller-manager (chart/README.md, deploy/ccm.yaml)
- github.com/hetznercloud/csi-driver (chart/README.md, docs/kubernetes/guides/quickstart.md)
- github.com/hetznercloud/helm-charts (README.md)

Fetch failures (not used): docs.hetzner.com S3 tools page (404), docs.siderolabs.com v1.12 and v1.14 upgrade-k8s pages (404 and redirect), www.imagefactory.talos.dev (DNS failure).

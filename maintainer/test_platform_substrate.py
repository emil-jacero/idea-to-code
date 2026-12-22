"""Tests for the install of Substrate by `install.py apply` (the seam Cluster files of the change
hosted-platform, slice S2; the owner's answer of 2026-12-22: apply installs the pinned Substrate
v1.1.0 from its own manifests and applies the rendered S3 snapshot settings to it, so no manual
step remains; ADR-005: no workload of the platform is applied by any other route).

They run `install.py apply` with the stand-ins of `test_platform_cluster.py` first on PATH
(hcloud, talosctl, helm, kubectl, git and go), each of which logs its calls, and read the calls.

What the calls must be comes from Substrate's own repo at the tag v1.1.0
(https://github.com/agent-substrate/substrate, commit 16a64bfc), read for these tests:

- Substrate v1.1.0 has no Helm chart: it installs with `ate-setup deploy ate-system`, from a
  checkout of the tag, with the release images (`--image-repo ghcr.io/agent-substrate/substrate
  --image-tag v1.1.0`). Sources: the install text of the release notes,
  hack/release/draft-release.sh lines 172-189 (`git clone --depth 1 --branch ${tag}
  https://github.com/agent-substrate/substrate.git`, then `go run ./cmd/ate-setup deploy
  ate-system --image-repo ghcr.io/agent-substrate/substrate --image-tag ${tag} ...`);
  cmd/ate-setup/commands.md, "Installing pre-built images" (the manifests come from the
  checkout of the tag; releases ship no ate-setup binary, so it runs from the checkout with Go).
- Each setting of ate-setup comes from a flag, an environment variable or the document of
  `--config` (or `ATE_CONFIG`), flag over document over environment. Source:
  docs/guides/operator-install.md, "Precedence" and the Settings table.
- `storage.snapshotLocation` has no default, and ate-setup fails without it. Source:
  operator-install.md, "Snapshot storage".
- `atenet.egress.credentialProvider` is required by `deploy ate-system` unless egress is off.
  Source: cmd/ate-setup/commands.md, Global flags, `--credential-provider`.
- `ingressAllowedSPIFFEIDs` has no default: unset, no client reaches an actor through
  atenet-router; the podidentity signer names a pod `spiffe://cluster.local/ns/<namespace>/sa/
  <service-account>`. Sources: operator-install.md, "Ingress to actors"; commands.md, Global
  flags, `--ingress-allowed-spiffe-ids`.
- On a cluster that is not kind or GKE, the default sandbox classes `gvisor,microvm` stage the
  microVM assets in a `<bucket>-assets` bucket; `--sandbox-classes=gvisor` installs gVisor only.
  Source: commands.md, "Installing pre-built images".
- ate-setup has no setting for an S3 snapshot store: only its kind overlays set the S3 backend,
  on the `objectstore-plugin` sidecar (an init container) of the DaemonSet `atelet` and of the
  Deployment `ate-api-server` in `ate-system`. Sources: manifests/ate-install/kind/atelet/
  kustomization.yaml and kind/ate-api-server/kustomization.yaml (the settings
  ATE_STORAGE_BACKEND, AWS_REGION, AWS_ENDPOINT_URL, AWS_S3_USE_PATH_STYLE, AWS_ACCESS_KEY_ID,
  AWS_SECRET_ACCESS_KEY); cmd/ate-setup/internal/steps/overlay_test.go, TestRenderFakeDataPlane
  (the base bundle keeps `gcs`). So the settings reach the two sidecars by kubectl after the
  install, or by the files of the checkout before it.

The tests fix what reaches Substrate, not the text of a command: a setting counts in any of the
three channels of ate-setup, and the S3 settings in any kubectl call (a patch, `set env`, an
apply) or file of the checkout that names the sidecar and its workload.
"""

import base64
import json
import re
import unittest
from pathlib import Path

import yaml

from maintainer.test_platform_cluster import (SECRETS, StandIns, example_config, failing_lines,
                                              holds_bucket, names_tool)

SUBSTRATE_TAG = "v1.1.0"
SUBSTRATE_IMAGES = "ghcr.io/agent-substrate/substrate"
SUBSTRATE_SOURCE = "agent-substrate/substrate"

# The settings of ate-setup that these tests read: key of the document -> (flag, environment
# variable). docs/guides/operator-install.md of Substrate v1.1.0, the Settings table.
SETTINGS = {
    "images.repo": ("--image-repo", "ATE_IMAGE_REPO"),
    "images.tag": ("--image-tag", "ATE_IMAGE_TAG"),
    "storage.snapshotLocation": ("--snapshot-location", "SNAPSHOT_LOCATION"),
    "sandboxClasses": ("--sandbox-classes", "ATE_INSTALL_SANDBOX_CLASSES"),
    "atenet.egress.credentialProvider": ("--credential-provider", "ATE_CREDENTIAL_PROVIDER"),
    "ingressAllowedSPIFFEIDs": ("--ingress-allowed-spiffe-ids", "ATE_INGRESS_ALLOWED_SPIFFE_IDS"),
    "kubeconfig": ("--kubeconfig", "KUBECONFIG"),
}

# The two workloads of Substrate whose object-store sidecar keeps the snapshots.
SIDECAR = "objectstore-plugin"
SIDECAR_WORKLOADS = ("atelet", "ate-api-server")


def substrate_config():
    """A config of its own for these tests: another name, atespace, endpoint, region and bucket
    than the example, so that a value copied from the example shows."""
    config = example_config()
    return dict(config, name="lab", atespace="lab-runs", storage=dict(
        config["storage"], endpoint="https://hel1.your-objectstorage.com", region="hel1",
        bucket="team-snaps-7"))


def apply_box(config, fail=None):
    """Stand-ins with what `install.py cluster` leaves beside the config, then `apply`."""
    box = StandIns(config, fail=fail)
    for name in ("kubeconfig", "talosconfig"):
        (box.install / name).write_text("stand-in: true\n", encoding="utf-8")
    done = box.run("apply", "--config", str(box.config), "--secrets", str(box.secrets))
    return box, done


def flag_of(argv, name):
    for i, arg in enumerate(argv):
        if arg == name and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith(name + "="):
            return arg.split("=", 1)[1]
    return None


def is_ate_setup(call):
    return call["tool"] == "go" or call["tool"].startswith("ate-setup")


def is_substrate_deploy(call):
    """A run of ate-setup that deploys Substrate's system: `deploy ate-system`."""
    argv = call["argv"]
    return (is_ate_setup(call) and "deploy" in argv and "ate-system" in argv
            and argv.index("deploy") < argv.index("ate-system"))


def resolved(call, key):
    """The value ate-setup takes for key in this call: its flag, else the document of
    `--config` (or ATE_CONFIG), else its environment variable; None when no channel sets it."""
    flag_name, env_name = SETTINGS[key]
    value = flag_of(call["argv"], flag_name)
    if value is not None:
        return value
    document = yaml.safe_load(call.get("config_text") or "") or {}
    node = document
    for part in key.split("."):
        node = node.get(part) if isinstance(node, dict) else None
    if node is not None:
        return node
    return (call.get("env") or {}).get(env_name)


def as_list(value):
    """A list setting as a list of words: a comma-separated string or a YAML list."""
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def call_text(call):
    """Everything a call carries: its arguments, its standard input and the files it names."""
    parts = [" ".join(call["argv"]), call.get("stdin") or ""]
    parts += list((call.get("files") or {}).values())
    return "\n".join(parts)


def documents(call):
    """The YAML or JSON documents of a call's standard input and named files."""
    docs = []
    for text in [call.get("stdin") or ""] + list((call.get("files") or {}).values()):
        try:
            docs += [d for d in yaml.safe_load_all(text) if d is not None]
        except yaml.YAMLError:
            continue
    out, stack = [], list(docs)
    while stack:
        doc = stack.pop()
        if isinstance(doc, dict):
            out.append(doc)
            if doc.get("kind") == "List":
                stack.extend(doc.get("items") or [])
    return out


def kubectl_words(call):
    return [w for w in call["argv"] if not w.startswith("-")]


def is_worker_pool_apply(call):
    return call["tool"] == "kubectl" and any(d.get("kind") == "WorkerPool"
                                             for d in documents(call))


def is_atespace_create(call):
    words = kubectl_words(call)
    return call["tool"] == "kubectl" and "create" in words and "atespace" in words


def is_template_create(call):
    words = kubectl_words(call)
    return call["tool"] == "kubectl" and "create" in words and "actor-template" in words


def setting(text, name, value):
    """True when text sets name to value, in the form `NAME=value` (`kubectl set env`) or
    `name: NAME` then `value: value` (a container's env in YAML or JSON)."""
    return re.search(r"%s\W+(?:value\W+)?%s(?![\w.-])" % (re.escape(name), re.escape(value)),
                     text) is not None


class SubstrateInstallCase(unittest.TestCase):
    """One `install.py apply` with stand-ins that all succeed, for the config of these tests."""

    @classmethod
    def setUpClass(cls):
        cls.config = substrate_config()
        cls.box, cls.done = apply_box(cls.config)
        cls.calls = cls.box.calls()

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def output(self):
        return "exit %d\n%s%s\ncalls: %s" % (
            self.done.returncode, self.done.stdout, self.done.stderr,
            [" ".join([c["tool"]] + c["argv"]) for c in self.calls])

    def deploy(self):
        """The index and the call of the one Substrate install; fails when there is none."""
        found = [(i, c) for i, c in enumerate(self.calls) if is_substrate_deploy(c)]
        self.assertTrue(found, "apply never runs `ate-setup deploy ate-system`:\n%s"
                        % self.output())
        return found[0]

    def first(self, match, what):
        found = [i for i, c in enumerate(self.calls) if match(c)]
        self.assertTrue(found, "apply %s:\n%s" % (what, self.output()))
        return found[0]


class TestApplyInstallsSubstrate(SubstrateInstallCase):
    def test_apply_exits_0_after_installing_substrate(self):
        """Scenario: An outside tool fails (the other side: every tool succeeds; F10, owner's
        answer 2026-12-22)
        Fails when: `install.py apply` with stand-ins that all succeed exits other than 0, or
        exits 0 with no `ate-setup deploy ate-system` among its calls.
        """
        self.assertEqual(self.done.returncode, 0, self.output())
        self.deploy()

    def test_substrate_is_installed_before_the_worker_pool_atespace_and_template(self):
        """Scenario: An outside tool fails (the order of the apply; F10, owner's answer
        2026-12-22)
        Fails when: apply applies the worker pool, creates the atespace or creates the actor
        template before `ate-setup deploy ate-system`, whose CRDs and API they need, or leaves
        one of the three out.
        """
        deploy, _ = self.deploy()
        later = {
            "the worker pool": self.first(is_worker_pool_apply, "applies no WorkerPool"),
            "the atespace": self.first(is_atespace_create, "creates no atespace"),
            "the actor template": self.first(is_template_create, "creates no actor template"),
        }
        early = [what for what, index in later.items() if index < deploy]
        self.assertEqual(early, [], self.output())

    def test_substrate_runs_the_release_images_of_v1_1_0(self):
        """Scenario: The Substrate values point at the bucket (the pinned Substrate v1.1.0 that
        keeps the snapshots; owner's answer 2026-12-22)
        Fails when: the Substrate install does not take its images from
        ghcr.io/agent-substrate/substrate at the tag v1.1.0 (in a flag, the document or the
        environment), so ate-setup builds images with ko or installs another release.
        """
        _, call = self.deploy()
        got = (resolved(call, "images.repo"), resolved(call, "images.tag"))
        self.assertEqual(got, (SUBSTRATE_IMAGES, SUBSTRATE_TAG), self.output())

    def test_substrate_runs_from_a_checkout_of_its_tag(self):
        """Scenario: The Substrate values point at the bucket (the manifests of the pinned
        release; owner's answer 2026-12-22)
        Fails when: no git call fetches github.com/agent-substrate/substrate at the tag
        v1.1.0 before the install, so ate-setup applies the manifests of another version.
        """
        deploy, _ = self.deploy()
        fetched = [c for c in self.calls[:deploy] if c["tool"] == "git"
                   and SUBSTRATE_SOURCE in " ".join(c["argv"])]
        tagged = [c for c in self.calls[:deploy] if c["tool"] == "git"
                  and SUBSTRATE_TAG in c["argv"]]
        self.assertTrue(fetched and tagged, self.output())

    def test_substrate_is_cloned_into_a_new_or_empty_folder(self):
        """Scenario: An outside tool fails (the other side: a Substrate checkout that git does
        not refuse; F74, design.md: apply installs Substrate v1.1.0 from a git checkout of the
        tag)
        Fails when: apply clones Substrate into a folder that already holds a file, such as
        the rendered `substrate/storage-values.yaml`, which the real git refuses with
        "destination path already exists and is not an empty directory" (exit 128).
        """
        clones = [c for c in self.calls if c["tool"] == "git" and "clone_target" in c
                  and SUBSTRATE_SOURCE in " ".join(c["argv"])]
        self.assertTrue(clones, "apply clones no Substrate:\n%s" % self.output())
        held = {c["clone_target"]["path"]: c["clone_target"]["entries"] for c in clones
                if c["clone_target"]["exists"] and c["clone_target"]["entries"] != []}
        self.assertEqual(held, {}, self.output())

    def test_substrate_reaches_the_cluster_of_the_kubeconfig_beside_the_config(self):
        """Scenario: An outside tool fails (the apply reaches the install's own cluster; F10)
        Fails when: the Substrate install is not given the kubeconfig that `install.py cluster`
        wrote beside the config, so ate-setup deploys to the cluster of the caller's own
        kubeconfig.
        """
        _, call = self.deploy()
        given = resolved(call, "kubeconfig")
        self.assertIsNotNone(given, "the Substrate install names no kubeconfig:\n%s"
                             % self.output())
        self.assertEqual((Path(call["cwd"]) / str(given)).resolve(),
                         (self.box.install / "kubeconfig").resolve(), self.output())

    def test_substrate_installs_the_gvisor_class_only(self):
        """Scenario: The Substrate values point at the bucket (an install with no manual step;
        owner's answer 2026-12-22)
        Fails when: the Substrate install keeps the default sandbox classes `gvisor,microvm`,
        whose microVM assets ate-setup stages in a `<bucket>-assets` bucket outside GKE, or
        installs any class other than gvisor, the one class of the worker pool.
        """
        _, call = self.deploy()
        self.assertEqual(as_list(resolved(call, "sandboxClasses")), ["gvisor"], self.output())

    def test_substrate_sets_a_credential_provider(self):
        """Scenario: An outside tool fails (an install that ate-setup does not refuse; F10)
        Fails when: the Substrate install sets no `--credential-provider` (or
        ATE_CREDENTIAL_PROVIDER, or atenet.egress.credentialProvider) to a JSON object or
        array, which `deploy ate-system` requires before it installs anything.
        """
        _, call = self.deploy()
        value = resolved(call, "atenet.egress.credentialProvider")
        try:
            parsed = value if isinstance(value, (dict, list)) else json.loads(value or "")
        except ValueError:
            parsed = None
        self.assertIsInstance(parsed, (dict, list),
                              "credential provider %r:\n%s" % (value, self.output()))

    def test_the_router_lets_the_hub_reach_the_sandboxes(self):
        """Scenario: A run started in the UI reaches the hub Inbox (the UI reaches each start
        server through atenet-router; F10)
        Fails when: the Substrate install does not list the SPIFFE ID of the hub pod's service
        account (spiffe://cluster.local/ns/<hub namespace>/sa/<its service account>, from the
        hub Deployment that apply applies) in the ingress allowlist, so the router refuses the
        UI's start request.
        """
        _, call = self.deploy()
        hubs = [d for c in self.calls if c["tool"] == "kubectl" for d in documents(c)
                if d.get("kind") == "Deployment"
                and (d.get("metadata") or {}).get("name") == "i2c-hub"]
        self.assertTrue(hubs, "apply applies no hub Deployment:\n%s" % self.output())
        hub = hubs[0]
        account = ((hub.get("spec") or {}).get("template") or {}).get("spec", {}).get(
            "serviceAccountName", "default")
        want = "spiffe://cluster.local/ns/%s/sa/%s" % (hub["metadata"]["namespace"], account)
        self.assertIn(want, as_list(resolved(call, "ingressAllowedSPIFFEIDs")), self.output())


class TestTheSnapshotSettingsReachSubstrate(SubstrateInstallCase):
    """The S3 snapshot settings that `install.py render` writes reach the two object-store
    sidecars of Substrate in the same apply (F36: they were rendered and never applied)."""

    def carriers(self, workload):
        """The texts that set settings on the sidecar of workload: each kubectl call after the
        install, and each file of the checkout at the install, that names both."""
        deploy, call = self.deploy()
        texts = [call_text(c) for c in self.calls[deploy + 1:] if c["tool"] == "kubectl"]
        texts += list((call.get("checkout_files") or {}).values())
        return [t for t in texts if SIDECAR in t
                and re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(workload), t)]

    def missing_settings(self, workload):
        storage = self.config["storage"]
        wanted = {
            "ATE_STORAGE_BACKEND=s3": ("ATE_STORAGE_BACKEND", "s3"),
            "AWS_ENDPOINT_URL=" + storage["endpoint"]: ("AWS_ENDPOINT_URL", storage["endpoint"]),
            "AWS_REGION=" + storage["region"]: ("AWS_REGION", storage["region"]),
            "AWS_S3_USE_PATH_STYLE=true": ("AWS_S3_USE_PATH_STYLE", "true"),
        }
        texts = self.carriers(workload)
        return [label for label, (name, value) in wanted.items()
                if not any(setting(t, name, value) for t in texts)]

    def test_the_atelet_sidecar_gets_the_s3_settings_of_the_config(self):
        """Scenario: The Substrate values point at the bucket (they reach Substrate: F36)
        Fails when: no kubectl call after the install (and no file of the checkout) sets the
        `objectstore-plugin` sidecar of `atelet` to the S3 backend with the config's endpoint
        https://hel1.your-objectstorage.com, its region hel1 and path-style addressing.
        """
        self.assertEqual(self.missing_settings("atelet"), [], self.output())

    def test_the_api_server_sidecar_gets_the_s3_settings_of_the_config(self):
        """Scenario: The Substrate values point at the bucket (both ends of a snapshot: F36)
        Fails when: no kubectl call after the install (and no file of the checkout) sets the
        `objectstore-plugin` sidecar of `ate-api-server` to the S3 backend with the config's
        endpoint, region and path-style addressing, so the API server and atelet disagree on
        where a snapshot lives.
        """
        self.assertEqual(self.missing_settings("ate-api-server"), [], self.output())

    def test_the_s3_keys_reach_the_sidecars_by_reference_only(self):
        """Scenario: The Substrate values point at the bucket (and hold no key)
        Fails when: a setting of the sidecars does not name AWS_ACCESS_KEY_ID and
        AWS_SECRET_ACCESS_KEY from a Secret (`secretKeyRef`), or holds the S3 key pair of the
        secrets file as a value, plain or in base64.
        """
        faults = []
        for workload in SIDECAR_WORKLOADS:
            texts = self.carriers(workload)
            joined = "\n".join(texts)
            for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
                if name not in joined:
                    faults.append("%s: no %s" % (workload, name))
            if "secretKeyRef" not in joined:
                faults.append("%s: no secretKeyRef" % workload)
            for key in ("s3_access_key", "s3_secret_key"):
                value = SECRETS[key]
                if value in joined or base64.b64encode(value.encode()).decode() in joined:
                    faults.append("%s: holds the %s" % (workload, key))
        self.assertEqual(faults, [], self.output())

    def test_the_snapshot_location_names_the_bucket_of_the_config(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: the Substrate install sets no snapshot location (ate-setup refuses to
        deploy without one), or one that does not name the config's bucket `team-snaps-7`.
        """
        _, call = self.deploy()
        location = resolved(call, "storage.snapshotLocation")
        self.assertTrue(location and holds_bucket(str(location).rstrip("/"), "team-snaps-7"),
                        "snapshot location %r:\n%s" % (location, self.output()))


class TestAFailedSubstrateInstall(unittest.TestCase):
    """`ate-setup deploy ate-system` exits 1 with known lines."""

    @classmethod
    def setUpClass(cls):
        cls.lines = failing_lines("5ub")
        failure = {"match": "deploy", "lines": cls.lines, "code": 1}
        cls.box, cls.done = apply_box(substrate_config(),
                                      fail={"go": failure, "ate-setup": failure})
        cls.calls = cls.box.calls()

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def output(self):
        return "exit %d\n%s%s\ncalls: %s" % (
            self.done.returncode, self.done.stdout, self.done.stderr,
            [" ".join([c["tool"]] + c["argv"]) for c in self.calls])

    def failed_deploy(self):
        found = [(i, c) for i, c in enumerate(self.calls) if is_substrate_deploy(c)]
        self.assertTrue(found, "apply never runs `ate-setup deploy ate-system`:\n%s"
                        % self.output())
        return found[0]

    def test_a_failed_substrate_install_exits_3_naming_the_tool(self):
        """Scenario: An outside tool fails (the Substrate install; owner's answer 2026-12-22)
        Fails when: with `ate-setup deploy ate-system` exiting 1, apply does not exit 3, or its
        error does not name the tool that ran it (go, or a built ate-setup) with the last two
        lines of its output, or apply never runs the install.
        """
        _, call = self.failed_deploy()
        self.assertEqual(self.done.returncode, 3, self.output())
        self.assertTrue(names_tool(self.done.stderr, call["tool"]),
                        "the error does not name %s: %s" % (call["tool"], self.done.stderr))
        for line in self.lines[-2:]:
            self.assertIn(line, self.done.stderr)

    def test_a_failed_substrate_install_applies_nothing_that_needs_it(self):
        """Scenario: An outside tool fails (the steps after the failed one do not run)
        Fails when: after `ate-setup deploy ate-system` fails, apply still applies the worker
        pool, creates the atespace or the actor template, or applies the hub.
        """
        deploy, _ = self.failed_deploy()
        after = [" ".join([c["tool"]] + c["argv"]) for c in self.calls[deploy + 1:]
                 if is_worker_pool_apply(c) or is_atespace_create(c) or is_template_create(c)
                 or any(d.get("kind") == "Deployment" for d in documents(c))]
        self.assertEqual(after, [], self.output())


if __name__ == "__main__":
    unittest.main()

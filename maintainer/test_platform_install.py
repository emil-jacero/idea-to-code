"""Tests for platform/install.py, run as a command (the seam Cluster files of the change
hosted-platform, slice S1).

They run `install.py check` on the repo's example config, call `install.py` wrongly, and read
the manifests that `install.py render` writes for the example config. `render` needs no network
and no outside tool, so no stand-in is on PATH here.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL = REPO_ROOT / "platform" / "install.py"
EXAMPLE = REPO_ROOT / "platform" / "config.example.yaml"

SUBCOMMANDS = ("check", "render", "cluster", "apply")


def run_install(*args, cwd=None):
    return subprocess.run(
        [sys.executable, str(INSTALL), *args],
        capture_output=True, text=True, cwd=cwd or REPO_ROOT, timeout=120,
    )


def manifests(folder: Path):
    """Each Kubernetes object of the YAML files under folder, with the file it came from.

    An object is a mapping with `apiVersion` and `kind`; the items of a `List` count one by one.
    Helm values and Talos machine configs have no `kind`, so they are no manifest here.
    """
    found = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix not in (".yaml", ".yml"):
            continue
        for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")):
            stack = [doc]
            while stack:
                item = stack.pop()
                if not isinstance(item, dict) or "apiVersion" not in item or "kind" not in item:
                    continue
                if item["kind"] == "List":
                    stack.extend(item.get("items") or [])
                    continue
                found.append((path.relative_to(folder), item))
    return found


def pod_specs(obj):
    """The pod specs an object holds: a Pod's own, or the template of a workload."""
    spec = obj.get("spec") or {}
    if obj.get("kind") == "Pod":
        return [spec]
    if obj.get("kind") == "CronJob":
        spec = ((spec.get("jobTemplate") or {}).get("spec")) or {}
    template = spec.get("template") or {}
    return [template["spec"]] if isinstance(template.get("spec"), dict) else []


class TestExampleConfig(unittest.TestCase):
    def test_example_config_passes_the_check(self):
        """Scenario: The example config passes the check
        Fails when: `install.py check --config platform/config.example.yaml` exits other than 0.
        """
        done = run_install("check", "--config", "platform/config.example.yaml")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class TestWrongCall(unittest.TestCase):
    def assert_wrong_call(self, *args):
        done = run_install(*args)
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 2, output)
        self.assertIn("usage", output.lower(), output)
        for name in SUBCOMMANDS:
            self.assertIn(name, output, "the usage names no subcommand %r: %s" % (name, output))

    def test_unknown_subcommand_exits_2_with_usage(self):
        """Scenario: A wrong call
        Fails when: a subcommand that does not exist exits other than 2, or prints no usage that
        names the four subcommands.
        """
        self.assert_wrong_call("frobnicate", "--config", "platform/config.example.yaml")

    def test_no_subcommand_exits_2_with_usage(self):
        """Scenario: A wrong call
        Fails when: a call with no subcommand at all exits other than 2, or prints no usage.
        """
        self.assert_wrong_call()

    def test_check_without_its_config_exits_2_with_usage(self):
        """Scenario: A wrong call
        Fails when: `check` without its `--config` option is not taken as a wrong call (exit 2
        with the usage), so it reads as a wrong config (exit 1) or a pass.
        """
        self.assert_wrong_call("check")


class TestRenderedManifests(unittest.TestCase):
    """The manifests that `install.py render` writes for the example config."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name) / "out"
        cls.done = run_install("render", "--config", str(EXAMPLE), "--out", str(cls.out))
        cls.objects = manifests(cls.out) if cls.out.is_dir() else []

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)

    def test_render_writes_the_hub_workload(self):
        """Scenario: The hub has no public Service
        Fails when: render writes no manifest that runs the hub pod (a Deployment, StatefulSet
        or Pod), so the checks below would pass on no manifest at all.
        """
        kinds = sorted({obj["kind"] for _, obj in self.objects})
        self.assertTrue(any(k in ("Deployment", "StatefulSet", "Pod") for k in kinds), kinds)

    def test_no_service_of_type_load_balancer_or_node_port(self):
        """Scenario: The hub has no public Service
        Fails when: a rendered manifest holds a Service of type LoadBalancer or NodePort.
        """
        public = [
            "%s: Service %s of type %s" % (path, (obj.get("metadata") or {}).get("name"),
                                           (obj.get("spec") or {}).get("type"))
            for path, obj in self.objects
            if obj["kind"] == "Service"
            and (obj.get("spec") or {}).get("type") in ("LoadBalancer", "NodePort")
        ]
        self.assertEqual(public, [])

    def test_no_ingress(self):
        """Scenario: The hub has no public Service
        Fails when: a rendered manifest holds an Ingress.
        """
        ingresses = ["%s: Ingress %s" % (path, (obj.get("metadata") or {}).get("name"))
                     for path, obj in self.objects if obj["kind"] == "Ingress"]
        self.assertEqual(ingresses, [])

    def test_no_pod_takes_a_port_of_the_node(self):
        """Scenario: The UI and the Inboxes listen on loopback only
        Fails when: a rendered pod uses the node's network (`hostNetwork: true`) or a
        `hostPort`, which would open a listener of the hub past `tailscale serve`.
        """
        open_ports = []
        for path, obj in self.objects:
            for spec in pod_specs(obj):
                if spec.get("hostNetwork"):
                    open_ports.append("%s: %s uses hostNetwork" % (path, obj["kind"]))
                for container in (spec.get("containers") or []) + (spec.get("initContainers") or []):
                    for port in container.get("ports") or []:
                        if port.get("hostPort"):
                            open_ports.append("%s: container %s has hostPort %s"
                                              % (path, container.get("name"), port["hostPort"]))
        self.assertEqual(open_ports, [])



# A hub image of these tests, pinned by a digest of its own, so that an image copied from the
# example config shows.
HUB_IMAGE = ("ghcr.io/emil-jacero/idea-to-code-hub@sha256:"
             "4a1b7c9d2e3f405162738495a6b7c8d9e0f1a2b3c4d5e6f708192a3b4c5d6e7f")


class TestRenderedHubImage(unittest.TestCase):
    """The hub Deployment that `install.py render` writes for a config with its own hub image
    (ADR-004, Confirmation: the validation of the generated manifests shows a hub Deployment
    with the pinned Plannotator image; F2 of verify)."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        config = yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))
        config["images"]["hub"] = HUB_IMAGE
        config_path = root / "config.yaml"
        config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        cls.out = root / "out"
        cls.done = run_install("render", "--config", str(config_path), "--out", str(cls.out))
        cls.objects = manifests(cls.out) if cls.out.is_dir() else []

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_the_hub_deployment_runs_the_hub_image_of_the_config(self):
        """Scenario: The hub has no public Service (the hub Deployment of the rendered
        manifests runs the pinned hub image; ADR-004 Confirmation; F2)
        Fails when: render writes no Deployment that runs the hub, or one whose containers do
        not all run the config's `images.hub` (pinned by its digest), such as a fixed image, a
        tag or the example's digest.
        """
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        hubs = [obj for _, obj in self.objects if obj["kind"] == "Deployment"
                and "hub" in str((obj.get("metadata") or {}).get("name", ""))]
        images = sorted({c.get("image") for obj in hubs for spec in pod_specs(obj)
                         for c in spec.get("containers") or []})
        self.assertEqual(images, [HUB_IMAGE])


# The hosts a sandbox may reach, by the four groups of the requirement A sandbox reaches only
# the hosts a run needs. A domain allows the domain and its subdomains; the Anthropic API is
# one host. Let's Encrypt answers ACME at letsencrypt.org and its certificate status at
# lencr.org; Tailscale runs at tailscale.com and its log host at tailscale.io; GitHub serves
# its clones and raw files at github.com and githubusercontent.com.
EGRESS_GROUPS = {
    "Tailscale": {"domains": ("tailscale.com", "tailscale.io"), "hosts": ()},
    "Let's Encrypt": {"domains": ("letsencrypt.org", "lencr.org"), "hosts": ()},
    "Anthropic API": {"domains": (), "hosts": ("api.anthropic.com",)},
    "GitHub": {"domains": ("github.com", "githubusercontent.com"), "hosts": ()},
}


def egress_group(hostname):
    """The group of EGRESS_GROUPS that allows hostname, or None. A leading `*.` is a wildcard
    over the subdomains of what follows it."""
    host = hostname.lower().rstrip(".")
    if host.startswith("*."):
        host = host[2:]
    for group, allowed in EGRESS_GROUPS.items():
        if host in allowed["hosts"]:
            return group
        if any(host == d or host.endswith("." + d) for d in allowed["domains"]):
            return group
    return None


class TestRenderedEgressPolicy(unittest.TestCase):
    """The egress policy of the sandboxes that `install.py render` writes for the example
    config: the file `egress-policy.json` and the copy in the ConfigMap that the UI mounts and
    gives each new sandbox."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name) / "out"
        cls.done = run_install("render", "--config", str(EXAMPLE), "--out", str(cls.out))
        cls.policies = []
        if cls.out.is_dir():
            for path in sorted(cls.out.rglob("egress-policy.json")):
                cls.policies.append((str(path.relative_to(cls.out)),
                                     json.loads(path.read_text(encoding="utf-8"))))
            for path, obj in manifests(cls.out):
                if obj["kind"] == "ConfigMap" and "egress-policy.json" in (obj.get("data") or {}):
                    cls.policies.append(("%s: ConfigMap %s" % (path, obj["metadata"]["name"]),
                                         json.loads(obj["data"]["egress-policy.json"])))

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertTrue(self.policies, "render wrote no egress policy")

    @staticmethod
    def rules(policy):
        """Each rule of a policy as (its kind, its hostnames, its port numbers)."""
        found = []
        for rule in policy.get("rules") or []:
            for kind, body in rule.items():
                body = body if isinstance(body, dict) else {}
                found.append((kind, list(body.get("hostnames") or []),
                              list((body.get("ports") or {}).get("numbers") or [])))
        return found

    def test_the_policy_allows_only_port_443(self):
        """Scenario: The policy names only the allowed hosts
        Fails when: a rule of the sandboxes' egress policy allows another port than 443 (such
        as 80 or 22), or names no port and so allows every port.
        """
        wrong = ["%s: %s %s ports %s" % (where, kind, hosts[:3], ports)
                 for where, policy in self.policies
                 for kind, hosts, ports in self.rules(policy) if ports != [443]]
        self.assertEqual(wrong, [])

    def test_the_policy_names_no_host_outside_the_four_groups(self):
        """Scenario: The policy names only the allowed hosts
        Fails when: the egress policy allows a host of none of Tailscale, Let's Encrypt, the
        Anthropic API and GitHub (a package registry such as pypi.org or registry.npmjs.org,
        another host of anthropic.com, or `*`), or holds a rule that names no host and so
        allows every host.
        """
        wrong = []
        for where, policy in self.policies:
            for kind, hosts, _ in self.rules(policy):
                if not hosts:
                    wrong.append("%s: a %s rule names no host" % (where, kind))
                wrong += ["%s: %s" % (where, h) for h in hosts if egress_group(h) is None]
        self.assertEqual(wrong, [])

    def test_the_policy_allows_each_of_the_four_groups(self):
        """Scenario: The policy names only the allowed hosts
        Fails when: the egress policy leaves out the hosts of Tailscale, Let's Encrypt, the
        Anthropic API or GitHub, so a run cannot join the tailnet, get its certificate, reach
        Claude or clone its repo.
        """
        for where, policy in self.policies:
            with self.subTest(where):
                groups = {egress_group(h) for _, hosts, ports in self.rules(policy)
                          if 443 in ports for h in hosts}
                self.assertEqual([g for g in EGRESS_GROUPS if g not in groups], [])


if __name__ == "__main__":
    unittest.main()

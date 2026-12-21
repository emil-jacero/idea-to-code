"""Tests for platform/install.py, run as a command (the seam Cluster files of the change
hosted-platform, slice S1).

They run `install.py check` on the repo's example config, call `install.py` wrongly, and read
the manifests that `install.py render` writes for the example config. `render` needs no network
and no outside tool, so no stand-in is on PATH here.
"""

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


if __name__ == "__main__":
    unittest.main()

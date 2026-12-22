"""Tests for the cluster part of platform/install.py, run as a command (the seam Cluster files of
the change hosted-platform, slice S2).

They read what `install.py render` writes for the cluster: the Talos machine configs, checked
with `talosctl validate --mode cloud`, and the Substrate values of the snapshot store. They run
`install.py cluster` and `install.py apply` with a folder of stand-ins first on PATH for hcloud,
talosctl, helm, kubectl, git and go (git and go: the install of Substrate v1.1.0, which runs its
`ate-setup` from a checkout of its tag). Each stand-in writes one JSON line per call to a log
outside HOME (its arguments, its folder, the settings in its environment, what it read on its
standard input, and the text of each file or folder its arguments name, read at the time of
the call) and answers as the real tool would for the calls a build of the cluster makes; a
stand-in told to fail prints known lines and exits 1, on each matching call or on the first
so many. As the real tools do, the stand-in git
refuses a clone into a destination that exists and is not an empty folder (git's own message,
exit 128), and the stand-in kubectl refuses a second `kubectl ate create` of the same atespace
or of the install's actor template with AlreadyExists (exit 1). `go build -o PATH` and `go install` write
a copy of the stand-in at PATH, so a built `ate-setup` is a stand-in too. No stand-in reaches
the network or Hetzner, and every token is fake.

The tests of the wait for new Talos nodes run `install.py cluster` in this process, through its
`main`, with the same stand-ins on PATH and `time.sleep` replaced by a recorder of the sleeps
that install.py itself calls: the command line has no setting for the 10 s pause, and a test
that slept it would take 10 s per try. Every other sleep, such as the short ones `subprocess`
makes on a Python before 3.14 while it waits for a child, is really slept and is no pause.

The validation needs the real talosctl (Talos v1.14.8 in evidence 13 of the change). Without
talosctl on the PATH that test skips, except when the environment variable `CI` is set: then it
fails, so a CI job that lost talosctl cannot pass in silence.
"""

import contextlib
import importlib.util
import inspect
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALL = REPO_ROOT / "platform" / "install.py"
EXAMPLE = REPO_ROOT / "platform" / "config.example.yaml"

STANDIN_TOOLS = ("hcloud", "talosctl", "helm", "kubectl", "git", "go")

# Fake tokens only: never a real secret. The secrets file of an install holds the three tokens
# of a sandbox (slice S1) and the Hetzner token and the S3 key pair that the cluster needs.
SECRETS = {
    "claude_token": "fake-claude-token-7f3a91",
    "github_token": "fake-github-token-9c1e42",
    "tailscale_key": "tskey-auth-fake-5b2d63",
    "hcloud_token": "fake-hcloud-token-2e8c17",
    "s3_access_key": "FAKEACCESSKEY4D19",
    "s3_secret_key": "fake-s3-secret-key-a63f05",
}

# Hetzner takes at most 32 KiB of user data, and the machine configs go in as user data
# (evidence 13, B2).
USER_DATA_LIMIT = 32 * 1024

# Kubernetes 1.36 or later (the requirement The cluster runs Talos on Hetzner Cloud).
KUBERNETES_FLOOR = (1, 36)
KUBERNETES_IMAGE = re.compile(
    r"(?:kubelet|kube-apiserver|kube-controller-manager|kube-scheduler|kube-proxy):v(\d+)\.(\d+)")

# The settings of Substrate's S3 snapshot backend, by the names Substrate v1.1.0 reads on its
# objectstore-plugin sidecars (evidence 13, A1 to A3).
BACKEND = "ATE_STORAGE_BACKEND"
ENDPOINT = "AWS_ENDPOINT_URL"
PATH_STYLE = "AWS_S3_USE_PATH_STYLE"
KEY_NAMES = ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY")


STANDIN = r'''
import fcntl, json, os, sys

tool = os.path.basename(sys.argv[0])
# A copy that `go build` or `go install` wrote names the folder of the stand-ins in STANDIN_BIN.
here = globals().get("STANDIN_BIN") or os.path.dirname(os.path.abspath(sys.argv[0]))
with open(os.path.join(here, "standin.json")) as f:
    cfg = json.load(f)
args = sys.argv[1:]

if cfg.get("linger"):
    # `linger`: at its exit the stand-in closes its output and error, then lives on for so many
    # seconds, so that the caller reads to the end before the child is gone and has to wait.
    import atexit, time

    def linger():
        sys.stdout.flush()
        sys.stderr.flush()
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, 1)
        os.dup2(null, 2)
        time.sleep(cfg["linger"])

    atexit.register(linger)

# The settings of the environment that a call records: those that Substrate's ate-setup reads
# (docs/guides/operator-install.md of Substrate v1.1.0, the Settings table) and kubectl's own.
ENV_KEYS = ("KUBECONFIG", "KUBECTL_CONTEXT", "BUCKET_NAME", "SNAPSHOT_LOCATION", "SETUP_CSI",
            "SNAPSHOT_TRANSFER_GSA_NAME", "EXPECTED_JWT_ISSUER", "KO_DOCKER_REPO")
TEXT_SUFFIXES = (".yaml", ".yml", ".json")


def read_text(path):
    try:
        if os.path.getsize(path) > (1 << 20):
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def named_files(argv, cwd):
    """The text of each file an argument names (`-f FILE`, `--patch-file=FILE`, `-k DIR`):
    a folder gives its YAML and JSON files. Read now, as a temporary file is gone later."""
    found = {}
    for arg in argv:
        for candidate in (arg, arg.split("=", 1)[1] if arg.startswith("-") and "=" in arg
                          else None):
            if not candidate or candidate in (".", "/") or candidate.startswith("-"):
                continue
            path = os.path.join(cwd, candidate)
            if os.path.isfile(path):
                text = read_text(path)
                if text is not None:
                    found[path] = text
            elif os.path.isdir(path) and os.path.realpath(path) != os.path.realpath(cwd):
                for folder, _, names in os.walk(path):
                    for name in sorted(names)[:200]:
                        if name.endswith(TEXT_SUFFIXES):
                            text = read_text(os.path.join(folder, name))
                            if text is not None:
                                found[os.path.join(folder, name)] = text
    return found


def checkout_files(cwd):
    """The YAML and JSON files under the folder of an ate-setup run that hold Substrate's
    storage settings: a stand-in clone holds none, so each was written by install.py."""
    found = {}
    for folder, dirs, names in os.walk(cwd):
        dirs[:] = [d for d in dirs if d not in (".git", "bin", "home")]
        for name in names:
            if name.endswith(TEXT_SUFFIXES):
                text = read_text(os.path.join(folder, name))
                if text and "ATE_STORAGE_BACKEND" in text:
                    found[os.path.join(folder, name)] = text
    return found


def go_cwd(argv):
    """The folder a call works in: `go -C DIR` and `git -C DIR` move it."""
    cwd = os.getcwd()
    for i, arg in enumerate(argv[:-1]):
        if arg == "-C":
            cwd = os.path.join(cwd, argv[i + 1])
    return cwd


def git_words(argv):
    """The words of a git call that are no flag and no flag's value."""
    return [w for i, w in enumerate(argv) if not w.startswith("-")
            and not (i > 0 and argv[i - 1] in ("-C", "-c", "--branch", "-b", "--depth",
                                                "--origin", "-o", "--filter"))]


def clone_target(argv):
    """The destination of a `git clone`, as given and as a path; None for another call."""
    found = git_words(argv)
    if found[:1] != ["clone"]:
        return None
    rest = found[1:]
    source = rest[0] if rest else "repo"
    given = rest[1] if len(rest) > 1 else os.path.basename(source.rstrip("/"))
    if len(rest) == 1 and given.endswith(".git"):
        given = given[:-4]
    return given, os.path.join(go_cwd(argv), given)


STDIN = sys.stdin.read() if "-" in args and not sys.stdin.isatty() else None


def record():
    cwd = go_cwd(args)
    rec = {"tool": tool, "argv": args, "cwd": cwd,
           "env": {k: v for k, v in os.environ.items()
                   if k in ENV_KEYS or k.startswith("ATE_")},
           "stdin": STDIN, "files": named_files(args, cwd)}
    if tool in ("go",) or tool.startswith("ate-setup"):
        config = None
        for i, arg in enumerate(args):
            if arg == "--config" and i + 1 < len(args):
                config = args[i + 1]
            elif arg.startswith("--config="):
                config = arg.split("=", 1)[1]
        config = config or os.environ.get("ATE_CONFIG")
        rec["config_text"] = read_text(os.path.join(cwd, config)) if config else None
        rec["checkout_files"] = checkout_files(cwd) if "deploy" in args else {}
    if tool == "git" and clone_target(args):
        # What the destination of a clone holds at the time of the call (entries None: no
        # folder there).
        path = clone_target(args)[1]
        rec["clone_target"] = {"path": path, "exists": os.path.exists(path),
                               "entries": sorted(os.listdir(path)) if os.path.isdir(path)
                               else None}
    with open(cfg["log"], "a") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.write(json.dumps(rec) + "\n")
        log.flush()
        fcntl.flock(log, fcntl.LOCK_UN)


def calls():
    with open(cfg["log"]) as log:
        return [json.loads(line) for line in log if line.strip()]


def value(flag, argv=args):
    for i, arg in enumerate(argv):
        if arg == flag and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith(flag + "="):
            return arg.split("=", 1)[1]
    return None


def positionals(argv=args):
    """The words of a call that are no flag and no flag's value (flags here take a value
    unless they are known switches)."""
    switches = {"--force", "--insecure", "--merge", "--with-examples", "--with-docs",
                "--wait", "--atomic", "--create-namespace", "--install", "--quiet", "-q",
                "--json", "--allow-deprecated-api", "--poll", "--dry-run"}
    words, skip = [], False
    for arg in argv:
        if skip:
            skip = False
        elif arg.startswith("-"):
            if "=" not in arg and arg not in switches and not arg.startswith("--with-"):
                skip = True
        else:
            words.append(arg)
    return words


def wants_json(argv=args):
    out = value("-o", argv) or value("--output", argv) or ""
    return out.startswith("json")


record()

failure = cfg.get("fail", {}).get(tool)
# `times`: the failure holds for the first so many matching calls only (no `times`: for each).
if failure and failure["match"] in " ".join(args) and (
        failure.get("times") is None
        or len([rec for rec in calls() if rec["tool"] == tool
                and failure["match"] in " ".join(rec["argv"])]) <= failure["times"]):
    sys.stderr.write("\n".join(failure["lines"]) + "\n")
    sys.exit(failure.get("code", 1))


def servers():
    """The servers made so far, by the calls of `hcloud server create` in the log."""
    made = []
    for rec in calls():
        words = positionals(rec["argv"])
        if rec["tool"] == "hcloud" and words[:2] == ["server", "create"]:
            labels = {}
            for i, arg in enumerate(rec["argv"]):
                text = None
                if arg == "--label" and i + 1 < len(rec["argv"]):
                    text = rec["argv"][i + 1]
                elif arg.startswith("--label="):
                    text = arg.split("=", 1)[1]
                if text and "=" in text:
                    k, v = text.split("=", 1)
                    labels[k] = v
            n = len(made)
            made.append({"id": 1001 + n, "name": value("--name", rec["argv"]) or "server-%d" % n,
                         "status": "running", "labels": labels,
                         "server_type": {"name": value("--type", rec["argv"])},
                         "public_net": {"ipv4": {"ip": "203.0.113.%d" % (10 + n)},
                                        "ipv6": {"ip": "2001:db8:%x::/64" % (n + 1)}},
                         "private_net": []})
    return made


LB = {"id": 77, "name": "i2c-api", "public_net": {"ipv4": {"ip": "203.0.113.100"},
                                                  "ipv6": {"ip": "2001:db8:ff::1"}},
      "labels": {}}
IMAGE = {"id": 424242, "type": "snapshot", "name": None, "description": "talos-v1.14.8",
         "labels": {"os": "talos", "version": "v1.14.8"}, "architecture": "x86",
         "status": "available"}

words = positionals()

if tool == "hcloud":
    noun, verb = (words + [None, None])[:2]
    if noun == "version":
        print("hcloud v1.62.0")
    elif noun == "server" and verb == "create":
        made = servers()[-1]
        if wants_json():
            print(json.dumps({"server": made, "action": {"id": 1, "status": "success"},
                              "next_actions": [], "root_password": None}))
        else:
            print("Server %d created" % made["id"])
            print("IPv4: %s" % made["public_net"]["ipv4"]["ip"])
            print("IPv6: %s" % made["public_net"]["ipv6"]["ip"])
    elif noun == "server" and verb in ("describe", "ip"):
        name = words[2] if len(words) > 2 else None
        found = [s for s in servers() if s["name"] == name or str(s["id"]) == name]
        if not found:
            sys.stderr.write("Server not found: %s\n" % name)
            sys.exit(1)
        if verb == "ip":
            print(found[0]["public_net"]["ipv4"]["ip"])
        elif wants_json():
            print(json.dumps(found[0]))
        else:
            fmt = value("-o") or value("--output") or ""
            if "IPv4" in fmt:
                print(found[0]["public_net"]["ipv4"]["ip"])
            else:
                print("ID: %d\nName: %s\nPublic Net:\n  IPv4:\n    IP: %s"
                      % (found[0]["id"], found[0]["name"], found[0]["public_net"]["ipv4"]["ip"]))
    elif noun == "server" and verb == "list":
        if wants_json():
            print(json.dumps(servers()))
        else:
            print("ID   NAME   STATUS   IPV4")
            for s in servers():
                print("%d   %s   running   %s" % (s["id"], s["name"], s["public_net"]["ipv4"]["ip"]))
    elif noun in ("load-balancer", "lb"):
        if verb == "create" and not wants_json():
            print("Load Balancer %d created\nIPv4: %s\nIPv6: %s"
                  % (LB["id"], LB["public_net"]["ipv4"]["ip"], LB["public_net"]["ipv6"]["ip"]))
        elif verb == "create":
            print(json.dumps({"load_balancer": LB, "action": {"id": 2, "status": "success"}}))
        elif verb == "list":
            print(json.dumps([LB]) if wants_json() else "ID   NAME   IPV4\n77   i2c-api   203.0.113.100")
        elif verb == "describe":
            fmt = value("-o") or value("--output") or ""
            print(json.dumps(LB) if wants_json() else
                  LB["public_net"]["ipv4"]["ip"] if "IPv4" in fmt else
                  "ID: 77\nName: i2c-api\nPublic Net:\n  IPv4: 203.0.113.100")
        else:
            print("Load Balancer 77 updated")
    elif noun == "image" and verb in ("list", "describe"):
        if wants_json():
            print(json.dumps([IMAGE] if verb == "list" else IMAGE))
        else:
            print("ID       TYPE       DESCRIPTION\n424242   snapshot   talos-v1.14.8")
    elif verb == "list":
        print("[]" if wants_json() else "ID   NAME")
    elif verb == "create":
        print(json.dumps({noun.replace("-", "_"): {"id": 5, "name": value("--name")}})
              if wants_json() else "%s 5 created" % noun)
elif tool == "talosctl":
    if words[:2] == ["gen", "config"]:
        out = value("-o") or value("--output-dir") or value("--output") or os.getcwd()
        os.makedirs(out, exist_ok=True)
        for name, kind in (("controlplane.yaml", "controlplane"), ("worker.yaml", "worker")):
            with open(os.path.join(out, name), "w") as f:
                f.write("version: v1alpha1\nmachine:\n  type: %s\ncluster: {}\n" % kind)
        with open(os.path.join(out, "talosconfig"), "w") as f:
            f.write("context: stand-in\ncontexts: {}\n")
    elif words[:2] == ["gen", "secrets"]:
        out = value("-o") or value("--output-file") or "secrets.yaml"
        with open(out, "w") as f:
            f.write("cluster: {}\n")
    elif words[:1] == ["kubeconfig"]:
        target = words[1] if len(words) > 1 else os.path.join(os.environ["HOME"], ".kube", "config")
        if os.path.isdir(target):
            target = os.path.join(target, "kubeconfig")
        os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
        with open(target, "w") as f:
            f.write("apiVersion: v1\nkind: Config\nclusters: []\n")
    elif words[:1] == ["version"]:
        print("Client:\n\tTag:         v1.14.8")
elif tool == "kubectl":
    def created_key(found):
        """What a `kubectl ate create` makes: the atespace by its name, the actor template of
        the install (one per install) by its kind."""
        if found[:2] != ["ate", "create"] or len(found) < 3:
            return None
        return tuple(found[2:4]) if found[2] == "atespace" else (found[2],)

    key = created_key(words)
    if key and len([rec for rec in calls() if rec["tool"] == "kubectl"
                    and created_key(positionals(rec["argv"])) == key]) > 1:
        sys.stderr.write("Error: rpc error: code = AlreadyExists desc = %s already exists\n"
                         % " ".join(key))
        sys.exit(1)
    if wants_json():
        print(json.dumps({"apiVersion": "v1", "kind": "List", "items": []}))
elif tool == "helm":
    if words[:1] == ["version"]:
        print('version.BuildInfo{Version:"v3.19.0"}')
elif tool == "git":
    if clone_target(args):
        given, target = clone_target(args)
        if os.path.exists(target) and not (os.path.isdir(target) and not os.listdir(target)):
            sys.stderr.write("fatal: destination path '%s' already exists and is not an empty "
                             "directory.\n" % given)
            sys.exit(128)
        os.makedirs(os.path.join(target, ".git"), exist_ok=True)
        with open(os.path.join(target, "go.mod"), "w") as f:
            f.write("module go.ate.dev/substrate\n\ngo 1.26\n")
        sys.stderr.write("Cloning into '%s'...\n" % os.path.basename(target))
    elif git_words(args)[:1] == ["rev-parse"]:
        print("16a64bfc" + "0" * 32)
elif tool == "go":
    go_words = [w for i, w in enumerate(args) if not w.startswith("-")
                and not (i > 0 and args[i - 1] in ("-C", "-o"))]
    copy_to = None
    if go_words[:1] == ["version"]:
        print("go version go1.26.0 linux/amd64")
    elif go_words[:1] == ["build"]:
        out = value("-o")
        package = go_words[-1] if len(go_words) > 1 else "."
        copy_to = os.path.join(go_cwd(args), out or os.path.basename(package.rstrip("/")))
        if os.path.isdir(copy_to):
            copy_to = os.path.join(copy_to, os.path.basename(package.rstrip("/")))
    elif go_words[:1] == ["install"]:
        package = (go_words[-1] if len(go_words) > 1 else ".").split("@")[0]
        folder = os.environ.get("GOBIN") or os.path.join(
            os.environ.get("GOPATH") or os.path.join(os.environ["HOME"], "go"), "bin")
        copy_to = os.path.join(folder, os.path.basename(package.rstrip("/")))
    if copy_to:
        os.makedirs(os.path.dirname(os.path.abspath(copy_to)), exist_ok=True)
        with open(os.path.abspath(sys.argv[0])) as f:
            body = f.read().split("\n", 1)[1]
        with open(copy_to, "w") as f:
            f.write("#!%s\nSTANDIN_BIN = %r\n%s" % (sys.executable, here, body))
        os.chmod(copy_to, 0o755)
'''


def run_install(*args, env=None, cwd=None, timeout=300):
    return subprocess.run(
        [sys.executable, str(INSTALL), *args],
        capture_output=True, text=True, cwd=cwd or REPO_ROOT, env=env, timeout=timeout,
    )


def example_config():
    return yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))


def yaml_docs(path: Path):
    """The documents of a YAML or JSON file; an unreadable file gives none."""
    try:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".json":
            return [json.loads(text)]
        return [doc for doc in yaml.safe_load_all(text) if doc is not None]
    except (UnicodeDecodeError, yaml.YAMLError, ValueError):
        return []


def files_under(folder: Path):
    return [p for p in sorted(folder.rglob("*")) if p.is_file()]


def machine_configs(folder: Path):
    """The Talos machine configs under folder: each file with a `version: v1alpha1` document
    that has a `machine` section, with the type of that machine."""
    found = []
    for path in files_under(folder):
        if path.suffix not in (".yaml", ".yml", ""):
            continue
        for doc in yaml_docs(path):
            if isinstance(doc, dict) and doc.get("version") == "v1alpha1" \
                    and isinstance(doc.get("machine"), dict):
                found.append((path, doc["machine"].get("type")))
                break
    return found


def setting_groups(node):
    """Each group of settings in a document: an env list (`name` with `value` or `valueFrom`)
    as one group, and each mapping's scalar entries as one group. A setting is name -> value,
    where a value taken from a Secret is the mapping {'valueFrom': ...}."""
    groups = []
    stack = [node]
    while stack:
        item = stack.pop()
        if isinstance(item, list):
            env = {}
            for entry in item:
                if isinstance(entry, dict) and isinstance(entry.get("name"), str) \
                        and ("value" in entry or "valueFrom" in entry):
                    env[entry["name"]] = (entry["value"] if "value" in entry
                                          else {"valueFrom": entry["valueFrom"]})
            if env:
                groups.append(env)
            stack.extend(item)
        elif isinstance(item, dict):
            scalars = {k: v for k, v in item.items()
                       if isinstance(k, str) and not isinstance(v, (dict, list))}
            if scalars:
                groups.append(scalars)
            stack.extend(item.values())
    return groups


def scalars_of(node):
    stack, found = [node], []
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
        elif isinstance(item, str):
            found.append(item)
    return found


def substrate_values(folder: Path):
    """The Substrate values under folder: each group of settings that selects Substrate's
    storage backend, with the file it came from, and every document of those files."""
    groups, docs = [], []
    for path in files_under(folder):
        if path.suffix not in (".yaml", ".yml", ".json"):
            continue
        file_docs = yaml_docs(path)
        file_groups = [g for doc in file_docs for g in setting_groups(doc) if BACKEND in g]
        if file_groups:
            groups += [(path.relative_to(folder), g) for g in file_groups]
            docs += file_docs
    return groups, docs


def holds_bucket(text, bucket):
    """True when text names the bucket: the bucket itself, or an address or a snapshot location
    with the bucket as a whole segment (s3://<bucket>/..., <endpoint>/<bucket>)."""
    return text == bucket or re.search(r"(^|[/:])%s(/|$)" % re.escape(bucket), text) is not None


def render(config):
    """Render config into a new temporary folder; give (the call, the out folder, the cleanup)."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    config_path = root / "config.yaml"
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    out = root / "out"
    done = run_install("render", "--config", str(config_path), "--out", str(out))
    return done, out, tmp


class TestMachineConfigs(unittest.TestCase):
    """The Talos machine configs that `install.py render` writes for the example config."""

    @classmethod
    def setUpClass(cls):
        cls.done, cls.out, cls._tmp = render(example_config())
        cls.configs = machine_configs(cls.out) if cls.out.is_dir() else []

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)

    def test_render_writes_a_machine_config_for_each_role(self):
        """Scenario: The machine configs validate for the cloud
        Fails when: render writes no Talos machine config for a control plane or none for a
        worker, so the validation below would pass on no config at all.
        """
        types = sorted({kind for _, kind in self.configs if kind})
        self.assertEqual([t for t in ("controlplane", "worker") if t not in types], [],
                         "machine configs found: %s" % [(str(p), k) for p, k in self.configs])

    def test_each_machine_config_validates_for_the_cloud(self):
        """Scenario: The machine configs validate for the cloud
        Fails when: a machine config that render writes does not pass
        `talosctl validate --mode cloud`, or render writes none, or talosctl is missing in CI.
        """
        talosctl = shutil.which("talosctl")
        if talosctl is None:
            if "CI" in os.environ:
                self.fail("talosctl is not on the PATH")
            self.skipTest("talosctl is not on the PATH")
        self.assertTrue(self.configs, "render wrote no Talos machine config")
        faults = []
        for path, _ in self.configs:
            done = subprocess.run([talosctl, "validate", "--config", str(path), "--mode", "cloud"],
                                  capture_output=True, text=True, timeout=120)
            if done.returncode != 0:
                faults.append("%s: %s" % (path.name, (done.stdout + done.stderr).strip()))
        self.assertEqual(faults, [])

    def test_each_machine_config_fits_in_hetzner_user_data(self):
        """Scenario: The machine configs validate for the cloud (Done when: the Talos configs
        that the servers get as hcloud user data)
        Fails when: a machine config is larger than Hetzner's 32 KiB of user data, as one
        written with the examples and the docs of `talosctl gen config` is, or render writes
        none.
        """
        self.assertTrue(self.configs, "render wrote no Talos machine config")
        too_big = ["%s: %d bytes" % (p.name, p.stat().st_size) for p, _ in self.configs
                   if p.stat().st_size > USER_DATA_LIMIT]
        self.assertEqual(too_big, [])

    def test_no_machine_config_pins_kubernetes_below_1_36(self):
        """Scenario: The machine configs validate for the cloud (the requirement's Kubernetes
        1.36 or later)
        Fails when: a machine config names a Kubernetes image older than 1.36 (a config that
        names none runs Talos v1.14.8's default, Kubernetes 1.37.1), or render writes none.
        """
        self.assertTrue(self.configs, "render wrote no Talos machine config")
        old = []
        for path, _ in self.configs:
            for match in KUBERNETES_IMAGE.finditer(path.read_text(encoding="utf-8")):
                if (int(match.group(1)), int(match.group(2))) < KUBERNETES_FLOOR:
                    old.append("%s: %s" % (path.name, match.group(0)))
        self.assertEqual(old, [])


class TestRenderKeepsTheTalosFilesPrivate(unittest.TestCase):
    """The modes of the Talos folder and files that `install.py render` writes for the example
    config (the requirement The cluster's keys are readable by the owner only). Render runs
    with the umask 022, so a file that render does not make private comes out readable by
    every user."""

    @classmethod
    def setUpClass(cls):
        old = os.umask(0o022)
        try:
            cls.done, cls.out, cls._tmp = render(example_config())
        finally:
            os.umask(old)
        cls.talos = cls.out / "talos"

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertTrue(self.talos.is_dir(), "render wrote no Talos folder")

    def test_the_talos_folder_has_mode_0700(self):
        """Scenario: Render keeps the Talos files private
        Fails when: the Talos folder that render writes has another mode than 0700, so another
        user of the machine can list or enter it.
        """
        self.assertEqual(oct(stat.S_IMODE(self.talos.stat().st_mode)), oct(0o700))

    def test_each_talos_file_has_mode_0600(self):
        """Scenario: Render keeps the Talos files private
        Fails when: a file in the Talos folder (a machine config or the talosconfig, which
        hold the cluster's keys) has another mode than 0600, or the folder holds no
        controlplane.yaml, worker.yaml or talosconfig.
        """
        names = sorted(p.name for p in self.talos.iterdir())
        self.assertEqual([n for n in ("controlplane.yaml", "talosconfig", "worker.yaml")
                          if n not in names], [], names)
        wrong = ["%s: %s" % (p.name, oct(stat.S_IMODE(p.stat().st_mode)))
                 for p in sorted(self.talos.iterdir())
                 if stat.S_IMODE(p.stat().st_mode) != 0o600]
        self.assertEqual(wrong, [])


class SubstrateValuesCase(unittest.TestCase):
    """The Substrate values that `install.py render` writes for one config."""

    CONFIG = None  # set by each subclass

    @classmethod
    def setUpClass(cls):
        cls.done, cls.out, cls._tmp = render(cls.CONFIG)
        cls.groups, cls.docs = substrate_values(cls.out) if cls.out.is_dir() else ([], [])

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertTrue(self.groups, "render wrote no Substrate values: no file sets %s"
                        % BACKEND)

    def assert_each_group(self, check, what):
        wrong = ["%s: %s" % (path, {k: group.get(k) for k in (BACKEND, ENDPOINT, PATH_STYLE)})
                 for path, group in self.groups if not check(group)]
        self.assertEqual(wrong, [], what)


class TestSubstrateValuesOfTheExample(SubstrateValuesCase):
    CONFIG = example_config()

    def test_values_set_the_s3_backend(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: the Substrate values keep the default GCS backend: `ATE_STORAGE_BACKEND`
        is not `s3`.
        """
        self.assert_each_group(lambda g: g.get(BACKEND) == "s3", "the backend is not s3")

    def test_values_set_the_endpoint_of_the_config(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: `AWS_ENDPOINT_URL` beside the backend is not the config's
        `storage.endpoint`, https://fsn1.your-objectstorage.com.
        """
        self.assert_each_group(
            lambda g: g.get(ENDPOINT) == "https://fsn1.your-objectstorage.com",
            "the endpoint is not the config's")

    def test_values_set_path_style_addressing(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: `AWS_S3_USE_PATH_STYLE` beside the backend is not true, so the client
        would address the bucket in the host name.
        """
        self.assert_each_group(lambda g: str(g.get(PATH_STYLE)).lower() == "true",
                               "path-style addressing is not on")

    def test_values_name_the_bucket_of_the_config(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: no setting of the Substrate values names the config's bucket
        `i2c-snapshots` (as the bucket name or the bucket of the snapshot location).
        """
        names = [s for s in scalars_of(self.docs) if holds_bucket(s, "i2c-snapshots")]
        self.assertTrue(names, "no setting names the bucket i2c-snapshots")

    def test_values_hold_no_key(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: the Substrate values set `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY`
        to a literal value (as Substrate's kind overlay does) in place of a reference to a
        Kubernetes Secret.
        """
        literal = []
        for doc in self.docs:
            for group in setting_groups(doc):
                for name in KEY_NAMES:
                    value = group.get(name)
                    if isinstance(value, (str, int)) and str(value).strip():
                        literal.append("%s is set to a literal value" % name)
        self.assertEqual(literal, [])


class TestSubstrateValuesOfAnotherConfig(SubstrateValuesCase):
    """A config with another endpoint and bucket: the values follow the config, not the
    example."""

    CONFIG = dict(example_config(), storage=dict(
        example_config()["storage"], endpoint="https://hel1.your-objectstorage.com",
        region="hel1", bucket="team-snaps-7"))

    def test_values_follow_the_endpoint_of_the_config(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: the endpoint of the values stays the example's while the config names
        https://hel1.your-objectstorage.com.
        """
        self.assert_each_group(
            lambda g: g.get(ENDPOINT) == "https://hel1.your-objectstorage.com",
            "the endpoint is not the config's")

    def test_values_follow_the_bucket_of_the_config(self):
        """Scenario: The Substrate values point at the bucket
        Fails when: no setting of the values names the bucket `team-snaps-7` of the config,
        or one still names the example's bucket `i2c-snapshots`.
        """
        scalars = scalars_of(self.docs)
        self.assertTrue([s for s in scalars if holds_bucket(s, "team-snaps-7")],
                        "no setting names the bucket team-snaps-7")
        self.assertEqual([s for s in scalars if holds_bucket(s, "i2c-snapshots")], [])


class StandIns:
    """A temporary root with HOME, an install config, a secrets file and a folder of stand-ins
    first on PATH. `fail` maps a tool to the text its call must hold to fail, and its lines.
    `linger`: the seconds each stand-in lives on after it closed its output (None: none)."""

    def __init__(self, config, fail=None, linger=None):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.install = self.root / "install"
        self.install.mkdir()
        self.config = self.install / "config.yaml"
        self.config.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        self.secrets = self.root / "secrets.yaml"
        self.secrets.write_text(yaml.safe_dump(SECRETS), encoding="utf-8")
        self.log = self.root / "calls.jsonl"
        self.log.write_text("", encoding="utf-8")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        (bin_dir / "standin.json").write_text(
            json.dumps({"log": str(self.log), "fail": fail or {}, "linger": linger}),
            encoding="utf-8")
        for name in STANDIN_TOOLS:
            path = bin_dir / name
            path.write_text("#!%s\n%s" % (sys.executable, STANDIN), encoding="utf-8")
            path.chmod(0o755)
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("KUBECONFIG", "TALOSCONFIG", "HCLOUD_CONTEXT", "HCLOUD_CONFIG")}
        self.env.update({"PATH": "%s%s%s" % (bin_dir, os.pathsep, os.environ.get("PATH", "")),
                         "HOME": str(self.home), "HCLOUD_TOKEN": SECRETS["hcloud_token"]})

    def run(self, *args):
        return run_install(*args, env=self.env, cwd=self.root, timeout=300)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def close(self):
        self._tmp.cleanup()


def words(argv):
    """The words of a call that are no flag (and, for the flags known to take a value, not
    their value either)."""
    takes_value = {"--type", "--location", "--datacenter", "--image", "--name", "--label",
                   "--user-data-from-file", "--ssh-key", "--network", "--firewall",
                   "--placement-group", "-o", "--output", "--nodes", "-n", "--endpoints", "-e",
                   "--talosconfig", "--kubeconfig", "--namespace", "--context",
                   "--poll-interval", "--config"}
    found, skip = [], False
    for arg in argv:
        if skip:
            skip = False
        elif arg in takes_value:
            skip = True
        elif not arg.startswith("-"):
            found.append(arg)
    return found


def flag(argv, name):
    for i, arg in enumerate(argv):
        if arg == name and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith(name + "="):
            return arg.split("=", 1)[1]
    return None


def is_server_create(call):
    return call["tool"] == "hcloud" and words(call["argv"])[:2] == ["server", "create"]


def is_bootstrap(call):
    return call["tool"] == "talosctl" and words(call["argv"])[:1] == ["bootstrap"]


def cluster_config():
    """The example config with Hetzner settings of the test's own, so that a command line that
    copies the example's values shows."""
    config = example_config()
    return dict(config, hetzner=dict(config["hetzner"], location="nbg1", server_type="cpx31",
                                     control_planes=1, workers=2))


def failing_lines(tag):
    """Twelve lines of a failing tool's output that do not name the tool; the last two are the
    ones the error must show."""
    lines = ["step %02d of the stand-in run %s" % (i, tag) for i in range(1, 11)]
    lines += ["error: quota exceeded for this project (%s)" % tag,
              "giving up after 3 tries (%s)" % tag]
    return lines


def names_tool(output, tool):
    return re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(tool), output) is not None


class TestClusterCallsTheToolsInOrder(unittest.TestCase):
    """`install.py cluster` with stand-ins for hcloud and talosctl that all succeed."""

    @classmethod
    def setUpClass(cls):
        cls.box = StandIns(cluster_config())
        cls.done = cls.box.run("cluster", "--config", str(cls.box.config))
        cls.calls = cls.box.calls()

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def output(self):
        return "exit %d\n%s%s\ncalls: %s" % (
            self.done.returncode, self.done.stdout, self.done.stderr,
            [" ".join([c["tool"]] + c["argv"]) for c in self.calls])

    def test_cluster_exits_0(self):
        """Scenario: Done when: `install.py cluster` calls hcloud and talosctl in order with
        stand-ins
        Fails when: `install.py cluster` exits other than 0 when every outside tool succeeds.
        """
        self.assertEqual(self.done.returncode, 0, self.output())

    def test_cluster_creates_each_server_of_the_config(self):
        """Scenario: Done when: `install.py cluster` calls hcloud and talosctl in order with
        stand-ins
        Fails when: cluster does not create one server for each control plane and each worker
        of the config (1 and 2: three servers), or creates more.
        """
        self.assertEqual(len([c for c in self.calls if is_server_create(c)]), 3, self.output())

    def test_each_server_has_the_type_and_location_of_the_config(self):
        """Scenario: Done when: `install.py cluster` calls hcloud and talosctl in order with
        stand-ins
        Fails when: a server is created with another type than the config's `cpx31` or in
        another location than the config's `nbg1`, or none is created.
        """
        creates = [c for c in self.calls if is_server_create(c)]
        self.assertTrue(creates, self.output())
        wrong = []
        for call in creates:
            where = flag(call["argv"], "--location") or flag(call["argv"], "--datacenter") or ""
            if flag(call["argv"], "--type") != "cpx31" or where.split("-")[0] != "nbg1":
                wrong.append(" ".join(call["argv"]))
        self.assertEqual(wrong, [])

    def test_talos_is_bootstrapped_once_after_every_server_is_created(self):
        """Scenario: Done when: `install.py cluster` calls hcloud and talosctl in order with
        stand-ins
        Fails when: `talosctl bootstrap` runs before the last `hcloud server create`, runs
        more than once (Talos refuses a second bootstrap of etcd), or does not run.
        """
        creates = [i for i, c in enumerate(self.calls) if is_server_create(c)]
        boots = [i for i, c in enumerate(self.calls) if is_bootstrap(c)]
        self.assertTrue(creates, self.output())
        self.assertEqual(len(boots), 1, self.output())
        self.assertGreater(boots[0], max(creates), self.output())

    def test_cluster_writes_kubeconfig_and_talosconfig_beside_the_config(self):
        """Scenario: Done when: `install.py cluster` calls hcloud and talosctl in order with
        stand-ins (the interface sheet: writes `kubeconfig` and `talosconfig` beside the
        config)
        Fails when: after cluster, the folder of the config holds no `kubeconfig` or no
        `talosconfig`.
        """
        missing = [name for name in ("kubeconfig", "talosconfig")
                   if not (self.box.install / name).is_file()]
        self.assertEqual(missing, [], self.output())


class TestClusterKeepsItsKeysPrivate(unittest.TestCase):
    """The modes of `kubeconfig` and `talosconfig` that `install.py cluster` writes beside the
    config, with stand-ins that all succeed. Cluster runs with the umask 022, so a file that
    cluster does not make private comes out readable by every user."""

    @classmethod
    def setUpClass(cls):
        cls.box = StandIns(cluster_config())
        old = os.umask(0o022)
        try:
            cls.done = cls.box.run("cluster", "--config", str(cls.box.config))
        finally:
            os.umask(old)

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def test_cluster_writes_kubeconfig_and_talosconfig_with_mode_0600(self):
        """Scenario: Render keeps the Talos files private (the requirement also names the
        `kubeconfig` and `talosconfig` that `install.py cluster` writes)
        Fails when: the `kubeconfig` or the `talosconfig` that cluster writes beside the
        config has another mode than 0600, or cluster writes either of them not at all.
        """
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        modes = {}
        for name in ("kubeconfig", "talosconfig"):
            path = self.box.install / name
            modes[name] = oct(stat.S_IMODE(path.stat().st_mode)) if path.is_file() else None
        self.assertEqual(modes, {"kubeconfig": oct(0o600), "talosconfig": oct(0o600)})


# The files that a watched in-process run must never let another user read, and what was seen
# of them; empty when no run is watched. Python cannot remove an audit hook, so the hook stays
# for the rest of the process and does nothing while this list is empty.
_WATCHED = []
_HOOKED = []


def _watch_modes(event, args):
    """An audit hook: at each audited operation of a watched run (each open, chmod, copy,
    rename and start of a process, before it acts), note each watched file that exists with a
    group or other permission bit."""
    if not _WATCHED:
        return
    paths, seen = _WATCHED[-1]
    for path in paths:
        try:
            mode = stat.S_IMODE(os.lstat(path).st_mode)
        except OSError:
            continue
        if mode & 0o077:
            seen.setdefault(path.name, []).append("%s at %s" % (oct(mode), event))


class TestClusterNeverLetsItsKeysBeRead(unittest.TestCase):
    """The modes of `kubeconfig` and `talosconfig` beside the config during the whole of
    `install.py cluster`, not only at its end: a key file that exists for a moment with mode
    0644 before a chmod can be read by another user of the machine in that moment.

    Cluster runs in this process, through its `main` (cluster_in_process), with the umask 022
    and stand-ins that all succeed. An audit hook (sys.addaudithook) looks at the two files at
    each audited operation of the run, before the operation acts: a chmod that narrows a file
    from 0644 shows the file at 0644, and a file that talosctl wrote shows its mode at the next
    operation of install.py. No sleep and no race: the hook runs inside the operations."""

    @classmethod
    def setUpClass(cls):
        if not _HOOKED:
            sys.addaudithook(_watch_modes)
            _HOOKED.append(True)
        cls.box = StandIns(cluster_config())
        cls.seen = {}
        paths = [cls.box.install / "kubeconfig", cls.box.install / "talosconfig"]
        old = os.umask(0o022)
        _WATCHED.append((paths, cls.seen))
        try:
            cls.code, cls.stderr, _ = cluster_in_process(cls.box)
        finally:
            _WATCHED.pop()
            os.umask(old)
        # The end of the run is a moment too.
        for path in paths:
            if path.is_file() and stat.S_IMODE(path.stat().st_mode) & 0o077:
                cls.seen.setdefault(path.name, []).append(
                    "%s at the end" % oct(stat.S_IMODE(path.stat().st_mode)))

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def test_kubeconfig_never_exists_with_a_group_or_other_bit(self):
        """Scenario: Render keeps the Talos files private (the requirement also names the
        `kubeconfig` that `install.py cluster` writes with mode 0600)
        Fails when: at any moment of cluster under the umask 022, the `kubeconfig` beside the
        config exists with a group or other permission bit (such as 0644 between talosctl's
        write and a later chmod), or cluster does not exit 0 and write it.
        """
        self.assertEqual(self.code, 0, self.stderr)
        self.assertTrue((self.box.install / "kubeconfig").is_file(), self.stderr)
        self.assertEqual(self.seen.get("kubeconfig", []), [])

    def test_talosconfig_never_exists_with_a_group_or_other_bit(self):
        """Scenario: Render keeps the Talos files private (the requirement also names the
        `talosconfig` that `install.py cluster` writes with mode 0600)
        Fails when: at any moment of cluster under the umask 022, the `talosconfig` beside the
        config exists with a group or other permission bit (such as 0644 between its copy and
        a later chmod), or cluster does not exit 0 and write it.
        """
        self.assertEqual(self.code, 0, self.stderr)
        self.assertTrue((self.box.install / "talosconfig").is_file(), self.stderr)
        self.assertEqual(self.seen.get("talosconfig", []), [])


class TestAnOutsideToolFails(unittest.TestCase):
    """An outside tool that fails ends `install.py` with exit 3, its name and its last lines."""

    def run_failing(self, tool, match, *args):
        lines = failing_lines("c4e%s" % len(tool))
        box = StandIns(cluster_config(),
                       fail={tool: {"match": match, "lines": lines, "code": 1}})
        self.addCleanup(box.close)
        if args[0] == "apply":
            # What `install.py cluster` leaves beside the config, so apply finds its cluster.
            for name in ("kubeconfig", "talosconfig"):
                (box.install / name).write_text("stand-in: true\n", encoding="utf-8")
        done = box.run(*args, "--config", str(box.config),
                       *(("--secrets", str(box.secrets)) if args[0] == "apply" else ()))
        return done, lines, box.calls()

    def assert_named_failure(self, done, tool, lines):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 3, output)
        self.assertTrue(names_tool(done.stderr, tool),
                        "the error does not name %s: %s" % (tool, done.stderr))
        for line in lines[-2:]:
            self.assertIn(line, done.stderr)

    def test_apply_exits_3_and_names_helm_with_its_last_lines(self):
        """Scenario: An outside tool fails
        Fails when: `install.py apply` with a helm that exits 1 does not exit 3, or its error
        does not name `helm` or lacks the last two lines of helm's output (or apply never
        calls helm, and so exits 0).
        """
        done, lines, calls = self.run_failing("helm", "", "apply")
        self.assert_named_failure(done, "helm", lines)

    def test_cluster_exits_3_and_names_hcloud_when_a_server_create_fails(self):
        """Scenario: An outside tool fails (the requirement The install command: hcloud)
        Fails when: `install.py cluster` with an `hcloud server create` that exits 1 does not
        exit 3, or its error does not name `hcloud` with the last two lines of its output.
        """
        done, lines, calls = self.run_failing("hcloud", "server create", "cluster")
        self.assert_named_failure(done, "hcloud", lines)

    def test_cluster_bootstraps_nothing_after_a_failed_server_create(self):
        """Scenario: An outside tool fails (the requirement The install command: hcloud)
        Fails when: after an `hcloud server create` fails, cluster still runs
        `talosctl bootstrap`, or the failed create was never called.
        """
        done, lines, calls = self.run_failing("hcloud", "server create", "cluster")
        self.assertTrue([c for c in calls if is_server_create(c)],
                        "cluster made no hcloud server create: %s" % (done.stdout + done.stderr))
        self.assertEqual([c for c in calls if is_bootstrap(c)], [])

    def test_cluster_exits_3_and_names_talosctl_when_the_bootstrap_fails(self):
        """Scenario: An outside tool fails (the requirement The install command: talosctl)
        Fails when: `install.py cluster` with a `talosctl bootstrap` that exits 1 does not
        exit 3, or its error does not name `talosctl` with the last two lines of its output.
        """
        done, lines, calls = self.run_failing("talosctl", "bootstrap", "cluster")
        self.assert_named_failure(done, "talosctl", lines)


# What talosctl prints while the Talos API of a new node does not answer yet, one line for each
# kind of error that the requirement Cluster waits for new Talos nodes names. Each line carries
# its own kind only: no line holds gRPC's `code = Unavailable` but the line of a service that
# is not yet available, so each line tests its own path of the retry and no line passes on the
# words of another (F150).
NODE_BOOTING = {
    "refused": 'error executing bootstrap: dial tcp 203.0.113.10:50000: connect: '
               'connection refused',
    "timed out": 'error executing bootstrap: dial tcp 203.0.113.10:50000: i/o timeout',
    "timed out (deadline)": 'error executing bootstrap: rpc error: code = DeadlineExceeded '
                            'desc = context deadline exceeded',
    "unreachable": 'error executing bootstrap: dial tcp 203.0.113.10:50000: connect: '
                   'network is unreachable',
    "unreachable (no route)": 'error executing bootstrap: dial tcp 203.0.113.10:50000: '
                              'connect: no route to host',
    "reset": 'error executing bootstrap: read tcp 198.51.100.7:41822->203.0.113.10:50000: '
             'read: connection reset by peer',
    "closed early": 'error executing bootstrap: error reading server preface: EOF',
    "service not yet available": 'error executing bootstrap: rpc error: code = Unavailable '
                                 'desc = the service is currently unavailable',
}


def is_kubeconfig(call):
    return call["tool"] == "talosctl" and words(call["argv"])[:1] == ["kubeconfig"]


def cluster_in_process(box):
    """Run `install.py cluster` of a StandIns box through install.py's `main` in this process,
    with the box's environment and `time.sleep` replaced by a recorder (install.py is loaded
    inside the replacement, so a `from time import sleep` gets the recorder too). Return the
    exit code, the error output and the pauses in seconds.

    The recorder takes only a sleep that install.py's own code calls, known by the module of
    the calling frame, and never sleeps it. Every other sleep is really slept: on a Python
    before 3.14 `subprocess` sleeps in short steps while it waits for a child with a timeout,
    and those waits are no pause of install.py."""
    pauses = []
    stderr = io.StringIO()
    real_sleep = time.sleep
    spec = importlib.util.spec_from_file_location("i2c_install_wait", INSTALL)
    install = importlib.util.module_from_spec(spec)

    def sleep(seconds):
        caller = inspect.currentframe().f_back
        if caller is not None and caller.f_globals is vars(install):
            pauses.append(seconds)
        else:
            real_sleep(seconds)

    with mock.patch.dict(os.environ, box.env, clear=True), \
            mock.patch("time.sleep", new=sleep), \
            contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(install)
        try:
            code = install.main(["cluster", "--config", str(box.config)])
        except SystemExit as exit_:
            code = exit_.code
    return code, stderr.getvalue(), pauses


class TestClusterWaitsForNewTalosNodes(unittest.TestCase):
    """`install.py cluster` against Talos nodes whose API does not answer yet (the requirement
    Cluster waits for new Talos nodes)."""

    def cluster(self, match, line, times=None):
        """Run cluster with a talosctl that fails on the calls holding `match` with `line`
        (on the first `times` of them; None: on each). Return the exit code, the error output,
        the pauses and the calls."""
        failure = {"match": match, "lines": [line], "code": 1}
        if times is not None:
            failure["times"] = times
        box = StandIns(cluster_config(), fail={"talosctl": failure})
        self.addCleanup(box.close)
        code, stderr, pauses = cluster_in_process(box)
        return code, stderr, pauses, box.calls()

    def test_a_bootstrap_that_fails_once_on_a_connection_error_goes_on_to_exit_0(self):
        """Scenario: A node that is still booting is waited for
        Fails when: `install.py cluster` whose first `talosctl bootstrap` fails on one kind of
        error that the requirement names (a connection refused, timed out, unreachable, reset
        or closed early, or a service not yet available), with no word of another kind in its
        line, and whose second succeeds does not exit 0 (it gives up on a node that is still
        booting).
        """
        for kind, line in NODE_BOOTING.items():
            with self.subTest(kind):
                code, stderr, pauses, calls = self.cluster("bootstrap", line, times=1)
                self.assertEqual(code, 0, stderr)

    def test_a_refused_bootstrap_runs_again_after_a_pause_of_10_s(self):
        """Scenario: A node that is still booting is waited for
        Fails when: after one refused `talosctl bootstrap`, cluster does not run bootstrap
        exactly twice with one pause of 10 s between (no second try, more tries than needed,
        or another pause than the requirement's 10 seconds).
        """
        code, stderr, pauses, calls = self.cluster("bootstrap", NODE_BOOTING["refused"],
                                                   times=1)
        self.assertEqual((len([c for c in calls if is_bootstrap(c)]), pauses), (2, [10]),
                         stderr)

    def test_a_refused_kubeconfig_is_waited_for_too(self):
        """Scenario: A node that is still booting is waited for (the requirement names
        `talosctl kubeconfig` beside bootstrap)
        Fails when: cluster whose first `talosctl kubeconfig` fails on a refused connection
        does not run kubeconfig a second time and exit 0.
        """
        code, stderr, pauses, calls = self.cluster("kubeconfig", NODE_BOOTING["refused"],
                                                   times=1)
        self.assertEqual((code, len([c for c in calls if is_kubeconfig(c)])), (0, 2), stderr)

    def test_a_bootstrap_refused_each_time_stops_after_60_tries_with_exit_3(self):
        """Scenario: A node that is still booting is waited for (the limit of the
        requirement: up to 60 times)
        Fails when: cluster against a node whose `talosctl bootstrap` is refused on every call
        does not stop with exit 3 after exactly 60 tries (it waits for ever, stops early, or
        exits 0).
        """
        code, stderr, pauses, calls = self.cluster("bootstrap", NODE_BOOTING["refused"])
        self.assertEqual((code, len([c for c in calls if is_bootstrap(c)])), (3, 60), stderr)

    def test_another_bootstrap_failure_exits_3_naming_talosctl_with_no_second_try(self):
        """Scenario: Another talosctl failure stops at once
        Fails when: cluster whose `talosctl bootstrap` fails with an error that is no
        connection error (a quota error) runs bootstrap a second time, pauses, or does not
        exit 3 with `talosctl` named in its error.
        """
        line = failing_lines("b7d")[-2]
        code, stderr, pauses, calls = self.cluster("bootstrap", line)
        self.assertEqual(
            (code, names_tool(stderr, "talosctl"), len([c for c in calls if is_bootstrap(c)]),
             pauses),
            (3, True, 1, []), stderr)


class TestClusterInProcessRecordsOnlyThePausesOfInstall(unittest.TestCase):
    """The recorder of cluster_in_process, which the tests of the wait read."""

    def test_the_waits_of_subprocess_for_its_children_are_no_pause(self):
        """Scenario: A node that is still booting is waited for (the pauses its tests read)
        Fails when: a cluster run with every tool answering at once, by stand-ins that end a
        moment after they close their output so that `subprocess` has to wait for each,
        gives back a pause from cluster_in_process (the recorder takes the short sleeps that
        `subprocess` makes in its wait for a child, on a Python before 3.14, as pauses of
        install.py), or does not exit 0 (the recorder broke those waits).
        """
        box = StandIns(cluster_config(), linger=0.1)
        self.addCleanup(box.close)
        code, stderr, pauses = cluster_in_process(box)
        self.assertEqual((code, pauses), (0, []), stderr)


def is_ate_create(call, noun):
    found = words(call["argv"])
    return call["tool"] == "kubectl" and found[:3] == ["ate", "create", noun]


def names_actor_template(call):
    """True when a kubectl call names the actor template: by its noun or by its file."""
    return call["tool"] == "kubectl" and any(
        arg == "actor-template" or arg.endswith("actor-template.yaml") for arg in call["argv"])


class TestApplyRunsAgain(unittest.TestCase):
    """`install.py apply` twice on one cluster. The stand-in kubectl answers a second
    `kubectl ate create` of the atespace or the actor template with AlreadyExists, as
    Substrate's API does."""

    @classmethod
    def setUpClass(cls):
        cls.box = StandIns(cluster_config())
        # What `install.py cluster` leaves beside the config, so apply finds its cluster.
        for name in ("kubeconfig", "talosconfig"):
            (cls.box.install / name).write_text("stand-in: true\n", encoding="utf-8")
        args = ("apply", "--config", str(cls.box.config), "--secrets", str(cls.box.secrets))
        cls.first = cls.box.run(*args)
        cls.first_count = len(cls.box.calls())
        cls.second = cls.box.run(*args)
        cls.second_calls = cls.box.calls()[cls.first_count:]

    @classmethod
    def tearDownClass(cls):
        cls.box.close()

    def output(self):
        return "first: exit %d\n%s\nsecond: exit %d\n%s\nsecond calls: %s" % (
            self.first.returncode, self.first.stderr, self.second.returncode,
            self.second.stderr, [" ".join([c["tool"]] + c["argv"]) for c in self.second_calls])

    def test_a_second_apply_exits_0(self):
        """Scenario: A second apply goes through
        Fails when: a second `install.py apply` on the same cluster exits other than 0 when
        Substrate answers its create of the existing atespace and actor template with
        AlreadyExists, or never reaches that create.
        """
        self.assertEqual(self.first.returncode, 0, self.output())
        self.assertTrue([c for c in self.second_calls if is_ate_create(c, "atespace")],
                        self.output())
        self.assertEqual(self.second.returncode, 0, self.output())

    def test_a_second_apply_leaves_the_actor_template_as_it_is(self):
        """Scenario: A second apply goes through (the existing actor template is left as it is)
        Fails when: a second apply deletes, replaces or applies over the existing actor
        template: a kubectl call names it other than by `kubectl ate create actor-template`.
        """
        self.assertEqual(self.first.returncode, 0, self.output())
        touched = [" ".join(c["argv"]) for c in self.second_calls
                   if names_actor_template(c) and not is_ate_create(c, "actor-template")]
        self.assertEqual(touched, [], self.output())


if __name__ == "__main__":
    unittest.main()

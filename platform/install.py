#!/usr/bin/env python3
"""Check, render, build and apply one install of the hosted platform.

Usage: python3 platform/install.py check|render|cluster|apply ...

  check  --config FILE                     validate the install config, one line per fault
  render --config FILE --out DIR           write every generated file; no network
  cluster --config FILE                    create the cluster (built by a later slice)
  apply  --config FILE --secrets FILE      render, then kubectl apply and create the Secrets

Exit codes: 0 done; 1 the config or the secrets file is wrong (each fault on its own line), or the
secrets file is inside a git checkout; 2 a wrong call (usage printed); 3 an outside tool failed
(kubectl), named with its last lines of output.
"""

import argparse
import base64
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

EXIT_OK, EXIT_WRONG_FILE, EXIT_WRONG_CALL, EXIT_TOOL = 0, 1, 2, 3

SECRETS_NAME = "i2c-secrets"
SECRET_KEYS = ("claude_token", "github_token", "tailscale_key")
SANDBOX_TEMPLATE = "i2c-sandbox"
WORKER_IMAGE = "ghcr.io/agent-substrate/substrate/ateworker-gvisor:v1.1.0"
# Where the sandbox keeps what must survive a suspend: the template mounts a durable folder here.
SANDBOX_DATA = "/srv/agent/data"

IMAGE = re.compile(r"^[a-z0-9][a-z0-9./_-]*(:[\w.-]+)?@sha256:[0-9a-f]{64}$")
NAME = re.compile(r"^[a-z0-9]([-a-z0-9]{0,30}[a-z0-9])?$")
HOST = re.compile(r"^([a-z0-9]([-a-z0-9]*[a-z0-9])?\.)+[a-z]{2,}$")
BUCKET = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
ENDPOINT = re.compile(r"^https://[a-z0-9.-]+(:\d+)?$")
SLUG = re.compile(r"^[a-z0-9-]+$")


def positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def text(pattern, what):
    def check(value):
        if not isinstance(value, str) or not pattern.match(value):
            return what
        return None
    return check


def number(value):
    return None if positive_int(value) else "must be a whole number above 0"


# The form of the config: a key maps to a check, or to a mapping of keys. Every key is required.
SCHEMA = {
    "name": text(NAME, "must be lower case letters, digits and dashes, up to 32 characters"),
    "tailnet": text(HOST, "must be the name of your tailnet, such as example.ts.net"),
    "atespace": text(NAME, "must be lower case letters, digits and dashes, up to 32 characters"),
    "images": {
        "sandbox": text(IMAGE, "must be an image pinned by digest: name@sha256:<64 hex digits>"),
        "hub": text(IMAGE, "must be an image pinned by digest: name@sha256:<64 hex digits>"),
    },
    "worker_replicas": number,
    "hetzner": {
        "location": text(SLUG, "must be a Hetzner location, such as fsn1"),
        "server_type": text(SLUG, "must be a Hetzner server type, such as cpx41"),
        "control_planes": number,
        "workers": number,
    },
    "storage": {
        "endpoint": text(ENDPOINT, "must be an https address, such as https://fsn1.your-objectstorage.com"),
        "region": text(SLUG, "must be the region of the bucket, such as fsn1"),
        "bucket": text(BUCKET, "must be a bucket name"),
    },
}


def faults_of(data, schema, path=""):
    """One line for each fault of data against schema, naming the key by its dotted path."""
    if not isinstance(data, dict):
        return ["%s: must be a mapping" % (path or "the config")]
    lines = []
    for key in data:
        if key not in schema:
            lines.append("%s%s: unknown key" % (path, key))
    for key, rule in schema.items():
        where = "%s%s" % (path, key)
        if key not in data or data[key] is None:
            lines.append("%s: missing key" % where)
        elif isinstance(rule, dict):
            lines += faults_of(data[key], rule, where + ".")
        else:
            problem = rule(data[key])
            if problem:
                lines.append("%s: %s" % (where, problem))
    return lines


def load_yaml(path):
    """The mapping of a YAML file, or one line that says why it is not readable."""
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        return None, ["%s: not readable: %s" % (path, error.strerror)]
    except yaml.YAMLError:
        return None, ["%s: not valid YAML" % path]
    return data, []


def load_config(path):
    """The checked config; on faults print each on its own line and exit 1."""
    data, lines = load_yaml(path)
    if not lines:
        lines = faults_of(data, SCHEMA)
    if lines:
        for line in lines:
            print(line, file=sys.stderr)
        sys.exit(EXIT_WRONG_FILE)
    return data


def inside_git_checkout(path):
    for folder in Path(path).resolve().parents:
        if (folder / ".git").exists():
            return True
    return False


def load_secrets(path):
    """The values of the secrets file; on a fault print each line and exit 1."""
    if inside_git_checkout(path):
        print("%s: the secrets file is inside a git checkout; keep it outside" % path,
              file=sys.stderr)
        sys.exit(EXIT_WRONG_FILE)
    data, lines = load_yaml(path)
    if not lines:
        lines = faults_of(data, {key: text(re.compile(r"\S"), "must not be empty")
                                 for key in SECRET_KEYS})
    if lines:
        for line in lines:
            print(line, file=sys.stderr)
        sys.exit(EXIT_WRONG_FILE)
    return {key: str(data[key]).strip() for key in SECRET_KEYS}


# ---- the generated files -------------------------------------------------------------------

def egress_policy(config):
    """The rules of each sandbox's egress policy: the hosts that Tailscale, Claude Code and git
    over HTTPS need (evidence 11 of the change for Tailscale). Anything else is denied."""
    hostnames = [
        "controlplane.tailscale.com", "login.tailscale.com", "log.tailscale.com",
        "log.tailscale.io", "api.tailscale.com", "*.tailscale.com",
        "acme-v02.api.letsencrypt.org", "r10.o.lencr.org", "r10.i.lencr.org",
        "r11.o.lencr.org", "r11.i.lencr.org",
        "api.anthropic.com", "github.com", "api.github.com", "codeload.github.com",
        "objects.githubusercontent.com", "raw.githubusercontent.com",
    ]
    return {"rules": [{"tls_passthrough": {"hostnames": hostnames, "ports": {"numbers": [443]}}}]}


def actor_template(config):
    """The actor template of the install's sandboxes. It holds no token: the environment holds
    literal values only, and the tokens reach a sandbox in its start request."""
    return {
        "metadata": {"atespace": config["atespace"], "name": SANDBOX_TEMPLATE},
        "workerSelector": {"matchLabels": {"workload": config["atespace"]}},
        "containers": [{
            "name": "main",
            "image": config["images"]["sandbox"],
            "env": [{"name": "I2C_DATA_DIR", "value": SANDBOX_DATA}],
            "wakeupProbe": {"httpGet": {"path": "/readyz", "port": 80}},
            "volumeMounts": [{"name": "data", "mountPath": SANDBOX_DATA}],
        }],
        "resources": {"limits": {"cpuMillicores": 2000, "memoryBytes": 4 * 1024 ** 3}},
        "snapshotConfig": {"preferredFidelity": "SNAPSHOT_FIDELITY_MEMORY"},
        "volumes": [{"name": "data", "durableDir": {}}],
    }


def worker_pool(config):
    return {
        "apiVersion": "ate.dev/v1", "kind": "WorkerPool",
        "metadata": {"name": "i2c-pool", "namespace": config["atespace"],
                     "labels": {"workload": config["atespace"]}},
        "spec": {
            "replicas": config["worker_replicas"],
            "workerImage": WORKER_IMAGE,
            "sandboxClasses": [{"name": "gvisor"}],
            "template": {"resources": {"limits": {"cpu": "2", "memory": "4Gi"},
                                       "requests": {"cpu": "250m", "memory": "1Gi"}}},
        },
    }


def namespaces(config):
    names = []
    for name in (config["name"], config["atespace"]):
        if name not in names:
            names.append(name)
    return [{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": name}}
            for name in names]


def hub_objects(config):
    """The hub pod: the hub Inbox, Tailscale and the management UI in one pod. It has no
    Service, no Ingress and no host port: it reaches the owner only through `tailscale serve`."""
    ns = config["name"]
    labels = {"app": "i2c-hub"}
    secret_env = {"name": "TS_AUTHKEY", "valueFrom": {"secretKeyRef": {
        "name": SECRETS_NAME, "key": "tailscale_key"}}}
    env = [
        {"name": "HUB_HOSTNAME", "value": "i2c-hub"},
        {"name": "UI_ATESPACE", "value": config["atespace"]},
        {"name": "UI_TEMPLATE", "value": SANDBOX_TEMPLATE},
        {"name": "UI_SECRETS_DIR", "value": "/run/secrets/i2c"},
        {"name": "UI_EGRESS_POLICY", "value": "/etc/i2c/egress-policy.json"},
        {"name": "I2C_DATA_DIR", "value": "/data"},
        {"name": "PLANNOTATOR_DATA_DIR", "value": "/data/plannotator"},
        {"name": "PLANNOTATOR_INBOX_PORT", "value": "3939"},
        secret_env,
    ]
    return [
        {"apiVersion": "v1", "kind": "ServiceAccount",
         "metadata": {"name": "i2c-hub", "namespace": ns}},
        {"apiVersion": "v1", "kind": "ConfigMap",
         "metadata": {"name": "i2c-egress-policy", "namespace": ns},
         "data": {"egress-policy.json": json.dumps(egress_policy(config), indent=2) + "\n"}},
        {"apiVersion": "v1", "kind": "PersistentVolumeClaim",
         "metadata": {"name": "i2c-hub-data", "namespace": ns},
         "spec": {"accessModes": ["ReadWriteOnce"],
                  "resources": {"requests": {"storage": "1Gi"}}}},
        {"apiVersion": "apps/v1", "kind": "Deployment",
         "metadata": {"name": "i2c-hub", "namespace": ns, "labels": labels},
         "spec": {
             "replicas": 1, "strategy": {"type": "Recreate"},
             "selector": {"matchLabels": labels},
             "template": {
                 "metadata": {"labels": labels},
                 "spec": {
                     "serviceAccountName": "i2c-hub",
                     # Plannotator names the hub Inbox after the hostname.
                     "hostname": "i2c-hub",
                     "securityContext": {"runAsNonRoot": True, "runAsUser": 1001,
                                         "fsGroup": 1001},
                     "containers": [{
                         "name": "hub", "image": config["images"]["hub"], "env": env,
                         "volumeMounts": [
                             {"name": "data", "mountPath": "/data"},
                             {"name": "secrets", "mountPath": "/run/secrets/i2c",
                              "readOnly": True},
                             {"name": "egress", "mountPath": "/etc/i2c", "readOnly": True},
                             {"name": "ate", "mountPath": "/var/run/ate", "readOnly": True},
                         ],
                     }],
                     "volumes": [
                         {"name": "data",
                          "persistentVolumeClaim": {"claimName": "i2c-hub-data"}},
                         {"name": "secrets", "secret": {"secretName": SECRETS_NAME}},
                         {"name": "egress", "configMap": {"name": "i2c-egress-policy"}},
                         {"name": "ate", "projected": {"sources": [
                             {"clusterTrustBundle": {
                                 "signerName": "servicedns.podcert.ate.dev/identity",
                                 "labelSelector": {"matchLabels": {
                                     "podcert.ate.dev/canarying": "live"}},
                                 "path": "ca.crt"}},
                             {"serviceAccountToken": {"audience": "api.ate-system.svc",
                                                      "path": "token"}},
                             {"podCertificate": {
                                 "signerName": "podidentity.podcert.ate.dev/identity",
                                 "keyType": "ECDSAP256",
                                 "credentialBundlePath": "credential-bundle.pem"}},
                         ]}},
                     ],
                 },
             },
         }},
    ]


def dump_yaml(*docs):
    return "---\n".join(yaml.safe_dump(doc, sort_keys=False) for doc in docs)


def render_files(config):
    """Every generated file as (relative name, text). No secret goes in any of them."""
    return [
        ("00-namespaces.yaml", dump_yaml(*namespaces(config))),
        ("10-worker-pool.yaml", dump_yaml(worker_pool(config))),
        ("20-hub.yaml", dump_yaml(*hub_objects(config))),
        ("actor-template.yaml", dump_yaml(actor_template(config))),
        ("egress-policy.json", json.dumps(egress_policy(config), indent=2) + "\n"),
    ]


def write_files(config, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, body in render_files(config):
        (out / name).write_text(body, encoding="utf-8")


# ---- the outside tools ---------------------------------------------------------------------

class ToolFailed(Exception):
    pass


def tool(argv, stdin=None, secrets=()):
    """Run an outside tool; on failure raise ToolFailed with its name and its last lines."""
    try:
        done = subprocess.run(argv, input=stdin, capture_output=True, text=True, timeout=600)
    except FileNotFoundError:
        raise ToolFailed("%s: not installed" % argv[0])
    except subprocess.TimeoutExpired:
        raise ToolFailed("%s: did not finish within 600 s" % argv[0])
    if done.returncode != 0:
        output = (done.stderr + done.stdout).strip()
        for secret in secrets:
            output = output.replace(secret, "<secret>")
        last = "\n".join(output.splitlines()[-10:])
        raise ToolFailed("%s exited with %d. Last lines:\n%s"
                         % (" ".join(argv[:2]), done.returncode, last))
    return done


def tolerate_existing(argv):
    """A create that finds the object already there is no failure: apply can run again."""
    try:
        tool(argv)
    except ToolFailed as error:
        if "already exists" not in str(error).lower():
            raise


def secret_manifest(config, secrets):
    return {"apiVersion": "v1", "kind": "Secret", "type": "Opaque",
            "metadata": {"name": SECRETS_NAME, "namespace": config["name"]},
            "data": {key: base64.b64encode(value.encode()).decode()
                     for key, value in secrets.items()}}


# ---- the subcommands -----------------------------------------------------------------------

def cmd_check(args):
    load_config(args.config)
    return EXIT_OK


def cmd_render(args):
    write_files(load_config(args.config), args.out)
    return EXIT_OK


def cmd_cluster(args):
    load_config(args.config)
    print("install.py cluster is not built yet: a later slice of the change hosted-platform "
          "adds it", file=sys.stderr)
    return EXIT_WRONG_CALL


def cmd_apply(args):
    config = load_config(args.config)
    secrets = load_secrets(args.secrets)
    values = list(secrets.values())
    try:
        with tempfile.TemporaryDirectory() as out:
            write_files(config, out)
            tool(["kubectl", "apply", "-f", str(Path(out) / "00-namespaces.yaml")])
            # The Secrets go to kubectl on its standard input: no file holds a token.
            tool(["kubectl", "apply", "-f", "-"],
                 stdin=json.dumps(secret_manifest(config, secrets)), secrets=values)
            tool(["kubectl", "apply", "-f", str(Path(out) / "10-worker-pool.yaml")])
            tolerate_existing(["kubectl", "ate", "create", "atespace", config["atespace"]])
            tolerate_existing(["kubectl", "ate", "create", "actor-template", "-f",
                               str(Path(out) / "actor-template.yaml")])
            tool(["kubectl", "apply", "-f", str(Path(out) / "20-hub.yaml")])
    except ToolFailed as error:
        print(str(error), file=sys.stderr)
        return EXIT_TOOL
    return EXIT_OK


USAGE = """usage: install.py check --config FILE
       install.py render --config FILE --out DIR
       install.py cluster --config FILE
       install.py apply --config FILE --secrets FILE"""


class Parser(argparse.ArgumentParser):
    """A wrong call prints the usage of all four subcommands and exits 2."""

    def error(self, message):
        print(USAGE, file=sys.stderr)
        print("install.py: error: " + message, file=sys.stderr)
        sys.exit(EXIT_WRONG_CALL)


def build_parser():
    parser = Parser(prog="install.py", usage=USAGE,
                    description="Check, render, build and apply one install.")
    sub = parser.add_subparsers(dest="command", required=True, parser_class=Parser,
                                metavar="check|render|cluster|apply")
    check = sub.add_parser("check", help="validate the install config")
    check.add_argument("--config", required=True)
    check.set_defaults(run=cmd_check)
    render = sub.add_parser("render", help="write every generated file; no network")
    render.add_argument("--config", required=True)
    render.add_argument("--out", required=True)
    render.set_defaults(run=cmd_render)
    cluster = sub.add_parser("cluster", help="create the Hetzner cluster")
    cluster.add_argument("--config", required=True)
    cluster.set_defaults(run=cmd_cluster)
    apply = sub.add_parser("apply", help="render, then apply and create the Secrets")
    apply.add_argument("--config", required=True)
    apply.add_argument("--secrets", required=True)
    apply.set_defaults(run=cmd_apply)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

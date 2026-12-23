#!/usr/bin/env python3
"""Check, render, build and apply one install of the hosted platform.

Usage: python3 platform/install.py check|render|cluster|apply ...

  check  --config FILE                     validate the install config, one line per fault
  render --config FILE --out DIR           write every generated file; no network
  cluster --config FILE                    create the Hetzner cluster; needs HCLOUD_TOKEN
  apply  --config FILE --secrets FILE      render, then install Substrate (git and go), helm and
                                           kubectl apply, and create the Secrets

The out folder of `render` holds the Talos machine configs, which carry the cluster's secrets
(its CA keys): keep it outside any git checkout. `render` refuses an out folder inside one.
`cluster` writes `kubeconfig` and `talosconfig` beside the config; they are secrets too.

Exit codes: 0 done; 1 the config or the secrets file is wrong (each fault on its own line), or the
secrets file or the out folder is inside a git checkout, or `cluster` finds HCLOUD_TOKEN unset or
a `kubeconfig` or `talosconfig` already beside the config; 2 a wrong call (usage printed); 3 an
outside tool failed (hcloud, talosctl, helm, kubectl, git or go), named with its last lines of output.
"""

import argparse
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

EXIT_OK, EXIT_WRONG_FILE, EXIT_WRONG_CALL, EXIT_TOOL = 0, 1, 2, 3

SECRETS_NAME = "i2c-secrets"
SECRET_KEYS = ("claude_token", "github_token", "tailscale_key")
# Secrets of the cluster itself: they never go in the hub's Secret, which the hub pod mounts.
CLUSTER_SECRET_KEYS = ("hcloud_token", "s3_access_key", "s3_secret_key")
HCLOUD_SECRET = "hcloud"  # in kube-system, key `token`: what the hcloud charts read
S3_SECRET = "i2c-s3"  # in ate-system: what Substrate's object-store sidecars read
SUBSTRATE_NAMESPACE = "ate-system"
# Talos v1.14.8 (evidence 13); Kubernetes 1.36 or later is the requirement.
KUBERNETES_VERSION = "1.37.1"
LOAD_BALANCER_TYPE = "lb11"
API_PORT = 6443
# Where render has no network: the endpoint of the machine configs it writes. `cluster` writes
# its own with the address of the load balancer it makes.
PLACEHOLDER_ENDPOINT = "https://192.0.2.1:6443"
SANDBOX_TEMPLATE = "i2c-sandbox"
SUBSTRATE_VERSION = "v1.1.0"
SUBSTRATE_SOURCE = "https://github.com/agent-substrate/substrate.git"
SUBSTRATE_IMAGES = "ghcr.io/agent-substrate/substrate"
WORKER_IMAGE = SUBSTRATE_IMAGES + "/ateworker-gvisor:" + SUBSTRATE_VERSION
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
        "talos_image": number,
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
    here = Path(path).resolve()
    for folder in (here, *here.parents):
        if (folder / ".git").exists():
            return True
    return False


def load_secrets(path):
    """The values of the secrets file (the hub's three tokens, the Hetzner token and the S3 key
    pair); on a fault print each line and exit 1."""
    if inside_git_checkout(path):
        print("%s: the secrets file is inside a git checkout; keep it outside" % path,
              file=sys.stderr)
        sys.exit(EXIT_WRONG_FILE)
    data, lines = load_yaml(path)
    keys = SECRET_KEYS + CLUSTER_SECRET_KEYS
    if not lines:
        lines = faults_of(data, {key: text(re.compile(r"\S"), "must not be empty")
                                 for key in keys})
    if lines:
        for line in lines:
            print(line, file=sys.stderr)
        sys.exit(EXIT_WRONG_FILE)
    return {key: str(data[key]).strip() for key in keys}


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
        {"name": "UI_TAILNET", "value": config["tailnet"]},
        {"name": "UI_INBOX_URL",
         "value": "https://i2c-hub.%s:3939/" % config["tailnet"]},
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


def hccm_values(config):
    """Values of the hcloud cloud controller chart. It reads the token from the Secret `hcloud`
    of kube-system (key `token`), which `apply` creates: the values hold no token."""
    return {"networking": {"enabled": False}}


def hcloud_csi_values(config):
    """Values of the hcloud storage driver chart; it reads the same Secret."""
    return {"controller": {"hcloudToken": {"existingSecret": {
        "name": HCLOUD_SECRET, "key": "token"}}}}


def substrate_storage_values(config):
    """The settings of Substrate's S3 snapshot backend (evidence 13, A1 to A3). Substrate v1.1.0
    has no chart: `apply` installs it with ate-setup (install_substrate), and puts these settings
    on the `objectstore-plugin` sidecars of atelet and ate-api-server (substrate_sidecar_patch),
    as the kind overlay of its manifests does. The key pair is a reference to a Secret, never a
    value."""
    storage = config["storage"]

    def from_secret(key):
        return {"valueFrom": {"secretKeyRef": {"name": S3_SECRET, "key": key}}}

    return {
        "storage": {"bucketName": storage["bucket"],
                    "snapshotLocation": "s3://%s/" % storage["bucket"]},
        "objectstorePluginEnv": [
            {"name": "ATE_STORAGE_BACKEND", "value": "s3"},
            {"name": "AWS_ENDPOINT_URL", "value": storage["endpoint"]},
            {"name": "AWS_REGION", "value": storage["region"]},
            {"name": "AWS_S3_USE_PATH_STYLE", "value": "true"},
            dict(name="AWS_ACCESS_KEY_ID", **from_secret("s3_access_key")),
            dict(name="AWS_SECRET_ACCESS_KEY", **from_secret("s3_secret_key")),
        ],
    }


def talos_patch():
    """The patch of every machine config: the cloud controller of Hetzner runs the nodes."""
    return {"cluster": {"externalCloudProvider": {"enabled": True}}}


def talos_files(config, endpoint):
    """The Talos machine configs and talosconfig for a cluster whose API answers at endpoint, as
    (name, bytes), from the real `talosctl gen config`. The examples and docs of the generated
    files stay out: with them a config passes Hetzner's 32 KiB of user data."""
    with tempfile.TemporaryDirectory() as folder:
        tool(["talosctl", "gen", "config", config["name"], endpoint,
              "--kubernetes-version", KUBERNETES_VERSION,
              "--with-examples=false", "--with-docs=false",
              "--config-patch", json.dumps(talos_patch()),
              "--output", folder, "--force"])
        return [(name, (Path(folder) / name).read_bytes())
                for name in ("controlplane.yaml", "worker.yaml", "talosconfig")]


def dump_yaml(*docs):
    return "---\n".join(yaml.safe_dump(doc, sort_keys=False) for doc in docs)


def render_files(config):
    """Every generated file as (relative name, text), except the Talos machine configs. No
    secret goes in any of them."""
    return [
        ("helm/hccm-values.yaml", dump_yaml(hccm_values(config))),
        ("helm/hcloud-csi-values.yaml", dump_yaml(hcloud_csi_values(config))),
        ("substrate/storage-values.yaml", dump_yaml(substrate_storage_values(config))),
        ("00-namespaces.yaml", dump_yaml(*namespaces(config))),
        ("10-worker-pool.yaml", dump_yaml(worker_pool(config))),
        ("20-hub.yaml", dump_yaml(*hub_objects(config))),
        ("actor-template.yaml", dump_yaml(actor_template(config))),
        ("egress-policy.json", json.dumps(egress_policy(config), indent=2) + "\n"),
    ]


def write_files(config, out, talos=True):
    """Write every generated file under out. With talos the machine configs go in out/talos/;
    they hold the cluster's secrets, so that folder is private to its owner."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, body in render_files(config):
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(body, encoding="utf-8")
    if talos:
        folder = out / "talos"
        folder.mkdir(exist_ok=True)
        folder.chmod(0o700)
        for name, body in talos_files(config, PLACEHOLDER_ENDPOINT):
            (folder / name).write_bytes(body)
            (folder / name).chmod(0o600)


# ---- the outside tools ---------------------------------------------------------------------

class ToolFailed(Exception):
    pass


def tool(argv, stdin=None, secrets=(), env=None, timeout=600):
    """Run an outside tool; on failure raise ToolFailed with its name and its last lines."""
    try:
        done = subprocess.run(argv, input=stdin, capture_output=True, text=True, timeout=timeout,
                              env=env)
    except FileNotFoundError:
        raise ToolFailed("%s: not installed" % argv[0])
    except subprocess.TimeoutExpired:
        raise ToolFailed("%s: did not finish within %d s" % (argv[0], timeout))
    if done.returncode != 0:
        output = (done.stderr + done.stdout).strip()
        for secret in secrets:
            output = output.replace(secret, "<secret>")
        last = "\n".join(output.splitlines()[-10:])
        raise ToolFailed("%s exited with %d. Last lines:\n%s"
                         % (" ".join(argv[:2]), done.returncode, last))
    return done


def tool_until_up(argv, env=None, tries=60, pause=10):
    """Run a tool against a machine that is still booting: a refused or timed-out connection is
    tried again after a pause; any other failure ends at once."""
    for attempt in range(tries):
        try:
            return tool(argv, env=env)
        except ToolFailed as error:
            waiting = re.search(r"refused|timed out|timeout|deadline exceeded|unavailable"
                                r"|no route to host|unreachable|connection reset|\bEOF\b",
                                str(error), re.IGNORECASE)
            if not waiting or attempt == tries - 1:
                raise
            time.sleep(pause)


def tolerate_existing(argv, env=None):
    """A create that finds the object already there is no failure: apply can run again."""
    try:
        tool(argv, env=env)
    except ToolFailed as error:
        if "already exists" not in str(error).lower():
            raise


def secret_manifest(config, secrets):
    return {"apiVersion": "v1", "kind": "Secret", "type": "Opaque",
            "metadata": {"name": SECRETS_NAME, "namespace": config["name"]},
            "data": {key: base64.b64encode(value.encode()).decode()
                     for key, value in secrets.items() if key in SECRET_KEYS}}


# ---- the subcommands -----------------------------------------------------------------------

def cmd_check(args):
    load_config(args.config)
    return EXIT_OK


def cmd_render(args):
    config = load_config(args.config)
    if inside_git_checkout(args.out):
        print("%s: the out folder is inside a git checkout; it holds the Talos secrets, so "
              "keep it outside" % args.out, file=sys.stderr)
        return EXIT_WRONG_FILE
    try:
        write_files(config, args.out)
    except ToolFailed as error:
        print(str(error), file=sys.stderr)
        return EXIT_TOOL
    return EXIT_OK


def server_address(created):
    """The public IPv4 address in the JSON that `hcloud server create -o json` or
    `hcloud load-balancer describe -o json` prints."""
    data = json.loads(created)
    data = data.get("server") or data.get("load_balancer") or data
    return data["public_net"]["ipv4"]["ip"]


def cmd_cluster(args):
    config = load_config(args.config)
    token = os.environ.get("HCLOUD_TOKEN", "").strip()
    if not token:
        print("HCLOUD_TOKEN: not set; cluster reads the Hetzner token from it", file=sys.stderr)
        return EXIT_WRONG_FILE
    beside = Path(args.config).resolve().parent
    kept = [name for name in ("kubeconfig", "talosconfig") if (beside / name).exists()]
    if kept:
        print("%s: already there beside the config; cluster does not overwrite the secrets of a "
              "cluster that was built" % ", ".join(kept), file=sys.stderr)
        return EXIT_WRONG_FILE
    name, hetzner = config["name"], config["hetzner"]
    env = dict(os.environ, HCLOUD_TOKEN=token)
    labels = ["--label", "cluster=%s" % name]
    api = "%s-api" % name
    # The keys are owner-only from their first byte: talosctl and the copy below create the
    # kubeconfig and the talosconfig under this umask, so no window of a readable mode opens.
    old_umask = os.umask(0o077)
    try:
        # The API endpoint is a load balancer in front of the control planes, made first so
        # that its address is in every machine config.
        tool(["hcloud", "load-balancer", "create", "--name", api, "--type", LOAD_BALANCER_TYPE,
              "--location", hetzner["location"], *labels], env=env, secrets=[token])
        tool(["hcloud", "load-balancer", "add-service", api, "--protocol", "tcp",
              "--listen-port", str(API_PORT), "--destination-port", str(API_PORT)],
             env=env, secrets=[token])
        tool(["hcloud", "load-balancer", "add-target", api, "--label-selector",
              "cluster=%s,type=controlplane" % name], env=env, secrets=[token])
        described = tool(["hcloud", "load-balancer", "describe", api, "-o", "json"],
                         env=env, secrets=[token])
        endpoint = "https://%s:%d" % (server_address(described.stdout), API_PORT)
        with tempfile.TemporaryDirectory() as folder:
            files = {}
            for file_name, body in talos_files(config, endpoint):
                files[file_name] = Path(folder) / file_name
                files[file_name].write_bytes(body)
            addresses = {"controlplane": [], "worker": []}
            for role, count in (("controlplane", hetzner["control_planes"]),
                                ("worker", hetzner["workers"])):
                for number_ in range(1, count + 1):
                    made = tool(
                        ["hcloud", "server", "create",
                         "--name", "%s-%s-%d" % (name, "cp" if role == "controlplane" else "w",
                                                 number_),
                         "--type", hetzner["server_type"], "--location", hetzner["location"],
                         "--image", str(hetzner["talos_image"]), *labels,
                         "--label", "type=%s" % role,
                         "--user-data-from-file", str(files[role + ".yaml"]), "-o", "json"],
                        env=env, secrets=[token])
                    addresses[role].append(server_address(made.stdout))
            first = addresses["controlplane"][0]
            talos = ["--talosconfig", str(files["talosconfig"]), "--nodes", first,
                     "--endpoints", first]
            tool_until_up(["talosctl", "bootstrap", *talos], env=env)
            kubeconfig = beside / "kubeconfig"
            tool_until_up(["talosctl", "kubeconfig", str(kubeconfig), *talos, "--force"], env=env)
            kubeconfig.chmod(0o600)
            # The talosconfig names the load balancer as its endpoint, which carries the
            # Kubernetes API only: point it at the control planes, whose Talos API is open.
            tool(["talosctl", "config", "endpoint", *addresses["controlplane"],
                  "--talosconfig", str(files["talosconfig"])], env=env)
            shutil.copyfile(files["talosconfig"], beside / "talosconfig")
            (beside / "talosconfig").chmod(0o600)
    except ToolFailed as error:
        print(str(error), file=sys.stderr)
        return EXIT_TOOL
    finally:
        os.umask(old_umask)
    return EXIT_OK


def cluster_secret_manifests(secrets):
    """The Secrets that the cluster's own add-ons read: the Hetzner token for the cloud
    controller and the storage driver, and the S3 key pair for Substrate's snapshot store."""
    def secret(name, namespace, data):
        return {"apiVersion": "v1", "kind": "Secret", "type": "Opaque",
                "metadata": {"name": name, "namespace": namespace},
                "data": {key: base64.b64encode(value.encode()).decode()
                         for key, value in data.items()}}
    return {"apiVersion": "v1", "kind": "List", "items": [
        secret(HCLOUD_SECRET, "kube-system", {"token": secrets["hcloud_token"]}),
        {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": SUBSTRATE_NAMESPACE}},
        secret(S3_SECRET, SUBSTRATE_NAMESPACE,
               {"s3_access_key": secrets["s3_access_key"],
                "s3_secret_key": secrets["s3_secret_key"]}),
    ]}


def substrate_sidecar_patch(config):
    """The patch that puts the S3 snapshot settings on the `objectstore-plugin` sidecar (an init
    container) of a Substrate workload; the same patch fits atelet and ate-api-server. It holds
    the key pair by secretKeyRef only."""
    return {"spec": {"template": {"spec": {"initContainers": [{
        "name": "objectstore-plugin",
        "env": substrate_storage_values(config)["objectstorePluginEnv"]}]}}}}


def install_substrate(config, out, env, kubeconfig, secrets):
    """Install Substrate v1.1.0 with its own installer, then put the rendered S3 snapshot
    settings on its two sidecars. Substrate has no chart and ships no ate-setup binary: the
    installer runs from a checkout of the tag, with go, and takes the release images. Only the
    gVisor class is installed (the worker pool's one class; the microVM class needs a second
    bucket outside GKE), egress credential injection is off (the sandboxes' egress policy
    passes TLS through), and the router admits the hub pod's service account."""
    checkout = Path(out) / "substrate-src"
    if not (checkout / ".git").exists():
        tool(["git", "clone", "--depth", "1", "--branch", SUBSTRATE_VERSION, SUBSTRATE_SOURCE,
              str(checkout)], env=env)
    hub = "spiffe://cluster.local/ns/%s/sa/i2c-hub" % config["name"]
    argv = ["go", "-C", str(checkout), "run", "./cmd/ate-setup", "deploy", SUBSTRATE_NAMESPACE,
            "--image-repo", SUBSTRATE_IMAGES, "--image-tag", SUBSTRATE_VERSION,
            "--snapshot-location", substrate_storage_values(config)["storage"]["snapshotLocation"],
            "--sandbox-classes", "gvisor",
            "--credential-provider", json.dumps({"enabled": False}),
            "--ingress-allowed-spiffe-ids", hub]
    if kubeconfig.is_file():
        argv += ["--kubeconfig", str(kubeconfig)]
    tool(argv, env=env, secrets=secrets, timeout=1800)
    patch = Path(out) / "substrate-sidecar-patch.json"
    patch.write_text(json.dumps(substrate_sidecar_patch(config)), encoding="utf-8")
    for kind, name in (("daemonset", "atelet"), ("deployment", "ate-api-server")):
        tool(["kubectl", "patch", kind, name, "--namespace", SUBSTRATE_NAMESPACE,
              "--patch-file", str(patch)], env=env)


def cmd_apply(args):
    config = load_config(args.config)
    secrets = load_secrets(args.secrets)
    values = list(secrets.values())
    env = dict(os.environ)
    kubeconfig = Path(args.config).resolve().parent / "kubeconfig"
    if kubeconfig.is_file():  # what `cluster` wrote beside the config
        env["KUBECONFIG"] = str(kubeconfig)
    try:
        with tempfile.TemporaryDirectory() as out:
            write_files(config, out, talos=False)
            out = Path(out)
            # The Secrets go to kubectl on its standard input: no file holds a token.
            tool(["kubectl", "apply", "-f", "-"],
                 stdin=json.dumps(cluster_secret_manifests(secrets)), secrets=values, env=env)
            tool(["helm", "repo", "add", "hcloud", "https://charts.hetzner.cloud",
                  "--force-update"], env=env)
            tool(["helm", "upgrade", "--install", "hccm", "hcloud/hcloud-cloud-controller-manager",
                  "--namespace", "kube-system", "--values",
                  str(out / "helm" / "hccm-values.yaml")], env=env)
            tool(["helm", "upgrade", "--install", "hcloud-csi", "hcloud/hcloud-csi",
                  "--namespace", "kube-system", "--values",
                  str(out / "helm" / "hcloud-csi-values.yaml")], env=env)
            tool(["kubectl", "apply", "-f", str(out / "00-namespaces.yaml")], env=env)
            tool(["kubectl", "apply", "-f", "-"],
                 stdin=json.dumps(secret_manifest(config, secrets)), secrets=values, env=env)
            # Substrate comes before what needs its CRDs and its API.
            install_substrate(config, out, env, kubeconfig, values)
            tool(["kubectl", "apply", "-f", str(out / "10-worker-pool.yaml")], env=env)
            tolerate_existing(["kubectl", "ate", "create", "atespace", config["atespace"]],
                              env=env)
            tolerate_existing(["kubectl", "ate", "create", "actor-template", "-f",
                               str(out / "actor-template.yaml")], env=env)
            tool(["kubectl", "apply", "-f", str(out / "20-hub.yaml")], env=env)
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
    render = sub.add_parser("render", help="write every generated file; no network; the out "
                                           "folder holds Talos secrets, keep it out of git")
    render.add_argument("--config", required=True)
    render.add_argument("--out", required=True)
    render.set_defaults(run=cmd_render)
    cluster = sub.add_parser("cluster", help="create the Hetzner cluster (needs HCLOUD_TOKEN)")
    cluster.add_argument("--config", required=True)
    cluster.set_defaults(run=cmd_cluster)
    apply = sub.add_parser("apply", help="render, then install Substrate, helm and kubectl apply, and create the Secrets")
    apply.add_argument("--config", required=True)
    apply.add_argument("--secrets", required=True)
    apply.set_defaults(run=cmd_apply)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

"""Tests for platform/sandbox/start.py, the start server of a sandbox (the seam Sandbox start of
the change hosted-platform, slice S1).

Each test runs the start server as a command, `start.py --port <free port>`, with a temporary
HOME and a folder of stand-ins first on PATH: hostname, tailscaled, tailscale, plannotator, git,
gh, ttyd and claude. Each stand-in writes one JSON line per call to a file outside HOME (the
tool, its arguments, its environment, its folder) and answers as the real tool would for the
calls the start needs; tailscaled and ttyd stay up as daemons until the test ends. No stand-in
reaches the network, and every token is fake.
"""

import importlib.util
import json
import os
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START = REPO_ROOT / "platform" / "sandbox" / "start.py"

TOOLS = ("hostname", "tailscaled", "tailscale", "plannotator", "git", "gh", "ttyd", "claude")

HUB_OFFER = ("plannotator://link?v=1&id=ibx_hubfake&name=i2c-hub&tailnet=example"
             "&secret=fakesecret&code=000000")

# Fake tokens only: never a real secret.
TOKENS = {
    "claude_token": "fake-claude-token-7f3a91",
    "github_token": "fake-github-token-9c1e42",
    "tailscale_key": "tskey-auth-fake-5b2d63",
}


def start_request(name="demo", drop=()):
    """A whole start request of the run `name`, without the fields named in drop."""
    body = {
        "name": name,
        "repo": "https://github.com/example/%s.git" % name,
        "idea": "Add a page that says hello",
        "model": "opus",
        "effort": "high",
        "hub_offer": HUB_OFFER,
        **TOKENS,
    }
    for field in drop:
        del body[field]
    return body


# The fields of a start request that slice S1 sends; `model` and `effort` come with slice S4.
S1_FIELDS = ("name", "repo", "idea", "hub_offer", "claude_token", "github_token", "tailscale_key")

STANDIN = r'''
import fcntl, json, os, sys, time

tool = os.path.basename(sys.argv[0])
here = os.path.dirname(os.path.abspath(sys.argv[0]))
with open(os.path.join(here, "standin.json")) as f:
    cfg = json.load(f)
args = sys.argv[1:]


def record(**extra):
    rec = {"tool": tool, "argv": args, "env": dict(os.environ), "cwd": os.getcwd(),
           "pid": os.getpid(), "time": time.time(), **extra}
    with open(cfg["log"], "a") as log:
        fcntl.flock(log, fcntl.LOCK_EX)
        log.write(json.dumps(rec) + "\n")
        log.flush()
        fcntl.flock(log, fcntl.LOCK_UN)


def calls():
    with open(cfg["log"]) as log:
        return [json.loads(line) for line in log if line.strip()]


def daemon():
    with open(cfg["pids"], "a") as pids:
        pids.write("%d\n" % os.getpid())
    end = time.time() + 120
    while time.time() < end and not os.path.exists(cfg["stop"]):
        time.sleep(0.2)
    sys.exit(0)


def subcommand(argv, with_value=()):
    skip = False
    for arg in argv:
        if skip:
            skip = False
        elif arg in with_value:
            skip = True
        elif not arg.startswith("-"):
            return arg
    return None


time.sleep(cfg.get("delay", {}).get(tool, 0))

if tool == "tailscale" and subcommand(args) == "up":
    # A key given as `file:<path>` (stdin included) is read, so the test sees what reached it.
    from_file = None
    for i, arg in enumerate(args):
        value = None
        if arg.startswith(("--auth-key=", "--authkey=")):
            value = arg.split("=", 1)[1]
        elif arg in ("--auth-key", "--authkey") and i + 1 < len(args):
            value = args[i + 1]
        if value and value.startswith("file:"):
            with open(value[5:]) as f:
                from_file = f.read().strip()
    record(key_from_file=from_file)
else:
    record()

# A call named in `fail` ("<tool> <subcommand>") writes its stderr and exits with its code, as
# the real tool does when it fails.
failure = cfg.get("fail", {}).get("%s %s" % (tool, subcommand(args, ("-c", "-C", "--socket"))))
if failure:
    sys.stderr.write(failure["stderr"])
    sys.exit(failure["code"])

if tool in ("tailscaled", "ttyd"):
    daemon()
elif tool == "tailscale":
    sub = subcommand(args, ("--socket",))
    if sub == "status":
        host = "i2c-demo"
        for rec in calls():
            if rec["tool"] == "tailscale" and subcommand(rec["argv"], ("--socket",)) == "up":
                for i, arg in enumerate(rec["argv"]):
                    if arg.startswith("--hostname="):
                        host = arg.split("=", 1)[1]
                    elif arg == "--hostname" and i + 1 < len(rec["argv"]):
                        host = rec["argv"][i + 1]
        if "--json" in args:
            print(json.dumps({"BackendState": "Running", "MagicDNSSuffix": "example.ts.net",
                              "Self": {"HostName": host, "DNSName": host + ".example.ts.net.",
                                       "Online": True, "TailscaleIPs": ["100.64.0.2"]}}))
        else:
            print("100.64.0.2  %s  owner  linux  -" % host)
    elif sub == "ip":
        print("100.64.0.2")
elif tool == "plannotator":
    if "--version" in args:
        print("plannotator 0.29.49")
    elif "link" in args and "--offer" not in args:
        print("Linked i2c-hub (ibx_hubfake), both ways.")
    elif "status" in args and "--json" in args:
        print(json.dumps({"version": "0.29.49", "url": "http://localhost:3939/",
                          "tailnet_url": "https://i2c-demo.example.ts.net:3939/"}))
    elif "inbox" in args:
        print("Inbox on http://localhost:3939/")
elif tool == "git" and subcommand(args, ("-c", "-C")) == "clone":
    with_value = ("-b", "--branch", "--depth", "-o", "--origin", "-c", "--config", "--template",
                  "--reference", "--separate-git-dir", "-j", "--jobs", "--filter", "-u",
                  "--upload-pack", "-C")
    cwd = os.getcwd()
    positional, skip = [], False
    rest = args[args.index("clone") + 1:]
    for i, arg in enumerate(args[:args.index("clone")]):
        if arg == "-C" and i + 1 < len(args):
            cwd = os.path.join(cwd, args[i + 1])
    for arg in rest:
        if skip:
            skip = False
        elif arg in with_value:
            skip = True
        elif arg.startswith("-"):
            continue
        else:
            positional.append(arg)
    repo = positional[0]
    target = positional[1] if len(positional) > 1 else os.path.basename(repo.rstrip("/"))
    if len(positional) == 1 and target.endswith(".git"):
        target = target[:-4]
    target = os.path.join(cwd, target)
    os.makedirs(os.path.join(target, ".git"), exist_ok=True)
    with open(os.path.join(target, "README.md"), "w") as f:
        f.write("# demo\n")
    with open(cfg["clones"], "a") as f:
        f.write(os.path.realpath(target) + "\n")
    print("Cloning into '%s'..." % os.path.basename(target), file=sys.stderr)
elif tool == "claude":
    if "--bg" in args:
        name = "session"
        for i, arg in enumerate(args):
            if arg in ("--name", "-n") and i + 1 < len(args):
                name = args[i + 1]
            elif arg.startswith("--name="):
                name = arg.split("=", 1)[1]
        print("backgrounded \u00b7 61a0d566 \u00b7 %s" % name)
    elif "--version" in args:
        print("2.1.353 (Claude Code)")
    elif "agents" in args:
        print(json.dumps([{"id": "61a0d566", "kind": "background", "state": "working",
                           "status": "busy", "cwd": os.getcwd()}]))
sys.exit(0)
'''


# Runs start.py with its module constant STEP_TIMEOUT set to the seconds of argv[2] before any
# definition binds it, so a test of a step's time limit does not wait the real 2 minutes.
# Usage: python3 -c STEP_LIMIT_RUNNER <start.py> <seconds> [start.py's own arguments]
STEP_LIMIT_RUNNER = r'''
import ast, sys
path, seconds = sys.argv[1], int(sys.argv[2])
with open(path) as f:
    tree = ast.parse(f.read(), path)
found = False
for node in tree.body:
    if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == ["STEP_TIMEOUT"]:
        node.value = ast.Constant(seconds)
        found = True
if not found:
    sys.exit("start.py has no module constant STEP_TIMEOUT")
ast.fix_missing_locations(tree)
sys.argv = [path] + sys.argv[3:]
exec(compile(tree, path, "exec"), {"__name__": "__main__", "__file__": path})
'''


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class StartServer:
    """One start server with its stand-ins, in a temporary folder."""

    def __init__(self, delay=None, fail=None, step_timeout=None):
        """step_timeout, when set, is the time limit of a step in seconds in place of
        start.py's STEP_TIMEOUT."""
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.fixtures = self.root / "fixtures"  # outside HOME: the stand-ins' own records
        self.fixtures.mkdir()
        self.calls_file = self.fixtures / "calls.jsonl"
        self.calls_file.touch()
        self.pids_file = self.fixtures / "pids.txt"
        self.stop_file = self.fixtures / "stop"
        self.clones_file = self.fixtures / "clones.txt"
        self.output_file = self.fixtures / "server-output.txt"
        bin_dir = self.fixtures / "bin"
        bin_dir.mkdir()
        (bin_dir / "standin.json").write_text(json.dumps({
            "log": str(self.calls_file), "pids": str(self.pids_file),
            "stop": str(self.stop_file), "clones": str(self.clones_file),
            "delay": delay or {}, "fail": fail or {},
        }))
        script = "#!%s\n%s" % (sys.executable, STANDIN)
        for tool in TOOLS:
            path = bin_dir / tool
            path.write_text(script)
            path.chmod(0o755)
        self.port = free_port()
        self.base = "http://127.0.0.1:%d" % self.port
        env = dict(os.environ)
        env.update({"PATH": "%s%s%s" % (bin_dir, os.pathsep, os.environ.get("PATH", "")),
                    "HOME": str(self.home)})
        self._output = open(self.output_file, "w")
        command = [sys.executable, str(START)]
        if step_timeout is not None:
            command = [sys.executable, "-c", STEP_LIMIT_RUNNER, str(START), str(step_timeout)]
        self.process = subprocess.Popen(
            command + ["--port", str(self.port)],
            cwd=self.root, env=env, stdin=subprocess.DEVNULL,
            stdout=self._output, stderr=subprocess.STDOUT, start_new_session=True,
        )

    def close(self):
        self.stop_file.touch()
        try:
            os.killpg(self.process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(self.process.pid, signal.SIGKILL)
            self.process.wait(timeout=10)
        if self.pids_file.exists():
            for line in self.pids_file.read_text().split():
                try:
                    os.kill(int(line), signal.SIGTERM)
                except (ProcessLookupError, ValueError):
                    pass
        self._output.close()
        self._tmp.cleanup()

    def output(self):
        self._output.flush()
        return self.output_file.read_text(errors="replace")

    def request(self, method, path, body=None):
        """Return (status, text of the answer)."""
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as answer:
                return answer.status, answer.read().decode(errors="replace")
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.read().decode(errors="replace")

    def wait_ready(self, test):
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                test.fail("the start server exited %s before it answered: %s"
                          % (self.process.returncode, self.output()))
            try:
                if self.request("GET", "/readyz")[0] == 200:
                    return
            except OSError:
                pass
            time.sleep(0.1)
        test.fail("the start server did not answer GET /readyz within 15 s: %s" % self.output())

    def phase(self):
        code, text = self.request("GET", "/status")
        try:
            return code, json.loads(text)
        except ValueError:
            return code, {"unparsed": text}

    def wait_phase_after_start(self, test, seconds=30):
        """Wait until the phase is neither `waiting` nor `starting`, and return the status."""
        deadline = time.monotonic() + seconds
        status = {}
        while time.monotonic() < deadline:
            _, status = self.phase()
            if status.get("phase") not in ("waiting", "starting"):
                return status
            time.sleep(0.2)
        test.fail("the start did not end within %d s; last status %r; output: %s"
                  % (seconds, status, self.output()))

    def calls(self):
        return [json.loads(line) for line in self.calls_file.read_text().splitlines()
                if line.strip()]

    def clones(self):
        if not self.clones_file.exists():
            return []
        return self.clones_file.read_text().split()


def subcommand(argv, with_value=("-c", "-C", "--socket")):
    skip = False
    for arg in argv:
        if skip:
            skip = False
        elif arg in with_value:
            skip = True
        elif not arg.startswith("-"):
            return arg
    return None


def flag_value(argv, flag):
    """The value of `--flag value` or `--flag=value`, else None."""
    for i, arg in enumerate(argv):
        if arg == flag and i + 1 < len(argv):
            return argv[i + 1]
        if arg.startswith(flag + "="):
            return arg.split("=", 1)[1]
    return None


def is_hostname(call):
    return call["tool"] == "hostname"


def is_tailscale_up(call):
    return call["tool"] == "tailscale" and subcommand(call["argv"]) == "up"


def is_inbox_open(call):
    return (call["tool"] == "plannotator" and "inbox" in call["argv"]
            and "--open" in call["argv"])


def is_link_redeem(call):
    return (call["tool"] == "plannotator" and "link" in call["argv"]
            and "--offer" not in call["argv"])


def is_clone(call):
    return call["tool"] == "git" and subcommand(call["argv"]) == "clone"


def is_session(call):
    return call["tool"] == "claude" and "--bg" in call["argv"]


def is_serve(call):
    return call["tool"] == "tailscale" and subcommand(call["argv"]) == "serve"


def is_terminal(call):
    return call["tool"] == "ttyd"


# The steps of a start in the order of the interface sheet (design.md, Sandbox start).
STEPS = (("hostname", is_hostname), ("tailnet", is_tailscale_up), ("inbox", is_inbox_open),
         ("link", is_link_redeem), ("clone", is_clone), ("terminal", is_terminal),
         ("session", is_session))


class ServerCase(unittest.TestCase):
    delay = None
    fail = None
    step_timeout = None

    def new_server(self):
        server = StartServer(self.delay, self.fail)
        self.addCleanup(server.close)
        server.wait_ready(self)
        return server


class StartedRunCase(ServerCase):
    """One start server that took the start request of `demo` and ended its start."""

    @classmethod
    def setUpClass(cls):
        cls.server = StartServer()
        cls.answer = None
        cls.status = None
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline and cls.server.process.poll() is None:
                try:
                    if cls.server.request("GET", "/readyz")[0] == 200:
                        cls.answer = cls.server.request("POST", "/start", start_request())
                        break
                except OSError:
                    time.sleep(0.1)
            if cls.answer and cls.answer[0] == 202:
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    cls.status = cls.server.phase()[1]
                    if cls.status.get("phase") not in ("waiting", "starting"):
                        break
                    time.sleep(0.2)
        except Exception:
            cls.server.close()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.server.close()

    def setUp(self):
        self.assertIsNotNone(self.answer, "the start server did not take the start request: %s"
                             % self.server.output())
        self.assertEqual(self.answer[0], 202, self.answer[1])

    def first(self, match):
        for index, call in enumerate(self.server.calls()):
            if match(call):
                return index, call
        self.fail("no such call; calls: %r" % [(c["tool"], c["argv"])
                                                for c in self.server.calls()])


class TestNamedAfterItsRun(StartedRunCase):
    def test_steps_run_in_order(self):
        """Scenario: Each sandbox is named after its run
        Fails when: a step of hostname, tailnet, inbox, link, clone, terminal and session is
        missing or runs before the step ahead of it.
        """
        order = []
        for step, match in STEPS:
            index, _ = self.first(match)
            order.append((index, step))
        self.assertEqual([step for _, step in sorted(order)], [step for step, _ in STEPS])

    def test_hostname_is_i2c_and_the_run_name(self):
        """Scenario: Each sandbox is named after its run
        Fails when: the hostname step sets no hostname `i2c-demo` (the sandbox Inbox takes the
        hostname as its name, so the hub could not tell the sandboxes apart).
        """
        _, call = self.first(is_hostname)
        self.assertIn("i2c-demo", call["argv"])

    def test_tailnet_host_is_i2c_and_the_run_name(self):
        """Scenario: Each sandbox is named after its run
        Fails when: `tailscale up` does not name the tailnet host `i2c-demo`.
        """
        _, call = self.first(is_tailscale_up)
        self.assertEqual(flag_value(call["argv"], "--hostname"), "i2c-demo", call["argv"])

    def test_link_redeems_the_hub_offer(self):
        """Scenario: Each sandbox is named after its run
        Fails when: the link step does not redeem the hub's offer of the start request.
        """
        _, call = self.first(is_link_redeem)
        self.assertIn(HUB_OFFER, call["argv"])

    def test_clone_takes_the_repo(self):
        """Scenario: Each sandbox is named after its run
        Fails when: the clone step does not clone the repo of the start request.
        """
        _, call = self.first(is_clone)
        self.assertIn("https://github.com/example/demo.git", call["argv"])

    def test_one_session_named_after_the_run_with_the_idea(self):
        """Scenario: Each sandbox is named after its run
        Fails when: not exactly one `claude --bg` session starts, or it is not named `demo`, or
        the idea is not its prompt.
        """
        sessions = [c for c in self.server.calls() if is_session(c)]
        self.assertEqual(len(sessions), 1, [c["argv"] for c in sessions])
        argv = sessions[0]["argv"]
        name = flag_value(argv, "--name") or flag_value(argv, "-n")
        self.assertEqual(name, "demo", argv)
        self.assertIn("Add a page that says hello", argv)

    def test_session_starts_in_the_cloned_repo(self):
        """Scenario: Each sandbox is named after its run
        Fails when: the session does not start in the folder the clone step made.
        """
        _, call = self.first(is_session)
        self.assertEqual(len(self.server.clones()), 1, self.server.clones())
        self.assertEqual(os.path.realpath(call["cwd"]), self.server.clones()[0])


class TestRunningAfterTheLastStep(StartedRunCase):
    def test_status_is_running(self):
        """Scenario: After the last step the run is running
        Fails when: `GET /status` does not report `running` after every step succeeded.
        """
        self.assertEqual((self.status or {}).get("phase"), "running", self.status)


class TestLoopbackOnly(StartedRunCase):
    def test_sandbox_inbox_is_published_by_tailscale_serve(self):
        """Scenario: The UI and the Inboxes listen on loopback only
        Fails when: the sandbox Inbox opens without `--tailscale` (or
        PLANNOTATOR_INBOX_TAILSCALE), so `tailscale serve` does not publish its loopback port.
        """
        _, call = self.first(is_inbox_open)
        self.assertTrue("--tailscale" in call["argv"]
                        or call["env"].get("PLANNOTATOR_INBOX_TAILSCALE") not in (None, "", "0"),
                        call["argv"])

    def test_nothing_is_published_by_funnel(self):
        """Scenario: The UI and the Inboxes listen on loopback only
        Fails when: a listener of the sandbox is published to the internet with `tailscale
        funnel` or `tailscale serve --funnel`.
        """
        funnels = [c["argv"] for c in self.server.calls()
                   if c["tool"] == "tailscale" and any("funnel" in a for a in c["argv"])]
        self.assertEqual(funnels, [])

    def test_each_terminal_binds_loopback_behind_serve(self):
        """Scenario: The UI and the Inboxes listen on loopback only
        Fails when: a web terminal (ttyd) the server starts binds another interface than
        loopback, or no `tailscale serve` call publishes its port.
        """
        calls = self.server.calls()
        serves = [c["argv"] for c in calls if is_serve(c)]
        for call in [c for c in calls if c["tool"] == "ttyd"]:
            argv = call["argv"]
            bind = flag_value(argv, "--interface") or flag_value(argv, "-i")
            self.assertIn(bind, ("127.0.0.1", "lo", "localhost"), argv)
            port = flag_value(argv, "--port") or flag_value(argv, "-p")
            self.assertIsNotNone(port, argv)
            self.assertTrue(any(re.search(r"(^|[:/])%s$" % re.escape(port), a)
                                for serve in serves for a in serve), (argv, serves))


# The options of ttyd 1.7.7 that take a value.
TTYD_WITH_VALUE = ("-p", "--port", "-i", "--interface", "-U", "--socket-owner", "-c",
                   "--credential", "-H", "--auth-header", "-u", "--uid", "-g", "--gid", "-s",
                   "--signal", "-w", "--cwd", "-t", "--client-option", "-T", "--terminal-type",
                   "-m", "--max-clients", "-I", "--index", "-b", "--base-path", "-P",
                   "--ping-interval", "-f", "--srv-buf-size", "-C", "--ssl-cert", "-K",
                   "--ssl-key", "-A", "--ssl-ca", "-d", "--debug")
# ttyd's own port when it is given none.
TTYD_DEFAULT_PORT = "7681"


def ttyd_command(argv):
    """The command that ttyd runs: the arguments after its own options."""
    skip = False
    for i, arg in enumerate(argv):
        if skip:
            skip = False
        elif arg in TTYD_WITH_VALUE:
            skip = True
        elif not arg.startswith("-"):
            return argv[i:]
    return []


def serve_targets(argv):
    """The positional arguments of a `tailscale serve` call: its target, such as
    `http://127.0.0.1:7681` or `7681`, with `serve` itself left out."""
    with_value = ("--socket", "--https", "--http", "--tcp", "--tls-terminated-tcp",
                  "--set-path", "--service")
    out, skip, seen_serve = [], False, False
    for arg in argv:
        if skip:
            skip = False
        elif arg in with_value:
            skip = True
        elif arg.startswith("-"):
            continue
        elif not seen_serve and arg == "serve":
            seen_serve = True
        elif seen_serve:
            out.append(arg)
    return out


class TestTerminalOpensTheRunsSessions(StartedRunCase):
    """The step terminal of the run `demo`: ttyd on loopback with `claude agents` in the
    folder of the clone, published by `tailscale serve`.

    The terminal link of the management UI is `https://i2c-<name>.<tailnet>/`, so the serve
    call publishes ttyd at the root of HTTPS port 443 of the sandbox's tailnet host."""

    def terminal(self):
        terminals = [c for c in self.server.calls() if is_terminal(c)]
        self.assertEqual(len(terminals), 1, "want one ttyd call, got %r"
                         % [c["argv"] for c in terminals])
        return terminals[0]

    def terminal_port(self):
        argv = self.terminal()["argv"]
        return flag_value(argv, "--port") or flag_value(argv, "-p") or TTYD_DEFAULT_PORT

    def serves_of_the_terminal(self):
        port = self.terminal_port()
        return [c["argv"] for c in self.server.calls() if is_serve(c)
                and any(re.search(r"(^|[:/])%s/?$" % re.escape(port), target)
                        for target in serve_targets(c["argv"]))]

    def test_one_ttyd_runs_claude_agents(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: the start runs no ttyd, more than one, or a ttyd whose command is not
        `claude agents`.
        """
        argv = self.terminal()["argv"]
        command = ttyd_command(argv)
        self.assertEqual([os.path.basename(a) for a in command[:1]] + command[1:],
                         ["claude", "agents"], argv)

    def test_ttyd_runs_in_the_runs_folder(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: `claude agents` does not run in the folder that the clone step made (the
        folder of ttyd, or its `--cwd`), so it does not list the run's sessions.
        """
        call = self.terminal()
        folder = flag_value(call["argv"], "--cwd") or flag_value(call["argv"], "-w")
        folder = os.path.realpath(os.path.join(call["cwd"], folder or "."))
        self.assertEqual(self.server.clones(), [folder], call["argv"])

    def test_ttyd_binds_loopback(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: ttyd is not bound to loopback (`--interface 127.0.0.1` or `lo`), so it
        listens on every interface of the sandbox.
        """
        argv = self.terminal()["argv"]
        bind = flag_value(argv, "--interface") or flag_value(argv, "-i")
        self.assertIn(bind, ("127.0.0.1", "lo"), argv)

    def test_ttyd_lets_the_owner_type(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: ttyd starts without `--writable` (`-W`): ttyd 1.7 is read-only by default,
        so the owner could read the sessions but not type into them.
        """
        argv = self.terminal()["argv"]
        options = argv[:len(argv) - len(ttyd_command(argv))]
        self.assertTrue("-W" in options or "--writable" in options, argv)

    def test_ttyd_refuses_a_websocket_of_another_origin(self):
        """Scenario: The UI and the Inboxes listen on loopback only (the requirement Only the
        owner reaches the hub Inbox, the sandbox Inboxes and the sessions; F15, CWE-1385)
        Fails when: ttyd starts without `--check-origin` (`-O`), so a page of another site
        that the owner opens can open a WebSocket to the writable terminal through `tailscale
        serve` and type into the run's sessions.
        """
        argv = self.terminal()["argv"]
        options = argv[:len(argv) - len(ttyd_command(argv))]
        self.assertTrue("-O" in options or "--check-origin" in options, argv)

    def test_claude_agents_gets_the_claude_token(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: the Claude token of the start request is not in the environment of ttyd
        (which `claude agents` inherits), so the terminal shows the sessions as not logged in.
        """
        self.assertEqual(self.terminal()["env"].get("CLAUDE_CODE_OAUTH_TOKEN"),
                         TOKENS["claude_token"])

    def test_tailscale_serve_publishes_the_terminal_port(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: no `tailscale serve` call publishes the loopback port that ttyd listens on.
        """
        self.assertNotEqual(self.serves_of_the_terminal(), [],
                            [c["argv"] for c in self.server.calls() if is_serve(c)])

    def test_the_terminal_is_served_at_the_root_of_https(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: the serve call of the terminal publishes it on another port than HTTPS 443
        (`--https=<other>`, `--http`, `--tcp`) or below a path, so the terminal link of the
        UI, `https://i2c-demo.<tailnet>/`, does not open it.
        """
        serves = self.serves_of_the_terminal()
        self.assertEqual(len(serves), 1, serves)
        argv = serves[0]
        self.assertEqual(
            (flag_value(argv, "--https") or "443", flag_value(argv, "--set-path") or "/",
             [a for a in argv if a.split("=")[0] in ("--http", "--tcp",
                                                     "--tls-terminated-tcp")]),
            ("443", "/", []), argv)


class TestTokensNeverLogged(ServerCase):
    """A refused start, an accepted start and a second start, each holding the fake tokens."""

    @classmethod
    def setUpClass(cls):
        cls.server = StartServer()
        cls.codes = []
        cls.status_texts = []
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline and cls.server.process.poll() is None:
                try:
                    if cls.server.request("GET", "/readyz")[0] == 200:
                        break
                except OSError:
                    time.sleep(0.1)
            cls.codes.append(cls.server.request("POST", "/start", start_request(drop=("repo",)))[0])
            cls.codes.append(cls.server.request("POST", "/start", start_request())[0])
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                code, text = cls.server.request("GET", "/status")
                cls.status_texts.append(text)
                try:
                    if json.loads(text).get("phase") not in ("waiting", "starting"):
                        break
                except ValueError:
                    pass
                time.sleep(0.2)
            cls.codes.append(cls.server.request("POST", "/start", start_request())[0])
        except OSError:
            pass
        except Exception:
            cls.server.close()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.server.close()

    def setUp(self):
        self.assertEqual(self.codes, [400, 202, 409], self.server.output())

    def test_no_log_line_holds_a_token(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: the output of the start server holds a token, on a refused, an accepted or
        a second start request.
        """
        output = self.server.output()
        self.assertEqual([field for field, value in TOKENS.items() if value in output], [])

    def test_status_holds_no_token(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: an answer of `GET /status` holds a token.
        """
        texts = "\n".join(self.status_texts)
        self.assertEqual([field for field, value in TOKENS.items() if value in texts], [])

    def test_no_file_holds_a_token(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: a file that the start server or its tools left under HOME or in the
        folder it runs in holds a token (a log file included).
        """
        hits = []
        for path in self.server.root.rglob("*"):
            if self.server.fixtures in path.parents or not path.is_file():
                continue
            text = path.read_bytes().decode(errors="replace")
            hits += ["%s holds the %s" % (path.relative_to(self.server.root), field)
                     for field, value in TOKENS.items() if value in text]
        self.assertEqual(hits, [])

    def test_no_argument_holds_a_token(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: a token is passed to a tool in its arguments, where `ps` and logs see it,
        and not in its environment.
        """
        hits = ["%s %s" % (c["tool"], field) for c in self.server.calls()
                for field, value in TOKENS.items() if any(value in a for a in c["argv"])]
        self.assertEqual(hits, [])

    def test_the_session_gets_the_claude_token_in_its_environment(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: the Claude token of the start request does not reach the environment of
        the `claude --bg` session.
        """
        sessions = [c for c in self.server.calls() if is_session(c)]
        self.assertTrue(sessions)
        self.assertIn(TOKENS["claude_token"], sessions[0]["env"].values())

    def test_the_clone_gets_the_github_token_in_its_environment(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: the GitHub token of the start request does not reach the environment of
        the `git clone` call.
        """
        clones = [c for c in self.server.calls() if is_clone(c)]
        self.assertTrue(clones)
        self.assertIn(TOKENS["github_token"], clones[0]["env"].values())

    def test_the_tailnet_join_gets_the_tailscale_key(self):
        """Scenario: Tokens come from the Secrets and are never logged
        Fails when: the Tailscale key of the start request reaches `tailscale up` neither in
        its environment nor through a `file:` path that the tool reads (stdin included).
        """
        ups = [c for c in self.server.calls() if is_tailscale_up(c)]
        self.assertTrue(ups)
        key = TOKENS["tailscale_key"]
        self.assertTrue(key in ups[0]["env"].values() or ups[0].get("key_from_file") == key,
                        "the key did not reach tailscale up")


class TestWaitsBeforeAStart(ServerCase):
    def test_readyz_answers_200(self):
        """Scenario: Before a start the server waits
        Fails when: `GET /readyz` does not answer 200 while the server runs.
        """
        server = self.new_server()
        self.assertEqual(server.request("GET", "/readyz")[0], 200)

    def test_status_reports_waiting(self):
        """Scenario: Before a start the server waits
        Fails when: `GET /status` does not answer 200 with the phase `waiting` before a start.
        """
        server = self.new_server()
        code, status = server.phase()
        self.assertEqual((code, status.get("phase")), (200, "waiting"), status)

    def test_no_tool_runs_before_a_start(self):
        """Scenario: Before a start the server waits
        Fails when: the server runs a tool (tailscaled included) before it takes a start
        request, so the golden snapshot would hold a started step.
        """
        server = self.new_server()
        time.sleep(1.0)
        self.assertEqual([(c["tool"], c["argv"]) for c in server.calls()], [])


class TestMissingField(ServerCase):
    def test_each_missing_field_is_refused_with_its_name(self):
        """Scenario: A missing field is refused with its name
        Fails when: a start request without one of the fields of slice S1 is not answered 400
        with that field's name, or the answer names another field of the request.
        """
        for field in S1_FIELDS:
            with self.subTest(field=field):
                server = self.new_server()
                code, text = server.request("POST", "/start", start_request(drop=(field,)))
                self.assertEqual(code, 400, text)
                self.assertRegex(text, r"\b%s\b" % field)
                others = [f for f in S1_FIELDS if f not in (field, "name")
                          and re.search(r"\b%s\b" % f, text)]
                self.assertEqual(others, [], text)

    def test_a_missing_repo_starts_nothing(self):
        """Scenario: A missing field is refused with its name
        Fails when: a start request with no `repo` runs a tool or leaves the phase other than
        `waiting`.
        """
        server = self.new_server()
        server.request("POST", "/start", start_request(drop=("repo",)))
        time.sleep(1.0)
        self.assertEqual([(c["tool"], c["argv"]) for c in server.calls()], [])
        self.assertEqual(server.phase()[1].get("phase"), "waiting")

    def test_a_refused_request_does_not_use_up_the_start(self):
        """Scenario: A missing field is refused with its name
        Fails when: after a start request with no `repo` was refused, a whole start request is
        not accepted with 202.
        """
        server = self.new_server()
        server.request("POST", "/start", start_request(drop=("repo",)))
        code, text = server.request("POST", "/start", start_request())
        self.assertEqual(code, 202, text)


class TestSecondStart(ServerCase):
    # The clone waits 3 s, so the second request comes while the first start is starting.
    delay = {"git": 3}

    def test_second_start_while_starting_is_refused(self):
        """Scenario: A second start is refused
        Fails when: a start request that comes while the accepted start is still starting is
        not answered 409.
        """
        server = self.new_server()
        self.assertEqual(server.request("POST", "/start", start_request())[0], 202)
        code, text = server.request("POST", "/start", start_request("other"))
        self.assertEqual(code, 409, text)

    def test_second_start_after_running_is_refused(self):
        """Scenario: A second start is refused
        Fails when: a start request that comes after the accepted start is running is not
        answered 409.
        """
        server = self.new_server()
        self.assertEqual(server.request("POST", "/start", start_request())[0], 202)
        server.wait_phase_after_start(self)
        code, text = server.request("POST", "/start", start_request("other"))
        self.assertEqual(code, 409, text)

    def test_second_start_starts_nothing(self):
        """Scenario: A second start is refused
        Fails when: a refused second start runs a step: a second hostname, clone or session, or
        any call for the run `other`.
        """
        server = self.new_server()
        self.assertEqual(server.request("POST", "/start", start_request())[0], 202)
        server.request("POST", "/start", start_request("other"))
        server.wait_phase_after_start(self)
        server.request("POST", "/start", start_request("other"))
        time.sleep(1.0)
        calls = server.calls()
        counts = [sum(1 for c in calls if match(c)) for match in (is_hostname, is_clone, is_session)]
        other = [(c["tool"], c["argv"]) for c in calls
                 if any("i2c-other" in a or "example/other" in a for a in c["argv"])]
        self.assertEqual((counts, other), ([1, 1, 1], []))



# The model and the effort of a run (slice S4): the session starts with them.

def session_options(argv):
    """The arguments of a `claude --bg` call before a `--`: its options, never its prompt."""
    return argv[:argv.index("--")] if "--" in argv else argv


def has_flag(argv, flag):
    return any(arg == flag or arg.startswith(flag + "=") for arg in argv)


class TestSessionGetsTheModelAndEffort(StartedRunCase):
    """The start request of `demo` holds the model `opus` and the effort `high`."""

    def session(self):
        sessions = [c for c in self.server.calls() if is_session(c)]
        self.assertEqual(len(sessions), 1, [c["argv"] for c in sessions])
        return sessions[0]["argv"]

    def test_session_starts_with_the_model(self):
        """Scenario: The start form sets the model and effort
        Fails when: a start request with the model `opus` starts a session without
        `--model opus` among its options (no flag, another value, or the flag after `--`, where
        it would be part of the prompt).
        """
        argv = self.session()
        self.assertEqual(flag_value(session_options(argv), "--model"), "opus", argv)

    def test_session_starts_with_the_effort(self):
        """Scenario: The start form sets the model and effort
        Fails when: a start request with the effort `high` starts a session without
        `--effort high` among its options (no flag, another value, or the flag after `--`).
        """
        argv = self.session()
        self.assertEqual(flag_value(session_options(argv), "--effort"), "high", argv)

    def test_session_keeps_the_idea_as_its_prompt(self):
        """Scenario: The start form sets the model and effort
        Fails when: with the model and the effort added, the idea is no longer an argument of
        the session, or the model or the effort takes its place.
        """
        argv = self.session()
        self.assertIn("Add a page that says hello", argv)


class SessionOfOneStartCase(ServerCase):
    """One start server per test that takes one start request and ends its start."""

    def session_of(self, body):
        server = self.new_server()
        code, text = server.request("POST", "/start", body)
        self.assertEqual(code, 202, text)
        status = server.wait_phase_after_start(self)
        self.assertEqual(status.get("phase"), "running", status)
        sessions = [c for c in server.calls() if is_session(c)]
        self.assertEqual(len(sessions), 1, [c["argv"] for c in sessions])
        return sessions[0]["argv"]


class TestSessionGetsTheChosenModelAndEffort(SessionOfOneStartCase):
    def test_session_starts_with_another_model_and_effort(self):
        """Scenario: The start form sets the model and effort
        Fails when: the session gets a fixed model or effort, not the ones of the start
        request (here `sonnet` and `low`).
        """
        body = dict(start_request(), model="sonnet", effort="low")
        options = session_options(self.session_of(body))
        self.assertEqual((flag_value(options, "--model"), flag_value(options, "--effort")),
                         ("sonnet", "low"), options)


class TestNoModelOrEffort(SessionOfOneStartCase):
    """Assumption (the spec is silent): a start request whose model and effort are absent or
    empty is accepted, and its session gets no `--model` and no `--effort`, so Claude Code
    uses its own defaults."""

    def test_absent_model_and_effort_pass_no_flag(self):
        """Scenario: The start form sets the model and effort
        Fails when: a start request with no `model` and no `effort` is refused, or its session
        gets a `--model` or an `--effort` that the request did not hold.
        """
        argv = self.session_of(start_request(drop=("model", "effort")))
        self.assertEqual((has_flag(argv, "--model"), has_flag(argv, "--effort")),
                         (False, False), argv)

    def test_empty_model_and_effort_pass_no_flag(self):
        """Scenario: The start form sets the model and effort
        Fails when: a start request with an empty `model` and an empty `effort` is refused, or
        its session gets a `--model` or an `--effort` (an empty value included).
        """
        argv = self.session_of(dict(start_request(), model="", effort=""))
        self.assertEqual((has_flag(argv, "--model"), has_flag(argv, "--effort")),
                         (False, False), argv)



# A failed step (slice S8): the status reports `failed` with the step and the tool's error, and
# the steps after it do not run.

CLONE_ERROR = "fatal: repository 'https://github.com/example/demo.git/' not found"
def raw_post(server, length, body=b"", close_write=False, timeout=5.0):
    """POST /start on a socket of its own with the Content-Length header given as is, and
    return the status code of the answer, or None when no answer came within timeout or the
    server closed the connection without one. The write side stays open unless close_write,
    so a server that reads to the end of the stream waits for the timeout."""
    head = ("POST /start HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\n"
            "Content-Length: %s\r\n\r\n" % length).encode()
    with socket.create_connection(("127.0.0.1", server.port), timeout=timeout) as sock:
        sock.sendall(head + body)
        if close_write:
            sock.shutdown(socket.SHUT_WR)
        data = b""
        deadline = time.monotonic() + timeout
        try:
            while b"\r\n" not in data and time.monotonic() < deadline:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                data += chunk
        except (socket.timeout, ConnectionResetError):
            pass
    match = re.match(rb"HTTP/1\.[01] (\d{3})", data)
    return int(match.group(1)) if match else None


class FreshServerCase(unittest.TestCase):
    """A start server of its own for each test, with stand-ins that all succeed. Not a
    ServerCase: its class attribute `fail` (the stand-ins' failures) hides TestCase.fail, so a
    failed assertion on a sequence there ends in a TypeError instead of its message."""

    def new_server(self):
        server = StartServer()
        self.addCleanup(server.close)
        server.wait_ready(self)
        return server


class TestContentLengthIsChecked(FreshServerCase):
    """A start request whose Content-Length is no length the server may read (F16: CWE-20,
    CWE-770). The answer must come while the connection stays open."""

    WHOLE = json.dumps(start_request()).encode()

    def test_a_negative_length_is_refused_without_reading_to_the_end(self):
        """Scenario: A missing field is refused with its name (a start request the server
        cannot read; F16, CWE-770)
        Fails when: a start request with `Content-Length: -1` gets no 400 within 5 s while the
        peer keeps the connection open, as a server that reads until the peer closes does.
        """
        server = self.new_server()
        self.assertEqual(raw_post(server, "-1", self.WHOLE), 400, server.output())

    def test_a_negative_length_starts_nothing(self):
        """Scenario: A missing field is refused with its name (and starts nothing; F16)
        Fails when: a whole start request sent with `Content-Length: -1`, whose peer then
        closes its side, is taken as a start: a tool runs or the phase leaves `waiting`.
        """
        server = self.new_server()
        raw_post(server, "-1", self.WHOLE, close_write=True)
        time.sleep(1.0)
        self.assertEqual(([(c["tool"], c["argv"]) for c in server.calls()],
                          server.phase()[1].get("phase")), ([], "waiting"))

    def test_a_length_that_is_no_number_is_refused_with_400(self):
        """Scenario: A missing field is refused with its name (a start request the server
        cannot read; F16, CWE-20)
        Fails when: a start request with `Content-Length: abc` is answered with no 400 (a
        ValueError that ends the handler closes the connection with no answer).
        """
        server = self.new_server()
        self.assertEqual(raw_post(server, "abc", self.WHOLE), 400, server.output())

    def test_an_over_large_length_is_refused_before_its_body(self):
        """Scenario: A missing field is refused with its name (a body past the limit; F16)
        Fails when: a start request that announces 100 MiB and sends no body gets no 400 or
        413 within 5 s, as a server that waits to read the body does.
        """
        server = self.new_server()
        self.assertIn(raw_post(server, str(100 << 20)), (400, 413), server.output())

    def test_an_exact_length_is_still_taken(self):
        """Scenario: A missing field is refused with its name (the other side: a start request
        with its true length)
        Fails when: a whole start request whose Content-Length is the length of its body, sent
        on a connection that stays open, is not answered 202.
        """
        server = self.new_server()
        self.assertEqual(raw_post(server, str(len(self.WHOLE)), self.WHOLE), 202,
                         server.output())


class TestStartRequestFieldsAreChecked(FreshServerCase):
    """A start request whose name is no DNS label or whose repo is not https (the requirement
    The start server takes one start request, as the owner's answer to F11 extended it)."""

    def assert_refused(self, request, field):
        server = self.new_server()
        code, text = server.request("POST", "/start", request)
        time.sleep(0.5)
        self.assertEqual((code, bool(re.search(r"\b%s\b" % field, text)),
                          [(c["tool"], c["argv"]) for c in server.calls()]),
                         (400, True, []), text)

    def test_a_repo_that_is_not_https_is_refused_with_its_name(self):
        """Scenario: A missing field is refused with its name (a repo that is not https; F11)
        Fails when: a start request with an SSH, scp-style, plain-http or file repo is not
        answered 400 naming `repo`, or runs a tool.
        """
        for repo in ("git@github.com:owner/repo.git", "ssh://git@github.com/owner/repo.git",
                     "http://github.com/owner/repo.git", "file:///srv/agent/work"):
            with self.subTest(repo=repo):
                self.assert_refused(dict(start_request(), repo=repo), "repo")

    def test_a_name_that_is_no_dns_label_is_refused_with_its_name(self):
        """Scenario: A missing field is refused with its name (a name that is no DNS label;
        F11)
        Fails when: a start request whose name has a capital, an underscore, a leading or
        trailing dash, or 64 characters (longer than any DNS label) is not answered 400 naming
        `name`, or runs a tool.
        """
        for name in ("Demo", "de_mo", "-demo", "demo-", "a" * 64):
            with self.subTest(name=name):
                self.assert_refused(dict(start_request(), name=name), "name")


# The real `tailscale up` names the key it refused; the status must still hold no token.
TAILNET_ERROR = "backend error: invalid key"


class FailedStartCase(ServerCase):
    """One start server whose stand-in named in `fail` fails, after the start request of `demo`
    and the end of its start."""

    @classmethod
    def setUpClass(cls):
        cls.server = StartServer(delay=cls.delay, fail=cls.fail, step_timeout=cls.step_timeout)
        cls.answer = None
        cls.status = None
        cls.status_text = ""
        try:
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline and cls.server.process.poll() is None:
                try:
                    if cls.server.request("GET", "/readyz")[0] == 200:
                        cls.answer = cls.server.request("POST", "/start", start_request())
                        break
                except OSError:
                    time.sleep(0.1)
            if cls.answer and cls.answer[0] == 202:
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    cls.status_code, cls.status_text = cls.server.request("GET", "/status")
                    try:
                        cls.status = json.loads(cls.status_text)
                    except ValueError:
                        cls.status = {"unparsed": cls.status_text}
                    if cls.status.get("phase") not in ("waiting", "starting"):
                        break
                    time.sleep(0.2)
            # A step that would still run after the failure has a moment to show in the calls.
            time.sleep(1.0)
        except Exception:
            cls.server.close()
            raise

    @classmethod
    def tearDownClass(cls):
        cls.server.close()

    def setUp(self):
        self.assertIsNotNone(self.answer, "the start server did not take the start request: %s"
                             % self.server.output())
        self.assertEqual(self.answer[0], 202, self.answer[1])

    def ran(self):
        """The names of the steps whose tool call the stand-ins saw."""
        calls = self.server.calls()
        return [step for step, match in STEPS if any(match(c) for c in calls)]


class TestAFailedCloneShowsInTheStatus(FailedStartCase):
    fail = {"git clone": {"code": 128, "stderr": CLONE_ERROR + "\n"}}

    def test_status_reports_failed_at_the_step_clone(self):
        """Scenario: A failed step shows in the status
        Fails when: after `git clone` exits 128, `GET /status` does not report the phase
        `failed` with the step `clone`.
        """
        self.assertEqual((self.status.get("phase"), self.status.get("step")), ("failed", "clone"),
                         self.status_text)

    def test_status_holds_the_error_of_git(self):
        """Scenario: A failed step shows in the status
        Fails when: the `error` of the failed status does not hold what `git clone` wrote to
        its standard error.
        """
        self.assertIn(CLONE_ERROR, str(self.status.get("error")), self.status_text)

    def test_the_steps_after_the_clone_do_not_run(self):
        """Scenario: A failed step shows in the status
        Fails when: after the clone failed, the start runs ttyd, `tailscale serve` or the
        `claude --bg` session.
        """
        later = [(c["tool"], c["argv"]) for c in self.server.calls()
                 if is_terminal(c) or is_serve(c) or is_session(c)]
        self.assertEqual(later, [])

    def test_the_steps_before_the_clone_ran(self):
        """Scenario: A failed step shows in the status (the other side: the steps before it)
        Fails when: the start reports the clone failed without having run the steps before it,
        hostname, tailnet, inbox and link, and the clone itself.
        """
        self.assertEqual(self.ran(), ["hostname", "tailnet", "inbox", "link", "clone"])


class TestAFailedTailnetShowsInTheStatus(FailedStartCase):
    fail = {"tailscale up": {"code": 1, "stderr": "%s: %s not valid\n"
                             % (TAILNET_ERROR, TOKENS["tailscale_key"])}}

    def test_status_reports_failed_at_the_step_tailnet(self):
        """Scenario: A failed step shows in the status
        Fails when: after `tailscale up` exits 1, `GET /status` does not answer 200 with the
        phase `failed` and the step `tailnet`.
        """
        self.assertEqual((self.status_code, self.status.get("phase"), self.status.get("step")),
                         (200, "failed", "tailnet"), self.status_text)

    def test_status_holds_the_error_of_tailscale(self):
        """Scenario: A failed step shows in the status
        Fails when: the `error` of the failed status does not hold what `tailscale up` wrote
        to its standard error.
        """
        self.assertIn(TAILNET_ERROR, str(self.status.get("error")), self.status_text)

    def test_status_holds_no_token(self):
        """Scenario: A failed step shows in the status (the tool's error named the key)
        Fails when: the failed status, whose error comes from a tool that wrote the Tailscale
        key, holds a token, or the output of the start server does.
        """
        text = self.status_text + "\n" + self.server.output()
        self.assertEqual([field for field, value in TOKENS.items() if value in text], [])

    def test_the_steps_after_the_tailnet_do_not_run(self):
        """Scenario: A failed step shows in the status
        Fails when: after the tailnet join failed, the start runs a later step: the Inbox, the
        link, the clone, the terminal or the session.
        """
        self.assertEqual(self.ran(), ["hostname", "tailnet"])


class TestAHungCloneFailsTheRun(FailedStartCase):
    """The stand-in git sleeps 60 s before it answers, and the step's time limit is 3 s in place
    of the real 2 minutes (STEP_LIMIT_RUNNER), so the clone runs past its limit."""

    delay = {"git": 60}
    step_timeout = 3

    def test_status_reports_failed_at_the_step_clone(self):
        """Scenario: A clone that hangs fails the run
        Fails when: a `git clone` that runs past the time limit of its step leaves the start
        `starting`, or `GET /status` reports another phase or step than `failed` at `clone`.
        """
        self.assertEqual((self.status.get("phase"), self.status.get("step")), ("failed", "clone"),
                         self.status_text)


def load_start():
    """start.py as a module, to read its module constants; loading it starts no server."""
    spec = importlib.util.spec_from_file_location("i2c_sandbox_start", START)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestTheTimeLimitsOfTheSteps(unittest.TestCase):
    def test_tailnet_has_3_minutes_and_each_other_step_2(self):
        """Scenario: A clone that hangs fails the run (the limits of the requirement: 3 minutes
        for joining the tailnet, 2 minutes for each other step, the clone included)
        Fails when: start.py's time limit of a step is not 120 s, or that of the tailnet join is
        not 180 s, so the hung-clone test above, run with a shorter limit, would test another
        limit than the spec's.
        """
        start = load_start()
        self.assertEqual((start.STEP_TIMEOUT, start.UP_TIMEOUT), (120, 180))


if __name__ == "__main__":
    unittest.main()

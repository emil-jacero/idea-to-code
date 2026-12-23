#!/usr/bin/env python3
"""The start server of a sandbox: GET /readyz, POST /start and GET /status on port 80.

Usage: python3 start.py [--port PORT]

The management UI sends one start request through Substrate's router. The server then runs the
steps of a run in order: hostname, tailnet, inbox, link, clone, terminal and session. The session
starts with the optional `model` and `effort` of the request. Before that request
it runs no tool, so the golden snapshot of the sandbox holds no started step and no two
sandboxes share a node key.

The three tokens of the request (`claude_token`, `github_token`, `tailscale_key`) live only in
the environment of the processes the steps start. The server writes them to no file, no log line
and no argument, and its own environment never holds them.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# The fields of a start request, in the order they are checked.
FIELDS = ("name", "repo", "idea", "hub_offer", "claude_token", "github_token", "tailscale_key")
# Optional fields: absent or empty, the session passes no flag and Claude Code uses its defaults.
OPTIONAL_FIELDS = ("model", "effort")
TOKEN_FIELDS = ("claude_token", "github_token", "tailscale_key")

# A run name is a DNS label that still fits `i2c-<name>` in 63 bytes.
RUN_NAME = re.compile(r"^[a-z0-9]([-a-z0-9]{0,52}[a-z0-9])?$")

MAX_BODY = 1 << 20
INBOX_PORT = "3939"
# ttyd's own port: the web terminal listens on loopback only, `tailscale serve` publishes it.
TERMINAL_PORT = "7681"
# tailscaled's outbound proxy: userspace mode gives ordinary processes no route to the tailnet.
PROXY_ADDRESS = "localhost:1055"
STEP_TIMEOUT = 120
UP_TIMEOUT = 180


class StepError(Exception):
    """A step of the start failed; the message is safe to show (no token)."""


class Run:
    """The settings of one accepted start request and the phase of its start."""

    def __init__(self):
        self.lock = threading.Lock()
        self.phase = "waiting"
        self.step = None
        self.error = None
        self.accepted = False

    def status(self):
        with self.lock:
            body = {"phase": self.phase}
            if self.phase == "failed":
                body.update(step=self.step, error=self.error)
            return body

    def accept(self):
        """Take the one start; False when one was accepted before."""
        with self.lock:
            if self.accepted:
                return False
            self.accepted = True
            self.phase = "starting"
            return True

    def finish(self, step=None, error=None):
        with self.lock:
            if error is None:
                self.phase = "running"
            else:
                self.phase, self.step, self.error = "failed", step, error


def log(message):
    print(message, flush=True)


def home():
    return os.path.expanduser("~")


def data_dir():
    return os.environ.get("I2C_DATA_DIR") or os.path.join(home(), ".local", "share", "i2c")


def scrub(text, secrets):
    for secret in secrets:
        text = text.replace(secret, "<token>")
    return text


def tail(text, lines=5):
    return "\n".join([line for line in text.strip().splitlines() if line.strip()][-lines:])


def without_proxy(env):
    """tailscaled must not use a proxy: it would proxy through itself and hang."""
    return {k: v for k, v in env.items()
            if k.lower() not in ("http_proxy", "https_proxy", "no_proxy", "all_proxy")}


class Steps:
    """The steps of one run. Each tool gets its own copy of the environment."""

    def __init__(self, request):
        self.request = request
        self.name = request["name"]
        self.host = "i2c-" + self.name
        self.secrets = [request[field] for field in TOKEN_FIELDS]
        self.data = data_dir()
        # The default socket of tailscaled: Plannotator's own `tailscale serve` finds no other.
        self.socket = os.environ.get("I2C_TS_SOCKET", "/var/run/tailscale/tailscaled.sock")
        self.workdir = None

    def run(self, argv, env=None, cwd=None, stdin=None, timeout=STEP_TIMEOUT):
        try:
            done = subprocess.run(argv, env=env, cwd=cwd, input=stdin, capture_output=True,
                                  text=True, timeout=timeout)
        except FileNotFoundError:
            raise StepError("%s is not installed" % argv[0])
        except subprocess.TimeoutExpired:
            raise StepError("%s did not finish within %d s" % (argv[0], timeout))
        if done.returncode != 0:
            output = scrub(tail(done.stderr or done.stdout), self.secrets)
            raise StepError("%s exited %d: %s" % (argv[0], done.returncode, output))
        return done

    def proxied_env(self):
        """The environment of the Inbox processes: plannotator reaches the tailnet through
        tailscaled's proxy, in lower and upper case."""
        proxy = "http://" + PROXY_ADDRESS
        env = dict(os.environ)
        env.update(https_proxy=proxy, HTTPS_PROXY=proxy, no_proxy="127.0.0.1,localhost",
                   NO_PROXY="127.0.0.1,localhost",
                   PLANNOTATOR_DATA_DIR=os.path.join(self.data, "plannotator"),
                   PLANNOTATOR_INBOX_PORT=INBOX_PORT)
        return env

    def hostname(self):
        self.run(["hostname", self.host])

    def tailnet(self):
        state = os.path.join(self.data, "tailscale")
        os.makedirs(state, exist_ok=True)
        try:
            os.makedirs(os.path.dirname(self.socket), exist_ok=True)
        except OSError:
            pass  # tailscaled says so when it cannot make the folder of its socket
        env = without_proxy(os.environ)
        env["TS_ASSUME_NETWORK_UP_FOR_TEST"] = "1"
        with open(os.path.join(state, "tailscaled.log"), "ab") as out:
            subprocess.Popen(
                ["tailscaled", "--tun=userspace-networking",
                 "--state=" + os.path.join(state, "tailscaled.state"),
                 "--socket=" + self.socket, "--outbound-http-proxy-listen=" + PROXY_ADDRESS],
                env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
        self.wait_for_tailscaled()
        # The key reaches `tailscale up` on standard input through `file:`, and in TS_AUTHKEY,
        # so it is in no argument and in no file.
        up_env = without_proxy(os.environ)
        up_env["TS_AUTHKEY"] = self.request["tailscale_key"]
        self.run(["tailscale", "--socket=" + self.socket, "up", "--hostname=" + self.host,
                  "--accept-dns=false", "--reset", "--auth-key=file:/dev/stdin"],
                 env=up_env, stdin=self.request["tailscale_key"] + "\n", timeout=UP_TIMEOUT)

    def wait_for_tailscaled(self):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            done = subprocess.run(["tailscale", "--socket=" + self.socket, "status", "--json"],
                                  capture_output=True, text=True, timeout=30)
            try:
                if "BackendState" in json.loads(done.stdout):
                    return
            except ValueError:
                pass
            time.sleep(0.5)
        raise StepError("tailscaled did not answer within 30 s")

    def inbox(self):
        self.run(["plannotator", "inbox", "--open", "--tailscale"], env=self.proxied_env())

    def link(self):
        self.run(["plannotator", "inbox", "link", self.request["hub_offer"]],
                 env=self.proxied_env())

    def git_env(self):
        """git and gh read the GitHub token from the environment: a credential helper that
        echoes it, set through GIT_CONFIG_* so that it is no argument and no file."""
        env = dict(os.environ)
        token = self.request["github_token"]
        env.update(GITHUB_TOKEN=token, GH_TOKEN=token, GIT_TERMINAL_PROMPT="0",
                   GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="credential.helper",
                   GIT_CONFIG_VALUE_0='!f() { echo username=x-access-token; '
                                      'echo "password=$GITHUB_TOKEN"; }; f')
        return env

    def clone(self):
        root = os.path.join(home(), "work")
        os.makedirs(root, exist_ok=True)
        self.workdir = os.path.join(root, self.name)
        self.run(["git", "clone", "--", self.request["repo"], self.workdir],
                 env=self.git_env(), cwd=root)

    def claude_env(self):
        """The environment of the processes that run Claude Code: the Claude token and the
        Inbox settings, on top of the git environment."""
        env = self.git_env()
        env.update(CLAUDE_CODE_OAUTH_TOKEN=self.request["claude_token"],
                   PLANNOTATOR_DATA_DIR=os.path.join(self.data, "plannotator"),
                   PLANNOTATOR_INBOX_PORT=INBOX_PORT)
        return env

    def terminal(self):
        """The web terminal: ttyd on loopback runs `claude agents` in the run's folder, and
        `tailscale serve` publishes it on the tailnet at the root of HTTPS port 443. The serve
        call uses the background form, so it does not block the start."""
        with open(os.path.join(self.data, "ttyd.log"), "ab") as out:
            subprocess.Popen(
                ["ttyd", "--interface", "127.0.0.1", "--port", TERMINAL_PORT, "--writable",
                 "--check-origin", "--cwd", self.workdir, "claude", "agents"],
                env=self.claude_env(), cwd=self.workdir, stdin=subprocess.DEVNULL, stdout=out,
                stderr=out, start_new_session=True)
        self.run(["tailscale", "--socket=" + self.socket, "serve", "--bg",
                  "http://127.0.0.1:" + TERMINAL_PORT], env=without_proxy(os.environ))

    def session(self):
        env = self.claude_env()
        idea = self.request["idea"]
        argv = ["claude", "--bg", "--name", self.name]
        # Separate arguments, never a shell string; they come before `--`, so never in the prompt.
        for field in OPTIONAL_FIELDS:
            if self.request.get(field):
                argv += ["--" + field, self.request[field]]
        argv += ["--", idea] if idea.startswith("-") else [idea]
        self.run(argv, env=env, cwd=self.workdir)

    def all(self):
        return (("hostname", self.hostname), ("tailnet", self.tailnet), ("inbox", self.inbox),
                ("link", self.link), ("clone", self.clone), ("terminal", self.terminal),
                ("session", self.session))


def start_run(run, request):
    steps = Steps(request)
    for step, action in steps.all():
        log("step %s" % step)
        try:
            action()
        except StepError as error:
            log("step %s failed" % step)
            run.finish(step, scrub(str(error), steps.secrets))
            return
        except Exception as error:  # a step must end in a status, whatever it raises
            log("step %s failed" % step)
            run.finish(step, scrub("%s: %s" % (type(error).__name__, error), steps.secrets))
            return
    log("running")
    run.finish()


def check(request):
    """The refusal of a start request as a message that names one field, or None."""
    if not isinstance(request, dict):
        return "the body is not a JSON object"
    for field in FIELDS:
        value = request.get(field)
        if value is None or value == "":
            return "missing field: " + field
        if not isinstance(value, str):
            return "invalid field: " + field
    if not RUN_NAME.match(request["name"]):
        return "invalid field: name"
    for field in OPTIONAL_FIELDS:
        if request.get(field) is not None and not isinstance(request[field], str):
            return "invalid field: " + field
    if not request["repo"].startswith("https://"):
        return "invalid field: repo"
    return None


def handler_for(run):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body):
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/readyz":
                self.reply(200, {"ready": True})
            elif self.path == "/status":
                self.reply(200, run.status())
            else:
                self.reply(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/start":
                self.reply(404, {"error": "not found"})
                return
            # Refuse a bad length before any read: a negative one would read until the peer closes.
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            if length < 0:
                self.reply(400, {"error": "the Content-Length is not a length"})
                return
            if length > MAX_BODY:
                self.reply(400, {"error": "the body is too large"})
                return
            raw = self.rfile.read(length)
            if run.accepted:
                self.reply(409, {"error": "a start was accepted before"})
                return
            try:
                request = json.loads(raw)
            except ValueError:
                request = None
            problem = check(request)
            if problem:
                self.reply(400, {"error": problem})
                return
            if not run.accept():
                self.reply(409, {"error": "a start was accepted before"})
                return
            threading.Thread(target=start_run, args=(run, request), daemon=True).start()
            self.reply(202, {"phase": "starting"})

        def log_message(self, fmt, *args):
            # The request line only: never the body.
            log("%s %s" % (self.address_string(), fmt % args))

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description="The start server of a sandbox.")
    parser.add_argument("--port", type=int, default=80)
    args = parser.parse_args(argv)
    run = Run()
    # The router reaches the sandbox on its own address, so this one listener cannot bind
    # loopback; the sandbox's network admits only the router.
    server = ThreadingHTTPServer(("0.0.0.0", args.port), handler_for(run))
    server.daemon_threads = True
    log("the start server listens on port %d" % args.port)
    server.serve_forever()


if __name__ == "__main__":
    sys.exit(main())

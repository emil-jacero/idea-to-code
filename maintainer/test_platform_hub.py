"""Tests for platform/hub/entrypoint.py, the entrypoint of the hub pod (the seam Hub pod of the
change hosted-platform, which the design tests through its rows; here the hub's half of the
scenario The UI and the Inboxes listen on loopback only, finding F25 of verify).

Each test runs the entrypoint as a command with a temporary data folder and HOME, the fake
Tailscale auth key in TS_AUTHKEY, and a folder of stand-ins first on PATH for tailscaled,
tailscale and plannotator, as the tests of the start server do. Each stand-in writes one JSON
line per call to a file outside the data folder. The entrypoint ends by running the UI binary
of the image, `/usr/local/bin/i2c-ui`, which is not on this machine: that last exec fails, and
the tests read the calls made before it. No stand-in reaches the network, and the key is fake.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ENTRYPOINT = REPO_ROOT / "platform" / "hub" / "entrypoint.py"

TOOLS = ("tailscaled", "tailscale", "plannotator")
FAKE_KEY = "tskey-auth-fake-hub-71c2e9"
# The loopback port of the UI in these tests: another one than the entrypoint's default, so a
# serve call that names a fixed port shows.
UI_PORT = "18091"

STANDIN = r'''
import json, os, sys

tool = os.path.basename(sys.argv[0])
here = os.path.dirname(os.path.abspath(sys.argv[0]))
with open(os.path.join(here, "standin.json")) as f:
    cfg = json.load(f)
args = sys.argv[1:]
rec = {"tool": tool, "argv": args, "env_tailscale": os.environ.get("PLANNOTATOR_INBOX_TAILSCALE")}
if tool == "tailscale" and any(a.endswith("file:/dev/stdin") for a in args):
    rec["stdin"] = sys.stdin.read().strip()
with open(cfg["log"], "a") as log:
    log.write(json.dumps(rec) + "\n")
if tool == "tailscale" and "status" in args:
    print(json.dumps({"BackendState": "Running",
                      "Self": {"HostName": "i2c-hub", "DNSName": "i2c-hub.example.ts.net."}}))
elif tool == "plannotator" and "inbox" in args:
    print("Inbox on http://localhost:3939/")
sys.exit(0)
'''


def serve_targets(argv):
    """The words of a `tailscale serve` call after `serve` that are no option and no option's
    value: its target, such as `http://127.0.0.1:8080` or `8080`."""
    with_value = ("--socket", "--https", "--http", "--tcp", "--tls-terminated-tcp",
                  "--set-path", "--service")
    out, skip, seen = [], False, False
    for arg in argv:
        if skip:
            skip = False
        elif arg in with_value:
            skip = True
        elif arg.startswith("-"):
            continue
        elif not seen and arg == "serve":
            seen = True
        elif seen and arg not in ("on", "off", "reset", "status"):
            out.append(arg)
    return out


def is_loopback_target(target):
    """True for a serve target on this machine's loopback: a bare port, or an address of
    127.0.0.1, localhost or [::1]."""
    if re.fullmatch(r"\d+", target):
        return True
    return re.match(r"^(https?\+?\w*://)?(127\.0\.0\.1|localhost|\[::1\])(:\d+)?(/|$)",
                    target) is not None


def targets_port(target, port):
    return re.search(r"(^|:)%s(/|$)" % re.escape(port), target) is not None


class TestHubPublishesOnlyByServe(unittest.TestCase):
    """One run of the hub entrypoint with the stand-ins."""

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        root = Path(cls._tmp.name)
        (root / "home").mkdir()
        bin_dir = root / "bin"
        bin_dir.mkdir()
        cls.log = root / "calls.jsonl"
        cls.log.write_text("", encoding="utf-8")
        (bin_dir / "standin.json").write_text(json.dumps({"log": str(cls.log)}),
                                              encoding="utf-8")
        for tool in TOOLS:
            path = bin_dir / tool
            path.write_text("#!%s\n%s" % (sys.executable, STANDIN), encoding="utf-8")
            path.chmod(0o755)
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("TS_", "PLANNOTATOR_", "UI_", "HUB_"))}
        env.update({"PATH": "%s%s%s" % (bin_dir, os.pathsep, os.environ.get("PATH", "")),
                    "HOME": str(root / "home"), "I2C_DATA_DIR": str(root / "data"),
                    "TS_AUTHKEY": FAKE_KEY, "UI_PORT": UI_PORT})
        cls.done = subprocess.run([sys.executable, str(ENTRYPOINT)], cwd=root, env=env,
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  timeout=120)
        cls.calls = [json.loads(line) for line in cls.log.read_text().splitlines()
                     if line.strip()]

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def output(self):
        return "exit %d\n%s%s\ncalls: %s" % (self.done.returncode, self.done.stdout[-2000:],
                                             self.done.stderr[-2000:],
                                             [[c["tool"]] + c["argv"] for c in self.calls])

    def serves(self):
        return [c["argv"] for c in self.calls if c["tool"] == "tailscale" and "serve" in c["argv"]]

    def test_the_hub_inbox_opens_with_tailscale(self):
        """Scenario: The UI and the Inboxes listen on loopback only (the hub Inbox; F25)
        Fails when: the hub entrypoint opens the hub Inbox without `--tailscale` (or
        PLANNOTATOR_INBOX_TAILSCALE), so `tailscale serve` does not publish its loopback port,
        or opens no hub Inbox at all.
        """
        opens = [c for c in self.calls if c["tool"] == "plannotator"
                 and "inbox" in c["argv"] and "--open" in c["argv"]]
        self.assertTrue(opens, self.output())
        self.assertTrue(all("--tailscale" in c["argv"]
                            or c.get("env_tailscale") not in (None, "", "0") for c in opens),
                        self.output())

    def test_the_ui_is_published_by_serve_on_its_loopback_port(self):
        """Scenario: The UI and the Inboxes listen on loopback only (the management UI; F25)
        Fails when: no `tailscale serve` call of the hub publishes the UI's loopback port
        (UI_PORT, here 18091), so the owner cannot reach the UI, or it is published on another
        port than the one the UI binds.
        """
        published = [argv for argv in self.serves()
                     if any(targets_port(t, UI_PORT) for t in serve_targets(argv))]
        self.assertTrue(published, self.output())

    def test_every_serve_of_the_hub_targets_loopback(self):
        """Scenario: The UI and the Inboxes listen on loopback only (every listener of the hub;
        F25)
        Fails when: a `tailscale serve` call of the hub targets an address other than the
        loopback of the pod (such as 0.0.0.0, the pod's IP or a Service), so a listener off
        loopback is published.
        """
        outside = [argv for argv in self.serves()
                   if not all(is_loopback_target(t) for t in serve_targets(argv))]
        self.assertEqual(outside, [], self.output())

    def test_nothing_of_the_hub_is_published_by_funnel(self):
        """Scenario: The UI and the Inboxes listen on loopback only (the hub reaches the
        tailnet only through `tailscale serve`; F25)
        Fails when: the hub entrypoint publishes a listener to the internet with
        `tailscale funnel` or `tailscale serve --funnel`.
        """
        funnels = [c["argv"] for c in self.calls
                   if c["tool"] == "tailscale" and any("funnel" in a for a in c["argv"])]
        self.assertEqual(funnels, [], self.output())


if __name__ == "__main__":
    unittest.main()

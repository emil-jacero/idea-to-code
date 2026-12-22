"""A container test of the sandbox image (the seam Sandbox image of the change hosted-platform,
slice S1), in the form of evidence/14-claude-bg-container-check/run.sh of the change.

It builds platform/sandbox/Dockerfile with docker or podman, whichever is on the PATH (docker
first), with the folder platform/sandbox as the build context, then runs the pinned tools in
the image and starts `claude --bg` with a fake token. The build needs the network and takes
minutes the first time; later builds reuse the engine's cache under the tag below.

Without docker and podman on the PATH the image tests skip, except when the environment
variable `CI` is set: then they fail, so a CI job that lost its container engine cannot pass
in silence. The pin tests read only the Dockerfiles (of the sandbox and of the hub) and the
sandbox's settings.json, and run everywhere.

The token is fake and goes to the container by name only (`-e CLAUDE_CODE_OAUTH_TOKEN`).
"""

import functools
import json
import os
import re
import shutil
import subprocess
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTEXT = REPO_ROOT / "platform" / "sandbox"
DOCKERFILE = CONTEXT / "Dockerfile"
SETTINGS = CONTEXT / "settings.json"
HUB_DOCKERFILE = REPO_ROOT / "platform" / "hub" / "Dockerfile"
TAG = "i2c-sandbox-test:local"
FAKE_TOKEN = "fake-claude-token-for-the-image-test"
PROMPT = "Reply with the single word READY."

VERSION = re.compile(r"^\d+\.\d+\.\d+$")


def engine():
    return shutil.which("docker") or shutil.which("podman")


def pins(dockerfile=DOCKERFILE):
    """The build arguments of a Dockerfile with their default values: `ARG NAME=value`."""
    found = {}
    for line in dockerfile.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*ARG\s+(\w+)=(\S+)\s*$", line)
        if match:
            found[match.group(1)] = match.group(2).strip("\"'")
    return found


def expanded(dockerfile=DOCKERFILE):
    """The text of a Dockerfile with each line continuation joined and each `${ARG}` or `$ARG`
    of a build argument written out with its default value."""
    values = pins(dockerfile)
    text = re.sub(r"\\\n", " ", dockerfile.read_text(encoding="utf-8"))
    text = re.sub(r"\$\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), text)
    return re.sub(r"\$(\w+)", lambda m: values.get(m.group(1), m.group(0)), text)


def apt_packages(text):
    """The words of each `apt-get install` (or `apt install`) command of a Dockerfile text: a
    package with its version is `name=version`."""
    words = []
    for command in re.findall(r"\bapt(?:-get)?\s+install\b([^&;|\n]*)", text):
        words += [w for w in command.split() if not w.startswith("-")]
    return words


# The sandbox's tools that a release download or npm installs, each with the pattern of its
# version in the expanded Dockerfile (the requirement The images pin their tools).
DOWNLOADED = {
    "Claude Code": r"@anthropic-ai/claude-code@(\S+)",
    "OpenSpec": r"@fission-ai/openspec@(\S+)",
    "Plannotator": r"backnotprop/plannotator/releases/download/v([^/\s]+)/",
    "Tailscale": r"tailscale_([^_/\s]+)_amd64\.tgz",
    "gh": r"cli/cli/releases/download/v([^/\s]+)/",
    "ttyd": r"tsl0922/ttyd/releases/download/([^/\s]+)/",
    "the idea-to-code plugin": r"emil-jacero/idea-to-code#v([^\"'\s]+)",
}

# The sandbox's tools that apt installs, and what counts as their pin: `name=version` with no
# wildcard (PyYAML may come from pip as `pyyaml==X.Y.Z` instead).
APT_TOOLS = ("git", "python3", "python3-yaml")
PLANNOTATOR_SOURCE = "backnotprop/plannotator"
COMMIT = re.compile(r"^[0-9a-f]{40}$")


def plannotator_marketplace_refs(text):
    """The ref of each `claude plugin marketplace add backnotprop/plannotator[#ref]` of an
    expanded Dockerfile text: "" for an add with no ref."""
    return [m.group(1) or "" for m in re.finditer(
        r"marketplace\s+add\s+[\"']?%s(?:#([^\"'\s]+))?" % re.escape(PLANNOTATOR_SOURCE),
        text)]


@functools.lru_cache(maxsize=None)
def build():
    """Build the image once for this file; return the finished process."""
    return subprocess.run(
        [engine(), "build", "-t", TAG, "-f", str(DOCKERFILE), str(CONTEXT)],
        capture_output=True, text=True, timeout=1800,
    )


class ImageCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if engine() is None:
            if "CI" in os.environ:
                raise AssertionError("neither docker nor podman is on the PATH")
            raise unittest.SkipTest("neither docker nor podman is on the PATH")
        cls.built = build()

    def setUp(self):
        self.assertEqual(self.built.returncode, 0,
                         "the image does not build:\n" + self.built.stdout[-3000:]
                         + self.built.stderr[-3000:])

    def run_tool(self, tool, *args):
        done = subprocess.run([engine(), "run", "--rm", "--entrypoint", tool, TAG, *args],
                              capture_output=True, text=True, timeout=300)
        return done.stdout + done.stderr


class TestPinnedVersions(ImageCase):
    def test_claude_reports_its_pinned_version(self):
        """Scenario: The sandbox image reports the pinned versions
        Fails when: `claude --version` in the built image does not print the version that the
        Dockerfile pins in `ARG CLAUDE_VERSION`.
        """
        pin = pins().get("CLAUDE_VERSION")
        self.assertIsNotNone(pin, "the Dockerfile pins no CLAUDE_VERSION")
        output = self.run_tool("claude", "--version")
        self.assertRegex(output, r"(^|\s)v?%s(\s|$)" % re.escape(pin))

    def test_plannotator_reports_its_pinned_version(self):
        """Scenario: The sandbox image reports the pinned versions
        Fails when: `plannotator --version` in the built image does not print the version that
        the Dockerfile pins in `ARG PLANNOTATOR_VERSION`.
        """
        pin = pins().get("PLANNOTATOR_VERSION")
        self.assertIsNotNone(pin, "the Dockerfile pins no PLANNOTATOR_VERSION")
        output = self.run_tool("plannotator", "--version")
        self.assertRegex(output, r"(^|\s)v?%s(\s|$)" % re.escape(pin))

    def test_ttyd_reports_its_pinned_version(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: the built image holds no ttyd, or `ttyd --version` does not print the
        version that the Dockerfile pins in `ARG TTYD_VERSION` (ttyd prints it with a build
        suffix, such as `ttyd version 1.7.7-40e79c7`).
        """
        pin = pins().get("TTYD_VERSION")
        self.assertIsNotNone(pin, "the Dockerfile pins no TTYD_VERSION")
        output = self.run_tool("ttyd", "--version")
        self.assertRegex(output, r"(^|\s)v?%s([-+\s]|$)" % re.escape(pin))


class TestPinsAreExact(unittest.TestCase):
    def test_claude_and_plannotator_are_pinned_to_one_version(self):
        """Scenario: The sandbox image reports the pinned versions
        Fails when: the Dockerfile does not pin Claude Code and Plannotator each to one exact
        version MAJOR.MINOR.PATCH (a missing pin, `latest` or a range).
        """
        found = pins() if DOCKERFILE.is_file() else {}
        got = {name: bool(VERSION.match(found.get(name, "")))
               for name in ("CLAUDE_VERSION", "PLANNOTATOR_VERSION")}
        self.assertEqual(got, {"CLAUDE_VERSION": True, "PLANNOTATOR_VERSION": True}, found)

    def test_ttyd_is_pinned_to_the_version_of_the_design(self):
        """Scenario: The terminal opens the run's sessions
        Fails when: the Dockerfile does not pin ttyd in `ARG TTYD_VERSION` to 1.7.7, the
        version that the Libraries section of the design settles.
        """
        found = pins() if DOCKERFILE.is_file() else {}
        self.assertEqual(found.get("TTYD_VERSION"), "1.7.7", found)


class TestEveryToolIsPinned(unittest.TestCase):
    """Each tool that the requirement The images pin their tools names, read from the
    Dockerfiles (F21 and F2 of verify)."""

    def test_each_downloaded_tool_has_one_exact_version(self):
        """Scenario: The sandbox image reports the pinned versions (each tool the requirement
        names: Claude Code, the plugin, Plannotator, OpenSpec, gh, Tailscale and ttyd)
        Fails when: the sandbox Dockerfile installs one of these tools with no version, with
        `latest` or a range, or not at all, so the image floats between builds.
        """
        text = expanded()
        loose = {}
        for tool, pattern in DOWNLOADED.items():
            versions = re.findall(pattern, text)
            if not versions or not all(VERSION.match(v) for v in versions):
                loose[tool] = versions
        self.assertEqual(loose, {})

    def test_git_python3_and_pyyaml_are_pinned(self):
        """Scenario: The sandbox image reports the pinned versions (git and python3 with PyYAML;
        F21)
        Fails when: the sandbox Dockerfile installs git, python3 or python3-yaml from apt with
        no `=version` (or a wildcard one), and PyYAML has no `pyyaml==X.Y.Z` from pip either,
        so these parts float with each `apt-get update`.
        """
        text = expanded()
        words = apt_packages(text)
        pip_yaml = re.search(r"(?i)\bpyyaml==\d+(\.\d+)+\b", text)
        loose = []
        for tool in APT_TOOLS:
            pinned = [w for w in words if w.startswith(tool + "=")
                      and w.split("=", 1)[1] and "*" not in w]
            if not pinned and not (tool == "python3-yaml" and pip_yaml):
                loose.append(tool)
        self.assertEqual(loose, [], words)

    def test_the_plannotator_plugins_come_from_a_fixed_ref(self):
        """Scenario: The sandbox image reports the pinned versions (the Plannotator plugins;
        F21)
        Fails when: the sandbox Dockerfile adds the marketplace backnotprop/plannotator with
        no ref, or with a ref that is neither the tag of the pinned Plannotator
        (v<PLANNOTATOR_VERSION>) nor a 40-hex commit, so its plugins float between builds.
        """
        tag = "v%s" % pins().get("PLANNOTATOR_VERSION")
        refs = plannotator_marketplace_refs(expanded())
        self.assertTrue(refs, "the Dockerfile adds no marketplace %s" % PLANNOTATOR_SOURCE)
        self.assertEqual([r for r in refs if r != tag and not COMMIT.match(r)], [], refs)

    def test_the_settings_keep_the_plannotator_marketplace_at_its_ref(self):
        """Scenario: The sandbox image reports the pinned versions (the settings that Claude
        Code reads in a session; F21)
        Fails when: the marketplace `plannotator` of settings.json has no `ref`, or a ref
        other than the one the Dockerfile adds it at (a placeholder counts as the value that
        a `sed` of the Dockerfile writes in its place), so a session can move it.
        """
        settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
        source = ((settings.get("extraKnownMarketplaces") or {}).get("plannotator")
                  or {}).get("source") or {}
        ref = str(source.get("ref") or "")
        text = expanded()
        for placeholder, value in re.findall(r"s\|(__\w+__)\|([^|]*)\|", text):
            ref = ref.replace(placeholder, value)
        added = plannotator_marketplace_refs(text)
        self.assertTrue(ref and added and all(r == ref for r in added), (ref, added))

    def test_the_hub_pins_the_plannotator_of_the_sandbox(self):
        """Scenario: The sandbox image reports the pinned versions (the hub image the same
        pinned Plannotator; ADR-004 Confirmation; F2)
        Fails when: the hub Dockerfile pins Plannotator in `ARG PLANNOTATOR_VERSION` to no
        exact version, or to another one than the sandbox Dockerfile, so the hub Inbox and the
        sandbox Inboxes run different Plannotators.
        """
        hub, sandbox = pins(HUB_DOCKERFILE), pins()
        self.assertTrue(VERSION.match(hub.get("PLANNOTATOR_VERSION", "")), hub)
        self.assertEqual(hub.get("PLANNOTATOR_VERSION"), sandbox.get("PLANNOTATOR_VERSION"))

    def test_the_hub_pins_the_tailscale_of_the_sandbox(self):
        """Scenario: The sandbox image reports the pinned versions (the hub image the same
        pinned Tailscale; F2)
        Fails when: the hub Dockerfile pins Tailscale in `ARG TAILSCALE_VERSION` to no exact
        version, or to another one than the sandbox Dockerfile.
        """
        hub, sandbox = pins(HUB_DOCKERFILE), pins()
        self.assertTrue(VERSION.match(hub.get("TAILSCALE_VERSION", "")), hub)
        self.assertEqual(hub.get("TAILSCALE_VERSION"), sandbox.get("TAILSCALE_VERSION"))


class TestSessionStartsWithNoPrompt(ImageCase):
    """`claude --bg` started in the image's working folder with a fake token."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.bg_output = cls.transcript = cls.plugins = ""
        if cls.built.returncode != 0:
            return
        cls.container = "i2c-sandbox-test-%d" % os.getpid()
        env = dict(os.environ, CLAUDE_CODE_OAUTH_TOKEN=FAKE_TOKEN)
        started = subprocess.run(
            [engine(), "run", "-d", "--init", "--name", cls.container,
             "-e", "CLAUDE_CODE_OAUTH_TOKEN", "--entrypoint", "sleep", TAG, "600"],
            env=env, capture_output=True, text=True, timeout=300,
        )
        if started.returncode != 0:
            raise AssertionError("the container does not start: " + started.stderr)
        try:
            cls.bg_output = cls.in_container("claude", "--bg", "--name", "image-test", PROMPT)
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline:
                cls.transcript = cls.in_container(
                    "sh", "-c", 'f=$(ls -t "$HOME"/.claude/projects/*/*.jsonl 2>/dev/null'
                                ' | head -1); [ -n "$f" ] && cat "$f"')
                if cls.reached_the_model(cls.transcript):
                    break
                time.sleep(5)
            cls.plugins = cls.in_container("claude", "plugin", "list")
        except Exception:
            cls.remove()
            raise

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "container", None):
            cls.remove()

    @classmethod
    def remove(cls):
        subprocess.run([engine(), "rm", "--force", cls.container],
                       capture_output=True, text=True, timeout=120)

    @classmethod
    def in_container(cls, *command):
        done = subprocess.run([engine(), "exec", cls.container, *command],
                              capture_output=True, text=True, timeout=300)
        return (done.stdout + done.stderr).replace(FAKE_TOKEN, "<token>")

    @staticmethod
    def reached_the_model(transcript):
        """True when the session sent a request to the model: past every dialog of the start.
        With the fake token the request ends in an API error, which is also a request."""
        for line in transcript.splitlines():
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if record.get("type") == "api-request-route" or "API Error" in line:
                return True
        return False

    def test_session_starts_in_the_background(self):
        """Scenario: A session starts with no prompt
        Fails when: `claude --bg` with the fake token does not start a background session.
        """
        self.assertIn("backgrounded", self.bg_output)

    def test_no_trust_onboarding_or_terms_dialog(self):
        """Scenario: A session starts with no prompt
        Fails when: the start shows a trust, onboarding or terms dialog, so the session never
        sends its first request to the model within 90 s.
        """
        dialog = re.search(r"trust|onboarding|terms|refus|not logged in", self.bg_output, re.I)
        self.assertIsNone(dialog, self.bg_output)
        self.assertTrue(self.reached_the_model(self.transcript),
                        "the session sent no request to the model: " + self.transcript[-3000:])

    def test_the_plugin_skills_are_loaded(self):
        """Scenario: A session starts with no prompt
        Fails when: the idea-to-code plugin is not installed in the image, or the session's
        request does not carry its skills.
        """
        self.assertIn("idea-to-code@idea-to-code", self.plugins)
        self.assertIn("idea-to-code:", self.transcript)


if __name__ == "__main__":
    unittest.main()

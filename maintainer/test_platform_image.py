"""A container test of the sandbox image (the seam Sandbox image of the change hosted-platform,
slice S1), in the form of evidence/14-claude-bg-container-check/run.sh of the change.

It builds platform/sandbox/Dockerfile with docker or podman, whichever is on the PATH (docker
first), with the folder platform/sandbox as the build context, then runs the pinned tools in
the image and starts `claude --bg` with a fake token. The build needs the network and takes
minutes the first time; later builds reuse the engine's cache under the tag below.

Without docker and podman on the PATH the image tests skip, except when the environment
variable `CI` is set: then they fail, so a CI job that lost its container engine cannot pass
in silence. The pin test reads only the Dockerfile and runs everywhere.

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
TAG = "i2c-sandbox-test:local"
FAKE_TOKEN = "fake-claude-token-for-the-image-test"
PROMPT = "Reply with the single word READY."

VERSION = re.compile(r"^\d+\.\d+\.\d+$")


def engine():
    return shutil.which("docker") or shutil.which("podman")


def pins():
    """The build arguments of the Dockerfile with their default values: `ARG NAME=value`."""
    found = {}
    for line in DOCKERFILE.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\s*ARG\s+(\w+)=(\S+)\s*$", line)
        if match:
            found[match.group(1)] = match.group(2).strip("\"'")
    return found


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

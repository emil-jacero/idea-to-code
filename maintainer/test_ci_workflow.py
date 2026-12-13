"""Tests for the CI workflow, .github/workflows/ci.yml, and the pins of every workflow file.

The tests read the workflow files (design.md, "The CI workflow" and "Workflow hardening"). Some
of them also run the shell of a step in a scratch folder, with fake download tools on the PATH,
the way GitHub Actions runs it: the digest check of a pinned asset, and the install smoke test.
The runner's system python may lack PyYAML, so the tests read the workflow files with a small
reader of the YAML forms that a workflow uses (WorkflowReader).
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_reference_docs import TreeCopy, REPO_ROOT

WORKFLOWS = REPO_ROOT / ".github" / "workflows"
CI_WORKFLOW = WORKFLOWS / "ci.yml"
CI_REL = ".github/workflows/ci.yml"

# design.md, "The CI workflow".
JOB = "check"
RUNNER = "ubuntu-latest"
AGY_REPO = "google-antigravity/antigravity-cli"
AGY_VERSION = "1.5.24"
AGY_ASSET = "agy_cli_linux_x64.tar.gz"
ACTIONLINT_REPO = "rhysd/actionlint"
CLAUDE_PACKAGE = "@anthropic-ai/claude-code"
TREE_CHECK = "python3 -I -B maintainer/check_tree.py"
UNIT_TESTS = "python3 maintainer/run_tests.py"
VALIDATE = "claude plugin validate --strict ."
MARKETPLACE_ADD = "claude plugin marketplace add ./"
PLUGIN_INSTALL = "claude plugin install idea-to-code@idea-to-code"

FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
DIGEST = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{64}(?![0-9A-Za-z])")
EXACT_VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
USES_LINE = re.compile(r"^\s*(?:-\s+)?uses:\s*(['\"]?)([^'\"\s#]+)\1\s*(#.*)?$")
VERSION_COMMENT = re.compile(r"#\s*v?[0-9]+(\.[0-9]+)*\b")

# The bytes that every fake download tool writes in place of a release asset.
FAKE_ASSET = b"not the release asset\n"


# --- A reader of the YAML forms of a workflow file -------------------------------------------

class WorkflowSyntax(Exception):
    """The file uses a YAML form that the reader does not read."""


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _strip_comment(line: str) -> str:
    """The line less a comment: a `#` at the start or after a space, outside quotes."""
    quote = None
    for index, char in enumerate(line):
        if quote == '"' and char == "\\":
            continue
        if quote:
            if char == quote:
                quote = None
        elif char in "'\"" and (index == 0 or line[index - 1] in " :-[{,"):
            quote = char
        elif char == "#" and (index == 0 or line[index - 1] in " \t"):
            return line[:index].rstrip()
    return line.rstrip()


def _scalar(text: str):
    text = text.strip()
    if not text:
        return None
    if text[0] in "&*!" or text.startswith("<<"):
        raise WorkflowSyntax("anchors, aliases and tags are not read: %r" % text)
    if text[0] == "'":
        if len(text) < 2 or text[-1] != "'":
            raise WorkflowSyntax("a quoted scalar over lines is not read: %r" % text)
        return text[1:-1].replace("''", "'")
    if text[0] == '"':
        if len(text) < 2 or text[-1] != '"':
            raise WorkflowSyntax("a quoted scalar over lines is not read: %r" % text)
        try:
            return json.loads(text)
        except ValueError:
            return text[1:-1]
    if text[0] == "[":
        if text[-1] != "]":
            raise WorkflowSyntax("a flow sequence over lines is not read: %r" % text)
        inner = text[1:-1].strip()
        return [_scalar(part) for part in inner.split(",")] if inner else []
    if text[0] == "{":
        if text[-1] != "}":
            raise WorkflowSyntax("a flow mapping over lines is not read: %r" % text)
        inner = text[1:-1].strip()
        result = {}
        for part in filter(None, (piece.strip() for piece in inner.split(","))):
            key, _, value = part.partition(":")
            result[key.strip()] = _scalar(value)
        return result
    return text


KEY = re.compile(r"""^('[^']*'|"[^"]*"|[^'"\s][^:]*?)\s*:(?:\s+(.*))?$""")
BLOCK_SCALAR = re.compile(r"^[|>][+-]?$")


class WorkflowReader:
    """Reads block mappings, block sequences, `|` and `>` block scalars, and scalars."""

    def __init__(self, text: str):
        self.lines = text.split("\n")

    def read(self):
        start = self._content(0)
        if start < len(self.lines) and self.lines[start].strip() == "---":
            start = self._content(start + 1)
        if start >= len(self.lines):
            return None
        value, end = self._block(start)
        end = self._content(end)
        if end < len(self.lines):
            raise WorkflowSyntax("line %d is not read: %r" % (end + 1, self.lines[end]))
        return value

    def _content(self, index: int) -> int:
        while index < len(self.lines) and not _strip_comment(self.lines[index]).strip():
            index += 1
        return index

    def _block(self, index: int):
        index = self._content(index)
        text = _strip_comment(self.lines[index]).strip()
        if text == "-" or text.startswith("- "):
            return self._sequence(index, _indent(self.lines[index]))
        return self._mapping(index, _indent(self.lines[index]))

    def _mapping(self, index: int, indent: int):
        result = {}
        while True:
            index = self._content(index)
            if index >= len(self.lines):
                return result, index
            line = self.lines[index]
            if _indent(line) < indent:
                return result, index
            if _indent(line) > indent:
                raise WorkflowSyntax("line %d is indented too far: %r" % (index + 1, line))
            text = _strip_comment(line).strip()
            if text == "-" or text.startswith("- "):
                return result, index
            match = KEY.match(text)
            if not match:
                raise WorkflowSyntax("line %d is not a key: %r" % (index + 1, line))
            key = _scalar(match.group(1))
            rest = (match.group(2) or "").strip()
            if key in result:
                raise WorkflowSyntax("line %d repeats the key %r" % (index + 1, key))
            if not rest:
                after = self._content(index + 1)
                if after < len(self.lines) and (
                        _indent(self.lines[after]) > indent
                        or (_indent(self.lines[after]) == indent
                            and _strip_comment(self.lines[after]).strip().startswith("-"))):
                    result[key], index = self._block(after)
                else:
                    result[key], index = None, index + 1
            elif BLOCK_SCALAR.match(rest):
                result[key], index = self._block_scalar(index + 1, indent, rest)
            else:
                result[key], index = _scalar(rest), index + 1

    def _sequence(self, index: int, indent: int):
        result = []
        while True:
            index = self._content(index)
            if index >= len(self.lines):
                return result, index
            line = self.lines[index]
            text = _strip_comment(line).strip()
            if _indent(line) != indent or not (text == "-" or text.startswith("- ")):
                if _indent(line) > indent:
                    raise WorkflowSyntax("line %d is indented too far: %r" % (index + 1, line))
                return result, index
            after = line[indent + 1:]
            item = after.lstrip(" ")
            if not _strip_comment(item).strip():
                value, index = self._block(index + 1)
            elif KEY.match(_strip_comment(item).strip()):
                column = indent + 1 + len(after) - len(item)
                self.lines[index] = " " * column + item
                value, index = self._mapping(index, column)
            else:
                value, index = _scalar(_strip_comment(item)), index + 1
            result.append(value)

    def _block_scalar(self, index: int, parent: int, style: str):
        body = []
        while index < len(self.lines):
            line = self.lines[index]
            if line.strip() and _indent(line) <= parent:
                break
            body.append(line)
            index += 1
        filled = [line for line in body if line.strip()]
        width = min((_indent(line) for line in filled), default=0)
        text_lines = [line[width:] if line.strip() else "" for line in body]
        if style.startswith(">"):
            text = " ".join(line for line in text_lines if line) + "\n"
        else:
            text = "\n".join(text_lines)
        if style.endswith("-"):
            text = text.rstrip("\n")
        elif not style.endswith("+"):
            text = text.rstrip("\n") + "\n"
        return text, index


def read_workflow(text: str):
    return WorkflowReader(text).read()


# --- Helpers on a read workflow ---------------------------------------------------------------

def uses_defects(text: str) -> list[str]:
    """Each `uses:` line that does not name a full commit SHA with a version comment."""
    defects = []
    for number, line in enumerate(text.splitlines(), 1):
        match = USES_LINE.match(line)
        if not match:
            continue
        ref = match.group(2)
        _, at, sha = ref.rpartition("@")
        if not at or not FULL_SHA.match(sha):
            defects.append("line %d: `%s` names no 40-character commit SHA" % (number, ref))
        elif not (match.group(3) and VERSION_COMMENT.search(match.group(3))):
            defects.append("line %d: `%s` has no version in a comment" % (number, ref))
    return defects


def uses_count(text: str) -> int:
    return sum(1 for line in text.splitlines() if USES_LINE.match(line))


def workflow_files() -> list[Path]:
    if not WORKFLOWS.is_dir():
        return []
    return sorted(path for path in WORKFLOWS.iterdir()
                  if path.is_file() and path.suffix in (".yml", ".yaml"))


def env_of(*nodes) -> dict:
    """The `env:` mappings of the workflow, the job and a step, merged in that order."""
    merged = {}
    for node in nodes:
        if isinstance(node, dict) and isinstance(node.get("env"), dict):
            merged.update({key: "" if value is None else str(value)
                           for key, value in node["env"].items()})
    return merged


def expand(text: str, env: dict) -> str:
    """The text with `${{ env.X }}`, `${X}` and `$X` of the given env written out."""
    text = re.sub(r"\$\{\{\s*env\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}",
                  lambda match: env.get(match.group(1), match.group(0)), text)
    text = re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}",
                  lambda match: env.get(match.group(1), match.group(0)), text)
    return re.sub(r"\$([A-Za-z_][A-Za-z0-9_]*)",
                  lambda match: env.get(match.group(1), match.group(0)), text)


def walk(node):
    """Every key and every scalar of a read workflow."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)
    elif node is not None:
        yield node


class CIWorkflow:
    """The read CI workflow and its job `check`."""

    def __init__(self, test: unittest.TestCase, text: str | None = None):
        self.test = test
        if text is None:
            test.assertTrue(CI_WORKFLOW.is_file(), "%s does not exist" % CI_REL)
            text = CI_WORKFLOW.read_text(encoding="utf-8")
        self.text = text
        try:
            self.data = read_workflow(text)
        except WorkflowSyntax as error:
            test.fail("%s: %s" % (CI_REL, error))
        test.assertIsInstance(self.data, dict, "%s holds no mapping" % CI_REL)
        jobs = self.data.get("jobs")
        test.assertIsInstance(jobs, dict, "%s has no `jobs`" % CI_REL)
        self.jobs = jobs
        test.assertIn(JOB, jobs, "%s has no job `%s`" % (CI_REL, JOB))
        self.job = jobs[JOB]
        test.assertIsInstance(self.job, dict, "the job `%s` is not a mapping" % JOB)
        steps = self.job.get("steps")
        test.assertIsInstance(steps, list, "the job `%s` has no steps" % JOB)
        self.steps = steps

    def triggers(self) -> dict:
        on = self.data.get("on")
        if isinstance(on, str):
            return {on: None}
        if isinstance(on, list):
            return {name: None for name in on}
        return on if isinstance(on, dict) else {}

    def env(self, step: dict) -> dict:
        return env_of(self.data, self.job, step)

    def run(self, step: dict) -> str:
        """The `run:` of a step, with the env of the workflow, the job and the step written out."""
        run = step.get("run") if isinstance(step, dict) else None
        return expand(run, self.env(step)) if isinstance(run, str) else ""

    def find(self, needle) -> int | None:
        """The index of the first step whose run holds the text or matches the pattern."""
        for index, step in enumerate(self.steps):
            run = self.run(step)
            if (needle.search(run) if isinstance(needle, re.Pattern) else needle in run):
                return index
        return None

    def need(self, needle, what: str) -> int:
        index = self.find(needle)
        self.test.assertIsNotNone(index, "no step of the job `%s` %s" % (JOB, what))
        return index

    def span(self, needle, word: re.Pattern, what: str) -> list[dict]:
        """The install steps of a tool: the first step whose run holds `needle`, and each next
        step with a run whose name or run names the tool."""
        first = self.need(needle, what)
        found = [self.steps[first]]
        for step in self.steps[first + 1:]:
            if not isinstance(step, dict) or "run" not in step:
                break
            if not word.search("%s\n%s" % (step.get("name", ""), self.run(step))):
                break
            found.append(step)
        return found

    def pins(self, steps: list[dict]) -> set[str]:
        """The 64-hex digests that the given steps hold, in their runs or in their env."""
        found = set()
        for step in steps:
            found.update(DIGEST.findall(self.run(step)))
            run = step.get("run") or ""
            for name, value in self.env(step).items():
                if re.search(r"\$\{?%s\b|env\.%s\b" % (name, name), run):
                    found.update(DIGEST.findall(value))
        return found


AGY_WORD = re.compile(r"\bagy\b|agy_cli", re.IGNORECASE)
ACTIONLINT_WORD = re.compile(r"actionlint", re.IGNORECASE)
CLAUDE_INSTALL = re.compile(
    r"\bnpm\s+(?:install|i|add)\b[^\n]*?%s@([^\s\"';|&]+)" % re.escape(CLAUDE_PACKAGE))


# --- Running the shell of steps in a scratch folder -------------------------------------------

FAKE_DOWNLOADER = r'''
import os, sys
from pathlib import Path

name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as log:
    log.write(name + " " + " ".join(args) + "\n")
data = Path(os.environ["FAKE_ASSET"]).read_bytes()


def write(target):
    if target == "-":
        sys.stdout.buffer.write(data)
        return
    path = Path(target)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def basename(url):
    return url.split("?")[0].rstrip("/").rsplit("/", 1)[-1]


def options(args, takes):
    """(option, value) pairs and the plain words, for long and short options."""
    pairs, words, index = [], [], 0
    while index < len(args):
        arg = args[index]
        if arg.startswith("--"):
            key, eq, value = arg.partition("=")
            if key in takes and not eq and index + 1 < len(args):
                index += 1
                value = args[index]
            pairs.append((key, value))
        elif arg.startswith("-") and len(arg) > 1:
            flags = arg[1:]
            for at, char in enumerate(flags):
                if "-" + char in takes:
                    value = flags[at + 1:]
                    if not value and index + 1 < len(args):
                        index += 1
                        value = args[index]
                    pairs.append(("-" + char, value))
                    break
                pairs.append(("-" + char, ""))
        else:
            words.append(arg)
        index += 1
    return pairs, words


if name == "curl":
    takes = {"-o", "--output", "--output-dir", "-H", "--header", "-A", "--user-agent", "-u",
             "--user", "--retry", "--retry-delay", "--retry-max-time", "--connect-timeout",
             "-m", "--max-time", "-w", "--write-out", "-X", "--request", "-d", "--data",
             "--proto", "-e", "--referer", "-K", "--config", "-r", "--range", "-C",
             "--continue-at", "--max-redirs"}
    pairs, urls = options(args, takes)
    out = [value for key, value in pairs if key in ("-o", "--output")]
    remote = any(key in ("-O", "--remote-name") for key, _ in pairs)
    folder = ([value for key, value in pairs if key == "--output-dir"] or ["."])[-1]
    for url in urls:
        if out and out[-1] == "-":
            write("-")
        elif out:
            write(os.path.join(folder, out[-1]))
        elif remote:
            write(os.path.join(folder, basename(url)))
        else:
            write("-")
elif name == "wget":
    takes = {"-O", "--output-document", "-P", "--directory-prefix", "-o", "--output-file",
             "-t", "--tries", "-T", "--timeout", "-U", "--user-agent", "-e", "--header"}
    pairs, urls = options(args, takes)
    out = [value for key, value in pairs if key in ("-O", "--output-document")]
    folder = ([value for key, value in pairs if key in ("-P", "--directory-prefix")]
              or ["."])[-1]
    for url in urls:
        if out and out[-1] == "-":
            write("-")
        elif out:
            write(out[-1])
        else:
            write(os.path.join(folder, basename(url)))
elif name == "gh" and args[:2] == ["release", "download"]:
    takes = {"-p", "--pattern", "-D", "--dir", "-O", "--output", "-R", "--repo", "-A",
             "--archive"}
    pairs, _ = options(args[2:], takes)
    out = [value for key, value in pairs if key in ("-O", "--output")]
    folder = ([value for key, value in pairs if key in ("-D", "--dir")] or ["."])[-1]
    if out:
        write(out[-1] if out[-1] == "-" else os.path.join(folder, out[-1]))
    for key, value in pairs:
        if key in ("-p", "--pattern") and not out:
            write(os.path.join(folder, value))
'''

FAKE_UNPACKER = """#!/bin/sh
echo "$(basename "$0") $*" >> "$FAKE_LOG"
exit 0
"""

FAKE_SUDO = """#!/bin/sh
echo "sudo $*" >> "$FAKE_LOG"
exec "$@"
"""

# The shell of a step, as GitHub Actions runs it on Linux (docs: "jobs.<job_id>.steps[*].shell").
SHELLS = {
    None: ["bash", "-e", "{0}"],
    "bash": ["bash", "--noprofile", "--norc", "-eo", "pipefail", "{0}"],
    "sh": ["sh", "-e", "{0}"],
    "python": ["python3", "{0}"],
}

# Tools that a scratch PATH must not reach in the real PATH: an installed copy of a tool whose
# install the test runs would hide a run of the downloaded binary.
HIDDEN_TOOLS = ("agy", "actionlint")


def path_without(names) -> list[str]:
    entries = os.environ.get("PATH", "").split(os.pathsep)
    return [entry for entry in entries
            if entry and not any((Path(entry) / name).exists() for name in names)]


class Sandbox:
    """A scratch runner: a workspace, RUNNER_TEMP, an empty HOME and a folder of fake tools."""

    def __init__(self, test: unittest.TestCase, workspace: Path, hide=HIDDEN_TOOLS,
                 ci: bool = False):
        self.test = test
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.workspace = workspace
        self.bin = self.root / "fakebin"
        self.log = self.root / "calls.log"
        self.asset = self.root / "fake-asset"
        for folder in ("fakebin", "runner-temp", "home", "tmp"):
            (self.root / folder).mkdir()
        self.log.write_text("", encoding="utf-8")
        self.asset.write_bytes(FAKE_ASSET)
        self.github_path = self.root / "github_path"
        self.github_env = self.root / "github_env"
        self.github_path.write_text("", encoding="utf-8")
        self.github_env.write_text("", encoding="utf-8")
        self.path = [str(self.bin)] + path_without(hide)
        self.env = {
            "PATH": os.pathsep.join(self.path),
            "HOME": str(self.root / "home"),
            "TMPDIR": str(self.root / "tmp"),
            "LANG": "C.UTF-8",
            "RUNNER_TEMP": str(self.root / "runner-temp"),
            "RUNNER_OS": "Linux",
            "RUNNER_ARCH": "X64",
            "GITHUB_WORKSPACE": str(workspace),
            "GITHUB_PATH": str(self.github_path),
            "GITHUB_ENV": str(self.github_env),
            "FAKE_LOG": str(self.log),
            "FAKE_ASSET": str(self.asset),
        }
        if ci:
            self.env["CI"] = "true"
            self.env["GITHUB_ACTIONS"] = "true"

    def fake(self, name: str, body: str) -> None:
        path = self.bin / name
        path.write_text(body, encoding="utf-8")
        path.chmod(0o755)

    def fake_downloads(self) -> None:
        for name in ("curl", "wget", "gh"):
            self.fake(name, "#!%s -I\n%s" % (sys.executable, FAKE_DOWNLOADER))
        for name in ("tar", "unzip", "bsdtar", "gunzip"):
            self.fake(name, FAKE_UNPACKER)
        self.fake("sudo", FAKE_SUDO)

    def calls(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines()

    def _expression(self, match: re.Match, env: dict) -> str:
        name = match.group(1)
        values = {
            "github.workspace": str(self.workspace),
            "github.token": "fake-token",
            "runner.temp": self.env["RUNNER_TEMP"],
            "runner.os": "Linux",
            "runner.arch": "X64",
        }
        if name.startswith("env."):
            return env.get(name[4:], "")
        if name not in values:
            self.test.fail("the test cannot write out the expression `${{ %s }}`" % name)
        return values[name]

    def _write_out(self, text: str, env: dict) -> str:
        return re.sub(r"\$\{\{\s*([^}]+?)\s*\}\}",
                      lambda match: self._expression(match, env), text)

    def run_steps(self, workflow: CIWorkflow, steps: list[dict], timeout: int = 120):
        """Run the steps in order, as one job does; stop at the first that fails.

        Returns (the exit code of the last step run, the output of all steps)."""
        env = dict(self.env)
        output = []
        code = 0
        defaults = [node.get("defaults", {}).get("run", {})
                    for node in (workflow.data, workflow.job)
                    if isinstance(node.get("defaults"), dict)]
        for number, step in enumerate(steps):
            self.test.assertIn("run", step, "a step to run has no `run`: %r" % step)
            step_env = dict(env)
            for key, value in workflow.env(step).items():
                step_env[key] = self._write_out(value, step_env)
            script = self._write_out(step["run"], step_env)
            shell = step.get("shell")
            folder = step.get("working-directory")
            for default in defaults:
                shell = shell or default.get("shell")
                folder = folder or default.get("working-directory")
            command = SHELLS.get(shell) or str(shell).split()
            path = self.root / "runner-temp" / ("step-%d.sh" % number)
            path.write_text(script, encoding="utf-8")
            args = [str(path) if part == "{0}" else part for part in command]
            if "{0}" not in command:
                args.append(str(path))
            done = subprocess.run(args, cwd=self.workspace / (folder or "."), env=step_env,
                                  capture_output=True, text=True, timeout=timeout, check=False)
            output.append("--- step %r: exit %d\n%s%s" % (
                step.get("name", number), done.returncode, done.stdout, done.stderr))
            code = done.returncode
            if code != 0:
                break
            added = self.github_path.read_text(encoding="utf-8").split()
            env["PATH"] = os.pathsep.join(list(reversed(added)) + self.path)
            for line in self.github_env.read_text(encoding="utf-8").splitlines():
                key, eq, value = line.partition("=")
                if eq:
                    env[key] = value
        return code, "\n".join(output)


# --- The tests --------------------------------------------------------------------------------

class WorkflowReaderGuard(unittest.TestCase):
    """A guard of the test helper: the reader reads the YAML forms of a workflow."""

    def test_reads_a_workflow_with_steps_and_a_block_run(self):
        text = (
            "name: CI  # a comment\n"
            "on:\n"
            "  pull_request:\n"
            "    branches: [main]\n"
            "permissions:\n"
            "  contents: read\n"
            "jobs:\n"
            "  check:\n"
            "    runs-on: ubuntu-latest\n"
            "    steps:\n"
            "      - uses: actions/checkout@0123456789abcdef0123456789abcdef01234567 # v4.2.2\n"
            "      - name: Install\n"
            "        env:\n"
            "          PIN: 'abc'\n"
            "        run: |\n"
            "          echo \"$PIN  f\" | sha256sum -c -\n"
            "\n"
            "          # not a key: a shell comment\n"
            "          tar -xzf f\n"
            "      - run: echo one\n"
        )
        data = read_workflow(text)
        self.assertEqual(data["on"], {"pull_request": {"branches": ["main"]}})
        self.assertEqual(data["permissions"], {"contents": "read"})
        steps = data["jobs"]["check"]["steps"]
        self.assertEqual(steps[0], {"uses": "actions/checkout@0123456789abcdef0123456789abcdef01234567"})
        self.assertEqual(steps[1]["env"], {"PIN": "abc"})
        self.assertEqual(steps[1]["run"],
                         "echo \"$PIN  f\" | sha256sum -c -\n\n# not a key: a shell comment\n"
                         "tar -xzf f\n")
        self.assertEqual(steps[2], {"run": "echo one"})


class ABrokenSkillLink(unittest.TestCase):
    """Scenario A pull request with a broken skill link: the workflow runs on each pull request
    to `main`, with no path filter, and runs the tree check and the unit tests; no step may fail
    in silence."""

    def test_runs_on_each_pull_request_and_push_to_main(self):
        ci = CIWorkflow(self)
        triggers = ci.triggers()
        for event in ("pull_request", "push"):
            self.assertIn(event, triggers, "%s does not run on `%s`" % (CI_REL, event))
            branches = (triggers[event] or {}).get("branches")
            self.assertEqual(branches, ["main"],
                             "`%s` of %s is not limited to `main`" % (event, CI_REL))

    def test_has_no_path_filter(self):
        ci = CIWorkflow(self)
        for event, spec in ci.triggers().items():
            for key in ("paths", "paths-ignore", "branches-ignore"):
                self.assertNotIn(key, spec or {},
                                 "`%s` of %s has a filter `%s`" % (event, CI_REL, key))

    def test_runs_the_tree_check_and_the_unit_tests(self):
        ci = CIWorkflow(self)
        ci.need(TREE_CHECK, "runs `%s`" % TREE_CHECK)
        ci.need(UNIT_TESTS, "runs `%s`" % UNIT_TESTS)

    def test_no_step_may_fail_in_silence(self):
        ci = CIWorkflow(self)
        for node in [ci.job] + ci.steps:
            value = str(node.get("continue-on-error", "false")).lower()
            self.assertEqual(value, "false", "%s lets a failure pass: %r" % (CI_REL, node))


class APullRequestFromAFork(unittest.TestCase):
    """Scenario A pull request from a fork: no secret, no `pull_request_target`, every check
    runs, and only `contents: read`."""

    def test_names_no_secret(self):
        ci = CIWorkflow(self)
        named = [str(item) for item in walk(ci.data)
                 if item == "secrets" or re.search(r"\bsecrets\s*[.\[]", str(item))]
        self.assertEqual(named, [], "%s names a secret" % CI_REL)

    def test_runs_on_pull_request_not_pull_request_target(self):
        ci = CIWorkflow(self)
        self.assertIn("pull_request", ci.triggers())
        for event in ("pull_request_target", "workflow_run"):
            self.assertNotIn(event, ci.triggers(), "%s runs on `%s`" % (CI_REL, event))

    def test_every_check_runs(self):
        ci = CIWorkflow(self)
        conditional = [node for node in [ci.job] + ci.steps if "if" in node]
        self.assertEqual(conditional, [], "%s skips a check by a condition" % CI_REL)

    def test_grants_only_contents_read(self):
        ci = CIWorkflow(self)
        self.assertEqual(ci.data.get("permissions"), {"contents": "read"},
                         "%s does not grant `contents: read` at the top" % CI_REL)
        for name, job in ci.jobs.items():
            permissions = job.get("permissions") if isinstance(job, dict) else None
            values = list(walk(permissions))
            self.assertFalse([value for value in values if "write" in str(value)],
                             "the job `%s` of %s asks for a write permission" % (name, CI_REL))


class TheJob(unittest.TestCase):
    """design.md, The CI workflow: one job `check` and the order of its steps."""

    def test_one_job_check_on_ubuntu_latest(self):
        ci = CIWorkflow(self)
        self.assertEqual(list(ci.jobs), [JOB], "%s does not hold the one job `%s`" % (CI_REL, JOB))
        self.assertEqual(ci.job.get("runs-on"), RUNNER)

    def test_first_step_checks_out_the_repo(self):
        ci = CIWorkflow(self)
        first = ci.steps[0] if ci.steps else {}
        self.assertTrue(str(first.get("uses", "")).startswith("actions/checkout@"),
                        "the first step of `%s` is not actions/checkout" % JOB)

    def test_installs_claude_code_at_an_exact_version(self):
        ci = CIWorkflow(self)
        index = ci.need(CLAUDE_INSTALL, "installs %s with npm" % CLAUDE_PACKAGE)
        version = CLAUDE_INSTALL.search(ci.run(ci.steps[index])).group(1)
        self.assertRegex(version, EXACT_VERSION,
                         "%s is not pinned to an exact version" % CLAUDE_PACKAGE)

    def test_validates_the_plugin_with_claude_code(self):
        ci = CIWorkflow(self)
        ci.need(VALIDATE, "runs `%s`" % VALIDATE)

    def test_agy_is_installed_before_the_tree_check(self):
        # Check d runs `agy plugin validate --strict`, and fails under CI with no `agy`.
        ci = CIWorkflow(self)
        agy = ci.need(AGY_ASSET, "downloads `%s`" % AGY_ASSET)
        self.assertLess(agy, ci.need(TREE_CHECK, "runs `%s`" % TREE_CHECK))

    def test_tools_of_the_unit_tests_are_installed_before_them(self):
        # The unit tests of the smoke test and of actionlint fail under CI with no tool.
        ci = CIWorkflow(self)
        tests = ci.need(UNIT_TESTS, "runs `%s`" % UNIT_TESTS)
        self.assertLess(ci.need(CLAUDE_INSTALL, "installs %s" % CLAUDE_PACKAGE), tests)
        self.assertLess(ci.need(ACTIONLINT_REPO, "downloads %s" % ACTIONLINT_REPO), tests)
        self.assertLess(ci.need(AGY_ASSET, "downloads `%s`" % AGY_ASSET), tests)

    def test_runs_actionlint_on_the_workflows(self):
        ci = CIWorkflow(self)
        runs = [line for step in ci.steps for line in ci.run(step).splitlines()
                if re.match(r"^\s*(\S*/)?actionlint(\s|$)", line)
                and not re.search(r"\s-+version\b", line)]
        self.assertTrue(runs, "no step of `%s` runs actionlint" % JOB)


class APinnedAsset:
    """Scenario A changed agy download, and the same rule for the actionlint asset: the step
    checks the SHA-256 of the asset against a pin in the workflow before it unpacks or runs it."""

    needle = ""
    word = AGY_WORD

    def install_steps(self, ci: CIWorkflow) -> list[dict]:
        return ci.span(self.needle, self.word, "downloads `%s`" % self.needle)

    def test_the_pin_is_a_sha256_digest(self):
        ci = CIWorkflow(self)
        self.assertTrue(ci.pins(self.install_steps(ci)),
                        "the install of `%s` holds no 64-hex SHA-256 pin" % self.needle)

    def test_a_changed_download_fails_before_the_binary_runs(self):
        ci = CIWorkflow(self)
        steps = self.install_steps(ci)
        sandbox = Sandbox(self, REPO_ROOT)
        sandbox.fake_downloads()
        code, output = sandbox.run_steps(ci, steps, timeout=60)
        calls = sandbox.calls()
        self.assertTrue([call for call in calls if call.split()[0] in ("curl", "wget", "gh")],
                        "the install of `%s` downloads nothing:\n%s" % (self.needle, output))
        self.assertNotEqual(code, 0, "a download with a changed digest passed:\n%s" % output)
        unpacked = [call for call in calls if call.split()[0] in ("tar", "unzip", "bsdtar",
                                                                  "gunzip")]
        self.assertEqual(unpacked, [], "the asset was unpacked before its digest was checked")

    def test_the_pinned_digest_lets_the_install_go_on(self):
        # The control: with the pin set to the digest of the fake asset, the step unpacks it.
        ci = CIWorkflow(self)
        pins = ci.pins(self.install_steps(ci))
        self.assertTrue(pins, "the install of `%s` holds no 64-hex SHA-256 pin" % self.needle)
        text = ci.text
        for pin in pins:
            text = text.replace(pin, hashlib.sha256(FAKE_ASSET).hexdigest())
        changed = CIWorkflow(self, text)
        sandbox = Sandbox(self, REPO_ROOT)
        sandbox.fake_downloads()
        _, output = sandbox.run_steps(changed, self.install_steps(changed), timeout=60)
        unpacked = [call for call in sandbox.calls()
                    if call.split()[0] in ("tar", "unzip", "bsdtar", "gunzip")]
        self.assertTrue(unpacked, "the install stops even with the right digest:\n%s" % output)


class AChangedAgyDownload(APinnedAsset, unittest.TestCase):
    needle = AGY_ASSET
    word = AGY_WORD

    def test_downloads_the_pinned_release_of_agy(self):
        ci = CIWorkflow(self)
        sandbox = Sandbox(self, REPO_ROOT)
        sandbox.fake_downloads()
        _, output = sandbox.run_steps(ci, self.install_steps(ci), timeout=60)
        downloads = [call for call in sandbox.calls() if call.split()[0] in ("curl", "wget", "gh")]
        named = [call for call in downloads
                 if AGY_REPO in call and AGY_VERSION in call and AGY_ASSET in call]
        self.assertTrue(named, "no download names %s, %s and %s:\n%s"
                        % (AGY_REPO, AGY_VERSION, AGY_ASSET, "\n".join(downloads) or output))


class AChangedActionlintDownload(APinnedAsset, unittest.TestCase):
    needle = ACTIONLINT_REPO
    word = ACTIONLINT_WORD


class AnActionByTag(unittest.TestCase):
    """Scenario An action by tag: every `uses:` of every workflow file names a full commit SHA,
    with the version in a comment."""

    def test_the_rule_finds_an_action_by_tag(self):
        # A guard of the test helper: a step with `@v4` is a defect.
        text = "    steps:\n      - uses: actions/checkout@v4\n"
        self.assertEqual(len(uses_defects(text)), 1)

    def test_every_uses_names_a_full_commit_sha(self):
        files = workflow_files()
        self.assertTrue(files, "%s holds no workflow file" % WORKFLOWS.relative_to(REPO_ROOT))
        self.assertIn(CI_WORKFLOW, files, "%s does not exist" % CI_REL)
        self.assertGreater(uses_count(CI_WORKFLOW.read_text(encoding="utf-8")), 0,
                           "%s uses no action" % CI_REL)
        defects = ["%s %s" % (path.relative_to(REPO_ROOT), defect)
                   for path in files for defect in uses_defects(path.read_text(encoding="utf-8"))]
        self.assertEqual(defects, [])


class TheInstallSmokeTest(unittest.TestCase):
    """Scenario The install smoke test: in an empty HOME, the workflow adds the marketplace from
    the checkout, installs the plugin and compares the listed skills with `skills/`."""

    def smoke_steps(self, ci: CIWorkflow) -> list[dict]:
        return ci.span(MARKETPLACE_ADD, re.compile(r"claude plugin|skills"),
                       "runs `%s`" % MARKETPLACE_ADD)

    def test_installs_in_an_empty_home(self):
        ci = CIWorkflow(self)
        steps = self.smoke_steps(ci)
        script = "\n".join(step.get("run", "") for step in steps)
        self.assertIn(PLUGIN_INSTALL, "\n".join(ci.run(step) for step in steps))
        home_in_env = any("HOME" in (step.get("env") or {}) for step in steps)
        home_in_run = re.search(r"(^|[\s;&(])(export\s+)?HOME=", script, re.MULTILINE)
        self.assertTrue(home_in_env or home_in_run,
                        "the smoke test does not set HOME to a new folder")

    def need_claude(self) -> str:
        claude = shutil.which("claude")
        if claude is None:
            if os.environ.get("CI"):
                self.fail("claude is not on the PATH")
            self.skipTest("claude is not on the PATH")
        return claude

    def test_lists_every_skill(self):
        ci = CIWorkflow(self)
        steps = self.smoke_steps(ci)
        self.need_claude()
        copy = TreeCopy(self)
        sandbox = Sandbox(self, copy.root, hide=())
        code, output = sandbox.run_steps(ci, steps, timeout=600)
        self.assertEqual(code, 0, output)

    def test_a_missing_skill_fails_the_smoke_test(self):
        # The install that lists every skill but one: a wrapper of the real `claude` drops the
        # name of one skill from its output.
        ci = CIWorkflow(self)
        steps = self.smoke_steps(ci)
        claude = self.need_claude()
        copy = TreeCopy(self)
        hidden = sorted(path.parent.name for path in copy.path("skills").glob("*/SKILL.md"))[-1]
        sandbox = Sandbox(self, copy.root, hide=())
        sandbox.fake("claude", (
            "#!%s -I\n"
            "import re, subprocess, sys\n"
            "done = subprocess.run([%r] + sys.argv[1:], capture_output=True)\n"
            "out = re.sub(rb'(?<![\\w-])%s(?![\\w-])', b'', done.stdout)\n"
            "sys.stdout.buffer.write(out)\n"
            "sys.stderr.buffer.write(done.stderr)\n"
            "sys.exit(done.returncode)\n") % (sys.executable, claude, hidden))
        code, output = sandbox.run_steps(ci, steps, timeout=600)
        self.assertNotEqual(code, 0, "the smoke test passed with `%s` missing from the "
                            "install:\n%s" % (hidden, output))


class ActionlintPasses(unittest.TestCase):
    """Done when: actionlint passes on .github/workflows/. With no actionlint on the PATH the
    test skips, except when the environment variable `CI` is set: then it fails."""

    def test_actionlint_passes_on_the_workflows(self):
        self.assertTrue(CI_WORKFLOW.is_file(), "%s does not exist" % CI_REL)
        actionlint = shutil.which("actionlint")
        if actionlint is None:
            if os.environ.get("CI"):
                self.fail("actionlint is not on the PATH")
            self.skipTest("actionlint is not on the PATH")
        files = [str(path) for path in workflow_files()]
        done = subprocess.run([actionlint] + files, cwd=REPO_ROOT, capture_output=True,
                              text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()

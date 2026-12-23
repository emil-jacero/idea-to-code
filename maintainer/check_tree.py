#!/usr/bin/env python3
"""Check the tree of the `idea-to-code` plugin repo.

Run:  python3 -I -B maintainer/check_tree.py [--tree DIR]

The script reads and never writes. It runs eleven checks, each one for a tool, a link or a leak
guard that relies on it. It checks no wording: no fixed phrase, no retired string, no name, no
dash, no form of a document. The checks keep their letters and numbers from the older, longer
list, so the list below skips some:

  8  what another file names exists: the headings of `skills/slice-build/SKILL.md` and
     `skills/pr/SKILL.md` that other files point at, `skills/slice-build/CHECKS.md` with
     its heading `## Test lock at verify`, `skills/codebase-design/DEEPENING.md`, and the
     three files that the reference documents link to (LINK_TARGETS); each of the three is
     linked from at least one document of docs/reference/
  9  the layout and the leak grep: no `PLUGIN.md`, no `commands/` folder, `profiles/` holds
     only `TEMPLATE.md`, `skills/` holds exactly the twenty-five skill folders; the generic
     leak patterns (a local path, an email address) and the private words, with an allow
     list of hits that were read (the address of the attribution line,
     `noreply@anthropic.com`, is no leak)
  10 the step commands: each folder of `build`, `idea`, `ship` and `verify` holds only its allowed
     files (`SKILL.md`; the folder of `idea` also `LEVELS.md`, `WRITE.md`, `SECTIONS.md` and
     `REFINE.md`; the folder of `ship` also `FAILURES.md`) and no folder; `SKILL.md` starts with a front matter that holds `name:` equal to
     the folder, `description:` and `argument-hint:`; `disable-model-invocation: true`
     matches LOCKED; no `$ARGUMENTS`; the front matter of `skills/setup/SKILL.md` holds
     `name: setup`
  a  the leak grep again, with a label for each pattern (a local path, an email address,
     a private word)
  b  the three JSON manifests parse, hold no placeholder and hold the expected
     values; each plugin.json holds a `version` of the form MAJOR.MINOR.PATCH
     with no leading zero, no pre-release part, no build part and no `v`
     prefix, and the Antigravity manifest (.antigravity-plugin/plugin.json) equals the Claude Code manifest in
     `name`, `description`, `version`, `author`, `homepage`, `repository` and
     `license`
  c  every relative link of README.md, profiles/TEMPLATE.md, each `.md` file
     of docs/reference/ and each `.md` file under skills/ resolves, and so does
     each link of these files that starts with the `repository` address of
     .claude-plugin/plugin.json and `/blob/main/`
     (a link into this repo's main branch): its path is a file or folder of the
     tree, and its anchor is a heading of the file
  d  `agy plugin validate --strict` reports no error and no warning on the tree,
     except its warning that the root `AGENTS.md` is never loaded as a plugin
     rule: that file is the repo guide, not a rule of the plugin;
     without `agy` on the PATH the check prints SKIP and does not fail, except
     when the environment variable `CI` is set: then it fails
  f  the eight reference documents of docs/reference/ (REFERENCE_DOCUMENTS) exist
  h  the current version of the setup skill stands in four places that agree:
     `CURRENT_VERSION` in skills/setup/check_config.py, the last entry of `STEPS` in
     skills/setup/migrate_config.py, the last `## Version <n>` heading of
     skills/setup/MIGRATE.md and the first line `version: <n>` of examples/i2c.yaml;
     each file that differs from the check script is named
  i  no file of the kit names a key or a block of the old form of `i2c.yaml`: not a file under
     skills/, docs/reference/, examples/ or profiles/, nor README.md or workflow.html; the migration
     guide and the migration program are left out; in a `.py` file only the strings and the
     comments count; `rules.specs` and `rules.design` of examples/openspec-config.yaml are keys of
     the OpenSpec config
  j  no file under skills/, hooks/ or docs/reference/, and not README.md, names `ledger.py`,
     `questions.yaml`, `run.yaml` or `idea-to-code:ledger`; the converter
     `skills/context/context-convert.py`, the migration guide and the migration program are left
     out; in a `.py` file only the strings and the comments count

The function `heading_anchors` is also read by `maintainer/build_site.py`.

Without `--tree` the script reads the files that
`git ls-files --cached --others --exclude-standard` lists from the repo root, the parent of
`maintainer/`: the files git would commit, and no file that git ignores. The checks that look
for a folder use that same list, and `agy` validates a temporary copy of it.
With `--tree DIR` it reads every file of another copy of the tree. The `maintainer/` folder,
the `.git` folder and `.agents/skills/` (written by `openspec init` and
`openspec update`) are never part of the tree that is read.

An optional file, `maintainer/private-words.txt` (git-ignored), adds a
maintainer's own search words to the leak checks. One line per word:
`<label><TAB><regex>`. A line that starts with `#` is a comment. A label that
starts with `page:` is for the page checker only. The label `allow` marks a
hit that is fine: its regex matches the line with the hit marked as `<<hit>>`.

The size line: after the lines of the checks and before the summary line, the script prints one
line `NOTE  size     <path>  <count> characters, over 20000` for each `SKILL.md` directly in a
folder under `skills/` whose body, the text after the closing line of the front matter (the
whole file when it has none), holds more than 20,000 characters. It counts characters, not bytes,
and no other file. A size line is no check: it changes no exit code and no count of the summary line.

Output: one line per check that passes or is skipped, one line per failure of
a check that fails. A failure names the file by its path in the tree that is
read, also with `--tree DIR`. Exit code 1 when a check fails, else 0.
"""

import io
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIVATE = HERE / "private-words.txt"

SKILLS = [
    "chief-of-staff", "code-review", "codebase-design", "commit", "debt", "diagnosing-bugs", "domain-modeling",
    "grilling", "inbox", "library-check", "owner-gate", "pr", "prototype", "research", "slice-build", "tdd", "tracking", "worker",
    "writing-for-owner",
]

# The four step commands. Each one is a skill folder whose `name:` is the folder name. The folder
# of `idea` also holds `LEVELS.md`, the four levels, `WRITE.md`, the write stage, `SECTIONS.md`, the form of the four sections of a design, and `REFINE.md`, the rules of a refine; the folder of `ship` also holds `FAILURES.md`, the road of a failed answer; no other command folder holds a further file.
COMMANDS = ["build", "idea", "ship", "verify"]
STEP_FILES = {"idea": ["SKILL.md", "LEVELS.md", "WRITE.md", "SECTIONS.md", "REFINE.md"],
              "ship": ["SKILL.md", "FAILURES.md"]}

# The size line: a `SKILL.md` directly in a folder under `skills/` whose body holds more than this
# many characters gets a NOTE line. It stands for 5k tokens at 4 characters a token, the advice of
# Anthropic's documentation for a skill body. It is a note and fails nothing.
SIZE_FIGURE = 20000

# The setup command. Its folder is a skill folder whose `name:` is the folder name. It is
# no step command: it has no run folder, so check 10 reads only its front matter.
SETUP = "setup"

# The context system. Its folder holds `SKILL.md`, commands and a library: it is one of the method
# skills that the docs count, and no step command, so only check 9 reads it.
CONTEXT = "context"

# THE LOCK. The commands whose frontmatter carries `disable-model-invocation: true`.
# To change the lock, change this list and the frontmatter of the command file
# together. Check 10 reads this list and nothing else.
LOCKED = []

EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"

# Check 9, the search: the generic patterns. A maintainer's own words come from
# the private file and join this list.
LOCAL_PATH = (r"/var/home|/home/|(?-i:/Users/)|(?<![\w.])~/|file://|\b[A-Za-z]:\\")

PRIVATE_PATTERNS, PRIVATE_ALLOW = [], []

# Checks 9 and a: whole hits that are no leak. The address of the attribution line of the
# `## Text rules` of `AGENTS.md` is a public no-reply address, not a person's.
PUBLIC_ALLOW = {"noreply@anthropic.com"}

LEAK9 = [LOCAL_PATH, EMAIL]

# Check a. The same patterns as check 9, each with a label.
# `/Users/` keeps its letter case: `/users/` is a route in an upstream code example.
LEAK_A = [
    ("local path", LOCAL_PATH),
    ("email address", EMAIL),
]


def load_private():
    """Read the private file. Returns (patterns, allow, info line).

    `patterns` is a list of (label, regex source) for the tree checks. `allow` is a
    list of context regexes: a hit is fine when the regex matches the line with the
    hit marked as `<<hit>>`.
    """
    if not PRIVATE.is_file():
        return [], [], ("# private words: none (%s is absent), only the generic leak "
                        "checks run" % PRIVATE.name)
    patterns, allow = [], []
    for number, line in enumerate(PRIVATE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        label, _, regex = line.partition("\t")
        if not regex:
            print("FAIL  private  %s:%d is not `<label><TAB><regex>`" % (PRIVATE.name, number))
            sys.exit(1)
        try:
            re.compile(regex, re.IGNORECASE)
        except re.error as error:
            print("FAIL  private  %s:%d bad regex: %s" % (PRIVATE.name, number, error))
            sys.exit(1)
        if label == "allow":
            allow.append(regex)
        elif not label.startswith("page:"):
            patterns.append((label.removeprefix("tree:"), regex))
    return patterns, allow, "# private words: %d patterns, %d allow rules from %s" % (
        len(patterns), len(allow), PRIVATE.name)


def handles(tree):
    """The GitHub handles that the manifests name: the author and the owner."""
    found = set()
    for rel, keys in ((".claude-plugin/plugin.json", ("author", "name")),
                      (".claude-plugin/marketplace.json", ("owner", "name"))):
        doc = tree.get(rel)
        if doc is None:
            continue
        try:
            value = json.loads(doc.text)
            for key in keys:
                value = value[key]
        except (ValueError, KeyError, TypeError):
            continue
        if isinstance(value, str) and value:
            found.add(value.lower())
    return found


def allowed(line, start, end, names, allow):
    """A hit is fine when it is a whole hit of `PUBLIC_ALLOW`, when it lies inside a
    handle that the manifests name, or when a private allow rule matches the line with
    the hit marked."""
    if line[start:end].lower() in PUBLIC_ALLOW:
        return True
    low = line.lower()
    for name in names:
        at = low.find(name)
        while at >= 0:
            if at <= start and end <= at + len(name):
                return True
            at = low.find(name, at + 1)
    marked = "%s<<%s>>%s" % (line[:start], line[start:end], line[end:])
    return any(re.search(rule, marked, re.IGNORECASE) for rule in allow)


CLAUDE = ".claude-plugin/plugin.json"
ANTIGRAVITY = ".antigravity-plugin/plugin.json"
# The fields that the two plugin manifests share, value for value.
SHARED = ("name", "description", "version", "author", "homepage", "repository", "license")
# The version rule: the core of SemVer 2.0.0 (MAJOR.MINOR.PATCH) with no leading zero, no
# pre-release part, no build part and no `v` prefix.
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")

PLACEHOLDER = re.compile(
    r"\b(todo|tbd|fixme|xxx+|changeme|placeholder|lorem|example\.(com|org|net)|"
    r"your[-_ ]?(name|org|repo|email|handle|plugin)|owner[-_ ]?name|user[-_ ]?name)\b"
    r"|<[^>]*>|\{\{|\$\{|\[[A-Z_ ]{3,}\]",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------


def squeeze(numbered):
    """Count each run of white space as one space.

    `numbered` yields (line number, text of the line). Returns the text and,
    for each of its characters, the line that the character comes from.
    """
    out, where = [], []
    for number, line in numbered:
        for char in line:
            if char.isspace():
                if out and out[-1] != " ":
                    out.append(" ")
                    where.append(number)
            else:
                out.append(char)
                where.append(number)
        if out and out[-1] != " ":
            out.append(" ")
            where.append(number)
    while out and out[-1] == " ":
        out.pop()
        where.pop()
    return "".join(out), where


class Doc:
    def __init__(self, rel, path):
        self.rel = rel
        self.path = path
        self.raw = path.read_bytes()
        self.text = self.raw.decode("utf-8", "replace")
        self.lines = [line.rstrip("\r") for line in self.text.split("\n")]
        if self.lines and self.lines[-1] == "":
            self.lines.pop()
        self._norm = None

    @property
    def shown(self):
        """The path of the file in the tree that is read, also with `--tree DIR`."""
        return self.rel

    @property
    def norm(self):
        if self._norm is None:
            self._norm = squeeze(enumerate(self.lines, 1))
        return self._norm[0]

    def line_at(self, pos):
        where = self._norm[1] if self._norm else squeeze(enumerate(self.lines, 1))[1]
        if not where:
            return 1
        return where[min(max(pos, 0), len(where) - 1)]

    def frontmatter_end(self):
        """The index (0-based) of the line after the frontmatter, or 0."""
        if self.lines and self.lines[0].strip() == "---":
            for index in range(1, len(self.lines)):
                if self.lines[index].strip() == "---":
                    return index + 1
        return 0

    def body_size(self):
        """The count of characters after the closing line of the front matter; a file with no
        front matter counts as a whole."""
        if self.frontmatter_end() == 0:
            return len(self.text)
        rest = self.text
        for _ in range(self.frontmatter_end()):
            rest = rest.partition("\n")[2]
        return len(rest)

    def fenced(self):
        """The numbers of the lines inside a fenced code block, fence lines included."""
        inside, marker, result = False, "", set()
        for number, line in enumerate(self.lines, 1):
            stripped = line.lstrip()
            match = re.match(r"(`{3,}|~{3,})", stripped)
            if not inside and match:
                inside, marker = True, match.group(1)[0] * 3
                result.add(number)
            elif inside:
                result.add(number)
                if stripped.startswith(marker) and stripped.strip(marker[0] + " \t") == "":
                    inside = False
        return result


def git_files(root):
    """The files that git would commit in `root`: tracked, or untracked and not ignored.

    Returns (paths relative to `root`, a problem or None)."""
    try:
        done = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return [], "`git ls-files` did not run: %s" % error
    if done.returncode != 0:
        return [], "`git ls-files` exits %d: %s" % (done.returncode, done.stderr.strip()[:200])
    return [Path(rel) for rel in done.stdout.split("\0") if rel], None


def build_tree(tree_dir):
    """Return ({path in the tree: Doc}, [problems]).

    With no folder: the files of the git list at the repo root. With a folder: every file of it."""
    problems = []
    if tree_dir is None:
        base = ROOT
        rels, problem = git_files(base)
        if problem:
            problems.append(problem)
    else:
        base = tree_dir
        rels = [path.relative_to(base) for path in sorted(base.rglob("*"))]
    files = {}
    for rel in sorted(rels):
        if rel.parts[0] in (".git", "maintainer") or "__pycache__" in rel.parts:
            continue
        if rel.parts[:2] == (".agents", "skills"):
            continue
        path = base / rel
        if path.is_file():
            files[rel.as_posix()] = path
    return {rel: Doc(rel, path) for rel, path in files.items()}, problems


def group_of(rel):
    parts = rel.split("/")
    if parts[0] == "skills" and len(parts) > 2:
        return parts[1]
    if parts[0] == "examples":
        return "examples"
    if rel == "workflow.html" or parts[0] == "diagrams":
        return "doc"
    if parts[:2] == ["docs", "reference"]:
        return "doc"
    if parts[0] == "profiles":
        return "template"
    return "root-files"


class Run:
    def __init__(self, tree, problems):
        self.tree = tree
        self.problems = problems
        self.fails = []
        self.skip = None

    def fail(self, rel, line, text):
        """Record one failure. `rel` is a path of the public tree, or a Doc, or None."""
        if isinstance(rel, Doc):
            doc = rel
            self.fails.append((group_of(doc.rel), "%s:%d" % (doc.shown, line), text))
        elif rel in self.tree:
            doc = self.tree[rel]
            self.fails.append((group_of(rel), "%s:%d" % (doc.shown, line), text))
        else:
            self.fails.append((group_of(rel) if rel else "root-files", "%s:%d" % (rel, line), text))

    def need(self, rel):
        """The Doc of a file that must exist, or None with a failure."""
        doc = self.tree.get(rel)
        if doc is None:
            self.fails.append((group_of(rel), "%s:0" % rel, "the file is not in the public tree"))
        return doc

    def under(self, prefix, suffix=""):
        return [doc for rel, doc in sorted(self.tree.items())
                if rel.startswith(prefix) and rel.endswith(suffix)]


def find_all_exact(hay, string):
    hits, start = [], hay.find(string)
    while start >= 0:
        hits.append(start)
        start = hay.find(string, start + 1)
    return hits


# ---------------------------------------------------------------------------
# Checks 8, 9 and 10
# ---------------------------------------------------------------------------


def exact_line(doc, text):
    return next((index + 1 for index, line in enumerate(doc.lines) if line == text), None)


def md_links(doc):
    """The link targets of a Markdown file: (line, target). Code is left out.

    A link text may wrap over lines, so the search reads the whole file.
    """
    fenced = doc.fenced()
    masked = []
    for number, line in enumerate(doc.lines, 1):
        if number in fenced:
            masked.append("")
        else:
            masked.append(re.sub(r"`+[^`]*`+", lambda m: " " * len(m.group(0)), line))
    text = "\n".join(masked)
    patterns = (
        re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"),
        re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?", re.MULTILINE),
        re.compile(r"\b(?:src|href)=\"([^\"]+)\""),
    )
    found = []
    for pattern in patterns:
        for match in pattern.finditer(text):
            found.append((text.count("\n", 0, match.start(1)) + 1, match.group(1)))
    return sorted(found)


def resolve(doc, target):
    """The path in the public tree that a relative link target names, and its anchor."""
    path, _, anchor = target.partition("#")
    path = unquote(path)
    if path == "":
        return doc.rel, anchor
    return posixpath.normpath(posixpath.join(posixpath.dirname(doc.rel), path)), anchor


# The three files that a document of docs/reference/ links to (check 8).
LINK_TARGETS = ("examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md")


def main_branch(run):
    """The address of this repo's main branch: the `repository` field of
    `.claude-plugin/plugin.json` and `/blob/main/`, or None when the field is absent.
    Check b reports a manifest that is absent or is not JSON."""
    doc = run.tree.get(".claude-plugin/plugin.json")
    if doc is None:
        return None
    try:
        repository = json.loads(doc.text).get("repository")
    except (ValueError, AttributeError):
        return None
    if not isinstance(repository, str) or not repository.strip():
        return None
    return repository.strip().rstrip("/") + "/blob/main/"


def link_path(doc, target, base):
    """The path in the public tree and the anchor that a link names, or None.

    A relative link names a path from the folder of `doc`. A link that starts with
    `base` (this repo's main branch) names the path after `base`, from the root of
    the tree. Every other link with a scheme names no path of the tree.
    """
    if base and target.startswith(base):
        path, _, anchor = target[len(base):].partition("#")
        return posixpath.normpath(unquote(path)) if path else "", anchor
    if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("//"):
        return None
    return resolve(doc, target)


def check_8(run):
    """What another file names exists."""
    doc = run.need("skills/slice-build/SKILL.md")
    if doc and exact_line(doc, "## After verify") is None:
        run.fail(doc, 1, "no line is exactly `## After verify`")
    # The start and the end of a build live in files of their own.
    run.need("skills/slice-build/BEFORE-FIRST-SLICE.md")
    run.need("skills/slice-build/AFTER-LAST-SLICE.md")
    run.need("skills/codebase-design/DEEPENING.md")
    doc = run.need("skills/slice-build/CHECKS.md")
    if doc and exact_line(doc, "## Test lock at verify") is None:
        run.fail(doc, 1, "no line is exactly `## Test lock at verify`")
    doc = run.need("skills/pr/SKILL.md")
    if doc:
        for heading in ("## Squash footer", "## The body", "## Merge"):
            if exact_line(doc, heading) is None:
                run.fail(doc, 1, "no line is exactly `%s`" % heading)
    for rel in LINK_TARGETS:
        run.need(rel)
    base = main_branch(run)
    linked = set()
    for doc in run.under(REFERENCE, ".md"):
        for _, target in md_links(doc):
            found = link_path(doc, target, base)
            if found is not None:
                linked.add(found[0])
    for rel in LINK_TARGETS:
        if rel not in linked:
            run.fail(REFERENCE, 0, "no link of a document of `%s` points at `%s`"
                     % (REFERENCE, rel))


def check_9(run):
    """No leak."""
    patterns = [re.compile(source, re.IGNORECASE)
                for source in LEAK9 + [regex for _, regex in PRIVATE_PATTERNS]]
    names = handles(run.tree)
    for doc in run.under(""):
        for index, line in enumerate(doc.lines):
            hits = []
            for pattern in patterns:
                for match in pattern.finditer(line):
                    if allowed(line, match.start(), match.end(), names, PRIVATE_ALLOW):
                        continue
                    hits.append(match.group(0))
            if hits:
                run.fail(doc, index + 1, "the leak pattern finds: %s" % ", ".join(sorted(set(hits))))
    names = set(run.tree)
    for rel in sorted(names):
        parts = rel.split("/")
        if parts[-1] == "PLUGIN.md":
            run.fail(rel, 0, "the public tree holds a `PLUGIN.md`")
        if parts[0] == "profiles" and rel != "profiles/TEMPLATE.md":
            run.fail(rel, 0, "`profiles/` holds a file other than `TEMPLATE.md`")
        if "commands" in parts[1:-1]:
            run.fail(rel, 0, "the public tree holds a `commands/` folder")
    for folder in ("commands",):
        if any(rel.startswith(folder + "/") for rel in names):
            run.fail(folder + "/", 0, "the public tree holds a `%s/` folder" % folder)
    found = sorted({rel.split("/")[1] for rel in names
                    if rel.startswith("skills/") and rel.count("/") >= 2})
    wanted = sorted(SKILLS + COMMANDS + [SETUP, CONTEXT])
    if found != wanted:
        extra = sorted(set(found) - set(wanted))
        missing = sorted(set(wanted) - set(found))
        run.fail("skills/", 0, "`skills/` does not hold exactly the twenty-five folders (extra: %s; "
                 "missing: %s)" % (", ".join(extra) or "none", ", ".join(missing) or "none"))
    for problem in run.problems:
        run.fail(None, 0, problem)


def check_setup_front(run):
    """The frontmatter of the setup command names its folder."""
    doc = run.tree.get("skills/%s/SKILL.md" % SETUP)
    if doc is None:
        return
    front = doc.lines[1:max(doc.frontmatter_end() - 1, 1)]
    if "name: %s" % SETUP not in [line.rstrip() for line in front]:
        run.fail(doc, 1, "the frontmatter holds no line `name: %s`" % SETUP)


def check_10(run):
    """The step commands."""
    for command in COMMANDS:
        folder = "skills/%s/" % command
        rel = folder + "SKILL.md"
        for other in sorted(run.tree):
            if other.startswith(folder) and other[len(folder):] not in STEP_FILES.get(
                    command, ["SKILL.md"]):
                run.fail(other, 0,
                         "the folder of a step command holds a file other than `SKILL.md`")
        for name in sorted({other[len(folder):].split("/")[0] for other in run.tree
                            if other.startswith(folder) and "/" in other[len(folder):]}):
            run.fail(folder + name + "/", 0, "the folder of a step command holds a folder")
        doc = run.need(rel)
        if doc is None:
            continue
        # The frontmatter.
        end = doc.frontmatter_end()
        if end == 0:
            run.fail(doc, 1, "the file does not start with a frontmatter")
        front = [(index + 1, doc.lines[index]) for index in range(1, max(end - 1, 1))]
        if end:
            for field in ("description:", "argument-hint:"):
                if not any(line.startswith(field) for _, line in front):
                    run.fail(doc, 1, "the frontmatter holds no `%s` line" % field)
            names = [(number, line) for number, line in front if line.startswith("name:")]
            if not names:
                run.fail(doc, 1, "the frontmatter holds no `name: %s` line" % command)
            for number, line in names:
                if line.rstrip() != "name: %s" % command:
                    run.fail(doc, number, "the `name:` line is %r, not `name: %s`"
                             % (line.rstrip(), command))
        # The lock.
        lock = [(number, line) for number, line in front
                if line.startswith("disable-model-invocation")]
        if command in LOCKED:
            if end and not any(line.rstrip() == "disable-model-invocation: true"
                               for _, line in lock):
                run.fail(doc, 1, "the frontmatter does not hold the line "
                         "`disable-model-invocation: true`, and the LOCKED list locks this command")
        else:
            for number, _ in lock:
                run.fail(doc, number, "a line starts with `disable-model-invocation`, and the "
                         "LOCKED list does not lock this command")
        # The body.
        for pos in find_all_exact(doc.norm, "$ARGUMENTS"):
            run.fail(doc, doc.line_at(pos), "`$ARGUMENTS` stands here: no harness but Claude "
                     "Code fills it in")
    check_setup_front(run)


# ---------------------------------------------------------------------------
# The other checks
# ---------------------------------------------------------------------------


def check_a(run):
    """The wide leak grep, with its allow list."""
    patterns = [(label, re.compile(source, re.IGNORECASE))
                for label, source in LEAK_A + PRIVATE_PATTERNS]
    names = handles(run.tree)
    for doc in run.under(""):
        for index, line in enumerate(doc.lines):
            hits = []
            for label, pattern in patterns:
                for match in pattern.finditer(line):
                    if allowed(line, match.start(), match.end(), names, PRIVATE_ALLOW):
                        continue
                    hits.append("%s `%s`" % (label, match.group(0)))
            if hits:
                run.fail(doc, index + 1, "leak: %s" % ", ".join(sorted(set(hits))))


def check_b(run):
    """The JSON manifests."""
    wanted = {
        ".claude-plugin/plugin.json": [
            (("name",), "idea-to-code"), (("license",), "MIT"),
            (("author", "name"), None), (("description",), None),
        ],
        ".claude-plugin/marketplace.json": [
            (("name",), "idea-to-code"), (("owner", "name"), None),
            (("plugins", 0, "name"), "idea-to-code"), (("plugins", 0, "source"), None),
        ],
        ANTIGRAVITY: [],
    }

    def line_of(doc, needle):
        return next((index + 1 for index, line in enumerate(doc.lines) if needle in line), 1)

    def strings(value, key="(root)"):
        if isinstance(value, dict):
            for name, item in value.items():
                yield "key", name
                yield from strings(item, name)
        elif isinstance(value, list):
            for item in value:
                yield from strings(item, key)
        elif isinstance(value, str):
            yield key, value

    for rel, fields in wanted.items():
        doc = run.need(rel)
        if doc is None:
            continue
        try:
            data = json.loads(doc.text)
        except ValueError as error:
            run.fail(doc, getattr(error, "lineno", 1), "the file is not JSON: %s" % error)
            continue
        for key, string in strings(data):
            if string.strip() == "":
                run.fail(doc, line_of(doc, '"%s"' % key), "the value of `%s` is empty" % key)
            elif PLACEHOLDER.search(string):
                run.fail(doc, line_of(doc, string[:20]),
                         "a placeholder stands in `%s`: %s" % (key, string[:60]))
        for path, want in fields:
            value = data
            try:
                for step in path:
                    value = value[step]
            except (KeyError, IndexError, TypeError):
                run.fail(doc, 1, "the field `%s` is absent" % ".".join(map(str, path)))
                continue
            if want is not None and value != want:
                run.fail(doc, line_of(doc, '"%s"' % path[-1]),
                         "the field `%s` is %r, not %r" % (".".join(map(str, path)), value, want))
        # A plugin.json holds a `version`: `agy plugin validate --strict` asks for one,
        # and Claude Code updates when it changes. A release changes it in both
        # manifests. The marketplace entry holds none, so plugin.json alone sets it.
        # The value follows the version rule (SEMVER).
        if rel.endswith("plugin.json"):
            version = data.get("version") if isinstance(data, dict) else None
            if not isinstance(version, str) or not SEMVER.match(version):
                run.fail(doc, line_of(doc, '"version"'), "the field `version` is %r, not "
                         "MAJOR.MINOR.PATCH with no leading zero, such as `0.1.0`" % (version,))
        else:
            entries = [data] + (data.get("plugins") or [] if isinstance(data, dict) else [])
            if any(isinstance(entry, dict) and "version" in entry for entry in entries):
                run.fail(doc, line_of(doc, '"version"'), "a `version` field is set: the "
                         "version stands in the plugin.json files only")
    # The Antigravity manifest equals the Claude Code manifest in each shared field.
    docs = [run.tree.get(rel) for rel in (CLAUDE, ANTIGRAVITY)]
    if all(docs):
        try:
            claude, antigravity = (json.loads(doc.text) for doc in docs)
        except ValueError:
            claude = antigravity = None
        if isinstance(claude, dict) and isinstance(antigravity, dict):
            for field in SHARED:
                if claude.get(field) != antigravity.get(field):
                    run.fail(docs[1], line_of(docs[1], '"%s"' % field),
                             "the field `%s` differs from %s: %r, not %r"
                             % (field, CLAUDE, antigravity.get(field), claude.get(field)))
    pair = [handles({rel: run.tree[rel]}) for rel in (CLAUDE, ".claude-plugin/marketplace.json")
            if rel in run.tree]
    if len(pair) == 2 and pair[0] != pair[1]:
        run.fail(".claude-plugin/plugin.json", 1, "the author of plugin.json and the owner of "
                 "marketplace.json are not the same name")


def check_d(run):
    """Antigravity validates the plugin in strict mode."""
    agy = shutil.which("agy")
    if agy is None:
        # In CI (the environment variable `CI` is set) a missing `agy` fails, so a job
        # that lost its `agy` step cannot pass in silence. A local run skips.
        if "CI" in os.environ:
            run.fail(None, 0, "agy is not on the PATH")
        else:
            run.skip = "agy is not on the PATH"
        return
    # `agy` validates a temporary copy of the files of the tree, so it sees no ignored file.
    try:
        with tempfile.TemporaryDirectory() as copy:
            for rel, doc in run.tree.items():
                target = Path(copy) / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(doc.path, target)
            done = subprocess.run([agy, "plugin", "validate", copy, "--strict", "--json"],
                                  capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        run.fail(None, 0, "`agy plugin validate` did not run: %s" % error)
        return
    try:
        report = json.loads(done.stdout)
    except ValueError:
        run.fail(None, 0, "`agy plugin validate` printed no JSON (exit %d): %s"
                 % (done.returncode, (done.stderr or done.stdout).strip()[:200]))
        return
    findings = [item for item in report.get("findings") or []
                if item.get("severity") in ("error", "warning")]
    # The root `AGENTS.md` is the repo guide, for Claude Code and for `agy`, so `agy`
    # warns that the plugin never loads it as a rule. That one warning is accepted.
    accepted = [item for item in findings
                if item.get("severity") == "warning" and item.get("file") == "AGENTS.md"
                and (item.get("message") or "").startswith("never loaded:")]
    findings = [item for item in findings if item not in accepted]
    for item in findings:
        rel = item.get("file") or ""
        run.fail(rel if rel in run.tree else None, 0, "agy %s: %s%s" % (
            item.get("severity"), "" if rel in run.tree else rel + ": ", item.get("message")))
    if done.returncode != 0 and not findings and not accepted:
        run.fail(None, 0, "`agy plugin validate --strict` exits %d: %s"
                 % (done.returncode, done.stderr.strip()[:200]))


def slug(heading):
    """The anchor that GitHub gives a Markdown heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*]", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def heading_anchors(doc):
    """The anchor of each heading of a Markdown file: {line: anchor}."""
    found = {}
    if doc.rel.endswith(".md"):
        fenced, seen = doc.fenced(), {}
        for number, line in enumerate(doc.lines, 1):
            match = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
            if number in fenced or not match:
                continue
            base = slug(match.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found[number] = base if count == 0 else "%s-%d" % (base, count)
    return found


def anchors(doc):
    found = set(heading_anchors(doc).values())
    found.update(re.findall(r"\b(?:id|name)=\"([^\"]+)\"", doc.text))
    return found


def check_c(run):
    """Relative links resolve in the public tree."""
    folders = {posixpath.dirname(rel) for rel in run.tree}
    folders |= {folder[:end] for folder in folders for end in range(len(folder)) if folder[end] == "/"}
    cache = {}
    base = main_branch(run)
    docs = [run.need(rel) for rel in ("README.md", "profiles/TEMPLATE.md")]
    docs += run.under(REFERENCE, ".md")
    docs += run.under("skills/", ".md")
    for doc in docs:
        if doc is None:
            continue
        for number, target in md_links(doc):
            found = link_path(doc, target, base)
            if found is None:
                continue
            path, anchor = found
            if path in ("", ".") and base and target.startswith(base):
                run.fail(doc, number, "the link `%s` names no file of the tree" % target)
                continue
            if path.startswith("..") or path.startswith("/"):
                run.fail(doc, number, "the link `%s` points outside the public tree" % target)
                continue
            if path not in run.tree:
                if path.rstrip("/") not in folders:
                    run.fail(doc, number, "the link `%s` points at `%s`, which is not in the "
                             "public tree" % (target, path))
                continue
            if anchor and (path.endswith(".md") or path.endswith(".html")):
                if path not in cache:
                    cache[path] = anchors(run.tree[path])
                if unquote(anchor) not in cache[path]:
                    run.fail(doc, number, "the link `%s` names an anchor that `%s` does not have"
                             % (target, path))


# Check f. The reference documents of the flow: the files that checks 8 and c link into.
REFERENCE = "docs/reference/"

# The phase documents, one per phase of PHASES, in the same order.
PHASE_DOCUMENTS = ("idea.md", "build.md", "verify.md", "ship.md")

# The eight reference documents. The file of the old flow is gone, and no file outside
# `openspec/` names it (OLD_FLOW matches its name).
REFERENCE_DOCUMENTS = ("README.md",) + PHASE_DOCUMENTS + (
    "other-roads.md", "optional-parts.md", "setup.md")


def check_f(run):
    """The eight reference documents exist."""
    for name in REFERENCE_DOCUMENTS:
        run.need(REFERENCE + name)


# Check h. The current version of the setup skill stands in four places. The check script is the
# first of them: each other place that differs from it is named, and so is a place with no version.
def version_of_check(text):
    found = re.findall(r"^CURRENT_VERSION = (\d+)\s*$", text, re.M)
    return int(found[0]) if found else None


def version_of_program(text):
    block = re.search(r"^STEPS = \[(.*?)^\]", text, re.M | re.S)
    found = re.findall(r"^\s*\((\d+),", block.group(1), re.M) if block else []
    return int(found[-1]) if found else None


def version_of_guide(text):
    found = re.findall(r"^## Version (\d+)\s*$", text, re.M)
    return int(found[-1]) if found else None


def version_of_example(text):
    found = re.match(r"version: (\d+)\s*$", text.split("\n", 1)[0])
    return int(found.group(1)) if found else None


VERSION_PLACES = [
    ("skills/setup/check_config.py", version_of_check, "the line `CURRENT_VERSION = <n>`"),
    ("skills/setup/migrate_config.py", version_of_program,
     "the last entry `(<n>, ...)` of the list `STEPS`"),
    ("skills/setup/MIGRATE.md", version_of_guide, "the last heading `## Version <n>`"),
    ("examples/i2c.yaml", version_of_example, "the first line `version: <n>`"),
]


def check_h(run):
    """The version stands in four places that agree."""
    versions = []
    for rel, read, where in VERSION_PLACES:
        doc = run.need(rel)
        got = read(doc.text) if doc is not None else None
        versions.append((doc, rel, where, got))
        if doc is not None and got is None:
            run.fail(doc, 1, "the file holds no current version: it needs %s" % where)
    reference = versions[0][3]
    for doc, rel, where, got in versions[1:]:
        if doc is not None and got is not None and reference is not None and got != reference:
            run.fail(doc, 1, "the version %d (%s) differs from the version %d of %s"
                     % (got, where, reference, VERSION_PLACES[0][0]))


# Check i. No file of the kit names a key or a block of the old form of `i2c.yaml`. The pattern is a
# copy of OLD_KEY (maintainer/test_no_old_key.py): this script imports no test file, and the two
# must mean the same.
NOT_A_FILE = r"(?!(?:md|jsonl?|ya?ml|py|html|txt)\b)"
OLD_KEY = re.compile(r"\b(parts|agents)\." + NOT_A_FILE + r"[a-z_]"
                     r"|\bworkspace\.(plannotator|review_tool)"
                     r"|(?<![\w.])(gates|commands|rules)\." + NOT_A_FILE + r"[a-z_]")
OLD_BLOCK = re.compile(r"(?:`|<code>)(parts|agents|gates|commands|rules)(?:`|</code>) block")
# The keys of the OpenSpec config that stand in one example file: they are no keys of `i2c.yaml`.
OPENSPEC_KEYS = re.compile(r"\brules\.(specs|design)\b")
OPENSPEC_KEYS_FILE = "examples/openspec-config.yaml"
OLD_KEY_PLACES = ("skills/", "docs/reference/", "examples/", "profiles/")
OLD_KEY_FILES = ("README.md", "workflow.html")
OLD_KEY_LEFT_OUT = ("skills/setup/MIGRATE.md", "skills/setup/migrate_config.py")


def text_lines_of(doc):
    """The (number, line) pairs to read: all lines, but in a `.py` file only strings and comments."""
    if not doc.rel.endswith(".py"):
        return list(enumerate(doc.lines, 1))
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(doc.text).readline):
            if tok.type in (tokenize.STRING, tokenize.COMMENT) or \
                    tok.type == getattr(tokenize, "FSTRING_MIDDLE", None):
                for number, line in enumerate(tok.string.splitlines(), tok.start[0]):
                    out.append((number, line))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return list(enumerate(doc.lines, 1))
    return out


def check_i(run):
    """No file of the kit names a key of the old form."""
    for rel, doc in sorted(run.tree.items()):
        if rel in OLD_KEY_LEFT_OUT:
            continue
        if not (rel.startswith(OLD_KEY_PLACES) or rel in OLD_KEY_FILES):
            continue
        for number, line in text_lines_of(doc):
            if rel == OPENSPEC_KEYS_FILE:
                line = OPENSPEC_KEYS.sub("", line)
            found = OLD_KEY.search(line) or OLD_BLOCK.search(line)
            if found:
                run.fail(doc, number, "names a key or a block of the old form of `i2c.yaml` (`%s`); "
                         "write the key of the current form" % found.group(0).rstrip("`<"))


# Check j. No file of the kit names a part of the old ledger tool. In a `.py` file only the strings
# and the comments count, as check i reads them. The converter and the two migration files are left
# out: they name the old files that they read or move.
OLD_TOOL = re.compile(r"ledger\.py|questions\.yaml|run\.yaml|idea-to-code:ledger")
OLD_TOOL_PLACES = ("skills/", "hooks/", "docs/reference/")
OLD_TOOL_FILES = ("README.md",)
OLD_TOOL_LEFT_OUT = ("skills/context/context-convert.py", "skills/setup/MIGRATE.md",
                     "skills/setup/migrate_config.py")


def check_j(run):
    """No file of the kit names a part of the old ledger tool."""
    for rel, doc in sorted(run.tree.items()):
        if rel in OLD_TOOL_LEFT_OUT:
            continue
        if not (rel.startswith(OLD_TOOL_PLACES) or rel in OLD_TOOL_FILES):
            continue
        for number, line in text_lines_of(doc):
            found = OLD_TOOL.search(line)
            if found:
                run.fail(doc, number, "names `%s` of the old ledger tool; write the context command "
                         "or the log in its place" % found.group(0))


CHECKS = [
    ("check 8", check_8), ("check 9", check_9), ("check 10", check_10),
    ("check a", check_a), ("check b", check_b), ("check c", check_c), ("check d", check_d),
    ("check f", check_f), ("check h", check_h), ("check i", check_i),
    ("check j", check_j),
]


def size_lines(tree):
    """The size lines: one NOTE for each `skills/<folder>/SKILL.md` whose body is over SIZE_FIGURE."""
    lines = []
    for rel in sorted(tree):
        parts = rel.split("/")
        if len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md":
            count = tree[rel].body_size()
            if count > SIZE_FIGURE:
                lines.append("NOTE  size     %s  %d characters, over %d" % (rel, count, SIZE_FIGURE))
    return lines


def main(argv):
    global PRIVATE_PATTERNS, PRIVATE_ALLOW
    tree_dir = None
    if len(argv) == 3 and argv[1] == "--tree":
        tree_dir = Path(argv[2]).resolve()
        if not tree_dir.is_dir():
            print("FAIL  args     %s is not a folder" % tree_dir)
            return 1
    elif len(argv) != 1:
        print("usage: python3 -I -B maintainer/check_tree.py [--tree DIR]")
        return 2
    PRIVATE_PATTERNS, PRIVATE_ALLOW, info = load_private()
    tree, problems = build_tree(tree_dir)
    print("# tree: %s, %d files" % (tree_dir or "the repo root", len(tree)))
    print(info)
    failed = total = 0
    for name, function in CHECKS:
        run = Run(tree, problems)
        function(run)
        title = function.__doc__.strip().splitlines()[0].rstrip(".")
        if run.skip and not run.fails:
            print("SKIP  %-8s %s (%s)" % (name, title, run.skip))
            continue
        if not run.fails:
            print("PASS  %-8s %s" % (name, title))
            continue
        failed += 1
        total += len(run.fails)
        for group, place, text in run.fails:
            print("FAIL  %-8s [%s] %s  %s" % (name, group, place, text))
    for line in size_lines(tree):
        print(line)
    print("# %d checks, %d failed, %d failures" % (len(CHECKS), failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

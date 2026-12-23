"""Migrate the i2c.yaml of a folder to the current version.

Call: python3 migrate_config.py --root <folder> [--kind workspace|repo] [--keep-openspec]
          [--dry-run] [--yes] [--set <key>=<value> ...]

The program reads <folder>/i2c.yaml with the loader of the check script, finds its version
(a file with no `version` is a file from before the version), and applies one step for each
version up to the current one, in order. It writes the whole file or nothing: when a step
needs a value that the old file does not hold, it prints each key that it needs and writes
nothing. A call that gives each value with `--set` writes the file once. The new file must
pass the check script, or the program writes nothing.

With `--kind` the program also turns the file into the kind of its folder. `--kind workspace`
makes a workspace file: `global` stays, `repo.openspec_store` becomes `workspace.openspec_store`,
`repo.tracker` becomes `workspace.tracker`, and each other value of `repo` is removed and printed. It also lists what an earlier setup wrote
into the folder as a repo and a workspace does not hold: the block `repo`, `openspec/` (refused,
with exit 1, when it holds a change or a spec, unless `--keep-openspec`), the folders
`openspec-*` and the file `.openspec-target` under `.agents/skills/`, the folders or links
`openspec-*` under `.claude/skills/`, the build line and the verify line word for word in
`AGENTS.md` and `CLAUDE.md`, and each folder that the removal leaves empty. `--kind repo` makes a
repo file, with the switches of a repo at the defaults of examples/i2c.yaml, `workspace.openspec_store` as
`repo.openspec_store` and `workspace.tracker` as `repo.tracker`; its list holds the
two sections of the workspace guide that setup wrote into `AGENTS.md` and `CLAUDE.md`, as
examples/workspace-guide.md gives them. Without `--kind` the kind of the file stays and the program lists nothing. A list that
is not empty is printed, and it is removed only with `--yes`.

A file from before the version goes through the step to version 1, which moves each key, and
the steps to versions 2, 3, 4, 5, 6, 7 and 8. The program writes it anew, with `version: 8` as its first line. A
file of version 1 or above needs no move: the program changes the number on the line of the
version and keeps each other byte of the file, each comment and each line end included.

The program prints each key of the old file with its new key or the word removed, each
removed value in full, each value that it needs, and each comment of the old file with its
line and the old key that it stood at. The comment lines above the first key stay, below
the version. It prints no comment for a file that it does not write anew.

Exit 0: the file is current: it was current, or the program migrated it, and the list is
        empty or removed. With `--dry-run` the moves and the list are printed and nothing is
        written.
Exit 1: the file cannot be migrated: it is no valid YAML, it is ahead of the plugin, it
        holds a key that the old form did not know, it misses a switch of `parts` that every
        old release required, a given value is of the wrong kind, the new file would fail the
        check script, the folder `openspec/` holds a change or a spec and `--keep-openspec` is
        missing, or the call is wrong.
Exit 2: the folder holds no i2c.yaml.
Exit 3: a value is needed, or the list is not empty and `--yes` is missing: the program prints
        `needs: --yes`. Nothing is written. A trial run with `--dry-run` and no `--yes` exits 3
        on a list that is not empty; with `--yes` it exits 0.
"""

import argparse
import datetime
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path, PurePosixPath

FILE_NAME = "i2c.yaml"
SETUP = "/idea-to-code:setup"

# The values that a step can need, each with the words that say what it is.
NEEDED_VALUES = {
    "repo.openspec_store": "the id of the OpenSpec store of the repo",
    "repo.tracker.place": "the place of the issues of the repo, such as example-org/.github",
}

# The layout of the new file: the order of the keys of each block. A key that stands in no
# list keeps its place after the others. None means a value with no keys of its own to order.
GLOBAL_LAYOUT = {
    "plannotator": None,
    "compaction_hooks": None,
    "autonomy": None,
    "models": {"small": None, "medium": None, "large": None},
    "capture": {"proposals": None},
}
REPO_LAYOUT = {
    "specs": None,
    "glossary": None,
    "adr_folder": None,
    "openspec_store": None,
    "tracker": {"kind": None, "place": None},
    "side_steps": None,
    "gates": {"plan": None, "result": None},
    "commands": {"check": None, "test": None, "test_files": None, "slice_check": None,
                 "test_check": None},
    "rules": {"commit": None, "release": None, "pull_request": None, "merge": None,
              "decision_records": None, "written_standards": None, "own": None},
}
# The four groups of the repo block, each with its comment line.
REPO_GROUPS = [
    ("What the repo keeps", ["specs", "glossary", "adr_folder", "openspec_store", "tracker"]),
    ("How a run goes", ["side_steps", "gates"]),
    ("The commands of the repo", ["commands"]),
    ("The rules of the repo", ["rules"]),
]
BLOCK_LAYOUTS = {"global": GLOBAL_LAYOUT, "repo": REPO_LAYOUT}

# The blocks and the keys of the old form.
OLD_REPO_BLOCKS = ["parts", "gates", "commands", "rules"]
# The switches of `parts` that the check script of every old release required. Each release
# also required one switch for the review tool: `plannotator`, or in an older file `review_tool`.
REQUIRED_SWITCHES = ["enhancement_store", "tracker_issues", "many_repos",
                     "commit_type_releases", "specs", "side_steps",
                     "glossary_and_decision_records", "check_scripts"]
REVIEW_TOOL_SWITCHES = ["plannotator", "review_tool"]
# The folder that the old rule on the ADR folder named when the file gave no rule.
OLD_ADR_DEFAULT = "adr/"
SLICE_AND_TEST_CHECK = ["slice_check", "test_check"]

# Words that the loader of the check script reads as another kind than text, so a key of
# that spelling is written in quotes.
KEY_WORDS_QUOTED = {"on", "off", "true", "false", "null", "yes", "no", "y", "n"}
PLAIN_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")

# The cleanup of the kind workspace: what setup writes into a repo and not into a workspace.
GUIDE_FILES = ["AGENTS.md", "CLAUDE.md"]
AGENTS_SKILLS = ".agents/skills"
CLAUDE_SKILLS = ".claude/skills"
SKILL_FOLDERS = [AGENTS_SKILLS, CLAUDE_SKILLS]
OPENSPEC_PREFIX = "openspec-"
OPENSPEC_TARGET = ".agents/skills/.openspec-target"
# The build line and the verify line of the repo guide, word for word as setup writes them.
GUIDE_LINES = [
    ("build line", "A request in words to build, apply or implement an OpenSpec change, or to work "
                   "through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`."),
    ("verify line", "A verify run on an OpenSpec change also applies `openspec/verify.md`, because "
                    "the generated verify skill does not name that file."),
]
# The template of the two sections that setup writes into the guide of a workspace. The plugin
# root, which holds `examples/`, is two folders above this file's folder.
GUIDE_TEMPLATE = Path(__file__).resolve().parent.parent.parent / "examples" / "workspace-guide.md"
# Lines of the template of version 5 that the template of today words otherwise: the third bullet
# of the places of the work and the sentence on shared terms and decisions, as setup wrote them.
VERSION_5_GUIDE_LINES = (
    ("- Work of several repos that is no enhancement becomes one run of the workspace, which ends "
     "with the repos in merge order and one idea line for each. When `workspace.tracker` in "
     "`i2c.yaml` names a tracker, the run of the workspace also writes one tracking item there, "
     "after you approve the list of repos, and each idea line ends with `Part of` and the item.",
     "- Work of several repos that is no enhancement becomes one run of the workspace, which ends "
     "with the repos in merge order and one idea line for each."),
    ("The workspace stores no term and no decision. A decision that binds several repos goes to "
     "the OpenSpec store of the workspace, to a tracking item, or nowhere when it needs no "
     "record. A term that several repos use goes to the glossary of each repo that uses it.",
     "The workspace stores no term and no decision. A decision that binds several repos goes to "
     "the OpenSpec store of the workspace, to a tracking issue, or nowhere when it needs no "
     "record. A term that several repos use goes to the glossary of each repo that uses it."),
)
TABLE_LINE = re.compile(r"^\s*\|.*\|\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^#{1,2} ")
# The switches of a repo file at the defaults of examples/i2c.yaml.
REPO_DEFAULTS = {"specs": True, "side_steps": True, "gates": {"plan": True, "result": True}}
DEFAULT_PLANNOTATOR = True


class Unmigratable(Exception):
    """The file cannot be migrated: the exit code is 1."""


def load_check_script():
    """The check script that stands beside this program, as a module."""
    path = Path(__file__).resolve().parent / "check_config.py"
    spec = importlib.util.spec_from_file_location("check_config_for_migrate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK = load_check_script()


def dotted(path):
    return ".".join(str(part) for part in path)


def show(value):
    """A value as one printed piece: a text in full as it is, a switch as on or off."""
    if value is True:
        return "on"
    if value is False:
        return "off"
    if isinstance(value, str) and "\n" not in value and "\r" not in value:
        return value
    return json.dumps(value, ensure_ascii=False, default=str)


def leaves(value, path=()):
    """Each leaf of a mapping with its path: a value that is no mapping, or an empty one."""
    if isinstance(value, dict) and value:
        for key, item in value.items():
            yield from leaves(item, path + (key,))
    else:
        yield path, value


def spellings(yaml, loader, text, data):
    """The keys of the old file as it writes them, by the path of the loaded keys.

    The loader reads the key `on` as true, so the data cannot tell how a key was written. The
    composed nodes can: they are walked beside the data, key by key, in the same order.
    """
    names = {}
    try:
        root = yaml.compose(text, Loader=loader)
    except yaml.YAMLError:
        return names

    def walk(node, value, path, spelled):
        if node is None or node.id != "mapping" or not isinstance(value, dict) \
                or len(node.value) != len(value):
            return
        for (key_node, value_node), (key, item) in zip(node.value, value.items()):
            if key_node.id != "scalar":
                continue
            here = path + (key,)
            names[here] = spelled + (key_node.value,)
            walk(value_node, item, here, names[here])

    walk(root, data, (), ())
    return names


# The writer of the new file.


def key_text(key):
    if isinstance(key, str):
        if PLAIN_KEY.match(key) and key.lower() not in KEY_WORDS_QUOTED:
            return key
        return json.dumps(key, ensure_ascii=False)
    return scalar(key)


def scalar(value):
    if value is True:
        return "on"
    if value is False:
        return "off"
    if value is None:
        return "null"
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    if isinstance(value, (int, float)):
        return repr(value)
    return json.dumps(value, ensure_ascii=False)


def flat(item):
    if isinstance(item, dict):
        return "{}"
    if isinstance(item, list):
        return "[]"
    return scalar(item)


def emit(value, indent=0):
    """The lines of one value, as the body below its key: block style, text in double quotes."""
    pad = "  " * indent
    lines = []
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, (dict, list)) and item:
                lines.append("%s%s:" % (pad, key_text(key)))
                lines.extend(emit(item, indent + 1))
            else:
                lines.append("%s%s: %s" % (pad, key_text(key), flat(item)))
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, (dict, list)) and item:
                body = emit(item, indent + 1)
                lines.append("%s- %s" % (pad, body[0].lstrip()))
                lines.extend(body[1:])
            else:
                lines.append("%s- %s" % (pad, flat(item)))
    return lines


def ordered(value, layout):
    """The mapping with its keys in the order of the layout; the other keys stay after them."""
    if not isinstance(value, dict) or not isinstance(layout, dict):
        return value
    result = {}
    for key, sub in layout.items():
        if key in value:
            result[key] = ordered(value[key], sub)
    for key, item in value.items():
        if key not in result:
            result[key] = item
    return result


def render(new, top_comments):
    """The text of the new file: the version first, the comments of the top, then the blocks."""
    lines = ["version: %d" % new["version"]]
    lines.extend(top_comments)
    for block in ("global", "repo", "workspace"):
        if block not in new:
            continue
        lines.append("")
        if block == "repo" and new[block]:
            lines.append("repo:")
            lines.extend(render_repo_groups(new[block]))
        else:
            lines.extend(emit({block: new[block]}))
    return "\n".join(lines) + "\n"


def render_repo_groups(repo):
    lines = []
    grouped = set()
    for comment, keys in REPO_GROUPS:
        present = {key: repo[key] for key in keys if key in repo}
        grouped.update(present)
        if not present:
            continue
        if lines:
            lines.append("")
        lines.append("  # %s" % comment)
        lines.extend(emit(present, 1))
    rest = {key: item for key, item in repo.items() if key not in grouped}
    if rest:
        lines.append("")
        lines.extend(emit(rest, 1))
    return lines


# The comments of the old file.


class Comments:
    """The comments of a text, found with the nodes that the parser composes.

    A `#` that stands outside every scalar and after a space or at the start of a line
    begins a comment. A comment on the line of a key stands at that key. A comment on a line
    of its own stands at the next key. The comment lines above the first key are the top.
    """

    def __init__(self, yaml, loader, text):
        self.lines = text.splitlines()
        self.keys = []
        self.spans = []
        root = yaml.compose(text, Loader=loader)
        if root is not None:
            self.walk(root, ())
        self.keys.sort(key=lambda entry: (entry[0], entry[1]))
        self.first_key_line = self.keys[0][0] if self.keys else len(self.lines)
        self.found = self.find_comments()

    def walk(self, node, path):
        if node.id == "scalar":
            self.add_span(node)
        elif node.id == "mapping":
            for key_node, value_node in node.value:
                name = key_node.value if key_node.id == "scalar" else "?"
                key_path = path + (name,)
                self.keys.append((key_node.start_mark.line, key_node.start_mark.column,
                                  dotted(key_path)))
                self.add_span(key_node)
                self.walk(value_node, key_path)
        elif node.id == "sequence":
            for index, item in enumerate(node.value):
                self.walk(item, path[:-1] + ("%s[%d]" % (path[-1], index),) if path
                          else (("[%d]" % index),))

    def add_span(self, node):
        start = (node.start_mark.line, node.start_mark.column)
        if node.style in ("|", ">"):
            # The header line of a block scalar may hold a comment: the text starts below it.
            start = (node.start_mark.line + 1, 0)
        self.spans.append((start, (node.end_mark.line, node.end_mark.column)))

    def inside_scalar(self, line, column):
        return any(start <= (line, column) < end for start, end in self.spans)

    def find_comments(self):
        """A list of (line index, column, text, stands on a line of its own)."""
        found = []
        for index, text in enumerate(self.lines):
            for column, char in enumerate(text):
                if char != "#" or (column > 0 and text[column - 1] not in " \t"):
                    continue
                if self.inside_scalar(index, column):
                    continue
                found.append((index, column, text[column:].rstrip(),
                              not text[:column].strip()))
                break
        return found

    def top(self):
        """The comment lines above the first key, in their order."""
        return [text for index, _, text, alone in self.found
                if alone and index < self.first_key_line]

    def owner(self, line):
        """The key at a line: the first key that starts on it, else the key before it."""
        before = None
        for key_line, _, name in self.keys:
            if key_line == line:
                return name
            if key_line < line:
                before = name
        return before

    def others(self):
        """Each other comment as (line number from 1, old key or None, text)."""
        alone_lines = {index for index, _, _, alone in self.found if alone}
        result = []
        for index, _, text, alone in self.found:
            if alone and index < self.first_key_line:
                continue
            if not alone:
                result.append((index + 1, self.owner(index), text))
                continue
            following = index + 1
            while following < len(self.lines) and (
                    not self.lines[following].strip() or following in alone_lines):
                following += 1
            if following < len(self.lines):
                result.append((index + 1, self.owner(following), text))
            else:
                result.append((index + 1, None, text))
        return result


# The step to version 1.


class StepToOne:
    """Move each key of the old form to its home, by the table of the design."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.spelling = spelling or {}
        self.root = root
        self.given = given
        self.report = report
        self.needs = []
        self.used = set()
        self.tree = {}
        parts = old.get("parts")
        self.parts = parts if isinstance(parts, dict) else {}
        agents = old.get("agents")
        self.agents = agents if isinstance(agents, dict) else {}
        self.workspace_file = "workspace" in old and not any(
            block in old for block in OLD_REPO_BLOCKS)

    # What the step writes and says.

    def set(self, path, value):
        node = self.tree
        for part in path[:-1]:
            node = node.setdefault(part, {})
        if value == {} and isinstance(node.get(path[-1]), dict):
            return
        node[path[-1]] = value

    def named(self, path, like=()):
        """A path as the old file writes its keys. A key that the loader reads as another
        kind, such as `on`, is named as the old file wrote it. A new path takes the spelling
        of the old path that it ends like."""
        spelled = self.spelling.get(tuple(path))
        if spelled is not None:
            return dotted(spelled)
        parts = list(path)
        old_parts = self.spelling.get(tuple(like), ())
        for back in range(1, min(len(parts), len(old_parts)) + 1):
            if isinstance(parts[-back], bool):
                parts[-back] = old_parts[-back]
        return dotted(parts)

    def move(self, old, new, value):
        self.set(new, value)
        self.report.append("%s -> %s" % (self.named(old), self.named(new, old)))

    def remove(self, old, value, why):
        self.report.append("%s: removed (%s). Value: %s" % (self.named(old), why, show(value)))

    def switch(self, path, value):
        """A switch as a boolean."""
        if value is True or value == "on":
            return True
        if value is False or value == "off":
            return False
        raise Unmigratable("%s accepts on or off" % dotted(path))

    def is_on(self, key):
        return key in self.parts and self.switch(("parts", key), self.parts[key])

    def is_off(self, key):
        return key in self.parts and not self.switch(("parts", key), self.parts[key])

    # The walk.

    def run(self):
        if not self.workspace_file:
            self.require_switches()
        for path, value in leaves(self.old):
            self.route(path, value)
        if not self.workspace_file:
            self.adr_folder_by_default()
            self.say_when_the_offer_is_lost()
            self.say_where_the_track_question_reads()
        self.tree.setdefault("global", {})
        if self.workspace_file:
            self.tree["workspace"] = {}
        else:
            self.tree.setdefault("repo", {})
        new = {"version": 1}
        for block in ("global", "repo", "workspace"):
            if block in self.tree:
                new[block] = ordered(self.tree[block], BLOCK_LAYOUTS.get(block))
        self.report.extend(not_needed_notes(self.given, self.used))
        return new

    def require_switches(self):
        """A file that misses a switch that its release required is refused, whole."""
        if "parts" in self.old and not isinstance(self.old["parts"], dict):
            return
        missing = [key for key in REQUIRED_SWITCHES if key not in self.parts]
        if not any(key in self.parts for key in REVIEW_TOOL_SWITCHES):
            missing.append(REVIEW_TOOL_SWITCHES[0])
        if missing:
            raise Unmigratable("the file misses a switch of parts that its release required: %s"
                               % ", ".join("parts.%s" % key for key in missing))

    def has_old(self, *path):
        node = self.old
        for key in path:
            if not isinstance(node, dict) or key not in node:
                return False
            node = node[key]
        return True

    def route(self, path, value):
        head = path[0]
        if head == "parts" and len(path) == 2:
            self.parts_key(path, value)
        elif path == ("parts",) and value == {}:
            self.remove(path, value, "an empty block holds nothing")
        elif head == "parts":
            raise Unmigratable("parts accepts a mapping of keys, and %s is not one" % dotted(path))
        elif head in ("gates", "commands", "rules"):
            self.repo_key(path, value)
        elif head == "agents":
            self.agents_key(path, value)
        elif head == "workspace":
            self.workspace_key(path, value)
        else:
            raise Unmigratable("%s is not a key of a file from before the version" % dotted(path))

    def parts_key(self, path, value):
        key = path[1]
        old = path
        if key == "plannotator":
            self.move(old, ("global", "plannotator"), self.switch(old, value))
        elif key == "review_tool":
            if "plannotator" in self.parts:
                self.remove(old, value, "parts.plannotator is set and wins")
            elif value in ("plannotator", "none"):
                self.move(old, ("global", "plannotator"), value == "plannotator")
            else:
                raise Unmigratable("parts.review_tool accepts plannotator or none")
        elif key == "compaction_hooks":
            self.move(old, ("global", "compaction_hooks"), self.switch(old, value))
        elif key == "chief_of_staff":
            self.chief_of_staff(old, value)
        elif key in ("specs", "side_steps"):
            self.move(old, ("repo", key), self.switch(old, value))
        elif key == "glossary_and_decision_records":
            if self.switch(old, value):
                self.move(old, ("repo", "glossary"), "GLOSSARY.md")
            else:
                self.remove(old, value, "the glossary is off, so the repo names none")
        elif key == "enhancement_store":
            self.place_switch(old, value, ("repo", "openspec_store"), None)
        elif key == "tracker_issues":
            self.place_switch(old, value, ("repo", "tracker", "place"), "issues")
        elif key == "check_scripts":
            self.remove(old, value, "each command is its own switch now")
        elif key == "commit_type_releases":
            self.remove(old, value, "the rule on releases is its own switch now")
        elif key == "many_repos":
            self.remove(old, value, "the file is a repo file")
        else:
            raise Unmigratable("%s is not a key of a file from before the version" % dotted(old))

    def chief_of_staff(self, old, value):
        if not self.switch(old, value):
            self.remove(old, value, "off gives no key")
        elif "autonomy" in self.agents:
            self.remove(old, value, "agents.autonomy is set and wins")
        else:
            self.move(old, ("global", "autonomy"), "chief")

    def place_switch(self, old, value, new, kind):
        """A switch that is on becomes a key with a needed value; one that is off gives none."""
        if not self.switch(old, value):
            self.remove(old, value, "the part is off, so the repo names none")
            return
        name = dotted(new)
        if name in self.given:
            self.used.add(name)
            if kind:
                self.set(new[:-1] + ("kind",), kind)
            self.set(new, self.given[name])
            self.report.append("%s -> %s (given with --set)" % (dotted(old), name))
        else:
            self.needs.append((name, "old key %s is on" % dotted(old)))

    def repo_key(self, path, value):
        head = path[0]
        new = ("repo",) + path
        if path == ("rules", "tracking"):
            self.tracking(path, value)
        elif path == ("rules", "decision_records", "adr_folder"):
            self.adr_folder(path, value)
        elif path in OFF_WITH_SWITCH and self.is_off(OFF_WITH_SWITCH[path]):
            self.remove(path, value, "parts.%s is off" % OFF_WITH_SWITCH[path])
        elif head == "commands" and path[1:] and path[1] in SLICE_AND_TEST_CHECK \
                and self.is_off("check_scripts"):
            self.remove(path, value, "parts.check_scripts is off")
        elif head == "gates" and len(path) == 2:
            self.move(path, new, self.as_switch(value))
        else:
            self.move(path, new, value)

    def as_switch(self, value):
        """A switch that the file writes as on, off, true or false is a boolean."""
        if value is True or value == "on":
            return True
        if value is False or value == "off":
            return False
        return value

    def tracking(self, path, value):
        if self.has_old("rules", "own", "tracking"):
            self.remove(path, value, "rules.own.tracking holds a value already and stays")
        elif self.is_on("enhancement_store") or self.is_on("tracker_issues"):
            self.move(path, ("repo", "rules", "own", "tracking"), value)
        else:
            self.remove(path, value, "parts.enhancement_store and parts.tracker_issues are off")

    def say_where_the_track_question_reads(self):
        if self.has_old("rules", "own", "tracking"):
            self.report.append(
                "note: the track question now reads repo.rules.own.tracking, the value of "
                "rules.own.tracking of the old file; it read rules.tracking before")

    def adr_folder(self, path, value):
        if not isinstance(value, str):
            raise Unmigratable("rules.decision_records.adr_folder accepts one text value")
        folder = self.existing_folder(value)
        if folder is None:
            self.remove(path, value, "the repo holds no folder that the sentence names")
            return
        self.set(("repo", "adr_folder"), folder)
        self.report.append("%s -> repo.adr_folder: %s" % (self.named(path), scalar(folder)))
        self.note_offer_is_on()

    def adr_folder_by_default(self):
        """With no rule on the ADR folder, the old default names the folder adr where it exists."""
        if self.has_old("rules", "decision_records", "adr_folder"):
            return
        if (self.root / OLD_ADR_DEFAULT).is_dir():
            self.set(("repo", "adr_folder"), OLD_ADR_DEFAULT)
            self.report.append("note: repo.adr_folder is written: the old file gave no rule on "
                               "the ADR folder, and the old default is the folder %s where it "
                               "exists" % OLD_ADR_DEFAULT)
            self.note_offer_is_on()

    def note_offer_is_on(self):
        if not self.is_on("glossary_and_decision_records"):
            self.report.append(
                "note: repo.adr_folder is written although the old switch of the glossary "
                "(parts.glossary_and_decision_records) was off, because six skills read it: "
                "the offer of a decision is now on")

    def say_when_the_offer_is_lost(self):
        repo = self.tree.get("repo") or {}
        records = (repo.get("rules") or {}).get("decision_records") or {}
        if self.is_on("glossary_and_decision_records") and "adr_folder" not in repo \
                and "decision_home" not in records:
            self.report.append(
                "note: the offer to record a decision is off: the new file holds neither "
                "repo.adr_folder nor repo.rules.decision_records.decision_home. Add one of "
                "them to turn the offer on")

    def existing_folder(self, sentence):
        """The first folder that the sentence names by a whole name and the repo holds, as the
        sentence wrote it. A name in backticks is the only kind of name when the sentence has
        one. Else the whole sentence is tried, then each word that holds a slash. A plain word
        of a sentence and a part of a name never count."""
        names = re.findall(r"`([^`]+)`", sentence)
        if not names:
            words = [word.strip(".,;:!?()[]\"'") for word in sentence.split()]
            names = [sentence] + [word for word in words if "/" in word]
        for name in names:
            name = name.strip()
            parts = PurePosixPath(name.replace("\\", "/"))
            if not name or parts.is_absolute() or re.match(r"^[A-Za-z]:", name) \
                    or ".." in parts.parts:
                continue
            if (self.root / name).is_dir():
                return name
        return None

    def agents_key(self, path, value):
        if path == ("agents",):
            self.remove(path, value, "an empty block holds nothing")
        elif path == ("agents", "autonomy") or path == ("agents", "models") \
                or (len(path) == 3 and path[:2] == ("agents", "models")):
            if self.workspace_file:
                self.remove(path, value, "the old form did not read agents in a workspace file")
            else:
                self.move(path, ("global",) + path[1:], value)
        else:
            raise Unmigratable("%s is not a key of a file from before the version" % dotted(path))

    def workspace_key(self, path, value):
        if not self.workspace_file:
            self.remove(path, value, "a repo file holds no block workspace")
        elif path == ("workspace",):
            self.report.append("workspace -> workspace (the block holds no key of the old form)")
        elif path == ("workspace", "plannotator"):
            self.move(path, ("global", "plannotator"), self.switch(path, value))
        elif path == ("workspace", "review_tool"):
            if "plannotator" in (self.old.get("workspace") or {}):
                self.remove(path, value, "workspace.plannotator is set and wins")
            elif value in ("plannotator", "none"):
                self.move(path, ("global", "plannotator"), value == "plannotator")
            else:
                raise Unmigratable("workspace.review_tool accepts plannotator or none")
        else:
            raise Unmigratable("%s is not a key of a file from before the version" % dotted(path))


# The values of a part that its old switch leaves unread: removed when the switch is off.
OFF_WITH_SWITCH = {
    ("rules", "decision_records", "decision_home"): "glossary_and_decision_records",
    ("rules", "decision_records", "cross_repo_decisions"): "glossary_and_decision_records",
    ("rules", "decision_records", "term_backing"): "glossary_and_decision_records",
    ("rules", "release", "releases"): "commit_type_releases",
    ("rules", "release", "title_check"): "commit_type_releases",
    ("rules", "release", "typing"): "commit_type_releases",
}


# The step to version 2.


class StepToTwo:
    """Version 2 changes no key: the state of the file stays, and its version becomes 2."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 2
        return new


# The step to version 3.


class StepToThree:
    """Version 3 changes no key: the state of the file stays, and its version becomes 3."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 3
        return new


# The step to version 4.


class StepToFour:
    """Version 4 changes no key: the state of the file stays, and its version becomes 4."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 4
        return new


# The step to version 5.


class StepToFive:
    """Version 5 changes no key: the state of the file stays, and its version becomes 5."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 5
        return new


# The step to version 6.


class StepToSix:
    """Version 6 changes no key: the state of the file stays, and its version becomes 6."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 6
        return new


# The step to version 7.


class StepToSeven:
    """Version 7 changes no key: the state of the file stays, and its version becomes 7."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 7
        return new


# The step to version 8.


class StepToEight:
    """Version 8 changes no key: the state of the file stays, and its version becomes 8."""

    def __init__(self, old, root, given, report, spelling=None):
        self.old = old
        self.needs = []

    def run(self):
        new = dict(self.old)
        new["version"] = 8
        return new


# The steps of the program: one entry for each version, in order. The current version is the
# number of the last entry.
STEPS = [
    (1, StepToOne),
    (2, StepToTwo),
    (3, StepToThree),
    (4, StepToFour),
    (5, StepToFive),
    (6, StepToSix),
    (7, StepToSeven),
    (8, StepToEight),
]
CURRENT_VERSION = STEPS[-1][0]


# The kind of the folder.


def removed_leaves(block, name, report, why):
    """Print each value of a block as removed, with the value in full."""
    for path, value in leaves(block):
        report.append("%s: removed (%s). Value: %s" % (dotted((name,) + path), why, show(value)))


def to_workspace(state, report):
    """The state as a workspace file, and whether it changed: `global` stays,
    `repo.openspec_store` becomes `workspace.openspec_store`, `repo.tracker` becomes
    `workspace.tracker`, each other value of `repo` goes."""
    if "repo" not in state:
        return state, False
    repo = state["repo"] if isinstance(state["repo"], dict) else {}
    new = {key: item for key, item in state.items() if key != "repo"}
    workspace = dict(state["workspace"]) if isinstance(state.get("workspace"), dict) else {}
    others = {key: item for key, item in repo.items() if key not in ("openspec_store", "tracker")}
    if "openspec_store" in repo:
        workspace.setdefault("openspec_store", repo["openspec_store"])
        report.append("repo.openspec_store -> workspace.openspec_store")
    if "tracker" in repo:
        workspace.setdefault("tracker", repo["tracker"])
        report.append("repo.tracker -> workspace.tracker")
    new["workspace"] = workspace
    if others or not repo:
        removed_leaves(others, "repo", report, "a workspace file holds no block repo")
    return new, True


def to_repo(state, report):
    """The state as a repo file, and whether it changed: the switches of a repo at the defaults
    of examples/i2c.yaml, `workspace.openspec_store` becomes `repo.openspec_store`, and
    `workspace.tracker` becomes `repo.tracker`."""
    if "workspace" not in state:
        return state, False
    workspace = state["workspace"] if isinstance(state["workspace"], dict) else {}
    old_repo = state["repo"] if isinstance(state.get("repo"), dict) else {}
    new = {key: item for key, item in state.items() if key != "workspace"}
    repo = json.loads(json.dumps(REPO_DEFAULTS))
    repo.update(old_repo)
    for key, value in REPO_DEFAULTS.items():
        if key not in old_repo:
            for path, leaf in leaves({key: value}):
                report.append("%s: written at the default of examples/i2c.yaml: %s"
                              % (dotted(("repo",) + path), show(leaf)))
    if "openspec_store" in workspace:
        repo.setdefault("openspec_store", workspace["openspec_store"])
        report.append("workspace.openspec_store -> repo.openspec_store")
    if "tracker" in workspace:
        repo.setdefault("tracker", workspace["tracker"])
        report.append("workspace.tracker -> repo.tracker")
    others = {key: item for key, item in workspace.items()
              if key not in ("openspec_store", "tracker")}
    if others:
        removed_leaves(others, "workspace", report, "a repo file holds no block workspace")
    glob = dict(new["global"]) if isinstance(new.get("global"), dict) else {}
    if "plannotator" not in glob:
        glob["plannotator"] = DEFAULT_PLANNOTATOR
        report.append("global.plannotator: written at the default of examples/i2c.yaml: %s"
                      % show(DEFAULT_PLANNOTATOR))
    new["global"] = glob
    new["repo"] = ordered(repo, REPO_LAYOUT)
    return new, True


# The cleanup lists of the kinds workspace and repo.


def split_sections(lines):
    """The `## ` sections of a text, as (heading line, first index, index after the last
    non-blank line). A section runs to the next heading of level 1 or 2; a heading inside a
    fenced block is no heading."""
    heads = []
    fenced = False
    for number, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and HEADING.match(line):
            heads.append(number)
    found = []
    for position, start in enumerate(heads):
        if not lines[start].startswith("## "):
            continue
        end = heads[position + 1] if position + 1 < len(heads) else len(lines)
        while end > start + 1 and not lines[end - 1].strip():
            end -= 1
        found.append((lines[start].rstrip(), start, end))
    return found


def fixed_lines(body):
    """The lines of a section of the template that setup writes as they are: each non-blank
    line, the header row and the separator row of the table of repos included. The rows after
    them are filled in for each workspace and are not compared."""
    fixed = []
    table = 0
    for line in body:
        if not line.strip():
            table = 0
        elif TABLE_LINE.match(line):
            table += 1
            if table <= 2:
                fixed.append(line.strip())
        else:
            table = 0
            fixed.append(line.strip())
    return fixed


class Cleanup:
    """The items that the kinds workspace and repo remove from the folder, and their removal.

    Each item is (what, path, label): what is `block`, `path`, `line`, `section` or `empty`. The
    label of a `path` is its last slash, when it is a folder or a link.
    """

    def __init__(self, root, keep_openspec):
        self.root = root
        self.keep_openspec = keep_openspec
        self.items = []

    def find(self, has_repo_block):
        """Fill the list; an `openspec/` folder that holds work is Unmigratable."""
        if has_repo_block:
            self.items.append(("block", "i2c.yaml", "the block `repo`"))
        removed = []
        if not self.keep_openspec and os.path.lexists(str(self.root / "openspec")):
            self.refuse_work()
            removed.append("openspec")
        for folder in SKILL_FOLDERS:
            top = self.root / folder
            if not top.is_dir():
                continue
            for name in sorted(os.listdir(str(top))):
                entry = top / name
                is_folder = entry.is_dir() and not entry.is_symlink()
                if name.startswith(OPENSPEC_PREFIX) and (
                        is_folder or (folder == CLAUDE_SKILLS and entry.is_symlink())):
                    removed.append("%s/%s" % (folder, name))
            if folder == AGENTS_SKILLS and os.path.lexists(str(self.root / OPENSPEC_TARGET)):
                removed.append(OPENSPEC_TARGET)
        for rel in removed:
            path = self.root / rel
            self.items.append(("path", rel, "/" if path.is_dir() or path.is_symlink() else ""))
        for guide in GUIDE_FILES:
            for number, label in self.guide_lines(guide):
                self.items.append(("line", guide, "the %s, line %d" % (label, number)))
        for rel in self.empty_folders(removed):
            self.items.append(("empty", rel, "/"))
        return self.items

    def template_sections(self):
        """The sections of examples/workspace-guide.md: (heading, fixed lines), then the same
        sections in the form of version 5 when a fixed line differs there."""
        try:
            with open(str(GUIDE_TEMPLATE), encoding="utf-8") as stream:
                lines = stream.read().splitlines()
        except (OSError, UnicodeDecodeError) as error:
            raise Unmigratable("%s cannot be read: %s" % (GUIDE_TEMPLATE, error))
        sections = [(heading, fixed_lines(lines[start + 1:end]))
                    for heading, start, end in split_sections(lines)]
        older = dict(VERSION_5_GUIDE_LINES)
        for heading, fixed in list(sections):
            if any(line in older for line in fixed):
                sections.append((heading, [older.get(line, line) for line in fixed]))
        return sections

    def find_sections(self):
        """Fill the list with the sections that setup wrote into a workspace guide."""
        for guide in GUIDE_FILES:
            for heading, start, end in self.guide_sections(guide):
                self.items.append(("section", guide, "the section `%s`, line %d to %d"
                                   % (heading, start + 1, end)))
        return self.items

    def guide_sections(self, guide):
        """The (heading, first index, index after the last line) of each section of a guide
        whose heading is a heading of the template and that holds each fixed line of it."""
        path = self.root / guide
        if not path.is_file():
            return []
        lines = [line.rstrip("\r\n") for line in self.read_lines(path)]
        templates = self.template_sections()
        found = []
        for heading, start, end in split_sections(lines):
            have = {line.strip() for line in lines[start + 1:end]}
            if any(heading == name and all(line in have for line in fixed)
                   for name, fixed in templates):
                found.append((heading, start, end))
        return found

    def refuse_work(self):
        """An openspec folder that holds a change or a spec is refused, and each one named."""
        top = self.root / "openspec"
        if not top.is_dir():
            return
        found = []
        for sub, label, skip in (("changes", "change", "archive"), ("specs", "spec", None)):
            folder = top / sub
            if folder.is_dir():
                found.extend("%s %s" % (label, name) for name in sorted(os.listdir(str(folder)))
                             if name != skip and (folder / name).is_dir())
        if found:
            raise Unmigratable(
                "openspec/ holds work (%s); nothing is written. Move the work to its store, or "
                "keep the folder with --keep-openspec" % "; ".join(found))

    def read_lines(self, path):
        try:
            with open(str(path), encoding="utf-8", newline="") as stream:
                return stream.read().splitlines(keepends=True)
        except (OSError, UnicodeDecodeError) as error:
            raise Unmigratable("%s cannot be read: %s" % (path, error))

    def guide_lines(self, guide):
        """The (line number, label) of each build line and verify line of a guide."""
        path = self.root / guide
        if not path.is_file():
            return []
        found = []
        for number, line in enumerate(self.read_lines(path), start=1):
            for label, text in GUIDE_LINES:
                if line.rstrip("\r\n") == text:
                    found.append((number, label))
        return found

    def empty_folders(self, removed):
        """The folders that the removal leaves empty, from the deepest up."""
        gone = set(removed)
        candidates = set()
        for rel in removed:
            parts = PurePosixPath(rel).parts
            for length in range(1, len(parts)):
                candidates.add("/".join(parts[:length]))
        empty = []
        for rel in sorted(candidates, key=lambda item: -item.count("/")):
            folder = self.root / rel
            if folder.is_dir() and not folder.is_symlink() and all(
                    "%s/%s" % (rel, child) in gone for child in os.listdir(str(folder))):
                empty.append(rel)
                gone.add(rel)
        return empty

    def lines(self):
        """One printed line for each item."""
        out = []
        for what, rel, label in self.items:
            if what == "path" or what == "empty":
                out.append("remove: %s%s" % (rel, label))
            else:
                out.append("remove: %s: %s" % (rel, label))
        return out

    def apply(self):
        """Remove each item. The block `repo` went with the write of the file."""
        for guide in GUIDE_FILES:
            if any(what in ("line", "section") and rel == guide for what, rel, _ in self.items):
                self.strip_guide(self.root / guide)
        for what, rel, _ in self.items:
            path = self.root / rel
            if what == "path":
                if path.is_symlink() or path.is_file():
                    os.remove(str(path))
                elif path.is_dir():
                    shutil.rmtree(str(path))
            elif what == "empty":
                os.rmdir(str(path))

    def strip_guide(self, path):
        """Delete the build line and the verify line, and the sections of the workspace guide
        that the list names, and the blank lines that they leave."""
        lines = self.read_lines(path)
        texts = {text for _, text in GUIDE_LINES}
        if not any(what == "line" and rel == path.name for what, rel, _ in self.items):
            texts = set()
        gone = set()
        if any(what == "section" and rel == path.name for what, rel, _ in self.items):
            for _, start, end in self.guide_sections(path.name):
                gone.update(range(start, end))
        kept = []
        index = 0
        while index < len(lines):
            if index not in gone and lines[index].rstrip("\r\n") not in texts:
                kept.append(lines[index])
                index += 1
                continue
            index += 1
            if not kept or not kept[-1].strip():
                while index < len(lines) and not lines[index].strip():
                    index += 1
            elif index >= len(lines):
                while kept and not kept[-1].strip():
                    kept.pop()
        write_file(path, "".join(kept))


# The program.


class Parser(argparse.ArgumentParser):
    def error(self, message):
        print("%s: %s" % (self.prog, message))
        sys.exit(1)


def parse_given(pairs):
    """The values of the options --set as a dictionary; a wrong call is Unmigratable."""
    given = {}
    for pair in pairs:
        key, equals, value = pair.partition("=")
        key = key.strip()
        if not equals:
            raise Unmigratable("--set %s: give a key and a value as <key>=<value>" % pair)
        if key not in NEEDED_VALUES:
            raise Unmigratable("--set %s: no migration needs this key; it accepts: %s"
                               % (key, ", ".join(NEEDED_VALUES)))
        if not value.strip():
            raise Unmigratable("--set %s=: the value is empty; %s accepts %s, as one text"
                               % (key, key, NEEDED_VALUES[key]))
        given[key] = value
    return given


def not_needed_notes(given, used=()):
    """The note on each value of --set that the file does not need."""
    return ["note: --set %s is not needed by this file: ignored" % key
            for key in given if key not in used]


def set_version_line(yaml, loader, text, number):
    """The text with the number of the top-level key `version` changed; each other byte stays."""
    root = yaml.compose(text, Loader=loader)
    if root is not None and root.id == "mapping":
        for key_node, value_node in root.value:
            if key_node.id == "scalar" and key_node.value == "version":
                start, end = value_node.start_mark.index, value_node.end_mark.index
                return text[:start] + str(number) + text[end:]
    raise Unmigratable("the line of the version cannot be found")


def write_file(path, text):
    """Write the whole file or none: a temporary file in the same folder, then a rename."""
    handle, name = tempfile.mkstemp(dir=str(path.parent), prefix=".i2c-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        try:
            os.chmod(name, path.stat().st_mode & 0o7777)
        except OSError:
            pass
        os.replace(name, str(path))
    except BaseException:
        if os.path.exists(name):
            os.remove(name)
        raise


def run(argv=None):
    parser = Parser(description="Migrate the i2c.yaml of a folder.")
    parser.add_argument("--root", default=".", help="the folder that holds i2c.yaml")
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                        help="a value that the migration needs, as plain text")
    parser.add_argument("--kind", choices=["workspace", "repo"],
                        help="turn the file into the kind of its folder; workspace also lists "
                             "what a repo setup wrote there")
    parser.add_argument("--keep-openspec", action="store_true",
                        help="leave openspec/ out of the list of --kind workspace")
    parser.add_argument("--yes", action="store_true",
                        help="remove the items of the list; without it a list that is not "
                             "empty exits 3 and removes nothing")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the moves and the list and write nothing")
    args = parser.parse_args(argv)

    path = Path(args.root) / FILE_NAME
    if not path.is_file():
        print("%s: no such file: the folder holds no %s" % (path, FILE_NAME))
        return 2
    try:
        return migrate(path, args)
    except Unmigratable as error:
        print("%s: cannot be migrated: %s" % (path, error))
        return 1


def migrate(path, args):
    yaml = CHECK.load_yaml_module()
    if yaml is None:
        raise Unmigratable("the program needs the YAML parser PyYAML "
                           "(install it with `python3 -m pip install pyyaml`)")
    loader = CHECK.make_loader(yaml)
    try:
        with open(str(path), encoding="utf-8", newline="") as stream:
            raw = stream.read()
        # The steps read the text with each line end as one newline, as they always did.
        text = raw.replace("\r\n", "\n").replace("\r", "\n")
        old = yaml.load(text, Loader=loader)
    except (OSError, UnicodeDecodeError) as error:
        raise Unmigratable("the file cannot be read: %s" % error)
    except yaml.YAMLError as error:
        raise Unmigratable("the file is no valid YAML: %s" % " ".join(str(error).split()))
    if not isinstance(old, dict):
        raise Unmigratable("the top level holds no mapping of keys")

    version = 0
    if "version" in old:
        version = old["version"]
        if isinstance(version, bool) or not isinstance(version, int) or version < 1:
            raise Unmigratable("version accepts a whole number of 1 or more")
    if version > CURRENT_VERSION:
        print("%s is at version %d, above version %d of this plugin: update the plugin, "
              "and write nothing" % (path, version, CURRENT_VERSION))
        return 1
    if version == CURRENT_VERSION and not args.kind:
        print("%s is current (version %d): nothing to do" % (path, version))
        return 0

    given = parse_given(args.set)
    spelling = spellings(yaml, loader, text, old)
    report = []
    needs = []
    state = old
    for step_version, step in STEPS:
        if step_version <= version:
            continue
        runner = step(state, path.parent, given, report, spelling)
        state = runner.run()
        needs.extend(runner.needs)

    converted = False
    cleanup = Cleanup(path.parent, args.keep_openspec)
    if args.kind == "workspace":
        # The block `repo` goes, so the place of its issues is no value that the file needs.
        needs = [need for need in needs if need[0] != "repo.tracker.place"]
        cleanup.find("repo" in state)
        state, converted = to_workspace(state, report)
    elif args.kind == "repo":
        cleanup.find_sections()
        state, converted = to_repo(state, report)
    if version == CURRENT_VERSION and not converted and not cleanup.items:
        print("%s is current (version %d): nothing to do" % (path, version))
        return 0

    top = []
    rewrite = version == 0 or converted
    if rewrite:
        comments = Comments(yaml, loader, text)
        top = comments.top()
        for line, key, comment in comments.others():
            if key is None:
                report.append("comment: line %d, at the end of the file: %s" % (line, comment))
            else:
                report.append("comment: line %d, at %s: %s" % (line, key, comment))
        if top:
            report.append("%d comment line%s at the top of the old file stay below the version"
                          % (len(top), "" if len(top) == 1 else "s"))
    else:
        # A file with a version is not written anew, and the steps to versions 2, 3, 4, 5, 6 and 7 use no given
        # value: each one gets the note.
        report.extend(not_needed_notes(given))
    for line in report:
        print(line)
    if cleanup.items:
        print("cleanup: %d item%s to remove" % (len(cleanup.items),
                                                "" if len(cleanup.items) == 1 else "s"))
        for line in cleanup.lines():
            print(line)

    if needs:
        for key, why in needs:
            print("needs: %s: %s (%s); give it with --set %s=<value>"
                  % (key, NEEDED_VALUES[key], why, key))
        print("%s is not changed: a value is needed" % path)
        return 3

    if rewrite:
        new_text = render(state, top)
    elif version == CURRENT_VERSION:
        new_text = raw
    else:
        new_text = set_version_line(yaml, loader, raw, CURRENT_VERSION)
    problems = verify(yaml, loader, path, state, new_text)
    if problems:
        for problem in problems:
            print(problem)
        raise Unmigratable("the new file would not pass the check script; nothing is written")

    if cleanup.items and not args.yes:
        print("needs: --yes: the cleanup removes the %d item%s above; run again with --yes"
              % (len(cleanup.items), "" if len(cleanup.items) == 1 else "s"))
        print("%s is not changed: the cleanup needs a yes" % path)
        return 3
    if args.dry_run:
        print("dry run: %s would be at version %d; nothing is written" % (path, CURRENT_VERSION))
        return 0
    if new_text != raw:
        write_file(path, new_text)
    try:
        cleanup.apply()
    except OSError as error:
        raise Unmigratable("the cleanup stopped: %s" % error)
    print("migrated: %s is at version %d" % (path, CURRENT_VERSION))
    return 0


def verify(yaml, loader, path, state, new_text):
    """The findings of the check script on the new data, and a read back of the new text."""
    checker = CHECK.Checker()
    checker.whole_file(path, state)
    if checker.findings:
        return checker.findings
    try:
        back = yaml.load(new_text, Loader=loader)
    except yaml.YAMLError as error:
        return ["the new text is no valid YAML: %s" % " ".join(str(error).split())]
    if back != state:
        return ["the new text does not read back to the same values"]
    return []


if __name__ == "__main__":
    sys.exit(run())

"""Check the i2c.yaml of a repo: its version, its blocks, its keys and the kind of each value.

Call: python3 check_config.py --root <root of the repo>
      python3 check_config.py --keys

It reads <root>/i2c.yaml, and the i2c.yaml in the folder that holds the primary checkout
of the repo, when that file holds the block `workspace` (the workspace file). A file above
with no block `workspace` is not read past its top level.
When the root is the top of a linked worktree, the primary checkout is the
one that the worktree belongs to; for a linked worktree of a submodule, that
is the checkout of the submodule. Every other root counts as the primary
checkout itself, so the folder is the one above the root. The script reads
the `.git` file of the worktree and the config of the shared git folder for
this, and does not call git.

The file holds `version`, the block `global` and exactly one of the blocks `repo` and
`workspace`. A file with no `version` is a file from before the version: the script gives
one finding for the whole file, names `/idea-to-code:setup`, and checks no key of the old form
(such as a key of the block `parts`). A file whose version is below OLDEST_WORKING_VERSION gets the
same one finding. A file whose version is above CURRENT_VERSION gets one finding that names
the update of the plugin, and no key of it is checked.

With `--keys` the script prints each key that it accepts, one per line, with its kind of
value and the word required or optional, and reads no config file.

Exit 0: the file is well formed. The script then prints, in this order: one line that starts
with `news:` for each file that is behind and still works (its version is below CURRENT_VERSION
and not below OLDEST_WORKING_VERSION); one line for each key of `global` that the workspace
file states, with the key, its value and the file; one line for `chief` acting as `run` while
Plannotator is off, counting the value of the workspace file first; and one warning for each
folder or link of the seven unused OpenSpec skills that the repo holds (`/idea-to-code:setup`
deletes them).
Exit 1: one line per finding, with the file, the key and what it accepts.
Exit 2: the root holds no i2c.yaml.
"""

import argparse
import re
import sys
from pathlib import Path, PurePosixPath

FILE_NAME = "i2c.yaml"

# The blocks of the top level, apart from `version`.
BLOCKS = ["global", "repo", "workspace"]
TOP_LEVEL = ["version"] + BLOCKS
# The keys of the block `global`.
GLOBAL_KEYS = ["plannotator", "compaction_hooks", "autonomy", "models", "capture"]
GLOBAL_SWITCHES = ["plannotator", "compaction_hooks"]
# The one key of the block `global.capture`, and the values that it accepts. A value is text:
# YAML reads an unquoted `off` as false, so the value `off` is written in quotes.
CAPTURE_KEYS = ["proposals"]
CAPTURE_PROPOSALS = ["confirm", "direct", "off"]
# The keys of the block `repo`.
REPO_KEYS = ["specs", "glossary", "adr_folder", "openspec_store", "tracker", "side_steps",
             "gates", "commands", "property_tool", "test_strategy", "program_design", "verify", "rules"]
# The switches that a repo file must state, under `repo`.
REPO_SWITCHES = ["specs", "side_steps"]
# The keys of the block `workspace`.
WORKSPACE_KEYS = ["openspec_store", "tracker"]
# The keys that name a path inside the repo.
REPO_PATHS = ["glossary", "adr_folder", "test_strategy"]
# The switches of the topics of Program design, under `repo.program_design`; each is optional.
PROGRAM_DESIGN_TOPICS = ["interfaces", "libraries", "errors", "layout_and_names"]
# The keys of the block `repo.verify`; each is optional.
VERIFY_KEYS = ["full_pass_at"]
# The ways that the test list passes a test to its command.
TEST_SCOPE_EACH = ["path", "folder"]
TRACKER_KINDS = ["issues"]
AUTONOMIES = ["step", "run", "chief"]
MODEL_SIZES = ["small", "medium", "large"]
GATES = ["plan", "result"]

# The kinds of value.
TEXT = "text"
FILLED_TEXT = "text that is not empty"
NUMBER = "number"
TEXT_LIST = "list of text"
PATH_LIST = "list of paths"
SWITCH = "switch"
PATH = "path"
MAPPING = "mapping"

COMMANDS = {
    "check": TEXT,
    "test": TEXT,
    "test_files": TEXT_LIST,
    "slice_check": TEXT,
    "test_check": TEXT,
    "coverage": FILLED_TEXT,
    "planted_bugs": FILLED_TEXT,
    "doc_examples": FILLED_TEXT,
}
# The map `repo.commands.test_scope` is checked apart from these: it holds a list of words and a word.
COMMAND_MAPS = ["test_scope"]

# The labelled sections of the rules block. Each may also hold `added` and `read`.
SECTIONS = {
    "commit": {
        "form": TEXT,
        "types": TEXT_LIST,
        "scope": TEXT,
        "subject": TEXT,
        "body": TEXT,
        "tests_commit": TEXT,
    },
    "release": {
        "release_tool": TEXT,
        "releases": TEXT,
        "title_check": TEXT,
        "typing": TEXT,
        "squash_commit": TEXT,
        "breaking_footer": TEXT,
        "body_traps": TEXT,
        "forced_version": TEXT,
        "prerelease_line": TEXT,
        "tags": TEXT,
        "release_branches": TEXT,
        "publishing": TEXT,
        "docs_fixes": TEXT,
    },
    "pull_request": {
        "word_cap": NUMBER,
        "not_counted": TEXT,
        "style": TEXT,
        "required_lines": TEXT,
        "exempt": TEXT,
    },
    "decision_records": {
        "decision_home": TEXT,
        "cross_repo_decisions": TEXT,
        "term_backing": TEXT,
    },
}
SECTION_EXTRAS = ["added", "read"]
PLAIN_RULES = {
    "merge": TEXT,
    "written_standards": PATH_LIST,
}
RULE_KEYS = list(SECTIONS) + list(PLAIN_RULES) + ["own"]

# The version of the form of i2c.yaml that this script knows, and the oldest version whose
# file still works. A file below the first is behind; a file below the second must migrate.
# Versions 2 and 3 change no key, version 4 adds the optional key `workspace.openspec_store`, and
# version 5 adds the optional keys `repo.commands.test_scope`, `repo.property_tool`,
# `repo.test_strategy` and `repo.program_design`, and version 6 adds the optional key
# `workspace.tracker`, and version 7 adds the four optional keys `repo.commands.coverage`,
# `repo.commands.planted_bugs`, `repo.commands.doc_examples` and `repo.verify.full_pass_at`, and
# version 8 adds the optional key `global.capture.proposals`: a file of an older version still
# works and gets a line of news.
CURRENT_VERSION = 8
OLDEST_WORKING_VERSION = 1

SWITCH_WORDS = "on or off"
SETUP = "/idea-to-code:setup"
# The generated OpenSpec skills that the flow never loads; setup deletes them from the repo.
UNUSED_SKILLS = [
    "openspec-apply-change",
    "openspec-ff-change",
    "openspec-onboard",
    "openspec-bulk-archive-change",
    "openspec-new-change",
    "openspec-continue-change",
    "openspec-update-change",
]
SKILL_FOLDERS = [".agents/skills", ".claude/skills"]

READ_WORDS = "a pointer line with `file` (a path inside the repo) and `before` (the task)"


def key_lines():
    """The keys that the script accepts: a list of (key, kind, required, note)."""
    keys = [("version", "whole number of 1 or more", True, "")]
    keys.append(("global.plannotator", SWITCH, True, "a workspace file may leave it out"))
    keys.append(("global.compaction_hooks", SWITCH, False, "absent means on"))
    keys.append(("global.autonomy", "one of " + ", ".join(AUTONOMIES), False, ""))
    for size in MODEL_SIZES:
        keys.append(("global.models.%s" % size, TEXT, False, "the name of a model"))
    keys.append(("global.capture.proposals", "one of " + ", ".join(CAPTURE_PROPOSALS), False,
                 "what a proposal of the log does; absent means confirm; write off in quotes"))
    keys.append(("repo.specs", SWITCH, True, ""))
    keys.append(("repo.glossary", PATH, False, "present means the repo has a glossary"))
    keys.append(("repo.adr_folder", PATH, False, "present means the repo has a folder of decision records"))
    keys.append(("repo.openspec_store", TEXT, False, "present means the repo has an OpenSpec store"))
    keys.append(("repo.tracker.kind", "one of " + ", ".join(TRACKER_KINDS), False,
                 "required with repo.tracker"))
    keys.append(("repo.tracker.place", TEXT, False, "required with repo.tracker"))
    keys.append(("repo.side_steps", SWITCH, True, ""))
    for gate in GATES:
        keys.append(("repo.gates.%s" % gate, SWITCH, True, ""))
    for name, kind in COMMANDS.items():
        keys.append(("repo.commands.%s" % name, kind, False, ""))
    keys.append(("repo.commands.test_scope.command", TEXT_LIST, False,
                 "a list of words; required with repo.commands.test_scope"))
    keys.append(("repo.commands.test_scope.each", "path or folder", False,
                 "how a test is passed to the command"))
    keys.append(("repo.verify.full_pass_at", "whole number of 1 or more", False,
                 "a later pass reads the whole diff when the last full pass recorded at least this many findings; absent means 3"))
    keys.append(("repo.property_tool", TEXT, False, "the name of the property-based test tool"))
    keys.append(("repo.test_strategy", PATH, False, "the document of the test strategy"))
    for name in PROGRAM_DESIGN_TOPICS:
        keys.append(("repo.program_design.%s" % name, SWITCH, False, "absent means on"))
    for section, labels in SECTIONS.items():
        for name, kind in labels.items():
            keys.append(("repo.rules.%s.%s" % (section, name), kind, False, ""))
        keys.append(("repo.rules.%s.added" % section, TEXT_LIST, False, ""))
        keys.append(("repo.rules.%s.read" % section, "list of pointer lines", False, ""))
    for name, kind in PLAIN_RULES.items():
        keys.append(("repo.rules.%s" % name, kind, False, ""))
    keys.append(("repo.rules.own", MAPPING, False, "any key is accepted"))
    keys.append(("workspace", MAPPING, False, "only in a workspace file"))
    keys.append(("workspace.openspec_store", TEXT, False, "the id of the OpenSpec store of the workspace"))
    keys.append(("workspace.tracker.kind", "one of " + ", ".join(TRACKER_KINDS), False,
                 "required with workspace.tracker"))
    keys.append(("workspace.tracker.place", TEXT, False, "required with workspace.tracker"))
    return keys


def print_keys():
    for key, kind, required, note in key_lines():
        line = "%s: %s, %s" % (key, kind, "required" if required else "optional")
        if note:
            line += " (%s)" % note
        print(line)


def load_yaml_module():
    """Return the yaml module, or None when PyYAML is not installed."""
    try:
        import yaml
    except ImportError:
        return None
    return yaml


def make_loader(yaml):
    """A safe loader with two changes.

    A boolean is only true, false, on or off: YAML 1.1 also reads yes, no, y
    and n as one, which would let `plan: yes` pass as a switch. A key that
    stands twice in one mapping is an error, not a silent overwrite.
    """

    class Loader(yaml.SafeLoader):
        pass

    bool_tag = "tag:yaml.org,2002:bool"
    Loader.yaml_implicit_resolvers = {
        first: [(tag, regexp) for tag, regexp in resolvers if tag != bool_tag]
        for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    Loader.add_implicit_resolver(
        bool_tag,
        re.compile(r"^(?:true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)$"),
        list("tTfFoO"),
    )

    def construct_mapping(loader, node, deep=False):
        loader.flatten_mapping(node)
        seen = []
        for key_node, _ in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in seen:
                raise yaml.constructor.ConstructorError(
                    "while reading a mapping", node.start_mark,
                    "the key %r stands twice" % (key,), key_node.start_mark)
            seen.append(key)
        return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)

    Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)
    return Loader


def is_switch(value):
    return isinstance(value, bool) or value in ("on", "off")


def switch_is_off(value):
    return value is False or value == "off"


class Checker:
    """Collects the findings (exit 1) and the reports."""

    def __init__(self):
        self.findings = []
        self.news = []

    def fail(self, file, key, accepts):
        self.findings.append("%s: %s: %s" % (file, key, accepts))

    def unknown(self, file, key, accepted):
        self.fail(file, key, "is not a known key; this place accepts: %s" % ", ".join(accepted))

    def mapping(self, file, key, value):
        """Return True when value is a mapping; else record a finding."""
        if isinstance(value, dict):
            return True
        self.fail(file, key, "accepts a mapping of keys")
        return False

    def value(self, file, key, kind, value):
        if kind == TEXT:
            if not isinstance(value, str):
                self.fail(file, key, "accepts one text value (a YAML string)")
        elif kind == FILLED_TEXT:
            if not isinstance(value, str) or not value.strip():
                self.fail(file, key, "accepts one text value that is not empty (a YAML string)")
        elif kind == NUMBER:
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                self.fail(file, key, "accepts a whole number of 1 or more")
        elif kind == TEXT_LIST:
            if not isinstance(value, list):
                self.fail(file, key, "accepts a list of text values")
                return
            for index, item in enumerate(value):
                if not isinstance(item, str):
                    self.fail(file, "%s[%d]" % (key, index), "accepts one text value (a YAML string)")
        elif kind == PATH_LIST:
            if not isinstance(value, list):
                self.fail(file, key, "accepts a list of paths inside the repo")
                return
            for index, item in enumerate(value):
                self.path(file, "%s[%d]" % (key, index), item)

    def path(self, file, key, value):
        words = "accepts a path inside the repo, relative to its root (no absolute path, no `..`)"
        if not isinstance(value, str) or not value.strip():
            self.fail(file, key, words)
            return
        parts = PurePosixPath(value.replace("\\", "/"))
        if parts.is_absolute() or re.match(r"^[A-Za-z]:", value) or ".." in parts.parts:
            self.fail(file, key, words)

    # The blocks.

    def whole_file(self, file, data):
        if data is None:
            data = {}
        if not isinstance(data, dict):
            self.fail(file, "(top level)", "accepts a mapping of the keys %s" % ", ".join(TOP_LEVEL))
            return
        if "version" not in data:
            self.fail(file, "version", "is missing: this file is from before the version, so no key "
                      "is checked; run %s to migrate it" % SETUP)
            return
        if not self.version(file, data["version"]):
            return
        for key in data:
            if key not in TOP_LEVEL:
                self.unknown(file, key, TOP_LEVEL)
        has_repo = "repo" in data
        has_workspace = "workspace" in data
        if has_repo and has_workspace:
            self.fail(file, "workspace", "stands beside `repo`: a file holds one of the blocks "
                      "repo and workspace, not both")
        elif not has_repo and not has_workspace:
            self.fail(file, "repo", "is required unless the file holds `workspace`: a file holds "
                      "exactly one of the blocks repo and workspace")
        if "global" in data:
            self.global_block(file, data["global"], has_repo)
        elif has_repo:
            self.fail(file, "global.plannotator", "is required; accepts %s" % SWITCH_WORDS)
        else:
            self.fail(file, "global", "is required; accepts a mapping of keys")
        if has_repo:
            self.repo(file, data["repo"])
        if has_workspace:
            self.workspace_block(file, data["workspace"])
        return data

    def version(self, file, value):
        """Return True when the keys of the file are to be checked."""
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            self.fail(file, "version", "accepts a whole number of 1 or more")
            return True
        if value > CURRENT_VERSION:
            self.fail(file, "version", "is %d, above version %d of this plugin: update the plugin; "
                      "no key is checked" % (value, CURRENT_VERSION))
            return False
        if value < OLDEST_WORKING_VERSION:
            self.fail(file, "version", "is %d, and version %d is the oldest that still works: run %s "
                      "to migrate it; no key is checked" % (value, OLDEST_WORKING_VERSION, SETUP))
            return False
        if value < CURRENT_VERSION:
            self.news.append("news: %s is version %d, and this plugin is at version %d: run %s to "
                             "migrate it, or go on as it is" % (file, value, CURRENT_VERSION, SETUP))
        return True

    def global_block(self, file, block, plannotator_required):
        if not self.mapping(file, "global", block):
            return
        for key in block:
            if key not in GLOBAL_KEYS:
                self.unknown(file, "global.%s" % key, GLOBAL_KEYS)
        for key in GLOBAL_SWITCHES:
            if key in block and not is_switch(block[key]):
                self.fail(file, "global.%s" % key, "accepts %s" % SWITCH_WORDS)
        if plannotator_required and "plannotator" not in block:
            self.fail(file, "global.plannotator", "is required; accepts %s" % SWITCH_WORDS)
        if "autonomy" in block:
            value = block["autonomy"]
            if not isinstance(value, str) or value not in AUTONOMIES:
                self.fail(file, "global.autonomy", "accepts %s" % ", ".join(AUTONOMIES))
        if "models" in block:
            self.models(file, block["models"])
        if "capture" in block:
            self.capture(file, block["capture"])

    def capture(self, file, block):
        """The block `global.capture`: the key `proposals`, optional."""
        if not self.mapping(file, "global.capture", block):
            return
        for key, value in block.items():
            if key not in CAPTURE_KEYS:
                self.unknown(file, "global.capture.%s" % key, CAPTURE_KEYS)
            elif not isinstance(value, str) or value not in CAPTURE_PROPOSALS:
                self.fail(file, "global.capture.proposals",
                          "accepts %s (write off in quotes)" % ", ".join(CAPTURE_PROPOSALS))

    def models(self, file, models):
        if not self.mapping(file, "global.models", models):
            return
        for key, value in models.items():
            if key not in MODEL_SIZES:
                self.unknown(file, "global.models.%s" % key, MODEL_SIZES)
            else:
                self.value(file, "global.models.%s" % key, TEXT, value)

    def repo(self, file, repo):
        if not self.mapping(file, "repo", repo):
            return
        for key in repo:
            if key not in REPO_KEYS:
                self.unknown(file, "repo.%s" % key, REPO_KEYS)
        for key in REPO_SWITCHES:
            dotted = "repo.%s" % key
            if key not in repo:
                self.fail(file, dotted, "is required; accepts %s" % SWITCH_WORDS)
            elif not is_switch(repo[key]):
                self.fail(file, dotted, "accepts %s" % SWITCH_WORDS)
        for key in REPO_PATHS:
            if key in repo:
                self.path(file, "repo.%s" % key, repo[key])
        if "openspec_store" in repo:
            self.value(file, "repo.openspec_store", TEXT, repo["openspec_store"])
        if "tracker" in repo:
            self.tracker(file, repo["tracker"], "repo")
        self.gates(file, repo.get("gates"), "gates" in repo)
        if "commands" in repo:
            self.commands(file, repo["commands"])
        if "property_tool" in repo:
            self.value(file, "repo.property_tool", TEXT, repo["property_tool"])
        if "program_design" in repo:
            self.program_design(file, repo["program_design"])
        if "verify" in repo:
            self.verify(file, repo["verify"])
        if "rules" in repo:
            self.rules(file, repo["rules"])

    def tracker(self, file, tracker, block):
        if not self.mapping(file, block + ".tracker", tracker):
            return
        for key in tracker:
            if key not in ("kind", "place"):
                self.unknown(file, block + ".tracker.%s" % key, ["kind", "place"])
        if "kind" not in tracker:
            self.fail(file, block + ".tracker.kind", "is required; accepts %s" % ", ".join(TRACKER_KINDS))
        elif tracker["kind"] not in TRACKER_KINDS or not isinstance(tracker["kind"], str):
            self.fail(file, block + ".tracker.kind", "accepts %s" % ", ".join(TRACKER_KINDS))
        if "place" not in tracker:
            self.fail(file, block + ".tracker.place", "is required; accepts one text value (a YAML string)")
        else:
            self.value(file, block + ".tracker.place", TEXT, tracker["place"])

    def gates(self, file, gates, present):
        if present and not self.mapping(file, "repo.gates", gates):
            return
        gates = gates or {}
        for key in gates:
            if key not in GATES:
                self.unknown(file, "repo.gates.%s" % key, GATES)
        for key in GATES:
            if key not in gates:
                self.fail(file, "repo.gates.%s" % key, "is required; accepts %s" % SWITCH_WORDS)
            elif not is_switch(gates[key]):
                self.fail(file, "repo.gates.%s" % key, "accepts %s" % SWITCH_WORDS)

    def commands(self, file, commands):
        if not self.mapping(file, "repo.commands", commands):
            return
        for key, value in commands.items():
            if key in COMMANDS:
                self.value(file, "repo.commands.%s" % key, COMMANDS[key], value)
            elif key == "test_scope":
                self.test_scope(file, value)
            else:
                self.unknown(file, "repo.commands.%s" % key, list(COMMANDS) + COMMAND_MAPS)

    def test_scope(self, file, scope):
        """The map `repo.commands.test_scope`: `command` (a list of words) and `each`."""
        if not self.mapping(file, "repo.commands.test_scope", scope):
            return
        for key in scope:
            if key not in ("command", "each"):
                self.unknown(file, "repo.commands.test_scope.%s" % key, ["command", "each"])
        words = "accepts a list of words, as the command and each of its arguments (not one string)"
        command = scope.get("command")
        if "command" not in scope:
            self.fail(file, "repo.commands.test_scope.command", "is required; " + words)
        elif (not isinstance(command, list) or not command
              or not all(isinstance(item, str) and item.strip() for item in command)):
            self.fail(file, "repo.commands.test_scope.command", words + ", and the list is not empty")
        if "each" in scope and scope["each"] not in TEST_SCOPE_EACH:
            self.fail(file, "repo.commands.test_scope.each", "accepts %s" % " or ".join(TEST_SCOPE_EACH))

    def verify(self, file, block):
        """The block `repo.verify`: the key `full_pass_at`, optional."""
        if not self.mapping(file, "repo.verify", block):
            return
        for key, value in block.items():
            if key in VERIFY_KEYS:
                self.value(file, "repo.verify.%s" % key, NUMBER, value)
            else:
                self.unknown(file, "repo.verify.%s" % key, VERIFY_KEYS)

    def program_design(self, file, block):
        """The block `repo.program_design`: one switch for each topic, each optional."""
        if not self.mapping(file, "repo.program_design", block):
            return
        for key, value in block.items():
            dotted = "repo.program_design.%s" % key
            if key not in PROGRAM_DESIGN_TOPICS:
                self.unknown(file, dotted, PROGRAM_DESIGN_TOPICS)
            elif not is_switch(value):
                self.fail(file, dotted, "accepts %s" % SWITCH_WORDS)

    def rules(self, file, rules):
        if not self.mapping(file, "repo.rules", rules):
            return
        for key, value in rules.items():
            dotted = "repo.rules.%s" % key
            if key == "text":
                self.fail(file, dotted, "is refused: the `## Text rules` section stays in the "
                          "repo guide; this place accepts: %s" % ", ".join(RULE_KEYS))
            elif key in SECTIONS:
                self.section(file, dotted, SECTIONS[key], value)
            elif key in PLAIN_RULES:
                self.value(file, dotted, PLAIN_RULES[key], value)
            elif key == "own":
                self.mapping(file, dotted, value)
            else:
                self.unknown(file, dotted, RULE_KEYS)

    def section(self, file, dotted, labels, section):
        if not self.mapping(file, dotted, section):
            return
        accepted = list(labels) + SECTION_EXTRAS
        for key, value in section.items():
            key_dotted = "%s.%s" % (dotted, key)
            if key in labels:
                self.value(file, key_dotted, labels[key], value)
            elif key == "added":
                self.value(file, key_dotted, TEXT_LIST, value)
            elif key == "read":
                self.read(file, key_dotted, value)
            else:
                self.unknown(file, key_dotted, accepted)

    def read(self, file, dotted, value):
        if not isinstance(value, list):
            self.fail(file, dotted, "accepts a list; each item is %s" % READ_WORDS)
            return
        for index, item in enumerate(value):
            item_dotted = "%s[%d]" % (dotted, index)
            if not isinstance(item, dict):
                self.fail(file, item_dotted, "accepts %s" % READ_WORDS)
                continue
            for key in item:
                if key not in ("file", "before"):
                    self.unknown(file, "%s.%s" % (item_dotted, key), ["file", "before"])
            if "file" in item:
                self.path(file, item_dotted + ".file", item["file"])
            else:
                self.fail(file, item_dotted + ".file", "is required; accepts a path inside the repo")
            before_words = "one text value (the task before which the skill reads the file)"
            if "before" not in item:
                self.fail(file, item_dotted + ".before", "is required; accepts %s" % before_words)
            elif not isinstance(item["before"], str):
                self.fail(file, item_dotted + ".before", "accepts %s" % before_words)

    def workspace_block(self, file, workspace):
        """The block `workspace` of the file at the root: it holds the keys `openspec_store`
        and `tracker`."""
        if not self.mapping(file, "workspace", workspace):
            return
        for key, value in workspace.items():
            if key == "tracker":
                self.tracker(file, value, "workspace")
            elif key in WORKSPACE_KEYS:
                self.value(file, "workspace.%s" % key, TEXT, value)
            else:
                self.unknown(file, "workspace.%s" % key, WORKSPACE_KEYS)


def switch_word(value):
    return "off" if switch_is_off(value) else "on"


def states_of_workspace(file, data):
    """One line for each key of `global` that the workspace file states."""
    block = data.get("global")
    if not isinstance(block, dict):
        return []
    lines = []
    for key in GLOBAL_KEYS:
        if key not in block:
            continue
        if key == "models":
            for size in MODEL_SIZES:
                if size in block["models"]:
                    lines.append(win_line(file, "global.models.%s" % size, block["models"][size]))
        elif key == "capture":
            for name in CAPTURE_KEYS:
                if name in block["capture"]:
                    lines.append(win_line(file, "global.capture.%s" % name, block["capture"][name]))
        elif key in GLOBAL_SWITCHES:
            lines.append(win_line(file, "global.%s" % key, switch_word(block[key])))
        else:
            lines.append(win_line(file, "global.%s" % key, block[key]))
    return lines


def win_line(file, key, value):
    return "%s: %s: %s (the workspace file wins over the repo file)" % (file, key, value)


def report_chief(file, repo_data, workspace_data):
    """One line when `chief` acts as `run`: the value of the workspace file counts first."""
    def effective(key):
        for data in (workspace_data, repo_data):
            block = (data or {}).get("global")
            if isinstance(block, dict) and key in block:
                return block[key]
        return None

    if effective("autonomy") == "chief" and switch_is_off(effective("plannotator")):
        return ["%s: chief acts as run, because Plannotator is off" % file]
    return []


def unused_skill_warnings(root):
    """One warning for each unused OpenSpec skill folder or link that the repo holds."""
    warnings = []
    for folder in SKILL_FOLDERS:
        for name in UNUSED_SKILLS:
            path = root / folder / name
            # A link that points nowhere still counts: exists() would miss it.
            if path.exists() or path.is_symlink():
                warnings.append("warning: %s/%s: an OpenSpec skill that the flow never loads is "
                                "back; run /idea-to-code:setup to delete it" % (folder, name))
    return warnings


def load(yaml, loader, path, checker):
    """Parse one file; return its data, or record a finding and return None."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        checker.fail(path, "(file)", "cannot be read: %s" % error)
        return None
    try:
        return yaml.load(text, Loader=loader)
    except yaml.YAMLError as error:
        checker.fail(path, "(file)", "is no valid YAML: %s" % " ".join(str(error).split()))
        return None


def primary_checkout(root):
    """Return the root of the primary checkout that the root belongs to.

    The top of a linked worktree holds a file `.git` with one line,
    `gitdir: <folder>`, and that folder holds a file `commondir` with the path
    of the git folder that all the worktrees share. As git does, take the
    folder that `core.worktree` in the config of the shared folder names as the
    primary checkout (git sets it for a submodule), then the folder that holds
    a shared `.git` folder, and else a shared folder of another name (a bare
    repo) as the primary checkout itself.
    Every other root is returned as it is: a primary checkout, a submodule, a
    folder with no `.git`, and a `.git` file that cannot be followed.
    """
    root = root.resolve()
    try:
        first = (root / ".git").read_text(encoding="utf-8").splitlines()[0]
        if not first.startswith("gitdir:"):
            return root
        # A relative path counts from the folder that holds the file.
        git_dir = root / first[len("gitdir:"):].strip()
        common = (git_dir / (git_dir / "commondir").read_text(encoding="utf-8").strip()).resolve()
        worktree = core_worktree(common / "config")
    except (OSError, UnicodeDecodeError, IndexError):
        return root
    if worktree:
        # A relative path counts from the shared git folder.
        return (common / worktree).resolve()
    return common.parent if common.name == ".git" else common


def core_worktree(config):
    """Return the value of `core.worktree` in a git config file, or None.

    Read the `[core]` section line by line: a key `worktree`, in any case, with
    its value after `=`, quotes and a comment after it removed. A missing file
    counts as a file without the key.
    """
    if not config.is_file():
        return None
    value = None
    in_core = False
    for line in config.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        section = re.match(r"^\[\s*([A-Za-z0-9.-]+)\s*(\"[^\"]*\")?\s*\]", line)
        if section:
            # A section with a subsection, such as [core "x"], is another section.
            in_core = section.group(1).lower() == "core" and section.group(2) is None
            line = line[section.end():].strip()
        if not in_core:
            continue
        key = re.match(r"^worktree\s*=\s*(.*)$", line, re.IGNORECASE)
        if key:
            text = key.group(1)
            if text.startswith('"'):
                text = text[1:].split('"', 1)[0]
            else:
                text = re.split(r"\s[#;]", text, 1)[0].strip()
            value = text
    return value or None


def run(argv=None):
    parser = argparse.ArgumentParser(description="Check the i2c.yaml of a repo.")
    parser.add_argument("--root", default=".",
                        help="the root of the repo (default: the current folder)")
    parser.add_argument("--keys", action="store_true",
                        help="print each key that the script accepts, and read no config file")
    args = parser.parse_args(argv)

    if args.keys:
        print_keys()
        return 0

    root = Path(args.root)
    path = root / FILE_NAME
    if not path.is_file():
        print("%s: no such file: the root of the repo holds no %s" % (path, FILE_NAME))
        return 2

    yaml = load_yaml_module()
    if yaml is None:
        print("%s: cannot be checked: the check script needs the YAML parser PyYAML "
              "(install it with `python3 -m pip install pyyaml`)" % path)
        return 1
    loader = make_loader(yaml)

    checker = Checker()
    data = load(yaml, loader, path, checker)
    if not checker.findings:
        data = checker.whole_file(path, data)

    # The folder that holds the primary checkout: its file counts only with the block `workspace`.
    above = primary_checkout(root).parent / FILE_NAME
    above_data = None
    if above.is_file() and above != path.resolve():
        loaded = load(yaml, loader, above, checker)
        if isinstance(loaded, dict):
            if "workspace" in loaded:
                above_data = checker.whole_file(above, loaded)
        elif loaded is not None:
            checker.fail(above, "(top level)", "accepts a mapping of the blocks %s"
                         % ", ".join(BLOCKS))

    if checker.findings:
        for line in checker.findings:
            print(line)
        return 1
    lines = list(checker.news)
    if above_data is not None:
        lines += states_of_workspace(above.resolve(), above_data)
    lines += report_chief(path, data, above_data)
    lines += unused_skill_warnings(root)
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(run())

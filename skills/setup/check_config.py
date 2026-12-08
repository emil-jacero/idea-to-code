"""Check the i2c.yaml of a repo: its blocks, its keys and the kind of each value.

Call: python3 check_config.py --root <root of the repo>

It reads <root>/i2c.yaml, and the `workspace` block of the i2c.yaml in the
folder that holds the primary checkout of the repo, when that file exists.
When the root is the top of a linked worktree, the primary checkout is the
one that the worktree belongs to; for a linked worktree of a submodule, that
is the checkout of the submodule. Every other root counts as the primary
checkout itself, so the folder is the one above the root. The script reads
the `.git` file of the worktree and the config of the shared git folder for
this, and does not call git.

Exit 0: the file is well formed. One line for each key of a part that is off, one for
`agents.autonomy: chief` while `parts.plannotator` is off, and one warning for each folder or
link of the seven unused OpenSpec skills that the repo holds (`/idea-to-code:setup` deletes them).
Exit 1: one line per finding, with the file, the key and what it accepts.
Exit 2: the root holds no i2c.yaml.
"""

import argparse
import re
import sys
from pathlib import Path, PurePosixPath

FILE_NAME = "i2c.yaml"

SWITCHES = [
    "enhancement_store",
    "tracker_issues",
    "many_repos",
    "commit_type_releases",
    "specs",
    "side_steps",
    "glossary_and_decision_records",
    "check_scripts",
    "plannotator",
]
# The keys of the `parts` block that a file may leave out; an absent one means `on`.
OPTIONAL_SWITCHES = ["compaction_hooks"]
# The keys that an earlier version of the file held, each with the key that replaces it.
OLD_KEYS = {
    "parts.review_tool": "parts.plannotator",
    "parts.chief_of_staff": "agents.autonomy",
    "workspace.review_tool": "workspace.plannotator",
}
AUTONOMIES = ["step", "run", "chief"]
MODEL_SIZES = ["small", "medium", "large"]
GATES = ["plan", "result"]
BLOCKS = ["parts", "gates", "commands", "rules", "workspace", "agents"]

# The kinds of value.
TEXT = "text"
NUMBER = "number"
TEXT_LIST = "list of text"
PATH_LIST = "list of paths"

COMMANDS = {
    "check": TEXT,
    "test": TEXT,
    "test_files": TEXT_LIST,
    "slice_check": TEXT,
    "test_check": TEXT,
}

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
        "adr_folder": TEXT,
        "decision_home": TEXT,
        "cross_repo_decisions": TEXT,
        "term_backing": TEXT,
    },
}
SECTION_EXTRAS = ["added", "read"]
PLAIN_RULES = {
    "merge": TEXT,
    "written_standards": PATH_LIST,
    "tracking": TEXT,
}
RULE_KEYS = list(SECTIONS) + list(PLAIN_RULES) + ["own"]

# The keys that a part that is off leaves unread. Each entry: the switches
# that must all be off, and the dotted keys that are then reported.
OFF_KEYS = [
    (["check_scripts"], ["commands.slice_check", "commands.test_check"]),
    (["commit_type_releases"],
     ["rules.release.releases", "rules.release.title_check", "rules.release.typing"]),
    # Only the capture of idea-to-code:domain-modeling reads these three keys.
    # Other skills still read rules.decision_records.adr_folder.
    (["glossary_and_decision_records"],
     ["rules.decision_records.decision_home", "rules.decision_records.cross_repo_decisions",
      "rules.decision_records.term_backing"]),
    (["enhancement_store", "tracker_issues"], ["rules.tracking"]),
]

SWITCH_WORDS = "on or off"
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


def has_key(data, dotted):
    node = data
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return False
        node = node[part]
    return True


class Checker:
    """Collects the findings (exit 1) and the reports of a part that is off."""

    def __init__(self):
        self.findings = []
        self.reports = []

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
            self.fail(file, "(top level)", "accepts a mapping of the blocks %s" % ", ".join(BLOCKS))
            return
        for key in data:
            if key not in BLOCKS:
                self.unknown(file, key, BLOCKS)
        for block in ("parts", "gates"):
            if block not in data:
                self.fail(file, block, "is required; accepts a mapping of keys")
        if "parts" in data:
            self.parts(file, data["parts"])
        if "gates" in data:
            self.gates(file, data["gates"])
        if "commands" in data:
            self.commands(file, data["commands"])
        if "rules" in data:
            self.rules(file, data["rules"])
        if "workspace" in data:
            self.workspace(file, data["workspace"])
        if "agents" in data:
            self.agents(file, data["agents"])
        if not self.findings:
            self.report_off_keys(file, data)

    def parts(self, file, parts):
        if not self.mapping(file, "parts", parts):
            return
        for key in parts:
            if "parts.%s" % key in OLD_KEYS:
                self.old_key(file, "parts.%s" % key)
            elif key not in SWITCHES and key not in OPTIONAL_SWITCHES:
                self.unknown(file, "parts.%s" % key, SWITCHES + OPTIONAL_SWITCHES)
        for key in OPTIONAL_SWITCHES:
            if key in parts and not is_switch(parts[key]):
                self.fail(file, "parts.%s" % key, "accepts %s" % SWITCH_WORDS)
        for key in SWITCHES:
            if key not in parts:
                self.fail(file, "parts.%s" % key, "is required; accepts %s" % SWITCH_WORDS)
            elif not is_switch(parts[key]):
                self.fail(file, "parts.%s" % key, "accepts %s" % SWITCH_WORDS)

    def old_key(self, file, key):
        self.fail(file, key, "is refused: it is now %s; run /idea-to-code:setup to mend the file"
                  % OLD_KEYS[key])

    def gates(self, file, gates):
        if not self.mapping(file, "gates", gates):
            return
        for key in gates:
            if key not in GATES:
                self.unknown(file, "gates.%s" % key, GATES)
        for key in GATES:
            if key not in gates:
                self.fail(file, "gates.%s" % key, "is required; accepts %s" % SWITCH_WORDS)
            elif not is_switch(gates[key]):
                self.fail(file, "gates.%s" % key, "accepts %s" % SWITCH_WORDS)

    def commands(self, file, commands):
        if not self.mapping(file, "commands", commands):
            return
        for key, value in commands.items():
            if key in COMMANDS:
                self.value(file, "commands.%s" % key, COMMANDS[key], value)
            else:
                self.unknown(file, "commands.%s" % key, list(COMMANDS))

    def rules(self, file, rules):
        if not self.mapping(file, "rules", rules):
            return
        for key, value in rules.items():
            dotted = "rules.%s" % key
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

    def workspace(self, file, workspace):
        if not self.mapping(file, "workspace", workspace):
            return
        for key in workspace:
            if "workspace.%s" % key in OLD_KEYS:
                self.old_key(file, "workspace.%s" % key)
            elif key != "plannotator":
                self.unknown(file, "workspace.%s" % key, ["plannotator"])
        if "plannotator" in workspace and not is_switch(workspace["plannotator"]):
            self.fail(file, "workspace.plannotator", "accepts %s" % SWITCH_WORDS)

    def agents(self, file, agents):
        if not self.mapping(file, "agents", agents):
            return
        for key, value in agents.items():
            if key == "autonomy":
                if value not in AUTONOMIES or not isinstance(value, str):
                    self.fail(file, "agents.autonomy", "accepts %s" % ", ".join(AUTONOMIES))
            elif key == "models":
                self.models(file, value)
            else:
                self.unknown(file, "agents.%s" % key, ["autonomy", "models"])

    def models(self, file, models):
        if not self.mapping(file, "agents.models", models):
            return
        for key, value in models.items():
            if key not in MODEL_SIZES:
                self.unknown(file, "agents.models.%s" % key, MODEL_SIZES)
            else:
                self.value(file, "agents.models.%s" % key, TEXT, value)

    def report_off_keys(self, file, data):
        parts = data.get("parts") or {}
        if (data.get("agents") or {}).get("autonomy") == "chief" \
                and switch_is_off(parts.get("plannotator")):
            self.reports.append("%s: agents.autonomy: chief acts as run, because "
                                "parts.plannotator is off" % file)
        for switches, keys in OFF_KEYS:
            if not all(switch_is_off(parts.get(name)) for name in switches):
                continue
            names = " and ".join("parts.%s" % name for name in switches)
            verb = "are" if len(switches) > 1 else "is"
            for dotted in keys:
                if has_key(data, dotted):
                    self.reports.append("%s: %s: not read, because %s %s off"
                                        % (file, dotted, names, verb))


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
    args = parser.parse_args(argv)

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
        checker.whole_file(path, data)

    # The folder that holds the primary checkout: only the workspace block of its file is read.
    above = primary_checkout(root).parent / FILE_NAME
    if above.is_file() and above != path.resolve():
        above_data = load(yaml, loader, above, checker)
        if isinstance(above_data, dict):
            if "workspace" in above_data:
                checker.workspace(above, above_data["workspace"])
        elif above_data is not None:
            checker.fail(above, "(top level)", "accepts a mapping of the blocks %s"
                         % ", ".join(BLOCKS))

    if checker.findings:
        for line in checker.findings:
            print(line)
        return 1
    for line in checker.reports:
        print(line)
    for line in unused_skill_warnings(root):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(run())

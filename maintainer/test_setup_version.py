"""Tests of the version of setup, for slice S6 of the change config-form.

The expected values come from the delta spec config-migration (The version stands in four
places that agree: scenario The guide is behind; A change to what setup writes raises the
version: scenarios A key is added and the version stays and A copied example file changes
and the version stays) and from design.md (The version is a whole number of its own, from 1;
Three checks keep the version, the program and the guide in step). The Done when line of S6:
the current version stands in its four places, and the tree check fails when the last
section of the migration guide is removed.

The seam is the tree check of the kit, run on the repo or on a scratch copy of it. The
record test runs `check_config.py --keys` as a command.

The four places of the version:

- `skills/setup/check_config.py`: the line `CURRENT_VERSION = <n>`;
- `skills/setup/migrate_config.py`: the last entry `(<n>, ...)` of the list `STEPS`;
- `skills/setup/MIGRATE.md`: the last heading `## Version <n>`;
- `examples/i2c.yaml`: the first line `version: <n>`.

The record of a version stands under `maintainer/fixtures/setup-version/<n>/`, in two files:

- `keys.txt`: one key per line, each key that `check_config.py --keys` prints, as it stands
  before the first colon of its line (such as `repo.gates.plan`). The order is free. Blank
  lines are ignored.
- `hashes.txt`: one line per example file that setup copies into a repo, in the form of
  `sha256sum`: the SHA-256 of the bytes of the file in lower-case hex, two spaces, and the
  path from the repo root. The files are `examples/openspec-config.yaml`,
  `examples/verify.md` and, since slice S3 of the change workspace, `examples/workspace-guide.md`,
  the template of the two sections that setup writes into the guide of a workspace (task 3.2 of
  that change: its hash goes into the record of version 4). The change build-stages-and-tests
  adds no copied file: setup drafts the test strategy document from `examples/test-strategy.md`
  and copies neither it nor the worked examples, so the record of version 5 holds no hash of
  them (the block "The version record" of its interface sheet).

`owed` below is the comparison of the design. The record test calls it with the real values;
the two scenario tests call it with the real record and one value changed.
"""

import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
PROGRAM_REL = "skills/setup/migrate_config.py"
GUIDE_REL = "skills/setup/MIGRATE.md"
EXAMPLE_REL = "examples/i2c.yaml"
CHECK_REL = "skills/setup/check_config.py"
RECORDS = REPO_ROOT / "maintainer" / "fixtures" / "setup-version"
WORKSPACE_GUIDE_REL = "examples/workspace-guide.md"
COPIED = ["examples/openspec-config.yaml", "examples/verify.md", WORKSPACE_GUIDE_REL]


# The one key that version 4 adds to the keys of version 3.
KEY_OF_VERSION_4 = "workspace.openspec_store"

# The keys that version 5 adds to the keys of version 4, as `check_config.py --keys` prints them:
# the keys of the block "The config check" of the interface sheet of the change
# build-stages-and-tests. The maps `repo.commands.test_scope` and `repo.program_design` get no
# line of their own, as `repo.tracker` gets none.
KEYS_OF_VERSION_5 = [
    "repo.commands.test_scope.command",
    "repo.commands.test_scope.each",
    "repo.property_tool",
    "repo.test_strategy",
    "repo.program_design.interfaces",
    "repo.program_design.libraries",
    "repo.program_design.errors",
    "repo.program_design.layout_and_names",
]

# The keys that version 6 adds to the keys of version 5, as `check_config.py --keys` prints them:
# `workspace.tracker` holds `kind` and `place` as `repo.tracker` does, and `--keys` lists the two
# keys under it as it lists `repo.tracker.kind` and `repo.tracker.place`, with no line for the map
# itself (the block "The check script" of the interface sheet of the change tracking-item).
KEYS_OF_VERSION_6 = ["workspace.tracker.kind", "workspace.tracker.place"]

# The keys that version 7 adds to the keys of version 6, as `check_config.py --keys` prints them:
# the four keys of verify of the block "The config check and the migration" of the interface sheet
# of the change verify-passes-and-findings. The map `repo.verify` gets no line of its own, as
# `repo.tracker` and `repo.program_design` get none.
KEYS_OF_VERSION_7 = [
    "repo.commands.coverage",
    "repo.commands.planted_bugs",
    "repo.commands.doc_examples",
    "repo.verify.full_pass_at",
]

# The one key that version 8 adds to the keys of version 7, as `check_config.py --keys` prints it:
# the key of the block "The config key" of the interface sheet of the change context-reconcile.
KEY_OF_VERSION_8 = "global.capture.proposals"

VERSION_IN_CHECK = re.compile(r"^CURRENT_VERSION = (\d+)\s*$", re.M)
VERSION_HEADING = re.compile(r"^## Version (\d+)\s*$", re.M)


# The four places, each read from its text.

def version_of_check(text):
    m = VERSION_IN_CHECK.search(text)
    return int(m.group(1)) if m else None


def version_of_program(text):
    m = re.search(r"^STEPS = \[(.*?)^\]", text, re.M | re.S)
    steps = re.findall(r"^\s*\((\d+),", m.group(1), re.M) if m else []
    return int(steps[-1]) if steps else None


def version_of_guide(text):
    found = VERSION_HEADING.findall(text)
    return int(found[-1]) if found else None


def version_of_example(text):
    m = re.match(r"version: (\d+)\s*$", text.splitlines()[0] if text else "")
    return int(m.group(1)) if m else None


# The tree check on a scratch copy.

def run_tree_check(tree=None):
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def fails_naming(output, rel):
    return [line for line in output.splitlines() if line.startswith("FAIL") and rel in line]


class ScratchCase(unittest.TestCase):
    def scratch(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tree = Path(tmp.name) / "tree"
        shutil.copytree(REPO_ROOT, tree, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
        return tree

    def need_guide(self, tree):
        self.assertTrue((tree / GUIDE_REL).is_file(),
                        "%s does not exist: the kit holds no migration guide" % GUIDE_REL)

    def edit(self, path, pattern, new, flags=re.M):
        text = path.read_text(encoding="utf-8")
        changed, count = re.subn(pattern, new, text, count=1, flags=flags)
        self.assertEqual(count, 1, "%s holds no match of %r" % (path.name, pattern))
        path.write_text(changed, encoding="utf-8")

    def assertFailsNaming(self, tree, rel):
        res = run_tree_check(tree)
        self.assertEqual(res.returncode, 1, "the tree check passes:\n" + res.stdout[-2000:])
        self.assertTrue(fails_naming(res.stdout, rel),
                        "no FAIL line of the tree check names %s:\n%s" % (rel, res.stdout[-2000:]))


class TestTheFourPlaces(ScratchCase):
    """Requirement: The version stands in four places that agree."""

    def test_the_current_version_stands_in_the_four_places(self):
        # Scenario: none of its own; requirement The version stands in four places that agree,
        # and the Done when line of slice S5 of the change verify-passes-and-findings
        # Fails when: the check script holds no `CURRENT_VERSION`, or the last step of the
        # program, the last heading `## Version <n>` of the migration guide or the first line of
        # examples/i2c.yaml is not that version
        # Done when: the current version stands in its four places. The version itself, 8 since
        # the change context-reconcile, is held by maintainer/test_context_config_version.py.
        guide = REPO_ROOT / GUIDE_REL
        self.assertTrue(guide.is_file(),
                        "%s does not exist: the kit holds no migration guide" % GUIDE_REL)
        places = {
            CHECK_REL: version_of_check(read(CHECK_CONFIG)),
            PROGRAM_REL: version_of_program(read(REPO_ROOT / PROGRAM_REL)),
            GUIDE_REL: version_of_guide(read(guide)),
            EXAMPLE_REL: version_of_example(read(REPO_ROOT / EXAMPLE_REL)),
        }
        current = places[CHECK_REL]
        self.assertIsNotNone(current, "%s holds no line `CURRENT_VERSION = <n>`" % CHECK_REL)
        self.assertEqual(places, dict.fromkeys(places, current))

    def version_of_tree(self, tree):
        version = version_of_check(read(tree / CHECK_REL))
        self.assertIsNotNone(version, "%s holds no line `CURRENT_VERSION = <n>`" % CHECK_REL)
        return version

    def test_the_guide_is_behind(self):
        # Scenario: The guide is behind: the check script holds a current version that is one
        # above the version of the last section of the guide. The copy raises the line of the
        # check script by one, whatever the version of the tree.
        tree = self.scratch()
        self.need_guide(tree)
        version = self.version_of_tree(tree)
        self.edit(tree / CHECK_REL, r"^CURRENT_VERSION = %d\s*$" % version,
                  "CURRENT_VERSION = %d" % (version + 1))
        self.assertFailsNaming(tree, GUIDE_REL)

    def test_the_tree_check_fails_without_the_last_section_of_the_guide(self):
        # Done when: the tree check fails when the last section of the migration guide is
        # removed.
        tree = self.scratch()
        self.need_guide(tree)
        path = tree / GUIDE_REL
        text = path.read_text(encoding="utf-8")
        headings = list(VERSION_HEADING.finditer(text))
        self.assertTrue(headings, "%s has no heading `## Version <n>`" % GUIDE_REL)
        path.write_text(text[:headings[-1].start()], encoding="utf-8")
        self.assertFailsNaming(tree, GUIDE_REL)

    def test_a_guide_ahead_of_the_check_script_fails(self):
        tree = self.scratch()
        self.need_guide(tree)
        version = self.version_of_tree(tree)
        path = tree / GUIDE_REL
        path.write_text(path.read_text(encoding="utf-8")
                        + "\n## Version %d\n\nA section of a version that the kit does not have.\n"
                        % (version + 1),
                        encoding="utf-8")
        self.assertFailsNaming(tree, GUIDE_REL)

    def test_an_example_file_of_another_version_fails(self):
        tree = self.scratch()
        self.need_guide(tree)
        version = self.version_of_tree(tree)
        self.edit(tree / EXAMPLE_REL, r"\Aversion: %d$" % version, "version: %d" % (version + 1))
        self.assertFailsNaming(tree, EXAMPLE_REL)

    def test_an_example_file_one_below_the_check_script_fails(self):
        # The same check, with the example file one below the current version.
        tree = self.scratch()
        self.need_guide(tree)
        version = self.version_of_tree(tree)
        self.edit(tree / EXAMPLE_REL, r"\Aversion: %d$" % version, "version: %d" % (version - 1))
        self.assertFailsNaming(tree, EXAMPLE_REL)


# The record of the current version.

def current_version():
    return version_of_check(read(CHECK_CONFIG))


def accepted_keys():
    res = subprocess.run([sys.executable, str(CHECK_CONFIG), "--keys"], cwd=REPO_ROOT,
                         capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise AssertionError("check_config.py --keys exits %d:\n%s"
                             % (res.returncode, res.stdout + res.stderr))
    return [line.split(":", 1)[0].strip() for line in res.stdout.splitlines() if line.strip()]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def file_hashes():
    """The hash of each copied file that exists; a missing file has no hash."""
    return {rel: sha256((REPO_ROOT / rel).read_bytes()) for rel in COPIED
            if (REPO_ROOT / rel).is_file()}


def read_record(version):
    """The keys and the hashes of the record of a version; fails when a file is missing."""
    folder = RECORDS / str(version)
    rel = folder.relative_to(REPO_ROOT).as_posix()
    for name in ("keys.txt", "hashes.txt"):
        if not (folder / name).is_file():
            raise AssertionError("%s/%s does not exist: the kit holds no record of version %d"
                                 % (rel, name, version))
    keys = [line.strip() for line in (folder / "keys.txt").read_text(encoding="utf-8")
            .splitlines() if line.strip()]
    hashes = {}
    for line in (folder / "hashes.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        m = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line.rstrip())
        if not m:
            raise AssertionError("%s/hashes.txt: the line %r is not `<sha256>  <path>`"
                                 % (rel, line))
        hashes[m.group(2)] = m.group(1)
    return keys, hashes


def owed(version, keys, hashes, record_keys, record_hashes):
    """The lines that say what a change owes when the keys or the copied files differ from
    the record of `version`; empty when they agree."""
    lines = []
    for key in sorted(set(keys) - set(record_keys)):
        lines.append("the check script accepts `%s`, which the record of version %d does not "
                     "hold" % (key, version))
    for key in sorted(set(record_keys) - set(keys)):
        lines.append("the record of version %d holds `%s`, which the check script no longer "
                     "accepts" % (version, key))
    for rel in sorted(set(hashes) | set(record_hashes)):
        if hashes.get(rel) != record_hashes.get(rel):
            lines.append("%s differs from its hash in the record of version %d"
                         % (rel, version))
    if lines:
        new = version + 1
        lines.append(
            "What setup writes into a repo changed, and the version stays %d. The change owes "
            "version %d: a step to version %d in %s, a section `## Version %d` in %s, and "
            "the record maintainer/fixtures/setup-version/%d/."
            % (version, new, new, PROGRAM_REL, new, GUIDE_REL, new))
    return lines


class TestTheRecordOfTheVersion(unittest.TestCase):
    """Requirement: A change to what setup writes raises the version."""

    def test_the_keys_and_the_copied_files_match_the_record_of_the_current_version(self):
        version = current_version()
        self.assertIsNotNone(version, "%s holds no line `CURRENT_VERSION = <n>`" % CHECK_REL)
        lines = owed(version, accepted_keys(), file_hashes(), *read_record(version))
        self.assertEqual(lines, [], "\n".join(lines))

    def test_the_records_of_version_1_and_2_hold_the_same_keys(self):
        # Requirement The second step changes only the line of the version: version 2 changes
        # no key of i2c.yaml, so the record of version 2 holds the keys of version 1.
        keys_1, _ = read_record(1)
        keys_2, _ = read_record(2)
        self.assertEqual(sorted(keys_2), sorted(keys_1))

    def test_the_check_script_accepts_the_keys_of_version_7_and_the_key_of_version_8(self):
        # Scenario: none of its own; requirement The capture step changes only the line of the
        # version (change context-reconcile)
        # Fails when: the check script lists a key that version 8 does not add, leaves out
        # `global.capture.proposals`, or drops a key of version 7
        # Version 8 exists because the block `global` gained one optional key,
        # `capture.proposals`. The check script accepts each key of the record of version 7 and
        # the key of version 8, and no other new key. This test replaces the one of version 7,
        # which compared the check script with the record of version 6; the record test of
        # version 7 below keeps that comparison.
        keys_7, _ = read_record(7)
        accepted = accepted_keys()
        self.assertEqual(sorted(set(accepted) - set(keys_7)), [KEY_OF_VERSION_8])
        self.assertEqual(sorted(set(keys_7) - set(accepted)), [])

    def test_the_record_of_version_7_holds_the_keys_of_version_6_and_the_keys_of_verify(self):
        # Scenario: none of its own; requirement The step to version 7, task 5.3 and the Done
        # when line of slice S5: the record of version 7 stands
        # Fails when: the record `maintainer/fixtures/setup-version/7/` is missing, or its keys
        # are not the keys of version 6 and the four keys of verify
        # The hashes of the record are held by the record test of the current version above.
        keys_6, _ = read_record(6)
        keys_7, _ = read_record(7)
        self.assertEqual(sorted(set(keys_7) - set(keys_6)), sorted(KEYS_OF_VERSION_7))
        self.assertEqual(sorted(set(keys_6) - set(keys_7)), [])

    def test_the_record_of_version_6_holds_the_keys_of_version_5_and_the_tracker(self):
        # Scenario: none of its own; requirement The step to version 6, and task 1.6
        # Fails when: the record `maintainer/fixtures/setup-version/6/` is missing, or its keys
        # are not the keys of version 5 and the two keys of `workspace.tracker`
        keys_5, _ = read_record(5)
        keys_6, _ = read_record(6)
        self.assertEqual(sorted(set(keys_6) - set(keys_5)), sorted(KEYS_OF_VERSION_6))
        self.assertEqual(sorted(set(keys_5) - set(keys_6)), [])

    def test_the_record_of_version_5_holds_the_keys_of_version_4_and_the_new_keys(self):
        # Scenario: A key is added and the version stays
        # Fails when: the record `maintainer/fixtures/setup-version/5/` is missing, or its keys
        # are not the keys of version 4 and the eight keys of version 5
        # Task 2.3: the record folder 5 holds the keys of version 5.
        keys_4, _ = read_record(4)
        keys_5, _ = read_record(5)
        self.assertEqual(sorted(set(keys_5) - set(keys_4)), sorted(KEYS_OF_VERSION_5))
        self.assertEqual(sorted(set(keys_4) - set(keys_5)), [])

    def test_the_record_of_version_4_holds_the_keys_of_version_3_and_the_store(self):
        # Task 1.3: the record folder 4 holds the keys of version 4, which are the keys of
        # version 3 and `workspace.openspec_store`.
        keys_3, _ = read_record(3)
        keys_4, _ = read_record(4)
        self.assertEqual(sorted(set(keys_4) - set(keys_3)), [KEY_OF_VERSION_4])
        self.assertEqual(sorted(set(keys_3) - set(keys_4) - {"workspace"}), [])

    def test_the_record_of_version_3_holds_the_keys_of_version_2(self):
        # Task 2.3 and decision "How is the step to version 3 laid out": the record folder 3
        # holds the keys of version 2.
        keys_2, _ = read_record(2)
        keys_3, _ = read_record(3)
        self.assertEqual(sorted(keys_3), sorted(keys_2))

    def test_the_record_of_version_3_holds_the_hash_of_the_new_example(self):
        # The Done when line of slice S2: the record of version 3 holds the hash of the new
        # examples/openspec-config.yaml, and that hash differs from the one in the record of
        # version 2, because version 3 exists for a change of that file.
        rel = "examples/openspec-config.yaml"
        _, hashes_2 = read_record(2)
        _, hashes_3 = read_record(3)
        self.assertEqual(hashes_3.get(rel), file_hashes()[rel],
                         "the record of version 3 does not hold the hash of %s" % rel)
        self.assertNotEqual(hashes_3.get(rel), hashes_2.get(rel),
                            "the hash of %s in the record of version 3 is the one of version 2"
                            % rel)

    def test_the_record_of_version_4_holds_the_hash_of_the_workspace_guide(self):
        # Task 3.2 of the change workspace: setup writes the sections of
        # examples/workspace-guide.md into the guide of a workspace, so the record of version 4
        # holds a hash of that file. The change tracking-item changes the guide at version 6
        # (task 2.5), so the hash of version 4 is the one of the guide of that version, and the
        # hash of the file as it is now is the one of the record of the current version (the
        # record test above).
        path = REPO_ROOT / WORKSPACE_GUIDE_REL
        self.assertTrue(path.is_file(), "%s does not exist" % WORKSPACE_GUIDE_REL)
        _, hashes_4 = read_record(4)
        self.assertRegex(hashes_4.get(WORKSPACE_GUIDE_REL) or "", r"\A[0-9a-f]{64}\Z",
                         "the record of version 4 does not hold a hash of %s"
                         % WORKSPACE_GUIDE_REL)

    def test_a_key_is_added_and_the_version_stays(self):
        # Scenario: A key is added and the version stays.
        version = current_version()
        record_keys, record_hashes = read_record(version)
        keys = list(record_keys) + ["repo.example_place"]
        message = "\n".join(owed(version, keys, dict(record_hashes), record_keys, record_hashes))
        self.assertIn("`repo.example_place`", message)
        self.assertIn("version %d" % (version + 1), message)
        self.assertIn("step", message)
        self.assertIn(PROGRAM_REL, message)
        self.assertIn("section", message)
        self.assertIn(GUIDE_REL, message)

    def changed_file(self, rel):
        version = current_version()
        record_keys, record_hashes = read_record(version)
        hashes = dict(record_hashes)
        self.assertIn(rel, hashes, "the record of version %d holds no hash of %s"
                      % (version, rel))
        hashes[rel] = sha256((REPO_ROOT / rel).read_bytes() + b"\n# one more line\n")
        return "\n".join(owed(version, list(record_keys), hashes, record_keys, record_hashes))

    def test_a_copied_example_file_changes_and_the_version_stays(self):
        # Scenario: A copied example file changes and the version stays.
        message = self.changed_file("examples/openspec-config.yaml")
        self.assertIn("examples/openspec-config.yaml", message)
        self.assertIn(GUIDE_REL, message)

    def test_a_change_of_the_verify_example_also_owes_a_version(self):
        message = self.changed_file("examples/verify.md")
        self.assertIn("examples/verify.md", message)
        self.assertIn(PROGRAM_REL, message)


if __name__ == "__main__":
    unittest.main()

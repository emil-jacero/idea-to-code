"""Text tests of the store of the workspace for a cross-repo decision, slice S5 of the change
workspace.

The seam is the text of skills/domain-modeling/SKILL.md, read by a text test. No test runs a
session: a live capture is what this seam misses.

The expected values come from the delta spec project-config of the change, the requirement "A
cross-repo decision below a workspace names the store of the workspace" and its scenarios The
store is the default, The repo's own rule wins and A lone clone, and from the block "The
domain-modeling skill" of the interface sheet in design.md. The slice's Done when line: the
text test finds in the domain-modeling skill that a repo with no rule on cross-repo decisions
names the store of its workspace, and that the repo's own rule wins.

The contract (the writer of the skill text follows it):

- The place of the rule is the section of the skill (the lines between two headings) that
  holds the first line that names a decision that binds more than one repo (or several repos).
  Every test reads only that section.
- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item is a sentence of its own). A test looks for one
  sentence that holds every key pattern of its rule, case ignored. The words are not fixed.
- The repo's own rule is named as the label `Cross-repo decisions:` or as its key
  `cross_repo_decisions` (also in its full form `repo.rules.decision_records.cross_repo_decisions`).
  The store of the workspace is named by its key `workspace.openspec_store`.
- The word workspace counts on its own, not inside `workspace.openspec_store` or WORKSPACE.md.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import read, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
DOMAIN = REPO_ROOT / "skills" / "domain-modeling" / "SKILL.md"

# A decision that binds more than one repo, as the skill names it.
BINDS = re.compile(r"binds? (more than one|several|two or more|many) repos?", re.I)
# The store of the workspace, by its key.
STORE_KEY = r"`workspace\.openspec_store`"
# The store as a word, not the tail of `openspec_store`.
STORE_WORD = r"\bstore\b|`workspace\.openspec_store`"
# The repo's own rule on cross-repo decisions, by its label or its key.
CROSS_KEY = r"`Cross-repo decisions:`|cross_repo_decisions`"
# The workspace file, the i2c.yaml above the main checkout.
WS_FILE = (r"workspace file|`i2c\.yaml` (in the folder )?above|folder that holds the "
           r"(primary|main) checkout|above the (primary|main) checkout")
# The word workspace on its own, not the key and not WORKSPACE.md.
WS_WORD = r"\bworkspace\b(?!\.\w)"
# A negation of the repo's own rule: the repo holds none.
NO_RULE = r"\bno\b|\bholds? no\b|\babsent\b|\bwithout\b|\bnot\b|\bnone\b"
# A write that does not happen.
NO_WRITE = (r"\bnothing\b|\bno file\b|\bnever writes?\b|\bnot writ|\bwrites? no\b"
            r"|\bdo(es)? not write\b")
# A rule that wins over another.
WINS = r"\bwins?\b|\bover\b|\bprecedence\b|\bcomes? first\b|\binstead of\b"
# The case with no workspace file, or no store in it.
NO_STORE = (r"no workspace|lone clone|not below a workspace|without a workspace|no store"
            r"|names no store|holds no `workspace\.openspec_store`|no `workspace\.openspec_store`"
            r"|\botherwise\b")


def place(text):
    """The section of the text that holds the first line naming a decision that binds more
    than one repo: from the heading above that line to the next heading ('' when none)."""
    lines = text.splitlines()
    hit = next((i for i, line in enumerate(lines) if BINDS.search(line)), None)
    if hit is None:
        return ""
    start = hit
    while start > 0 and not lines[start - 1].startswith("#"):
        start -= 1
    end = hit + 1
    while end < len(lines) and not lines[end].startswith("#"):
        end += 1
    return "\n".join(lines[start:end])


def holds(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in sentences(text))


class CrossRepoCase(unittest.TestCase):
    def setUp(self):
        self.place = place(read(DOMAIN))

    def assertRule(self, *patterns):
        self.assertTrue(holds(self.place, *patterns),
                        "no sentence at the place of a decision that binds more than one repo "
                        "in skills/domain-modeling/SKILL.md holds all of %s" % (patterns,))


class TestTheStoreIsTheDefault(CrossRepoCase):
    """Scenario: The store is the default. WHEN the owner settles a decision that binds two
    repos, in a repo with no rule on cross-repo decisions, below a workspace file that names the
    store platform-enhancements, THEN the skill names the decision as an open next step for the
    store platform-enhancements, and writes no file."""

    def test_guard_the_skill_has_a_place_for_a_decision_that_binds_more_than_one_repo(self):
        self.assertTrue(self.place, "skills/domain-modeling/SKILL.md names no decision that "
                                    "binds more than one repo")

    def test_the_decision_is_an_open_next_step_for_the_store_of_the_workspace(self):
        self.assertRule(STORE_KEY, r"open next step")

    def test_the_store_is_named_by_its_id(self):
        self.assertRule(STORE_WORD, r"\bid\b")

    def test_the_store_is_read_from_the_workspace_file(self):
        self.assertRule(STORE_KEY, WS_FILE)

    def test_the_store_holds_only_when_the_repo_has_no_rule_on_cross_repo_decisions(self):
        self.assertRule(STORE_KEY, CROSS_KEY, NO_RULE)

    def test_nothing_is_written_into_the_store_or_the_workspace(self):
        self.assertRule(r"\bstore\b", WS_WORD, NO_WRITE)


class TestTheReposOwnRuleWins(CrossRepoCase):
    """Scenario: The repo's own rule wins. WHEN the repo's i2c.yaml holds a rule on cross-repo
    decisions that names a tracking issue, THEN the skill follows that rule and does not name
    the store of the workspace."""

    def test_the_repos_own_rule_wins_over_the_store_of_the_workspace(self):
        self.assertRule(CROSS_KEY, WINS, STORE_WORD + "|" + WS_WORD)


class TestALoneClone(CrossRepoCase):
    """Scenario: A lone clone. WHEN the repo has no workspace file above it, THEN the skill
    follows its default for a decision that binds several repos."""

    def test_guard_the_default_of_today_names_an_open_next_step_and_writes_nothing_here(self):
        # The default of today: "the decision is not written into this repo: name it to the
        # owner as an open next step".
        self.assertRule(CROSS_KEY, r"\(default:", r"this repo", r"open next step")

    def test_with_no_workspace_file_or_no_store_the_default_stays(self):
        self.assertRule(NO_STORE, r"\bdefault\b")


if __name__ == "__main__":
    unittest.main()

"""Text tests of the tracking skill, for slice S2 of the change tracking-item.

The seam is the text of skills/tracking/SKILL.md and skills/tracking/ITEM.md, and the skill list
of maintainer/check_tree.py (the row "The tracking skill" of the seam map in design.md). No test
runs `gh` or a session: the item on the git host is not proven by a test (seam map, "The item on
the git host").

The expected values come from the delta spec tracking-item of the change (A tracking item is one
issue of a set form: scenarios A new item of two repos and The text of the item), from the block
"The tracking skill" of the interface sheet in design.md, and from task 2.3 of tasks.md.

The contract (the writer of the skill text follows it):

- skills/tracking/SKILL.md has `name: tracking` in its front matter, and a `description` that
  says the user invokes it to find and pick an open tracking item.
- skills/tracking/ITEM.md has a heading `The item` and a heading `Write an item` (level two or
  three, outside a fenced block). A section is the text from its heading to the next heading of
  the same or a higher level outside a fenced block, so the headings of the form of the body
  stand in a fenced block or in code spans.
- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item, a table row or a line of a fenced block is a
  sentence of its own). A test looks for one sentence that holds every key pattern of its rule,
  case ignored. The words are not fixed.
- A missing skill file reads as an empty text, so each test fails on an assertion.
- Literal forms, from the spec and the interface sheet: the headings `## Repos, in merge order`
  and `## Not affected`, the repo line `- [ ] <repo>: <what changes there>` (the line of the
  interface sheet goes on with ` · change <name> · <pull request link>`, added at the draft by a
  later slice), and the command `gh issue create --repo <place>` with `--body-file`.
- The README table of method skills has one row per method skill, each a line that starts with
  ``| `idea-to-code:<skill>` |``; with the tracking skill it has sixteen.
"""

import re
import sys
import unittest

from maintainer.test_idea_skill import REPO_ROOT, SKILLS, read_or_empty, sentences

TRACKING = SKILLS / "tracking"
SKILL_MD = TRACKING / "SKILL.md"
ITEM_MD = TRACKING / "ITEM.md"
ITEM_REL = "skills/tracking/ITEM.md"
README = REPO_ROOT / "README.md"

REPOS_HEADING = "## Repos, in merge order"
NOT_AFFECTED_HEADING = "## Not affected"
REPO_LINE = "- [ ] <repo>: <what changes there>"
NEG = r"\b(no|not|never|nothing)\b"


def matching(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return [s for s in sentences(text) if all(p.search(s) for p in pats)]


def section(text, title):
    """The text of the section whose heading (level two or three, outside a fenced block) is
    `title`, case ignored, up to the next heading of the same or a higher level; '' if none."""
    lines = text.splitlines()
    fence = False
    start = level = None
    out = []
    for line in lines:
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else re.match(r"^(#{2,3})\s+(.*?)\s*$", line)
        if start is None:
            if m and m.group(2).lower() == title.lower():
                start, level = True, len(m.group(1))
            continue
        if m and len(m.group(1)) <= level:
            break
        out.append(line)
    return "\n".join(out)


def front_matter(text):
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


class ItemCase(unittest.TestCase):
    def setUp(self):
        self.item = read_or_empty(ITEM_MD)
        self.form = section(self.item, "The item")
        self.write = section(self.item, "Write an item")

    def assertRule(self, *patterns, text=None, where=ITEM_REL):
        text = self.item if text is None else text
        self.assertTrue(matching(text, *patterns),
                        "no sentence of %s holds all of %s" % (where, patterns))


# ---------------------------------------------------------------------------
# Done when: the skill folder skills/tracking/ passes the tree check (task 2.3)
# ---------------------------------------------------------------------------


class TestTheSkillFolder(unittest.TestCase):
    """Done when: the skill folder `skills/tracking/` passes the tree check. The tree check
    itself runs in test_skill_links and test_readme; it fails on a folder of skills/ that its
    list does not hold."""

    def test_the_tracking_skill_holds_skill_md_and_item_md(self):
        # Fails when: skills/tracking/SKILL.md or skills/tracking/ITEM.md does not exist.
        for path in (SKILL_MD, ITEM_MD):
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                self.assertTrue(path.is_file(), "%s does not exist" % path.relative_to(REPO_ROOT))

    def test_the_front_matter_names_the_skill_tracking(self):
        # Fails when: the front matter of SKILL.md has no line `name: tracking`.
        self.assertRegex(front_matter(read_or_empty(SKILL_MD)), r"(?m)^name:\s*tracking\s*$")

    def test_the_description_says_the_user_invokes_it_to_find_and_pick_an_open_item(self):
        # Task 2.3: a description that says the user invokes it to find and pick an open
        # tracking item.
        # Fails when: the description does not name the user, an open tracking item, a find or
        # a list, and a pick.
        fm = front_matter(read_or_empty(SKILL_MD))
        m = re.search(r"(?m)^description:\s*(.+)$", fm)
        self.assertIsNotNone(m, "the front matter of skills/tracking/SKILL.md has no description")
        for pattern in (r"\buser\b", r"tracking items?", r"\bopen\b", r"\b(find|list)",
                        r"\bpick"):
            with self.subTest(pattern=pattern):
                self.assertRegex(m.group(1), re.compile(pattern, re.I))

    def test_the_tree_check_lists_the_skill_tracking(self):
        # Task 2.3: `tracking` stands in the skill list of maintainer/check_tree.py.
        # Fails when: the list SKILLS of the tree check does not hold `tracking`.
        sys.path.insert(0, str(REPO_ROOT / "maintainer"))
        import check_tree  # noqa: E402

        self.assertIn("tracking", check_tree.SKILLS)


class TestTheReadmeRowOfTheSkill(unittest.TestCase):
    """Task 2.3: a row for `idea-to-code:tracking` in the table of method skills of README.md,
    which then counts sixteen."""

    def setUp(self):
        self.readme = read_or_empty(README)
        self.rows = re.findall(r"(?m)^\| `idea-to-code:([\w-]+)` \|", self.readme)

    def test_the_table_of_method_skills_has_a_row_for_the_tracking_skill(self):
        # Fails when: no row of the table starts with `idea-to-code:tracking`.
        self.assertIn("tracking", self.rows)

    def test_the_table_of_method_skills_has_sixteen_rows(self):
        # Fails when: the table does not hold sixteen rows of method skills.
        self.assertEqual(len(self.rows), 16, "rows: %s" % ", ".join(self.rows))

    def test_the_readme_no_longer_counts_fifteen_method_skills(self):
        # The README says "fifteen" in three places today: the opening, the plugin section and
        # the summary of the table.
        # Fails when: README.md still says `fifteen method skills` anywhere.
        hits = [n for n, line in enumerate(self.readme.splitlines(), 1)
                if re.search(r"(?i)fifteen method skills", line)]
        self.assertEqual(hits, [], "README.md says `fifteen method skills` on these lines")


# ---------------------------------------------------------------------------
# tracking-item: A tracking item is one issue of a set form
# ---------------------------------------------------------------------------


class TestANewItemOfTwoRepos(ItemCase):
    """Scenario: A new item of two repos. The body holds `## Repos, in merge order` with one
    unticked line per changed repo in merge order, of the form `- [ ] <repo>: <what changes
    there>`, and `## Not affected` with one line per repo left alone; and no line `State:`."""

    def test_the_item_section_exists(self):
        # Fails when: ITEM.md has no section `The item`.
        self.assertTrue(self.form.strip(), "%s has no section `The item`" % ITEM_REL)

    def test_the_form_holds_the_section_repos_in_merge_order(self):
        # Fails when: the section The item does not hold the heading `## Repos, in merge order`.
        self.assertIn(REPOS_HEADING, self.form)

    def test_the_form_holds_the_section_not_affected(self):
        # Fails when: the section The item does not hold the heading `## Not affected`.
        self.assertIn(NOT_AFFECTED_HEADING, self.form)

    def test_the_repos_section_comes_before_not_affected(self):
        # Fails when: in the form, `## Not affected` stands before `## Repos, in merge order`.
        repos = self.form.find(REPOS_HEADING)
        other = self.form.find(NOT_AFFECTED_HEADING)
        self.assertNotEqual(repos, -1, "the form has no `%s`" % REPOS_HEADING)
        self.assertNotEqual(other, -1, "the form has no `%s`" % NOT_AFFECTED_HEADING)
        self.assertLess(repos, other)

    def test_a_repo_line_is_an_unticked_checkbox_of_the_repo_and_what_changes_there(self):
        # Fails when: the form gives no repo line that starts `- [ ] <repo>: <what changes there>`.
        self.assertIn(REPO_LINE, self.form)

    def test_one_line_for_each_repo_in_merge_order(self):
        # Fails when: no sentence of the section says one line for each repo, in merge order.
        self.assertRule(r"\bone (checkbox |repo )?line\b|\ba line (for|of) each\b|\beach repo\b",
                        r"merge order", text=self.form)

    def test_a_new_item_writes_each_repo_line_unticked(self):
        # Fails when: no sentence of ITEM.md says that a new item writes its repo lines unticked.
        self.assertRule(r"untick|not ticked|unchecked|`- \[ \]`|\bopen box",
                        r"\bnew\b|\bwrit")

    def test_not_affected_holds_one_line_per_repo_left_alone_with_its_reason(self):
        # Fails when: no sentence names `Not affected`, a repo and its reason.
        self.assertRule(r"not affected", r"\brepos?\b", r"\breason|\bwhy\b", text=self.form)

    def test_the_body_opens_with_one_to_three_sentences_of_what_and_why(self):
        # Fails when: no sentence of the section says one to three sentences on what and why.
        self.assertRule(r"one to three sentences|1 to 3 sentences", r"\bwhy\b", text=self.form)

    def test_the_text_says_the_body_holds_no_state_line(self):
        # Fails when: no sentence of ITEM.md says that the body holds no line of state.
        self.assertRule(NEG, r"state line|line of state|`State:`")

    def test_no_line_of_the_form_starts_with_state(self):
        # Fails when: the section The item is missing, or a line of it starts with `State:`.
        self.assertTrue(self.form.strip(), "%s has no section `The item`" % ITEM_REL)
        hits = [line for line in self.form.splitlines() if re.match(r"\s*(- )?State:", line)]
        self.assertEqual(hits, [], "the form holds a line of state")

    def test_an_item_is_an_issue_and_never_a_file_in_a_folder(self):
        # The requirement: a tracking item is one issue on the git host; no file in a folder
        # holds one.
        # Fails when: no sentence of ITEM.md says that an item is an issue and no file.
        self.assertRule(r"\bissues?\b",
                        r"\bno file\b|\bnever (a|in a) file\b|\bnot (a|in a) file\b|\bno folder\b")


class TestTheTextOfTheItem(ItemCase):
    """Scenario: The text of the item. ITEM.md gives the form of the body (TestANewItemOfTwoRepos)
    and names `gh issue create` with the place of the tracker as the way to write an item."""

    def test_the_write_an_item_section_exists(self):
        # Fails when: ITEM.md has no section `Write an item`.
        self.assertTrue(self.write.strip(), "%s has no section `Write an item`" % ITEM_REL)

    def test_write_an_item_gives_gh_issue_create_on_the_place(self):
        # Fails when: the section Write an item does not give `gh issue create --repo <place>`.
        self.assertIn("gh issue create --repo <place>", self.write)

    def test_the_body_goes_in_from_a_file(self):
        # Fails when: the `gh issue create` command of the section has no `--body-file`.
        lines = [line for line in self.write.splitlines() if "gh issue create" in line]
        self.assertTrue(any("--body-file" in line for line in lines),
                        "no `gh issue create` line of Write an item has `--body-file`")

    def test_the_place_is_the_place_of_the_tracker(self):
        # Fails when: no sentence of Write an item ties the place to the tracker.
        self.assertRule(r"\bplace\b", r"\btracker\b", text=self.write)

    def test_an_item_is_written_only_after_the_owner_approves_the_list_of_repos(self):
        # Interface sheet: Write an item runs after the owner approves the list of repos.
        # Fails when: no sentence of Write an item says the owner approves the list first.
        self.assertRule(r"\bowner\b", r"approv", r"\blist\b",
                        r"\bafter\b|\bonly when\b|\bonce\b|\buntil\b|\bbefore\b",
                        text=self.write)


if __name__ == "__main__":
    unittest.main()

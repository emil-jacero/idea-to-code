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
- Slice S4 (a repo run joins a tracking item) adds the section `Join an item` of ITEM.md, from
  the scenarios The draft of a change of an item and An edit of one line of the delta spec
  tracking-item, and from the block "The tracking skill" of the interface sheet. Literal forms
  of that section: the line `Part of <item URL>`, the commands `gh issue view <item> --json body`
  and `gh issue edit <item> --body-file <file>` (the read stands before the edit), and the end of
  a repo line ` · change <name> · <pull request link>`, which the section writes on the line of
  the repo. The tests of the Idea phase and the pr skill of S4 are in
  maintainer/test_idea_skill.py.
- Slice S5 (the tick and the close) adds the section `Tick and close` of ITEM.md, from the
  scenarios The owner asks for a tick of a merged pull request, The pull request is still open,
  The last line and No ask of the delta spec tracking-item, and from the block "The tracking
  skill" of the interface sheet. Literal forms of that section: the commands `gh pr view <link>
  --json state`, `gh issue edit <item> --body-file` and `gh issue close <item>`, in that order,
  the state `MERGED` and the ticked box `- [x]`. The tests of the Board initiative of S5 are in
  maintainer/test_inbox_skill.py.
- Slice S6 (the list and the pick) adds four sections to SKILL.md: `Find the open items`,
  `Read each item`, `In a repo` and `The pick`, from the requirements The tracking skill lists
  and reads the open items and A pick of an item starts its next step of the delta spec
  tracking-item, and from the block "The tracking skill" of the interface sheet. Literal forms of
  those sections: the command `gh issue list --repo <place> --state open --search '"Repos, in
  merge order" in:body' --json number,title,url,body` (Find the open items), the command `gh pr
  view <link> --json state`, the state `MERGED` and a count of the form `2 of 5 repos merged`
  (Read each item), and the commands `/idea-to-code:idea` and `/idea-to-code:build <change>`
  (The pick). The scenario A session starts is held by the hooks of the plugin and the First act
  of the worker skill, which name no `gh issue list` and no tracking item, and by two sentences
  of SKILL.md.
- A test whose name starts with `test_guard_` holds before the slice by design.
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


# ---------------------------------------------------------------------------
# Slice S4: tracking-item, A change of an item names it (The draft of a change of an item), and
# No script and no hook writes a tracking item (An edit of one line)
# ---------------------------------------------------------------------------

PART_OF_LINE = "Part of <item URL>"
# The line in a code span: `Part of <item URL>` or `Part of`, so the words "part of" of
# a plain sentence do not count.
PART_OF = r"`Part of\b"
VIEW_BODY = "gh issue view <item> --json body"
EDIT_BODY = "gh issue edit <item> --body-file"
LINE_END = " · change <name> · <pull request link>"


class JoinCase(ItemCase):
    def setUp(self):
        super().setUp()
        self.join = section(self.item, "Join an item")


class TestJoinAnItem(JoinCase):
    """Interface sheet, The tracking skill: Join an item gives the `Part of <item URL>` line, and
    at the draft `gh issue view <item> --json body`, then `gh issue edit <item> --body-file
    <file>` with the change name and the link on the line of the repo. Scenario: The draft of a
    change of an item (the line of its repo in the item holds the change name and the link)."""

    def test_the_join_an_item_section_exists(self):
        # Fails when: ITEM.md has no section `Join an item`.
        self.assertTrue(self.join.strip(), "%s has no section `Join an item`" % ITEM_REL)

    def test_join_an_item_gives_the_part_of_line(self):
        # Fails when: the section Join an item does not give the line `Part of <item URL>`.
        self.assertIn(PART_OF_LINE, self.join)

    def test_the_part_of_line_goes_in_the_proposal_and_the_pull_request_body(self):
        # Requirement A change of an item names it: the Part of line stands in the proposal and
        # in the body of the pull request.
        # Fails when: no sentence of Join an item names `Part of`, the proposal and the body of
        # the pull request.
        self.assertRule(PART_OF, r"proposal", r"pull request|\bPR\b", text=self.join)

    def test_at_the_draft_the_session_writes_the_change_name_and_the_link_on_the_line_of_its_repo(
            self):
        # Fails when: no sentence of Join an item says that at the draft the change name and the
        # link of the pull request go on the line of the repo.
        self.assertRule(r"\bdraft\b", r"change name|name of the change|change <name>",
                        r"\blink\b", r"\bline\b", r"\brepo\b", text=self.join)

    def test_the_line_of_the_repo_ends_with_the_change_and_the_pull_request_link(self):
        # Interface sheet: a repo line `- [ ] <repo>: <what changes there> · change <name> ·
        # <pull request link>`.
        # Fails when: the section Join an item does not give ` · change <name> · <pull request
        # link>`.
        self.assertIn(LINE_END, self.join)

    def test_the_edit_writes_the_body_back_with_gh_issue_edit_from_a_file(self):
        # Fails when: the section Join an item does not give `gh issue edit <item> --body-file`.
        self.assertIn(EDIT_BODY, self.join)


class TestAnEditOfOneLine(JoinCase):
    """Scenario: An edit of one line. When the agent adds a pull request link to the line of one
    repo, it reads the body with `gh issue view` first, and the body that it writes back differs
    from the read body in that line only."""

    def test_join_an_item_reads_the_body_with_gh_issue_view(self):
        # Fails when: the section Join an item does not give `gh issue view <item> --json body`.
        self.assertIn(VIEW_BODY, self.join)

    def test_the_read_stands_before_the_edit(self):
        # Fails when: in Join an item, `gh issue view` does not stand before `gh issue edit`.
        view = self.join.find("gh issue view")
        edit = self.join.find("gh issue edit")
        self.assertNotEqual(view, -1, "Join an item gives no `gh issue view`")
        self.assertNotEqual(edit, -1, "Join an item gives no `gh issue edit`")
        self.assertLess(view, edit)

    def test_the_agent_reads_the_body_before_each_edit(self):
        # Requirement: before each edit of the body, it reads the body of the issue.
        # Fails when: no sentence of ITEM.md says to read the body before each edit, or first.
        self.assertRule(r"\bread", r"\bbody\b", r"\bbefore\b|\bfirst\b", r"\bedit")

    def test_the_written_body_differs_from_the_read_body_in_one_line_only(self):
        # Fails when: no sentence of Join an item says that the edit changes the one line of the
        # repo and no other line.
        self.assertRule(r"\bone (repo )?line\b|\bthat line\b|\bthe line of (the|its|this|one) repo\b",
                        r"\bonly\b|\bno other\b|\bnothing else\b|\bevery other line\b",
                        text=self.join)

    def test_guard_no_script_and_no_hook_writes_an_item(self):
        # Requirement: no script and no hook of the plugin writes an item. ITEM.md says so since
        # slice S2.
        # Fails when: no sentence of ITEM.md says that no script and no hook writes an item.
        self.assertRule(r"\bno script\b", r"\bno hook\b", r"\bwrit")


# ---------------------------------------------------------------------------
# Slice S5: tracking-item, The owner starts each tick and the close
# ---------------------------------------------------------------------------

PR_STATE = "gh pr view <link> --json state"
CLOSE_ITEM = "gh issue close <item>"
TICKED = "- [x]"


class TickCase(ItemCase):
    def setUp(self):
        super().setUp()
        self.tick = section(self.item, "Tick and close")


class TestTheOwnerAsksForATickOfAMergedPullRequest(TickCase):
    """Scenario: The owner asks for a tick of a merged pull request. The agent ticks that line and
    changes no other line. Interface sheet, Tick and close: `gh pr view <link> --json state`
    first, a tick only on `MERGED`."""

    def test_the_tick_and_close_section_exists(self):
        # Fails when: ITEM.md has no section `Tick and close`.
        self.assertTrue(self.tick.strip(), "%s has no section `Tick and close`" % ITEM_REL)

    def test_tick_and_close_reads_the_state_of_the_pull_request(self):
        # Fails when: the section Tick and close does not give `gh pr view <link> --json state`.
        self.assertIn(PR_STATE, self.tick)

    def test_a_tick_only_on_the_state_merged(self):
        # Fails when: no sentence of Tick and close says that a line is ticked only on `MERGED`.
        self.assertRule(r"`MERGED`", r"\btick", r"\bonly\b|\bwhen\b|\bif\b", text=self.tick)

    def test_the_tick_writes_the_body_back_with_gh_issue_edit_from_a_file(self):
        # Fails when: the section Tick and close does not give `gh issue edit <item> --body-file`.
        self.assertIn(EDIT_BODY, self.tick)

    def test_the_state_is_read_before_the_edit(self):
        # Fails when: in Tick and close, `gh pr view` does not stand before `gh issue edit`.
        view = self.tick.find("gh pr view")
        edit = self.tick.find("gh issue edit")
        self.assertNotEqual(view, -1, "Tick and close gives no `gh pr view`")
        self.assertNotEqual(edit, -1, "Tick and close gives no `gh issue edit`")
        self.assertLess(view, edit)

    def test_the_tick_reads_the_body_of_the_item_before_its_edit(self):
        # Requirement Each write of an item goes through gh: before each edit of the body, the
        # agent reads the body of the issue. The section gives the read or says it.
        # Fails when: Tick and close neither gives `gh issue view` nor holds a sentence that says
        # to read the body or the item first.
        self.assertTrue(
            "gh issue view" in self.tick
            or matching(self.tick, r"\bread", r"\bbody\b|\bitem\b", r"\bbefore\b|\bfirst\b"),
            "Tick and close neither gives `gh issue view` nor says to read the body first")

    def test_a_ticked_line_starts_with_a_ticked_box(self):
        # The tick turns `- [ ]` into `- [x]`, the ticked box of a Markdown task list.
        # Fails when: the section Tick and close does not give `- [x]`.
        self.assertIn(TICKED, self.tick)

    def test_the_tick_changes_that_line_and_no_other_line(self):
        # Fails when: no sentence of Tick and close says that the tick changes the one line of the
        # repo and no other line.
        self.assertRule(r"\bone (repo )?line\b|\bthat line\b|\bthe line of (the|its|this|one) repo\b",
                        r"\bonly\b|\bno other\b|\bnothing else\b|\bevery other line\b",
                        text=self.tick)


class TestThePullRequestIsStillOpen(TickCase):
    """Scenario: The pull request is still open. The agent ticks nothing and says that the pull
    request is not merged."""

    def test_a_state_other_than_merged_ticks_nothing(self):
        # Fails when: no sentence of Tick and close says that an open pull request, or a state
        # other than `MERGED`, ticks nothing.
        self.assertRule(r"\bopen\b|\bnot `?MERGED`?|\bother state\b|\bany other\b",
                        r"\btick(s)? nothing\b|\bno tick\b|\bdo(es)? not tick\b|\bnever tick",
                        text=self.tick)

    def test_the_agent_says_that_the_pull_request_is_not_merged(self):
        # Fails when: no sentence of Tick and close says that the agent tells the owner that the
        # pull request is not merged.
        self.assertRule(r"\b(say|tell|report)", r"\bnot merged\b", text=self.tick)


class TestTheLastLine(TickCase):
    """Scenario: The last line. When the agent ticks the last unticked line of an item, it closes
    the issue, with `gh issue close <item>`."""

    def test_tick_and_close_gives_gh_issue_close(self):
        # Fails when: the section Tick and close does not give `gh issue close <item>`.
        self.assertIn(CLOSE_ITEM, self.tick)

    def test_the_last_tick_closes_the_item(self):
        # Fails when: no sentence of Tick and close says that the tick of the last line closes the
        # item or the issue.
        self.assertRule(r"\blast\b", r"\btick|\bunticked\b", r"\bclose", r"\bitem\b|\bissue\b",
                        text=self.tick)

    def test_the_close_stands_after_the_edit(self):
        # Fails when: in Tick and close, `gh issue close` does not stand after `gh issue edit`.
        edit = self.tick.find("gh issue edit")
        close = self.tick.find("gh issue close")
        self.assertNotEqual(edit, -1, "Tick and close gives no `gh issue edit`")
        self.assertNotEqual(close, -1, "Tick and close gives no `gh issue close`")
        self.assertLess(edit, close)


class TestNoAsk(TickCase):
    """Scenario: No ask. When a pull request of a line merges and the owner asks nothing, no agent
    ticks the line. Requirement: the agent ticks a line only when the owner asks, and the owner
    may tick a line and close the item by hand."""

    def test_the_agent_ticks_only_when_the_owner_asks(self):
        # Fails when: no sentence of Tick and close says that the agent ticks only on the owner's
        # ask or yes.
        self.assertRule(r"\btick", r"\bowner\b", r"\bask|\byes\b", r"\bonly\b|\bnever\b|\bno\b",
                        text=self.tick)

    def test_a_merge_with_no_ask_ticks_nothing(self):
        # Fails when: no sentence of Tick and close says that a merge with no ask of the owner
        # ticks nothing.
        self.assertRule(r"\bmerg", r"\btick", NEG,
                        r"\basks? nothing\b|\bno ask\b|\bwithout (an |the owner's )?ask"
                        r"|\bnot ask|\bunasked\b|\bon its own\b|\bby itself\b",
                        text=self.tick)

    def test_the_owner_may_tick_and_close_by_hand(self):
        # Fails when: no sentence of Tick and close says that the owner may tick a line and close
        # the item by hand.
        self.assertRule(r"\bowner\b", r"\bby hand\b", r"\btick", r"\bclose", text=self.tick)


# ---------------------------------------------------------------------------
# Slice S6: tracking-item, The tracking skill lists and reads the open items, and A pick of an
# item starts its next step
# ---------------------------------------------------------------------------

SKILL_REL = "skills/tracking/SKILL.md"
LIST_ITEMS = ("gh issue list --repo <place> --state open --search "
              "'\"Repos, in merge order\" in:body' --json number,title,url,body")
# `/idea-to-code:idea`, and not a longer name that starts with it.
IDEA_COMMAND = r"/idea-to-code:idea\b(?!-)"
BUILD_COMMAND = "/idea-to-code:build <change>"
NOT_TICKED = r"\bnot ticked\b|\bunticked\b|`- \[ \]`"
REPO_OF_LINE = r"\brepo of (the|that|its) line\b|\bthat repo\b|\bits repo\b"
HOOKS = REPO_ROOT / "hooks"
HOOKS_JSON = REPO_ROOT / ".claude-plugin" / "hooks.json"
WORKER = SKILLS / "worker" / "SKILL.md"


class SkillCase(unittest.TestCase):
    def setUp(self):
        self.skill = read_or_empty(SKILL_MD)
        self.find = section(self.skill, "Find the open items")
        self.read = section(self.skill, "Read each item")
        self.in_repo = section(self.skill, "In a repo")
        self.pick = section(self.skill, "The pick")

    def assertRule(self, *patterns, text=None, where=SKILL_REL):
        text = self.skill if text is None else text
        self.assertTrue(matching(text, *patterns),
                        "no sentence of %s holds all of %s" % (where, patterns))


class TestTheListInAWorkspace(SkillCase):
    """Scenario: The list in a workspace. The skill lists the open issues of the place of
    `workspace.tracker` whose body holds `## Repos, in merge order`, each with its title, its
    link and its count of ticked lines. Interface sheet: Find the open items and Read each
    item."""

    def test_the_find_the_open_items_section_exists(self):
        # Fails when: SKILL.md has no section `Find the open items`.
        self.assertTrue(self.find.strip(), "%s has no section `Find the open items`" % SKILL_REL)

    def test_find_the_open_items_gives_gh_issue_list_with_the_search_of_the_heading(self):
        # Fails when: the section Find the open items does not give the command
        # `gh issue list --repo <place> --state open --search '"Repos, in merge order" in:body'
        # --json number,title,url,body` of the interface sheet.
        self.assertIn(LIST_ITEMS, self.find)

    def test_the_tracker_of_a_workspace_is_workspace_tracker(self):
        # Fails when: no sentence of Find the open items names `workspace.tracker` as the tracker
        # in a workspace.
        self.assertRule(r"`workspace\.tracker`", r"\b(in|of) a workspace\b|\ba workspace\b",
                        text=self.find)

    def test_the_read_each_item_section_exists(self):
        # Fails when: SKILL.md has no section `Read each item`.
        self.assertTrue(self.read.strip(), "%s has no section `Read each item`" % SKILL_REL)

    def test_each_item_shows_its_title_its_link_and_its_count_of_ticked_lines(self):
        # Requirement: for each issue, its title, its link and its count of ticked lines.
        # Fails when: no sentence of SKILL.md names the title, the link and the count of ticked
        # lines of an item.
        self.assertRule(r"\btitle\b", r"\blink\b|\burl\b",
                        r"\bcount\b|\bnumber of\b|\bhow many\b", r"\bticked\b")

    def test_the_count_reads_as_n_of_m_repos_merged(self):
        # Interface sheet: the count of ticked lines, such as `2 of 5 repos merged`.
        # Fails when: Read each item gives no count of the form `<n> of <m> repos merged`.
        self.assertRegex(self.read, r"(\d+|<\w+>) of (\d+|<\w+>) repos merged")


class TestTheListInARepo(SkillCase):
    """Scenario: The list in a repo. In a repo whose file holds `repo.tracker`, the skill lists
    only the open items that hold a line of that repo. Interface sheet, In a repo: only the items
    with a line whose repo is the folder name of the repo's main checkout."""

    def test_the_tracker_of_a_repo_is_repo_tracker(self):
        # Fails when: no sentence of Find the open items names `repo.tracker` as the tracker in a
        # repo.
        self.assertRule(r"`repo\.tracker`", r"\b(in|of) a repo\b|\ba repo\b", text=self.find)

    def test_the_in_a_repo_section_exists(self):
        # Fails when: SKILL.md has no section `In a repo`.
        self.assertTrue(self.in_repo.strip(), "%s has no section `In a repo`" % SKILL_REL)

    def test_in_a_repo_only_the_items_with_a_line_of_that_repo(self):
        # Fails when: no sentence of In a repo says that only the items with a line of the repo
        # are listed.
        self.assertRule(r"\bonly\b", r"\bitems?\b", r"\bline\b", r"\brepo\b", text=self.in_repo)

    def test_the_repo_of_a_line_is_the_folder_name_of_the_main_checkout(self):
        # Fails when: no sentence of In a repo names the folder name of the main checkout as the
        # repo that a line must name.
        self.assertRule(r"\bfolder name\b|\bname of the folder\b", r"\bmain checkout\b",
                        text=self.in_repo)


class TestAMergedLineThatIsNotTicked(SkillCase):
    """Scenario: A merged line that is not ticked. The skill shows that line as merged, and ticks
    it only on the owner's yes. Interface sheet: `gh pr view <link> --json state` for each linked
    pull request (Read each item); the line is offered for a tick first, by Tick and close of
    ITEM.md (The pick)."""

    def test_read_each_item_gives_gh_pr_view_for_each_linked_pull_request(self):
        # Fails when: the section Read each item does not give `gh pr view <link> --json state`.
        self.assertIn(PR_STATE, self.read)

    def test_a_merged_line_that_is_not_ticked_is_shown_as_merged(self):
        # Fails when: no sentence of Read each item says that a line whose pull request is
        # `MERGED` and that is not ticked is shown as merged.
        self.assertRule(r"`MERGED`", NOT_TICKED, r"\bshow|\bmark|\blist", r"\bas merged\b",
                        text=self.read)

    def test_the_pick_offers_the_merged_line_for_a_tick_first(self):
        # Fails when: no sentence of The pick says that a merged line that is not ticked is
        # offered for a tick first.
        self.assertRule(r"\bmerged\b", NOT_TICKED, r"\boffer|\bask", r"\btick\b",
                        r"\bfirst\b|\bbefore\b", text=self.pick)

    def test_the_tick_goes_by_tick_and_close_of_item_md(self):
        # Fails when: no sentence of The pick names Tick and close of `ITEM.md`.
        self.assertRule(r"\bTick and close\b", r"ITEM\.md", text=self.pick)

    def test_the_skill_ticks_only_on_the_owner_yes(self):
        # Fails when: no sentence of SKILL.md says that the line is ticked only on the owner's
        # yes.
        self.assertRule(r"\btick", r"\bowner\b", r"\byes\b", r"\bonly\b|\bnever\b|\bno\b")


class TestNoTracker(SkillCase):
    """Scenario: No tracker. In a folder whose file names no tracker, the skill says that no
    tracker is named, and lists nothing."""

    def test_with_no_tracker_the_skill_says_so_and_lists_nothing(self):
        # Fails when: no sentence of Find the open items says that with no tracker the skill
        # says so and lists nothing.
        self.assertRule(r"\bno tracker\b|\bnames no tracker\b|\bno `?(workspace|repo)\.tracker`?",
                        r"\bsays?\b|\btells?\b|\breports?\b",
                        r"\blists? nothing\b|\bnothing (is )?listed\b|\blists? no (items?|issues?)\b"
                        r"|\bno list\b",
                        text=self.find)


class TestASessionStarts(SkillCase):
    """Scenario: A session starts. In a workspace whose file names a tracker, no hook and no step
    of the start lists the tracking items. The hooks of the plugin and the First act of the worker
    skill name no `gh issue list` and no tracking item, and SKILL.md says that it runs only when
    the user invokes it or asks, never at the start of a session."""

    def hook_texts(self):
        paths = sorted(p for p in HOOKS.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
        paths.append(HOOKS_JSON)
        return [(p, read_or_empty(p)) for p in paths]

    def test_guard_no_hook_of_the_plugin_lists_the_items(self):
        # Fails when: no hook text is read, or a file of hooks/ or .claude-plugin/hooks.json names
        # `gh issue list`, the heading `Repos, in merge order`, the tracking skill or a tracking
        # item.
        texts = self.hook_texts()
        self.assertTrue(any(t for _, t in texts), "no hook text was read")
        for path, text in texts:
            for pattern in (r"gh issue list", r"Repos, in merge order", r"idea-to-code:tracking",
                            r"(?i)tracking item"):
                with self.subTest(path=str(path.relative_to(REPO_ROOT)), pattern=pattern):
                    self.assertNotRegex(text, pattern)

    def test_guard_the_first_act_of_a_worker_lists_no_items(self):
        # Fails when: the section First act of the worker skill is missing, or names
        # `gh issue list`, the tracking skill or a tracking item.
        first = section(read_or_empty(WORKER), "First act")
        self.assertTrue(first.strip(), "skills/worker/SKILL.md has no section `First act`")
        for pattern in (r"gh issue list", r"idea-to-code:tracking", r"(?i)tracking item"):
            with self.subTest(pattern=pattern):
                self.assertNotRegex(first, pattern)

    def test_the_skill_runs_only_when_the_user_invokes_it_or_asks(self):
        # Fails when: no sentence of SKILL.md says that the skill runs only when the user invokes
        # it or asks.
        self.assertRule(r"\bonly\b", r"\buser\b|\bowner\b",
                        r"\binvoke|\basks? for (it|the list|the items|the open items)\b")

    def test_no_session_lists_the_items_at_its_start(self):
        # Fails when: no sentence of SKILL.md says that no session lists the items at its start.
        self.assertRule(NEG, r"\blist",
                        r"\bstart of (a|the|its|each) session\b|\bsession starts?\b"
                        r"|\bsession start\b|\bsessions? at (its|their) start\b")


class TestALineWithNoChange(SkillCase):
    """Scenario: A line with no change. The pick takes the first line in merge order whose pull
    request is not merged; when it names no change, the skill starts `/idea-to-code:idea` in the
    repo of that line, with the line as the idea and its `Part of` line."""

    def test_the_pick_section_exists(self):
        # Fails when: SKILL.md has no section `The pick`.
        self.assertTrue(self.pick.strip(), "%s has no section `The pick`" % SKILL_REL)

    def test_the_pick_takes_the_first_line_in_merge_order_that_is_not_merged(self):
        # Fails when: no sentence of The pick names the first line in merge order whose pull
        # request is not merged.
        self.assertRule(r"\bfirst\b", r"\bline\b", r"\bmerge order\b",
                        r"\bnot merged\b|\bunmerged\b|\bnot `MERGED`", text=self.pick)

    def test_a_line_with_no_change_starts_the_idea_phase_in_the_repo_of_the_line(self):
        # Fails when: no sentence of The pick says that a line with no change starts
        # `/idea-to-code:idea` in the repo of that line.
        self.assertRule(IDEA_COMMAND, r"\bno change\b|\bnames no change\b|\bwithout a change\b",
                        REPO_OF_LINE, text=self.pick)

    def test_the_idea_takes_the_line_as_the_idea_and_its_part_of_line(self):
        # Fails when: no sentence of The pick says that `/idea-to-code:idea` takes the line as the
        # idea, with its `Part of` line.
        self.assertRule(IDEA_COMMAND, r"\bas the idea\b", PART_OF, text=self.pick)

    def test_the_tick_offer_stands_before_the_next_step(self):
        # Interface sheet: a merged line that is not ticked is offered for a tick first, then the
        # next step.
        # Fails when: in The pick, `Tick and close` does not stand before `/idea-to-code:idea`.
        tick = self.pick.find("Tick and close")
        idea = self.pick.find("/idea-to-code:idea")
        self.assertNotEqual(tick, -1, "The pick names no `Tick and close`")
        self.assertNotEqual(idea, -1, "The pick names no `/idea-to-code:idea`")
        self.assertLess(tick, idea)


class TestAParkedChange(SkillCase):
    """Scenario: A parked change. When the first line that is not merged names a change with an
    open draft pull request, the skill starts `/idea-to-code:build <change>` in the repo of that
    line."""

    def test_the_pick_gives_the_build_of_the_change(self):
        # Fails when: the section The pick does not give `/idea-to-code:build <change>`.
        self.assertIn(BUILD_COMMAND, self.pick)

    def test_a_line_with_a_change_and_an_open_draft_starts_its_build_in_that_repo(self):
        # Fails when: no sentence of The pick says that a line whose change has an open draft
        # pull request starts `/idea-to-code:build` in the repo of that line.
        self.assertRule(r"/idea-to-code:build\b", r"\bdraft\b", r"\bopen\b", REPO_OF_LINE,
                        text=self.pick)


if __name__ == "__main__":
    unittest.main()

"""Tests of the debt tool, slice S4 of debt-skill: the proposals of the picked entries.

Seam (design.md, seam map, row The host calls of the debt tool): the command line of
`skills/slice-build/debt.py`, run as a command inside a temporary git repo, with the home folder
(the environment variable `HOME`) set to a temporary folder, as maintainer/test_debt_log.py runs
it, and with a stand-in `gh` first on the PATH of the tool's process. Git and the file system are
real. The temporary repo is RepoCase of maintainer/test_debt.py, with the helpers of DebtCase of
maintainer/test_debt_log.py, of PickCase of maintainer/test_debt_pick.py and of IssueCase of
maintainer/test_debt_issue.py.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The host calls of the debt tool:

- `picked` prints one line per picked entry, `<id>  <branch>  <state>  <proposal>  <link or ->`,
  and writes nothing. For each branch it runs `gh pr list --head <branch> --state all --json
  number,state,url` with a list of arguments and no shell.
- The state is `merged` when a pull request of the branch merged, else `open` when one is open,
  else `closed` when one is closed, else `none`.
- The proposal is `fixed` for `merged`, `keep` for `open`, `release` for `closed`, and for `none`
  it is `release` when the repo holds neither `refs/heads/<branch>` nor
  `refs/remotes/<remote>/<branch>` of any remote, else `keep`. These tests make the
  remote-tracking branches of `origin`; maintainer/test_debt_picked_remotes.py tests another
  remote.
- Exit codes: 0 done; 1 `gh` is missing or exits other than 0, with one line on stderr that starts
  with `debt:`, and nothing written.

The contract that these tests read beyond the interface sheet (the code writer follows it), on
top of the contracts of maintainer/test_debt_log.py, maintainer/test_debt_pick.py and
maintainer/test_debt_issue.py:

- The stand-in `gh` is the file `bin/gh` of the temporary folder, first on the PATH. It records
  the words of each call, and answers `pr list` as the real `gh` answers it, from a list of pull
  requests that the test sets, newest first:
  - `--head <branch>` (also `--head=<branch>` or `-H <branch>`) keeps the pull requests whose
    head is that branch, by its whole name; with no `--head`, it keeps the pull requests of every
    branch.
  - `--state <open|closed|merged|all>` (also `--state=<state>` or `-s <state>`) keeps the pull
    requests of that state, `closed` taking the closed and the merged ones; with no `--state`, it
    keeps the open ones, as `gh` does. Another state fails, with exit 1.
  - `--json <fields>` prints a JSON array, one object per pull request with the named fields
    only, and `[]` when no pull request is kept. The state of a pull request is in capitals,
    `OPEN`, `CLOSED` or `MERGED`, as the host gives it (evidence/01-debt-log-survey/survey.md
    records `MERGED`). With no `--json`, it prints a table of tab-separated cells, as `gh` prints
    to a pipe.
  - A call that is not `pr list` fails, with exit 1.
  - A failure that the test sets, for one branch or for every call, prints a line of the stand-in
    on stderr, nothing on stdout, and exits with the code that the test set.
- A line of `picked` splits at white space into five words: the id, the branch, the state, the
  proposal and the link. The link of a line whose state comes from a pull request is the url of
  that pull request; with the state `none`, it is `-`. Every line that is not blank is the line of
  one picked entry, and the tests read the lines in any order, by their id.
- "Writes nothing" is said of the two files of the log, each with the same bytes after the call
  as before, and of the working tree of the repo, which `git status` shows clean.
- A `gh` that fails: the tool's stderr holds one line, its own, that starts with `debt:`, though
  the stand-in prints a line of its own on stderr. A missing `gh` is a PATH that names a folder
  that holds `git` and no `gh`.

No test calls the real host: the stand-in is first on the PATH, the environment of the tool holds
no token of GitHub and points `GH_CONFIG_DIR` at an empty folder of the temporary folder, the
temporary repo has no remote, and the test of a missing `gh` gives the tool a PATH with no `gh` in
it. Each branch and ref that a test needs is made in the temporary repo.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import shlex
import shutil
import subprocess
import sys
import unittest

from maintainer.test_debt import DEBT
from maintainer.test_debt_issue import FAILED, GH, IssueCase
from maintainer.test_debt_log import A, B, C, D, E, F, G
from maintainer.test_debt_pick import BRANCH, OTHER_BRANCH

# The branches of the picked entries of the Done when test, beside BRANCH and OTHER_BRANCH.
CLOSED_BRANCH = "debt-guide-flags"
NONE_BRANCH = "debt-store-errors"
KEPT_BRANCH = "debt-test-inputs"
OLD_BRANCH = "debt-old-work"

# A branch whose name starts with the name of BRANCH, and is another branch.
LONGER_BRANCH = BRANCH + "-old"

# A branch that git takes and that a shell would run: backticks, `$(...)` and `; `, with
# `${IFS}` in the place of a space. Each command touches a marker file in the home folder of the
# tool's process.
SHELL_BRANCH = ("debt-`touch${IFS}$HOME/tick`-$(touch${IFS}$HOME/dollar);"
                "touch${IFS}$HOME/semi")
MARKERS = ("tick", "dollar", "semi")

PULL_URL = "https://github.com/owner/repo/pull/%d"

# The stand-in `gh` of these tests: the words of the call go, unchanged, to this script, which
# answers `pr list` as `gh` does, from the pull requests of the answer file.
PULLS = r'''
import json, os, sys

answer_path, record_path = sys.argv[1], sys.argv[2]
words = sys.argv[3:]
with open(record_path, "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"words": words, "cwd": os.getcwd()}) + "\n")
with open(answer_path, encoding="utf-8") as handle:
    answer = json.load(handle)


def option(long, short):
    for number, word in enumerate(words):
        if word in (long, short) and number + 1 < len(words):
            return words[number + 1]
        if word.startswith(long + "="):
            return word[len(long) + 1:]
    return None


if words[:2] != ["pr", "list"]:
    sys.stderr.write("unknown command %r of the stand-in gh\n" % " ".join(words[:2]))
    sys.exit(1)
head = option("--head", "-H")
fail = answer["fail"].get(head) if head is not None else None
fail = fail or answer["fail"].get("*")
if fail:
    sys.stderr.write(fail["stderr"])
    sys.exit(fail["code"])
state = option("--state", "-s") or "open"
kept = {"open": ["OPEN"], "closed": ["CLOSED", "MERGED"], "merged": ["MERGED"],
        "all": ["OPEN", "CLOSED", "MERGED"]}.get(state)
if kept is None:
    sys.stderr.write("invalid argument %r for the flag --state\n" % state)
    sys.exit(1)
pulls = [pull for pull in answer["pulls"]
         if (head is None or pull["headRefName"] == head) and pull["state"] in kept]
fields = option("--json", None)
if fields is None:
    for pull in pulls:
        sys.stdout.write("%d\t%s\t%s\t%s\n" % (pull["number"], pull["title"],
                                               pull["headRefName"], pull["state"]))
    sys.exit(0)
names = [name for name in fields.split(",") if name]
sys.stdout.write(json.dumps([{name: pull.get(name) for name in names} for pull in pulls]) + "\n")
'''


def pull(branch, state, number):
    """A pull request as the host knows it: its head branch and its state in capitals."""
    return {"number": number, "state": state, "url": PULL_URL % number, "headRefName": branch,
            "title": "Work on %s" % branch,
            "mergedAt": "2026-12-14T20:20:19Z" if state == "MERGED" else None}


class PickedCase(IssueCase):
    """IssueCase whose stand-in `gh` answers `pr list` from the pull requests that a test sets,
    with the command `picked` and the branches of the temporary repo."""

    def setUp(self):
        super().setUp()
        script = self.tmp / "gh_pulls.py"
        script.write_text(PULLS, encoding="utf-8")
        (self.bin() / "gh").write_text(GH.format(python=shlex.quote(sys.executable),
                                                 script=shlex.quote(str(script)),
                                                 answer=shlex.quote(str(self.pulls_path())),
                                                 record=shlex.quote(str(self.record_path()))),
                                       encoding="utf-8")
        self.host()

    def pulls_path(self):
        return self.tmp / "gh-pulls.json"

    def host(self, *pulls, fail=None):
        """Set the pull requests that the stand-in knows, newest first, and its failures: a
        mapping of a branch, or of `*` for every call, to the exit code and the line on stderr."""
        self.pulls_path().write_text(json.dumps({"pulls": list(pulls), "fail": fail or {}}),
                                     encoding="utf-8")

    def failing(self, code=1, branch="*"):
        """A failure of the stand-in for the branch, or for every call."""
        return {branch: {"code": code, "stderr": FAILED}}

    def local_branch(self, name):
        self.git("branch", name)

    def remote_branch(self, name):
        """The remote-tracking branch `origin/<name>`, as a fetch leaves it."""
        self.git("update-ref", "refs/remotes/origin/" + name, "HEAD")

    def lookup(self):
        """`picked`, as a command."""
        return self.debt("picked")

    def lookup_without_gh(self):
        """`picked`, with a PATH that names one folder, which holds `git` and no `gh`."""
        folder = self.tmp / "no-gh"
        folder.mkdir()
        git = folder / "git"
        git.write_text("#!/bin/sh\nexec %s \"$@\"\n" % shlex.quote(shutil.which("git")),
                       encoding="utf-8")
        git.chmod(0o755)
        env = self.env()
        env["PATH"] = str(folder)
        return subprocess.run([sys.executable, str(DEBT), "picked"], cwd=self.repo, env=env,
                              capture_output=True, text=True, timeout=120)

    def lines(self):
        """The words of each line of `picked`, which must be done, by the id of the line; and the
        call."""
        done = self.lookup()
        self.assertDone(done)
        found = {}
        for line in done.stdout.splitlines():
            if not line.strip():
                continue
            words = line.split()
            self.assertRegex(words[0], r"^D\d+$", "a line of picked starts with no id: %r\n%s"
                             % (line, self.where(done)))
            self.assertNotIn(words[0], found, "picked prints two lines of %s\n%s"
                             % (words[0], self.where(done)))
            found[words[0]] = words
        return found, done

    def proposal(self, entry_id):
        """The id, the branch, the state and the proposal of the line of one entry; and the call."""
        found, done = self.lines()
        self.assertIn(entry_id, found, "picked prints no line of %s\n%s"
                      % (entry_id, self.where(done)))
        return tuple(found[entry_id][:4]), done

    def pr_list_calls(self):
        return [call for call in self.calls() if call["words"][:2] == ["pr", "list"]]


class OnePickedEntry(PickedCase):
    """The log holds `D1` picked on BRANCH and `D2` open."""

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)
        self.picked("D1")


# ---------------------------------------------------------------------------
# debt-log: The debt tool proposes from the state of each picked branch
# ---------------------------------------------------------------------------


class AMergedPullRequest(OnePickedEntry):

    def test_a_merged_pull_request_gives_the_state_merged_and_the_proposal_fixed(self):
        # Scenario: A merged pull request
        # Fails when: the line of `D1`, whose branch has a merged pull request, holds another state than `merged` or another proposal than `fixed`, or another id or branch than its own
        self.local_branch(BRANCH)
        self.host(pull(BRANCH, "MERGED", 68))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "merged", "fixed"), self.where(done))

    def test_a_merged_pull_request_beside_a_newer_closed_one_gives_merged(self):
        # Scenario: A merged pull request
        # Fails when: the state comes from the first pull request that `gh` lists, so a closed pull request listed before the merged one gives `closed` and `release`
        self.host(pull(BRANCH, "CLOSED", 70), pull(BRANCH, "MERGED", 68))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "merged", "fixed"), self.where(done))

    def test_a_merged_pull_request_beside_a_newer_open_one_gives_merged(self):
        # Scenario: A merged pull request
        # Fails when: an open pull request of the branch outranks a merged one, so the line holds `open` and `keep`
        self.host(pull(BRANCH, "OPEN", 72), pull(BRANCH, "MERGED", 68))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "merged", "fixed"), self.where(done))

    def test_a_merged_pull_request_whose_branch_the_repo_no_longer_holds_gives_fixed(self):
        # Scenario: A merged pull request
        # Fails when: the tool proposes `release` for a merged pull request because the repo holds no local and no remote-tracking branch of its name, as the clean-up after a merge leaves it, so the branch lookup decides a state other than `none`
        self.host(pull(BRANCH, "MERGED", 68))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "merged", "fixed"), self.where(done))

    def test_the_line_ends_with_the_link_of_the_merged_pull_request(self):
        # Scenario: A merged pull request
        # Fails when: the line of `D1` is not five words, or its last word is not the url of the merged pull request, as when it is the url of the newer closed pull request of the branch, or `-`
        self.host(pull(BRANCH, "CLOSED", 70), pull(BRANCH, "MERGED", 68))
        found, done = self.lines()
        self.assertEqual(found.get("D1"), ["D1", BRANCH, "merged", "fixed", PULL_URL % 68],
                         self.where(done))

    def test_picked_writes_nothing_and_leaves_the_entry_picked(self):
        # Scenario: A merged pull request
        # Fails when: `picked` closes the entry of a merged pull request itself, or writes either file of the log or a file of the repo, instead of only printing its proposal
        self.local_branch(BRANCH)
        self.host(pull(BRANCH, "MERGED", 68))
        before = self.files()
        _, done = self.lines()
        self.assertEqual(self.files(), before, "a file of the log is not as it was\n"
                         + self.where(done))
        self.assertEqual(self.status(), [], self.where(done))

    def test_a_branch_that_a_shell_would_run_reaches_gh_as_one_word_and_runs_nothing(self):
        # Scenario: A merged pull request
        # Fails when: the tool passes the branch to `gh` or to git through a shell, so a shell runs a command of its backticks, its `$(...)` or its `;`, or splits or changes the branch, so the stand-in finds no pull request of it
        self.add(C)
        self.picked("D3", branch=SHELL_BRANCH)
        self.host(pull(SHELL_BRANCH, "MERGED", 68))
        got, done = self.proposal("D3")
        ran = [name for name in MARKERS if (self.home / name).exists()]
        self.assertEqual(ran, [], "a shell ran a command of the branch\n" + self.where(done))
        self.assertEqual(got, ("D3", SHELL_BRANCH, "merged", "fixed"), self.where(done))


# ---------------------------------------------------------------------------
# debt-log: Each state of a picked branch maps to one proposal
# ---------------------------------------------------------------------------


class AnOpenPullRequest(OnePickedEntry):

    def test_an_open_pull_request_gives_the_state_open_and_the_proposal_keep(self):
        # Scenario: An open pull request
        # Fails when: the line of `D1`, whose branch has an open pull request, holds another state than `open` or another proposal than `keep`
        self.local_branch(BRANCH)
        self.host(pull(BRANCH, "OPEN", 72))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "open", "keep"), self.where(done))

    def test_an_open_pull_request_of_a_branch_that_the_repo_does_not_hold_gives_keep(self):
        # Scenario: An open pull request
        # Fails when: the tool proposes `release` for an open pull request because the repo holds no local and no remote-tracking branch of its name, as in a clone that never fetched it, so the branch lookup decides a state other than `none`
        self.host(pull(BRANCH, "OPEN", 72))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "open", "keep"), self.where(done))

    def test_an_open_pull_request_beside_a_newer_closed_one_gives_open(self):
        # Scenario: An open pull request
        # Fails when: a closed pull request of the branch outranks an open one, or the state comes from the first pull request that `gh` lists, so the line holds `closed` and `release`
        self.host(pull(BRANCH, "CLOSED", 73), pull(BRANCH, "OPEN", 72))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "open", "keep"), self.where(done))


class APullRequestClosedUnmerged(OnePickedEntry):

    def test_only_a_closed_pull_request_gives_the_state_closed_and_the_proposal_release(self):
        # Scenario: A pull request closed unmerged
        # Fails when: the line of `D1`, whose branch has only a pull request that closed unmerged, holds another state than `closed` or another proposal than `release`, as when a closed pull request is taken for a merged one
        self.host(pull(BRANCH, "CLOSED", 70))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "closed", "release"), self.where(done))

    def test_a_closed_pull_request_of_a_branch_that_the_repo_holds_gives_release(self):
        # Scenario: A pull request closed unmerged
        # Fails when: the tool proposes `keep` for a pull request closed unmerged because the repo still holds its local and its remote-tracking branch, so the branch lookup decides a state other than `none`
        self.local_branch(BRANCH)
        self.remote_branch(BRANCH)
        self.host(pull(BRANCH, "CLOSED", 70))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "closed", "release"), self.where(done))


class NoPullRequestAndNoBranch(OnePickedEntry):

    def test_no_pull_request_and_no_branch_gives_the_state_none_and_the_proposal_release(self):
        # Scenario: No pull request and no branch
        # Fails when: the line of `D1`, whose branch has no pull request and no ref in the repo, holds another state than `none` or another proposal than `release`
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))

    def test_a_pull_request_of_another_branch_is_not_taken(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes a pull request of another branch for a pull request of the picked branch, as when it asks `gh` with no `--head`, or matches the head by the start of its name, so the line holds `merged` or `open`
        self.host(pull(LONGER_BRANCH, "OPEN", 75), pull(OTHER_BRANCH, "MERGED", 68))
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))

    def test_a_tag_of_the_name_of_the_branch_is_no_branch(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes the tag `<branch>` for a branch, as a lookup of the name with `git rev-parse` does, so the proposal is `keep`
        self.git("tag", BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))

    def test_a_branch_whose_name_starts_with_the_name_of_the_picked_branch_is_no_branch(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes a local or a remote-tracking branch `<branch>-old`, whose name only starts with the picked branch, for that branch, as a lookup by a pattern does, so the proposal is `keep`
        self.local_branch(LONGER_BRANCH)
        self.remote_branch(LONGER_BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))

    def test_a_remote_tracking_branch_alone_gives_keep(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool looks only at the local branches, so a branch that stands only as the remote-tracking branch `origin/<branch>`, as a fetch leaves the branch of another clone, is taken as no branch and the proposal is `release`
        self.remote_branch(BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "keep"), self.where(done))

    def test_the_line_of_a_branch_with_no_pull_request_ends_with_a_dash(self):
        # Scenario: No pull request and no branch
        # Fails when: the line of an entry whose branch has no pull request is not five words, or its last word, the place of the link, is not `-`
        found, done = self.lines()
        self.assertEqual(found.get("D1"), ["D1", BRANCH, "none", "release", "-"],
                         self.where(done))


class NoPullRequestAndALocalBranch(OnePickedEntry):

    def test_no_pull_request_and_a_local_branch_gives_the_state_none_and_the_proposal_keep(self):
        # Scenario: No pull request and a local branch
        # Fails when: the line of `D1`, whose branch has no pull request and stands as a local branch of the repo, holds another state than `none` or another proposal than `keep`
        self.local_branch(BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "keep"), self.where(done))

    def test_a_local_branch_in_the_packed_refs_gives_keep(self):
        # Scenario: No pull request and a local branch
        # Fails when: the tool looks for the branch as a file under `.git/refs/heads/`, so a branch that git keeps in `packed-refs`, as after `git gc`, is taken as no branch and the proposal is `release`
        self.local_branch(BRANCH)
        self.git("pack-refs", "--all")
        self.assertFalse((self.repo / ".git" / "refs" / "heads" / BRANCH).exists(),
                         "pack-refs left the branch as a file")
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "keep"), self.where(done))


# ---------------------------------------------------------------------------
# debt-log: The debt tool proposes from the state of each picked branch (the host fails)
# ---------------------------------------------------------------------------


class TheHostFailsOnALookup(PickedCase):
    """The log holds `D1` picked on BRANCH, `D2` picked on OTHER_BRANCH and `D3` open."""

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)
        self.picked("D1")
        self.picked("D2", branch=OTHER_BRANCH)

    def test_gh_that_exits_1_on_pr_list_makes_the_tool_exit_1_with_one_line(self):
        # Scenario: The host fails on a lookup
        # Fails when: the tool exits other than 1 when `gh pr list` exits 1, prints other than one line on stderr that starts with `debt:` (passing on the line of `gh` too), or changes either file of the log
        self.host(fail=self.failing())
        before = self.files()
        done = self.lookup()
        self.assertRefused(done, before, code=1)
        self.assertTrue(self.pr_list_calls(), "gh pr list was not called\n" + self.where(done))

    def test_a_lookup_that_fails_for_one_branch_of_two_makes_the_tool_exit_1(self):
        # Scenario: The host fails on a lookup
        # Fails when: the tool skips a branch whose lookup failed and exits 0 with the line of the other, or takes the failed lookup as no pull request, so the line holds `none`
        self.host(pull(BRANCH, "MERGED", 68), fail=self.failing(branch=OTHER_BRANCH))
        before = self.files()
        done = self.lookup()
        self.assertRefused(done, before, code=1)

    def test_gh_that_exits_2_or_4_makes_the_tool_exit_1(self):
        # Scenario: The host fails on a lookup
        # Fails when: the tool passes on the exit code of a `gh pr list` that exits 2 or 4 instead of exiting 1, or takes a code other than 0 and 1 as done
        for code in (2, 4):
            with self.subTest(code=code):
                self.host(fail=self.failing(code=code))
                before = self.files()
                self.assertRefused(self.lookup(), before, code=1)

    def test_a_missing_gh_makes_the_tool_exit_1_with_one_line(self):
        # Scenario: The host fails on a lookup
        # Fails when: the tool exits other than 1 when no `gh` stands on the PATH, lets the error of the missing program escape as a traceback, or changes either file of the log
        before = self.files()
        done = self.lookup_without_gh()
        self.assertRefused(done, before, code=1)


# ---------------------------------------------------------------------------
# Done when of S4: a line per picked entry with the state of its branch and its proposal
# ---------------------------------------------------------------------------


class TheLinesOfThePickedEntries(PickedCase):
    """The log holds `D1` and `D2` picked on BRANCH (merged), `D3` on OTHER_BRANCH (open), `D4`
    on CLOSED_BRANCH (closed), `D5` on NONE_BRANCH (no pull request, no ref), `D6` open, `D7` on
    KEPT_BRANCH (no pull request, a local branch); the archive holds `D8`, closed after its pick
    on OLD_BRANCH, whose pull request merged."""

    def setUp(self):
        super().setUp()
        old = dict(A, text="The upload kept a name it had refused.", where="src/upload.py:3")
        for entry in (A, B, C, D, E, F, G, old):
            self.add(entry)
        self.picked("D1", "D2")
        self.picked("D3", branch=OTHER_BRANCH)
        self.picked("D4", branch=CLOSED_BRANCH)
        self.picked("D5", branch=NONE_BRANCH)
        self.picked("D7", branch=KEPT_BRANCH)
        self.picked("D8", branch=OLD_BRANCH)
        self.closed("D8")
        self.local_branch(KEPT_BRANCH)
        self.host(pull(CLOSED_BRANCH, "CLOSED", 74), pull(OTHER_BRANCH, "OPEN", 72),
                  pull(OLD_BRANCH, "MERGED", 69), pull(BRANCH, "MERGED", 68))

    def test_picked_prints_one_line_per_picked_entry_with_its_branch_state_and_proposal(self):
        # Scenario: Done when of S4
        # Fails when: `picked` leaves out a picked entry, prints a line for the open entry `D6` or the closed entry `D8`, prints one line for the two entries of one branch, or gives an entry the state or the proposal of another branch
        found, done = self.lines()
        self.assertEqual({entry_id: tuple(words[:4]) for entry_id, words in found.items()},
                         {"D1": ("D1", BRANCH, "merged", "fixed"),
                          "D2": ("D2", BRANCH, "merged", "fixed"),
                          "D3": ("D3", OTHER_BRANCH, "open", "keep"),
                          "D4": ("D4", CLOSED_BRANCH, "closed", "release"),
                          "D5": ("D5", NONE_BRANCH, "none", "release"),
                          "D7": ("D7", KEPT_BRANCH, "none", "keep")}, self.where(done))


class ALogWithNoPickedEntry(PickedCase):

    def test_picked_prints_no_line_when_no_entry_is_picked(self):
        # Scenario: Done when of S4
        # Fails when: `picked` prints a line, such as a header or a line of an open entry, or exits other than 0, when the log holds open entries and no picked one
        self.add(A)
        self.add(B)
        self.host(pull(BRANCH, "MERGED", 68))
        found, done = self.lines()
        self.assertEqual(found, {}, self.where(done))


if __name__ == "__main__":
    unittest.main()

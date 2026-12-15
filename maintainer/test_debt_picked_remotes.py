"""Tests of the debt tool, slice S4 of debt-skill, fix rounds 1 and 2 after verify: a
remote-tracking branch of any remote holds a picked branch, a remote whose name holds a `/`
included.

Seam (design.md, seam map, row The host calls of the debt tool): the command line of
`skills/slice-build/debt.py`, run as a command inside a temporary git repo, with the home folder
(the environment variable `HOME`) set to a temporary folder, and with a stand-in `gh` first on the
PATH of the tool's process, as maintainer/test_debt_picked.py runs it. Git and the file system are
real. The helpers are those of PickedCase and OnePickedEntry of maintainer/test_debt_picked.py.

Expected values come from the debt-log spec of the change, the requirement Each state of a
picked branch maps to one proposal, and from the interface sheet of design.md, The host calls of
the debt tool:

- For the state `none`, the proposal is `release` when the repo holds neither
  `refs/heads/<branch>` nor `refs/remotes/<remote>/<branch>` of any remote, else `keep`.

The contract that these tests read beyond the interface sheet is the contract of
maintainer/test_debt_picked.py, with one more point:

- A remote-tracking branch is a ref under `refs/remotes/`, `refs/remotes/<remote>/<branch>`, as
  `git branch -r` lists it, whether or not the config of the repo names a remote `<remote>`: the
  temporary repo has no remote unless a test adds one, and each test makes its ref with
  `git update-ref`.
- A remote may hold a `/` in its name: `git remote add team/fork <url>` is taken, and a fetch of
  that remote writes `refs/remotes/team/fork/<branch>`. A ref that starts with
  `refs/remotes/<remote>/` of a remote that the config of the repo names, its whole name with
  each `/`, is the branch that follows of that remote. A ref that no named remote starts so is read
  with its first path part as the remote: `refs/remotes/origin/old/<branch>`, in a repo with no
  remote named `origin/old`, is the branch `old/<branch>` of `origin`, and no branch `<branch>`.
- A test that adds a remote gives it a url under `example.invalid` and never fetches it.

No test calls the real host and none reaches the network: the stand-in `gh` of PickedCase is
first on the PATH and answers that the branch has no pull request, and no test fetches.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import unittest

from maintainer.test_debt_pick import BRANCH
from maintainer.test_debt_picked import LONGER_BRANCH, OnePickedEntry

# A remote of the temporary repo other than `origin`, as a fork or the repo of a team names it.
REMOTE = "upstream"

# A remote whose name holds a `/`, which git takes, with a url that no fetch can reach.
SLASH_REMOTE = "team/fork"
SLASH_REMOTE_URL = "https://example.invalid/fork.git"

# A branch of `origin` whose last path part is the picked branch, and is another branch.
PATH_BRANCH = "old/" + BRANCH


class ARemoteTrackingBranchOfAnyRemote(OnePickedEntry):
    """The log holds `D1` picked on BRANCH and `D2` open; the stand-in `gh` knows no pull
    request."""

    def remote_branch_of(self, remote, name):
        """The remote-tracking branch `<remote>/<name>`, as a fetch of that remote leaves it."""
        self.git("update-ref", "refs/remotes/%s/%s" % (remote, name), "HEAD")

    def test_a_branch_that_only_another_remote_holds_gives_none_and_keep(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool counts only `refs/remotes/origin/<branch>` as a remote-tracking branch, so a branch with no pull request that stands only as `upstream/<branch>` is taken as no branch and the proposal is `release`
        self.remote_branch_of(REMOTE, BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "keep"), self.where(done))

    def test_a_branch_of_a_longer_name_on_another_remote_is_no_branch_and_gives_release(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes `upstream/<branch>-old`, a remote-tracking branch of another remote whose name only starts with the picked branch, for that branch, as a lookup of `refs/remotes/*/<branch>*` does, so the proposal is `keep`
        # Guard: the code of S4 gives `release` here already, since it reads no remote but `origin`; the fix of F16 and F18 must keep it.
        self.remote_branch_of(REMOTE, LONGER_BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))

    def named_remote(self, name, url):
        """A remote that the config of the repo names, added with no fetch."""
        self.git("remote", "add", name, url)

    def test_a_branch_that_only_a_remote_with_a_slash_in_its_name_holds_gives_none_and_keep(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes the first path part of each ref under `refs/remotes/` as the remote, so a branch with no pull request that stands only as `refs/remotes/team/fork/<branch>` of the named remote `team/fork` is read as the branch `fork/<branch>` of a remote `team`, taken as no branch, and the proposal is `release`
        self.named_remote(SLASH_REMOTE, SLASH_REMOTE_URL)
        self.remote_branch_of(SLASH_REMOTE, BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "keep"), self.where(done))

    def test_a_branch_of_origin_whose_last_path_part_is_the_picked_branch_gives_release(self):
        # Scenario: No pull request and no branch
        # Fails when: the tool takes any ref under `refs/remotes/` whose name ends in `/<branch>` for the picked branch, so `refs/remotes/origin/old/<branch>`, the branch `old/<branch>` of `origin` in a repo with no remote named `origin/old`, gives the proposal `keep`
        # Guard: the code of round 1 gives `release` here already, since it reads the first path part as the remote; the fix of F44 must keep it.
        self.assertNotIn("origin/old", self.git("remote").split(),
                         "the temporary repo names a remote origin/old")
        self.remote_branch_of("origin", PATH_BRANCH)
        got, done = self.proposal("D1")
        self.assertEqual(got, ("D1", BRANCH, "none", "release"), self.where(done))


if __name__ == "__main__":
    unittest.main()

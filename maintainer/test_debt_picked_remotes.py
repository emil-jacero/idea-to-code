"""Tests of the debt tool, slice S4 of debt-skill, fix round 1 after verify: a remote-tracking
branch of any remote holds a picked branch.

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
  temporary repo has no remote, and each test makes its ref with `git update-ref`.

No test calls the real host: the stand-in `gh` of PickedCase is first on the PATH and answers
that the branch has no pull request.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import unittest

from maintainer.test_debt_pick import BRANCH
from maintainer.test_debt_picked import LONGER_BRANCH, OnePickedEntry

# A remote of the temporary repo other than `origin`, as a fork or the repo of a team names it.
REMOTE = "upstream"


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


if __name__ == "__main__":
    unittest.main()

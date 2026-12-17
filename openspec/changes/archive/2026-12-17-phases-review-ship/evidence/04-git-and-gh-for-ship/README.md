# What git and gh answer for the Ship change

A runnable check, made on 2026-12-16 for the plan of the Ship change, with git 2.56.1 and gh 2.107.0. `check.sh` builds three throwaway repos in a temp folder, and `check-output.txt` holds what it printed. `gh-pr-view.json` holds what `gh pr view 70 --json statusCheckRollup,mergeable,mergeStateStatus,isDraft,headRefOid` answered in the repo of the plugin, with the link of the check left out.

## Hypothesis

1. git can say, with no write to the working tree, whether a branch merges cleanly with the default branch.
2. One rule gives what is left to review after an approved commit, also when the default branch was merged in after the approval: only the resolution made by hand, and nothing that the default branch brought.
3. gh can say whether the checks of a pull request are green, red, running or absent, and whether the pull request has a conflict.

## Outcome

All three hold.

1. `git merge-tree --write-tree --name-only <head> <base>` prints a tree and exits 0 for a clean merge, also when the branch is behind. For a conflict it exits 1, still prints a tree, and lists each conflicted file. The files of that tree hold the conflict markers. It writes nothing in the working tree.
2. Take `A`, the approved commit, `H`, the head, and `M`, the merge base of the head and the default branch. `T = git merge-tree --write-tree A M` is the tree of the automatic merge of what the owner approved with what the head holds of the default branch. `git diff T H` is then what the owner has not seen:
   - with no merge since the approval, `T` is the tree of `A`, so the diff is the new commits (case 5);
   - with a clean merge and nothing else, the diff is empty, while `git diff A..H` names the file that the default branch changed (case 4);
   - with a merge that needed a resolution by hand, the diff holds only the resolved file: the conflict markers go and the resolution comes (case 3).
   The output is the plain form of `git diff`. `git log --first-parent --remerge-diff -p` shows the same content for each commit, with one more line (`remerge CONFLICT ...`) in the header of the file (case 6).
3. `gh pr view --json` gives `isDraft`, `mergeable` (`MERGEABLE` in the sample), `headRefOid` and `statusCheckRollup`, a list with a `status` and a `conclusion` for each check run. The REST API gives the same for one commit: `gh api repos/{owner}/{repo}/commits/<sha>/check-runs` answers `total_count` 0 for a commit with no check run, and `gh api repos/{owner}/{repo}/commits/<sha>/status` answers `total_count` 0 and the state `pending` for a commit with no commit status, so a count of 0 in both means that the host reports no check.

## Three more pull requests, read after the first run

Read with `gh pr view <n> --json number,baseRefName,isDraft,mergeable,statusCheckRollup` in the repo of the plugin:

| Pull request | Base | `mergeable` | Checks in `statusCheckRollup` |
| --- | --- | --- | --- |
| A draft with a conflict against main | main | `CONFLICTING` | 0 |
| A draft on another branch than main | another working branch | `MERGEABLE` | 0 |
| A draft with a conflict against its base | another working branch | `CONFLICTING` | 0 |

So `statusCheckRollup` is an empty list for a pull request with no check, and a pull request with a conflict shows no check, as the documentation of GitHub says.

`gh pr checks <n> --json name,bucket,state` on the second of them printed `no checks reported on the '<branch>' branch` and left with exit 1. So exit 1 of `gh pr checks` alone does not tell a red check from no check: a tool counts the list of `gh pr view` first.

## Not checked

- How long a host takes to list the checks after a push. A tool that reads the checks right after a push can see none where some are about to start.
- A host other than GitHub.

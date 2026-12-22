# Failed answers of Ship

The roads of an answer of `ship.py merge` or of `ship.py checks` other than `merge: clean`, `checks: green` and `checks: none`, and the stops after the archive commit. `SKILL.md` links the heading of a road at each call whose answer is another.

## Push and checks, item 1: the merge test

### Push and checks, merge conflict

`merge: conflict` (exit 1): the line is followed by the path of each conflicted file. Push nothing. Run `python3 <folder of the slice-build skill>/findings.py add --change <name> --pass <n> --check merge --kind finding --why <one sentence that names the conflicted files> --plain <two to four sentences that name what conflicts and what the merge round does> --cites <the default branch and its commit>` once, with the `<n>` of the last pass. Write the event `stopped` and a note that holds `merge`. Then run the merge round of the fix round of the `idea-to-code:slice-build` skill and the next pass of verify. The stage Final review starts again at item 1, so the final review comes before the next push.

### Push and checks, merge exit 2

Exit 2 of `ship.py merge`: show the line of the tool, write the event `stopped`, with a note that holds the line, and stop.

## Push and checks, item 4: the checks of the host

### Push and checks, checks red

`checks: red` (exit 1): run `python3 <folder of the slice-build skill>/findings.py add --change <name> --pass <n> --check host_check --kind finding --why <one sentence> --plain <two to four sentences that say which check failed and what it means> --cites <the name and the link of the check>` once for each line with the bucket `fail`, with the `<n>` of the last pass. Archive nothing. Write the event `stopped` and a note that holds `host_check`, then run the fix round of the `idea-to-code:slice-build` skill, which is a round of its own, and the next pass of verify. The stage Final review starts again at item 1, so the final review comes before the next push.

### Push and checks, checks conflict

`checks: conflict` (exit 1): the host says that the pull request does not merge with the default branch. Archive nothing. Treat it as `merge: conflict` of [Push and checks, merge conflict](#push-and-checks-merge-conflict): write one finding of the check `merge`, with the conflicted files of `ship.py merge --base <Base>` in its `--why`, write the event `stopped` and a note that holds `merge`, then run the merge round, the next pass and the stage Final review again.

### Push and checks, checks running

`checks: running` (exit 3) four times in a row: write the event `stopped` and a note that holds the names of the checks that still run. Tell the owner which checks still run, as a message in the form of the `idea-to-code:inbox` skill. Archive nothing, and stop.

### Push and checks, checks exit 2

Exit 2 of `ship.py checks`: the line of the tool says why. When it says `not pushed`, the host still shows another head for the pull request than the local branch after the wait of the tool: the push did not arrive. Show the line, write the event `stopped` and a note that holds `not pushed`, and stop. For any other line the tool cannot ask the host: the session has no `gh` program, the repo is on another host than GitHub, or `gh` fails. Show the line and say that Ship cannot read the checks. Ask the owner whether they are green, as one question in the form of the `idea-to-code:grilling` skill. On the answer green, the stage is done. On any other answer, write the event `stopped`, with a note that holds the answer, and stop.

## Archive, item 1: the second merge test

### Archive, merge conflict or exit 2

On `merge: conflict` (exit 1), archive nothing and take the road of [Push and checks, merge conflict](#push-and-checks-merge-conflict) for that answer: one finding of the check `merge`, the event `stopped` with a note that holds `merge`, the merge round, the next pass of verify, and the stage Final review again at item 1. On exit 2, show the line of the tool, write the event `stopped`, with a note that holds the line, and stop.

## Archive, item 6: the checks of the archive push

### Archive, checks red or conflict

`checks: red` or `checks: conflict` (exit 1): mark nothing ready. Write the event `stopped` and a note that holds `archive checks red`. Tell the owner, as a message in the form of the `idea-to-code:inbox` skill: the change is archived, so verify cannot take it back; show each line with the bucket `fail`, with its link, or the line `checks: conflict`; and the owner decides what the failed check means. Then stop.

### Archive, checks running

`checks: running` (exit 3) four times in a row: mark nothing ready. Write the event `stopped` and a note that holds the names of the checks that still run, tell the owner which checks still run as a message in the form of the `idea-to-code:inbox` skill, and stop.

### Archive, checks exit 2

Exit 2 of `ship.py checks`: show the line of the tool. When it says `not pushed`, the host still shows another head than the archive commit: write the event `stopped` and a note that holds `not pushed`, mark nothing ready, and stop. For any other line, say that Ship cannot read the checks. Ask the owner whether they are green, as one question in the form of the `idea-to-code:grilling` skill. On the answer green, the stage is done. On any other answer, write the event `stopped`, with a note that holds the answer, and stop, as [After the archive commit](#after-the-archive-commit) says.

## After the archive commit

The change folder is archived, so a new start of Ship cannot take the change up. Each stop after the archive commit tells the owner so, in a message in the form of the `idea-to-code:inbox` skill, and names the two ways on: the owner tells this session to go on, or the owner marks the pull request ready by hand (`gh pr ready`). Those stops are the link of the body (item 5 of the stage Archive), each stop of the wait for the checks (item 6 of the stage Archive), and the moved head (item 1 of the stage Ready and merge). When the owner tells this session to go on, write the event `started`, as `RUN.md` of the `idea-to-code:grilling` skill says, and take up the item of the stop again.

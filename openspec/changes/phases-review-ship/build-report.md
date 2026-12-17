# Build report: phases-review-ship

The build of the Ship change: six slices of the plan and two fix slices that the build added (S7 and S8), built on 2026-12-16 in one session. Every commit is on the working branch `phases-review-ship`.

Base: main

## Slices and commits

### S1: The ship command takes in a verified change

- `f8c8631` test(ship): cover the verified answer, the step ship and its folder (tests commit, `Tests-For: S1`)

- `a6a1fe5` feat(ship): add the ship command and its check that verify passed (code commit; closes S1; tasks 8/34)

### S2: The final review at Ship and its record

- `3597740` test(ship): cover what is unseen since a commit and the ship stages (tests commit, `Tests-For: S2`)

- `0eb93ae` feat(ship): move the result gate to ship and bind it to one commit (code commit; closes S2; tasks 16/34)

### S3: The roads back from the final review

- `b4f3c51` feat(ship): send each comment of the final review on its road (the one commit of a slice of text only, `Text-Only: S3`; closes S3; tasks 20/34)

### S4: Push and the checks of the host

- `916134f` test(ship): cover the checks of the host and the two checks of ship (tests commit, `Tests-For: S4`)

- `fd1aea7` feat(ship): wait for the checks of the host after the push (code commit; closes S4; tasks 27/34)

### S5: A conflict with the default branch

- `5e45578` test(ship): cover the merge test with the default branch (tests commit, `Tests-For: S5`)

- `3b1ea21` test(ship): cover a merge test whose remote cannot be reached (a further tests commit, `Tests-For: S5`; one test)

- `c1fc2fe` feat(ship): test the merge with the default branch before the push (code commit; closes S5; tasks 32/34 of the plan)

### S7: The record tool takes the route merge (fix slice, added by the build)

- Block and tasks added to `design.md` and `tasks.md` after the code commit of S5; the tests commit of S7 carries them. Tasks 32/36 with them.

- `d88c7bd` test(ship): cover the route merge of the record tool (tests commit, `Tests-For: S7`; carries the block of S7 in `design.md` and its section in `tasks.md`)

- `8114d76` fix(ship): take the route merge in the record tool (code commit; closes S7; tasks 34/36)

### S6: Archive, ready and merge (text only)

- `6ec9fa1` feat(ship): archive after the checks and mark the draft ready (one commit, `Text-Only: S6`; closes S6; tasks 36/36)

### S8: The body links the archived change (fix slice, added by the build; text only)

- Block and tasks added to `design.md` and `tasks.md` after the commit of S6, during the docs pass; the one commit of S8 carries them. Tasks 36/37 with them.

- `c5da8d0` fix(ship): point the body link to the archived change (one commit, `Text-Only: S8`; closes S8; carries its block and its tasks section; tasks 37/37)

## Assumptions

Each assumption of a writer, with the question that it answered. The breaks of the break check stand under the code writer of their slice.

### S1, test writer (round 1)

1. Where does the line of `verified` go? To standard output, as its one line, for exit 0 and for exit 1.
2. Which commits count as "after the last pass"? `<to of the last pass>..HEAD`, from `findings.yaml`.
3. How is the commit named in the line? By its full hash or a short hash of at least 7 characters. The file is named by its path from the repo root.
4. What makes a finding open? Kind `finding` with an empty outcome or `open`, as the report of `findings.py` reads it. `fixed`, `kept` and `answered` close it. A lead, an outside item or an answered record never stops the change.
5. Is an open finding of an earlier pass open? Yes: the interface sheet says that no record of the kind `finding` is open, not only those of the last pass.
6. What wording shows that a change has no pass? The words `no pass`, in any case. A file with `passes: []` and a missing `findings.yaml` both count as no pass.
7. Does an uncommitted `findings.yaml` count as a change outside the folder? No: only commits are read.
8. What does a refusal look like? Exactly one stderr line that starts with `ship:`, empty stdout, exit 2. A path separator means `/`; the backslash is not tested.
9. How do the tests build passes and records? With the real `findings.py`; the tests make the session's commits of the change folder themselves.
10. How must a fault of the ship folder be named? A FAIL line whose place or text holds the path of the fault.
11. What is the note of a final review that waits? `final review at <full hash>`, kept as given.
12. Does `ask --phase ship` need predictions? The tests always give a complete question with predictions, so they do not decide this.

Points where the spec was too vague to test (S1): `verified` on a plain name with no change folder (no exit code given); `verified` when the `to` commit of the last pass is no ancestor of HEAD; "reads no file outside the change folders" is proven only through the answer; "names the id of the finding" for more than one open finding (assumed: every open id in the one line); "The repo tree as it stands" says the check finds the commands and the folders, but the check prints no such list.

### S1, test writer (round 2)

- Which scenario does a test of the stopped-without-a-note rule name? "A step stops without a note", with the step `ship` as the edge.
- Does a guard keep its value outside the values? Yes: each guard tries `explore` and `propose`, and `shipping` beside them.
- Does the deleted test (a `name:` that differs from its folder) need a replacement? No: a test of the passing side would not be red before the code, and the test of the repo tree covers that side.

Tests of S1 that check a rule that no scenario names (each took the nearest scenario of its requirement): the argument hint of the ship command (The repo tree as it stands); `check` on a ledger with the phase `ship` (An old ledger with the phase explore); `choice --phase ship` (A question in Ship); the tool run from a folder below the root; which outcomes close a finding, and whether an open finding of an earlier pass counts; the words `no pass`; how the line names a commit (a full hash or at least seven characters).

### S1, code writer

- Which commit does the line of `verified` name? The first commit, oldest first, after the `to` of the last pass that changes a file outside `openspec/changes/<name>/`, with its full hash and the first such file.
- Is a missing change folder a refusal or "no pass"? A refusal: exit 2 with `ship: no change folder ...`. A folder with no `findings.yaml` gives exit 1 and "no pass".
- What does the line of a change with no pass say? `not verified: the change <name> has no pass`.
- What is a last pass with no `to`? A refusal (exit 2), because the range of commits cannot be found.
- Which answer comes first, an open finding or a code commit after the pass? The open findings.
- Does `ship.py` import the helpers of `findings.py`? No: it holds its own `plain_change`, `git` and `repo_root`, in the style of `findings.py`, and adds no library (it uses `yaml`, as `findings.py` does).
- `skills/CREDITS.md`: the list of the step commands holds an entry for `/idea-to-code:ship` that says it loads the slice-build, owner-gate and pr skills, which the later slices make true.

Breaks of S1 (critical scenario A change name that is no plain name): (1) `plain_change` refused every name with a dot: `test_a_plain_name_with_a_dot_is_taken` failed with `2 != 0`. (2) the call of `plain_change` removed: `test_a_name_that_climbs_out_of_the_change_folders_is_refused`, `test_each_name_that_is_no_plain_name_is_refused` and `test_a_refusal_writes_nothing` each failed on `standard error does not start with ship:`. No listed test was green under its break. The file was restored from its copy and compared with `cmp`.

### S2, test writer

1. Where does the tool read `gates.json`? From the working tree, as `verified` reads `findings.yaml`: the record is written and not committed yet when the head is the approved commit.
2. In what form are paths printed? From the root of the repo, one on a line, in any order, each once.
3. What does "says on standard error that the record names no commit" look like? One line that holds the word `commit`. It need not start with `ship:`, because the exit is 0.
4. Is a missing `gates.json`, or a result record with no `outcome`, "no outcome of the gate"? Yes for both: exit 2.
5. Is the patch of a scoped pass the same as `git diff <since> HEAD` when the range holds no merge? Yes, as Risks of the design says; `git diff` is the oracle of the test.
6. How does a test see that no git command ran with a value that starts with a dash? A stand-in `git` first on the path logs each call and then runs the real git.
7. Does "runs no git command" forbid every git call before the refusal? No: only a call that carries the value is checked, and the call that finds the root of the repo is allowed.
8. Is `--patch` alone, with neither `--change` nor `--since`, a refusal? Yes, as the interface sheet reads.
9. How is "The local default branch is behind its remote" built? `origin/main` moves through a temporary branch that is pushed and deleted, the working branch merges `origin/main`, and the local `main` stays older.

Points where the spec was too vague to test (S2, no test written): whether `--since` leaves out `gates.json` of a change; `--change` and `--since` given together; a commit that changes a file and a later commit that restores it; `unseen` in a repo with no remote, or with an approved commit that the repo does not hold; "The tool leaves the repo as it was" for `unseen` (not in the Delivers of S2).

### S2, code writer

- Which commit does `unseen` merge the approved commit with? The newest commit of the default branch that HEAD holds, over the local branch and `origin/<base>` (the one that descends from the other).
- What if `--change` and `--since` are both given? Refused with exit 2.
- Which list of leads does the review show? `debt.py list --change <change>`.
- What is the `commit` of the result record when the review is sent? The full `git rev-parse HEAD`; the note of the event `stopped` holds the same hash.
- Where does the sentence on a lead that the owner names go? Beside the list of the leads in step 3 of the owner-gate skill; step 4 and the three roads are left for S3.
- Which diff does a review of unseen commits show? The patch of `ship.py unseen --base <Base> --change <name> --patch`.
- Outside the task list: `skills/slice-build/SKILL.md` said "the six stages of Build and the six of verify"; the writer brought it in line (six, five and four), because the runner changed.

Breaks of S2 (critical scenarios A commit follows the approved commit, A refusal, A base or a commit that starts with a dash), all in `skills/slice-build/ship.py`, each restored from a copy and compared with `cmp`: (1) count from the first commit that touched `gates.json`: the listed test failed with `'docs/guide.md\n' != ''`; (2) the refusal with neither `--change` nor `--since` disabled: both tests of A refusal failed on `standard error does not start with ship:`; (3) the dash check on `--since` removed: the test failed because git ran with the value; (4) the dash check on `--base` removed: the same; (5) any dash refused in place of a dash at the start: `test_a_base_with_a_dash_inside_its_name_is_taken` failed with `2 != 0`. No listed test was green under its break.

### S3, code writer (text only)

- Where do the roads of a comment live, so that each rule has one home? In step 4 of Apply a gate of the owner-gate skill; the ship skill and the Idea skill point to it.
- Where does the event `stopped` go? On the road of a finding and on the road of a requirement; a requirement that the owner puts off appends no event, and Ship goes on.
- How does the commit of the review before reach the review after feedback? The owner-gate skill names `--since <H1>`; the note of the event `stopped` of Ship holds that commit.
- Where does the Idea skill state the refine of a built change for a requirement of the final review? In a new bullet right after The road of A written change.

How the writer showed the Done when line (S3): a search of the owner-gate skill for `then go on`, `make a change` and `make each change` finds only lines of the plan gate; the block The roads of a comment at the result gate says that the session makes no change to code, a test or a doc by itself; the route Docs of the fix round takes a finding of the check `result_gate` on a doc; the Idea skill holds the bullet A requirement of the final review. Check command: 0 failures; `run_tests.py test_skill_links test_idea_skill test_tree_check test_finding_routes`: 6 files passed.

### S4, test writer

1. Which calls of `gh` does the stand-in take? `gh pr view` and `gh pr checks`, each with `--json`, and the number of `--pr` as the one argument, as the choice of the agent in `decisions.md` says.
2. What exit code does `gh pr checks --json` give when checks exist? 0, whatever the buckets are (the writer's reading of gh; the evidence records the pass case and the no-check case). The tool reads the buckets from standard output.
3. Do `--wait`, `--every` and `--settle` take whole seconds? Yes.
4. Which lines of checks are printed? Those of the last answer of the host: one line for each check, each once, in any order, before the last line.
5. Is `checks: none` the only line of standard output? Yes.
6. What does the line say when the pull request is behind the branch? It holds "not pushed" (asserted for a local head that is ahead of the host; for a head on the host that the local branch does not hold, only exit 2 and one `ship:` line).
7. Is `mergeable` `UNKNOWN`, or the merge state `BEHIND`, a conflict? No.
8. When do `none` and `red` come? `none` at the end of the settle time, `red` at the first failure, neither at the end of `--wait`.
9. Is a pull request whose every check was skipped green? Yes.
10. Which values of `--pr` are no whole number? `-7`, `7.5`, `seven`, the empty value, `7 8`, `0x7` and `7_0`.
11. What does a record with no place hold? An empty or absent `where`; its line in the report names no place, no `None` and no `null`.
12. Does a finding of `host_check` or `merge` with no place still need `--why` and `--cites`? Yes (filed under the scenarios A finding with no why and A finding with no citation).
13. What does "A host that the tool cannot ask" ask of the tool? With no `gh` on the path, exit 2 with gh named in the line; the rest is skill text.
14. Which records do the tests use? Built ones, in the forms of the design.

Points where the spec was too vague to test (S4, no test written): the defaults of 480, 15 and 120 seconds; which lines `checks` prints before `checks: red` for the checks that still run; whether `checks: conflict` prints lines of checks; a `--where` given to `host_check` or `merge`, and a lead or an item outside the change of those two checks with no place; when exactly "running" is decided against `--wait`.

### S4, code writer

- What does `checks: none` wait for when `--settle` is longer than `--wait`? The shorter of the two.
- Is every error of `gh pr checks` an error? No: the text `no checks reported` is read as no check; any other error gives exit 2.
- What makes a conflict? `mergeable` `CONFLICTING`, or the merge state `DIRTY`. `UNKNOWN` and `BEHIND` are no conflict.
- Is the conflict read when the host reports no check? Yes: `gh pr view` is asked first, so the conflict comes before `none`.
- What is `--every 0`? A refusal (exit 2). `--wait 0` gives one ask and then the answer.
- Does a lead or an item outside the change of the two new checks still need a place? Yes: it is refused with no `--where`, because its debt entry needs the place.
- What does the ship skill do at `checks: conflict`, at `checks: red` and when the waits run out? Each appends the event `stopped`. At a conflict it tells the owner; S5 adds the merge round.
- What does Ship do at exit 2? It asks the owner one question; on the answer green the stage is done, and on any other answer it appends `stopped` and stops.

Breaks of S4 (critical scenarios The host program fails and A pull request that is no number), all in `skills/slice-build/ship.py`, each restored from a copy and compared with `cmp`: (1) an error of `gh pr view` read as a check that still runs: the three tests of The host program fails each failed on `standard error does not start with ship:`; (2) the check of `--pr` removed: `test_pr_web_is_refused_and_runs_no_gh` failed because gh ran with `--web`, and `test_each_value_of_pr_that_is_no_whole_number_is_refused_and_runs_no_gh` failed on `-7` and `7.5`; (3) an error of `gh pr view` for an unknown pull request read as no check: `test_a_pull_request_number_that_the_host_does_not_know_gives_exit_2` failed on `standard error does not start with ship:`.

### S5, test writer

- What does exit 0 print? The line `merge: clean, behind <n>` is the one line of standard output.
- In what order are the conflicted paths printed? After the first line `merge: conflict`, each from the root of the repo, each once, in any order; a file of the default branch that merges cleanly is not printed.
- Where is `<n>` counted? Against the remote branch as fetched, so a commit that only the remote holds counts.
- Is the merge tested against the branch of the repo when the fetch cannot give the branch? Yes: in a repo with no `origin`, and for a branch that the repo holds and the remote does not. Exit 2 is for a branch that neither holds.
- What does "no branch changed" cover? `refs/heads`, the head and its branch. The remote-tracking refs and the object store, which the fetch and `merge-tree` write, are not checked.
- Does the stash belong to what stays as it was? Yes, and so does "no merge in progress".
- Is a push a write that the rule forbids? Yes: the branches of the bare remote stay as they were.

Scenarios of S5 that tests of S2 already cover (no new test, because a new one would pass and guard nothing): A scoped pass with no merge in its range (`SinceANamedCommit.test_with_no_merge_the_patch_of_since_is_the_diff_of_git`) and A scoped pass after a merge of the default branch (the two tests of `AMergeWithAResolutionFollows`, `SinceANamedCommit.test_with_since_a_clean_merge_of_the_default_branch_is_not_unseen`, and `ACleanMergeOfTheDefaultBranchFollows.test_a_source_commit_before_a_clean_merge_is_still_unseen_and_alone`). The case of a resolution with `--patch` is covered through `--change`; with `--since` only for a clean merge.

Points where the spec was too vague to test (S5, no test written): a local default branch that is ahead of its remote (whether its commits count in `behind <n>`); the object store, which `git merge-tree --write-tree` writes although "the fetch is its only write"; the check of task 5.5 that a search of the readers' brief finds nothing (a code task on skill text).

### S5, code writer

- Which ref does `merge` test where the repo has a remote `origin`? It asks the remote with `git ls-remote --exit-code --heads origin refs/heads/<base>`. Exit 0: the remote holds the branch, the tool fetches it with an explicit refspec into the remote-tracking branch and tests that. Exit 2: the remote holds no such branch, which is no failure, and the branch of the repo is tested. Any other exit, and a failed fetch, is exit 2 of the tool with the first line of git's message.
- How are the two cases of a failed fetch told apart? By the exit code of git and never by its message: in a scratch repo the message came in the language of the user, and the exit codes were the same.
- Which branch is tested when the remote does not hold the branch and the repo holds a remote-tracking branch of it from an earlier fetch? The branch of the repo; the stale remote-tracking branch is never tested, and a repo that holds only that one is refused.
- How does the session start the merge of the merge round? `git merge --no-ff --no-commit origin/<default branch>`, or the branch of the repo where it has no `origin`.
- Which pass does the finding of the check `merge` belong to? Ship writes it with the number of the last pass and cites the default branch and its commit, as the design says.
- The route `merge` is written with `findings.py set --route merge`; the tool takes it after S7.

Breaks of S5 (scenarios A branch that the repo does not hold, The tool leaves the repo as it was, and A base or a commit that starts with a dash for `merge`), all in `skills/slice-build/ship.py`, each restored from a copy and compared with `cmp`: (1) the refusal of a branch that neither holds replaced by `HEAD`: failed on `standard error does not start with 'ship:'`; (2) no fetch: `test_a_branch_that_only_the_remote_holds_is_taken` failed on `[] != ['merge: clean, behind 2']`; (3) a failed fetch raises: `test_a_branch_that_only_the_repo_holds_is_taken` failed on `[] != ['merge: clean, behind 1']`; (4) `git add -A` before the clean answer: `test_a_clean_merge_leaves_the_repo_as_it_was` failed on `the tool changed git status`; (5) see Failed checks; (6) `no_dash` removed from `merge`: failed on `git ran with --output=x`; (7) each dash in `--base` refused: failed on `[] != ['merge: clean, behind 1']`; (8) the failed fetch and the failed `ls-remote` ignored again: the test of `3b1ea21` failed on `'merge: clean, behind 1\n' != ''`.

### S7, test writer

- Does the tool bind the route `merge` to a finding of the check `merge`? No, and no test asks it: the requirement binds the session, not the tool.
- Which value stands for a route that the tool does not take? `Merge`, the value next to `merge`, so the refusal test also holds the edge of the new route.
- How does the refusal name the routes? Order and separator are open; the test asks only that each of the six stands as a word of its own on the one line of standard error.

One changed test stays green and is no new test: `TheRoutesOfARound.test_a_route_outside_the_six_is_refused_and_writes_nothing`. Its body is as before; its name and its `Fails when:` line say six in place of five.

### S7, code writer

- None. The change is the list of the routes and the usage line of the module docstring; the help of `--route` and the refusal are built from the list. No break check: no scenario of the slice belongs to a requirement with a critical mark.

### S6, code writer (text only)

- How does Ship check the head after the archive, when `ship.py verified` and `ship.py unseen --change` cannot read the moved folder? It keeps the hash of the archive commit, compares it with `git rev-parse HEAD`, and lists later commits with `git log`.
- Which push check does the push of the archive commit get? None of the owner-gate skill: the merge test and `ship.py unseen --change` of the two items before the archive are its check, because the tool cannot read the archived folder.
- Where does an unseen commit before the archive send the session? Back to the stage Final review at item 3, which shows a review of those commits only.
- Where does a conflict before the archive send the session? The road of the stage Push and checks: a finding of the check `merge`, the merge round, the next pass, and Final review again.
- What does `checks: conflict` after the archive do? It stops for the owner, as a red check does: the change is archived, so no finding and no round.

### S8, code writer (text only)

- How does the session find the archived folder? `ls -d openspec/changes/archive/????-??-??-<name>`: an archived folder is named with a date of ten characters, a dash and the whole name of the change. Where two folders match (a name archived twice), it takes the one that the archive commit made, read from `git show --name-only` of that commit.
- How does the session keep the box first and the rest of the body? It reads the live body with `gh pr view`, changes only the path of the link, and writes it back with `gh pr edit --body-file`.
- What follows when no folder is found or the edit fails? The event `stopped` with a note, a message to the owner, and a stop; nothing is marked ready.

## Bugs, fix slices and leads

No writer listed a bug under Bugs left, and the build names no lead. The build added two fix slices.

- Fix slice S7, added by the session after S5: the record tool does not take the route `merge`. The test writer of S5 found it: the requirement "A finding of the check merge takes the route merge" gives the finding that route, the requirement "Each record of a round gets its route and its outcome" has the session write the route into the record, and `findings.py` refuses `--route merge`. The plan missed it: the block The record tool of the interface sheet adds the two checks and no route, and no task names it. No main spec lists the routes, so no requirement changes. S7 adds the route to the record tool, tests first, at the seam of the record tool.

- Fix slice S8, added by the session during the docs pass: after the archive commit, no item of the ship skill points the link of the pull request body to the archived folder. The cause is an error of the session. The code writer of S6 had written that item, and the session had it taken out before the commit of S6, on the claim that no rule of the pull request skill asks for the link. The claim was wrong: The body of `skills/pr/SKILL.md` says "Link the OpenSpec change (after the archive commit, its folder under `openspec/changes/archive/`)". The session had searched the file with a command that cut each line at 360 characters, and the sentence stands later in a long line. The docs writer found the rule. The plan also missed it: Ship writes the body before the archive now, and the plan held no task that points the link to the archived folder afterwards. S8 puts the edit of the body into the stage Archive, after the push of the archive commit and before the wait for its checks (a choice of the session: a check that the host starts on a change of the body is then part of that wait).

## Disputed tests

None.

## Guard tests

- S1, `maintainer/test_ledger.py`, `TestEventsOfTheStepShip.test_an_old_step_and_a_step_outside_the_values_are_still_refused`: guards the scenario An old step is refused for a new event.
- S1, `maintainer/test_ledger.py`, `TestWritesOfThePhaseShip.test_ask_with_an_old_phase_or_a_phase_outside_the_values_is_still_refused`: guards the scenario An old phase for a new write.

- S2, `maintainer/test_runner.py`, `AStageOfVerify.test_each_stage_of_verify_is_taken_and_logged_as_given` (an existing test, brought from six stages to five): guards the scenario A stage of verify.

## Base failures and checkout failures

None.

## Failed checks

- Red check, S1, round 1 (set-up commit `8c030ff`, whole suite: 44 files passed, the 5 test files of the slice failed, no error): one new test passed and guarded no scenario (`test_tree_check_ship.py`, the test of a `name:` that differs from its folder, which check d of the tree check already fails); two guard tests of `test_ledger.py` named no scenario; and 24 tests held a `Requirement:` line in place of the `Scenario:` line. A fresh test writer (round 2) got the evidence. Nothing was committed, so nothing was restored.

- Red check, S1, round 2: passed (44 files passed, the 5 test files of the slice failed; 44 failing tests and subtests, each on an assertion, none with an error; the two guard tests passed). The test `test_a_missing_fixed_phrase_passes` of `test_tree_check_rules.py` is red through its fixture, which looks for the sentence of `docs/reference/setup.md` that task 1.6 changes; the session took that as red for the right reason, because the sentence is what the slice delivers.

- Red check, S2: passed at the first test writer (47 files passed, `test_ship_tool.py` and `test_runner.py` failed; 39 failing tests and subtests, each on an assertion, none with an error; the one guard test passed).

- Before the code commit of S2 the session read the new skill text and found two code spans in `skills/owner-gate/SKILL.md` with a backtick inside the span. The code writer of S2 corrected both on the session's word, before the commit; the test lock and the whole suite ran again on the corrected tree and passed (49 files).

- Before the commit of S3 the session read the new text and found that item 6 of the stage Final review of the ship skill appended the event `stopped` on all three roads, also on the road of a requirement that the owner puts off, where Ship goes on. The writer of S3 corrected it on the session's word, before the commit.

- Red check, S4: passed at the first test writer (47 files passed, `test_ship_tool.py` and `test_finding_records.py` failed; 48 failing tests and subtests, each on an assertion, none with an error; no guard test).

- Break check, S4: the code writer's first break for `TheHostProgramFails.test_a_pull_request_number_that_the_host_does_not_know_gives_exit_2` changed how an error of `gh pr checks` is read, and the test stayed green under it, because the test never reaches that call: `gh pr view` fails first for the unknown pull request. That break did not give the wrong behaviour of the test's `Fails when:` line on the path of the test. On the session's word the code writer made the break at `gh pr view` (the error read as no check, so `checks: none` and exit 0), and the test failed on its assertion. The session took the test as red under its break, and started no test writer.

- Red check, S5: passed (48 files passed, `test_ship_tool.py` failed; 18 failing tests, each on an assertion, none with an error; no guard test). Before it, on the session's word, the test writer added two tests of the scenario A base or a commit that starts with a dash for the new command `merge`, because the rule carries a critical mark and held tests for `unseen` only.

- The session's read of the code, S5, before the code commit: `merge` ignored each failure of its fetch. With a remote `origin` that cannot be reached it answered `merge: clean, behind <n>` with exit 0 from the remote-tracking branch of an earlier fetch, also when the default branch of the remote held a conflicting commit. The requirement "The ship tool answers by its exit code" says exit 2 for a failure of git, and no test of `5e45578` was red on it. The session made no code commit. The test writer of the slice added one test (`TheDefaultBranchMovedOnTheRemote.test_a_remote_that_cannot_be_reached_exits_2_and_answers_nothing`), red on `AssertionError: 'merge: clean, behind 1\n' != ''`; the red check passed (48 files passed, `test_ship_tool.py` failed with this one test, no error); it is the tests commit `3b1ea21`. The code writer then corrected the code. The session resumed the two writers of the slice for this, and started no fresh ones.
- Break check, S5: `TheToolLeavesTheRepoAsItWas.test_a_conflict_leaves_the_repo_as_it_was` stayed green under the code writer's first break, a trial `git merge --no-commit` before the conflict answer. Git refuses that merge in the tree of the test, which holds a change of a file that the default branch also changed, so the repo stayed as it was and the tool's behaviour was not wrong there. Under a second break (`git add -A` in the path of the conflict) the test failed on `the tool changed git status`. On the session's word the writer made the trial merge once more and ran the test of the clean repo: `TheBranchHasAConflict.test_a_conflict_leaves_the_working_tree_and_the_index_as_they_were` failed on `the tool changed the files of the working tree`. So a trial merge that git takes is caught by the test of the clean repo, and a write that git takes in a tree with changes by the test of the rule. The session took the test as red under its break, and started no test writer.
- The session's read of the skill text, S5, before the code commit: step 3 of the merge round checked the writer with `git status --porcelain`, which also lists each file that the merge staged, so the check could never pass. The code writer reworded steps 1 and 3 (three lists kept before the writer starts, compared after it) and ran each command in a scratch repo.

- Red check, S7: passed (48 files passed, `test_finding_routes.py` failed; three tests red on an assertion, one of them also in its sub-test of the route `merge`; no error).

- The session's read of the skill text, S6, before the commit, three corrections by the same writer. The first was wrong: an item that edited the body of the pull request to link the archived folder was taken out, on the session's claim that no rule of the pull request skill asks for that link; the rule exists, and fix slice S8 put the edit back (see Bugs, fix slices and leads). The other two stand: a sentence that kept the approved commit as a value that no later item used was taken out; and exit 2 of `ship.py unseen --change` before the archive now stops with the event `stopped`, where it had sent the session back to an item of the stage Final review that runs the same command again.

- The session's read of the skill text, S8, before the commit: the first listing of the archived folder, `*-<name>`, also matched the folder of another change whose name ends the same way. The same writer made it exact (the date form, then the whole name) and checked both forms in the repo.

## Stops

- 2026-12-16: the build started at S1, with no earlier build on the branch. It ran to its end with no stop and no resume.

- One question went to the owner after the last slice, in the thread of the run, and held up nothing of the build: which flow ships this change after verify, the Ship command that it builds (the session's recommendation: the only real try-out of the stage texts and of `ship.py checks` against the real host) or the flow of main. Asked 2026-12-16; it was open when this report was written, and its answer goes into the report of the step that it decides.

## Added to the test list

### S1

- `maintainer/test_ledger_skill.py`, `maintainer/test_check_config.py`, `maintainer/test_skill_links.py`, `maintainer/test_release_checks.py`, `maintainer/test_reference_docs.py`, `maintainer/test_no_old_key.py` (test writer, round 1). The repo has no `repo.commands.test_scope`, so every run of the test list is the whole suite and holds them already.

### S2

- `maintainer/test_tree_check_ship.py`, `maintainer/test_idea_skill.py` (test writer): both run the tree check on the repo tree, which the skill texts of tasks 2.5 to 2.8 can break. The whole suite holds them.

### S4

- `maintainer/test_tree_check_ship.py`, `maintainer/test_reference_docs.py`, `maintainer/test_skill_links.py` (test writer): they run the tree check over the skill texts that tasks 4.5 to 4.7 change. The whole suite holds them.

### S5

- `maintainer/test_skill_links.py`, `maintainer/test_tree_check_ship.py` (test writer). The whole suite holds them.

## Departures

None: each test writer and each code writer of S1 to S8 reported no departure from a choice of the agent in `decisions.md`.

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, before each commit that is no tests commit; exit 0 at each of them.

## Docs

- Whole suite after the last slice (stage Whole suite and docs), before the docs writer: 49 files passed, 0 failed, 0 errored.
- One docs writer (size medium) started after it, with the four lists of the Docs section of the design and three things that the build added beyond the plan: the sixth route `merge` of the record tool, exit 2 of `ship.py merge` for a remote that cannot be asked, and the body of the pull request written before the archive.

- The docs writer reported: each line of the four lists done; no test stood in the way; the whole suite passed (49 files) and the check command passed on its work. It corrected, beyond the lists: the sixth route in `docs/reference/verify.md`, the remote asked first in `docs/reference/ship.md`, the refine paragraph of `docs/reference/idea.md`, the scoped pass in `docs/reference/verify.md` and `GLOSSARY.md`, and the route Docs of a `result_gate` finding on a doc.
- It named one skill text that disagreed with what the session had told it: The body of the pull request skill asks for the link to the archived folder. That is the source of fix slice S8; the sentence on the link in `docs/reference/ship.md` is corrected after S8 by the same docs writer.
- Its assumptions: the section of the ship tool stands after Stage 4 of `docs/reference/ship.md`; a section The end of verify takes the place of Stage 6 in `docs/reference/verify.md` and is no stage; the loop of the stage map of Ship leaves from Push and checks and stands for each way back; `docs/reference/ship.md` names the three checks of the start in one paragraph before Stage 1.
- The same docs writer brought the docs in line with S8 (`docs/reference/ship.md`, the stage Push and checks and the stage Archive, and the Ship screen of `workflow.html`).
- Docs commit: `284ce8d` docs(ship): describe the ship command, its stages and its tool. It holds `README.md`, `GLOSSARY.md`, `workflow.html`, `profiles/TEMPLATE.md`, seven documents under `docs/reference/` and three diagrams.
- After the docs commit, in the stage Whole suite and docs: the test command passed (49 files passed, 0 failed, 0 errored) and the check command passed (10 checks, 0 failures).
- Left for verify to judge, named by the docs writer: the list Changed of the design says that a finding record can have no place and names the search `result_gate`; in the code only a record of the checks `host_check` and `merge` needs no place, as the interface sheet says, and a finding of the check `result_gate` still needs one. The docs say what the code does.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 17 | 37 | 127.2, 128.1, 130.7 |
| S2 | 15 | 35 | 129.3, 131.6, 131.6 |
| S4 | 20 | 44 | 131.3, 132.5 |
| S5 | 7 | 19 | 131.9, 133.3, 133.1, 132.3, 133.7 |
| S7 | 2 | 4 | 134, 136.6 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 126.9 |
| Whole suite and docs | 144.3 |
| Whole suite and docs | 134.8 |

## Fix round

Base: main, at `3e2ec9f`, which is also the merge base of the branch.

### Round 1, after pass 1

Pass 1, full, `3e2ec9f..9ecb982`: 15 findings of the change and 12 leads (debt entries D118 to D129). The round added one record, F28, for the lead F22 that the owner asked to fix in this change.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F8: `checks` told no check from a failure by an English text of `gh` | test first | fixed | `16218b5` (two red tests), `41e502c`: whether the host lists a check comes from the count of the checks of `gh pr view`; with a check in the count, an error of `gh pr checks` is exit 2 |
| F13: a failure of git or `gh` could print several lines | test first | fixed | `16218b5` (seven red tests, one for each command and for each call of `gh`), `41e502c`: every refusal passes one place that prints one line; the two calls of `git merge-tree`, which no test reaches from the command line, got the same form |
| F14: a lead of the two checks of Ship with no place is refused | owner | answered | The test writer handed it back as a design flaw: two requirements contradicted each other. The owner kept the refusal; `fb9a18b` holds the requirement A lead of a check of Ship keeps its place and its guard test |
| F15: `checks` refuses a wait value that cannot work | owner | answered | The owner kept it; `16218b5` holds the requirement The ship tool refuses a wait value that cannot work and three guard tests |
| F16: `checks: none` came after the shorter of the wait and the settle time | test first | fixed | `16218b5` (one red test), `41e502c`: none only after the whole settle time; a wait that is over first gives `checks: running` (the choice `q71` of the session, below) |
| F17: the archive push runs no push check, and no rule named the exception | owner, then fix | fixed | The owner kept the exception; `16218b5` holds the requirement The push of the archive commit needs no push check, and `41e502c` names the exception in the pull request skill and the owner-gate skill |
| F18: a restarted Ship picks up a review that waits | owner | answered | The owner kept it; `16218b5` holds the requirement A session that starts Ship again finds the review that waits |
| F19: the list Removed of the plan made the docs check print 46 false lines | docs | fixed | `16218b5`: the list names the four removed sections in the form `path#fragment`; the docs check prints nothing |
| F20: the size table named no size for the merge writer | fix | fixed | `41e502c` (`skills/grilling/MODELS.md`) |
| F21, F27: the round of the final review named code or tests, and no doc | fix | fixed | `41e502c` (`skills/slice-build/FIX-ROUND.md`); a search of `skills/` found no other such sentence |
| F23: three stale anchors in the map of the old workflow anchors | docs | fixed | `88367c6` (`maintainer/designs/workflow-md-anchors.md`) |
| F24: the Verify row of the capture design still named the result gate | docs | fixed | `88367c6` (`docs/design/capture-system.md`: the comments at the result gate moved to the Ship row) |
| F25, F26: `ship.py unseen --since` with no `--base` in two docs | docs | fixed | `88367c6` (`docs/reference/verify.md`, `docs/reference/ship.md`) |
| F28: `checks` refused at once while the host still showed the old head (the lead F22) | test first | fixed | `16218b5` (four red tests), `41e502c`: the tool keeps asking within the wait, and exits 2 only when the head still differs after it; debt entry D129 is closed as fixed |

**Questions to the owner**, answered in the thread of the run on 2026-12-16:
- F15, whether `checks` keeps its refusal of a wait value that cannot work: "Keep it, and write it into the spec".
- F17, whether the push of the archive commit goes without the push check: "Keep the exception, and write it into the spec and both skills".
- F18, whether a restarted Ship picks up a final review that waits: "Keep it, and write it into the spec".
- The lead F22, whether this change also fixes it: "Fix it in this change".
- F14, whether a lead of a red check of the host or of a merge conflict must name a file and a line: "Only a finding of these two kinds goes without a file and line; a hint still needs one".
- Which way the last steps of this change run: "With the new command, on pull request #72". The session asked it twice, because the owner wrote that the first wording was not clear.

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**Choices of the session**, each an entry of the ledger with a doubt, shown in `decisions.md`:
- `q71`: the wait of `checks` is a hard bound. When it is over before the settle time and the host has listed no check, the tool says `checks: running` and exits 3. The first reading that the session gave the test writer (the tool keeps asking past the wait) made the sentence "for at most `--wait` seconds" false, so the session changed it before the tests commit, and the test writer changed its two tests.
- `q72`: the settle time counts from the first ask at which the host shows the head of the local branch. The session found the gap when it read the fix of F28 before the fix commit: a host that showed the old head for longer than the settle time got `checks: none` at once.
- `q73`: when the tool says that the branch is not pushed, Ship shows the line, appends `stopped` and stops, and asks no question on the checks. The code writer wrote it into the ship skill for F28; the session added the requirement that asks for it.

**Commits of the round:**
- `16218b5` test(ship): cover the findings of the first pass of verify, with the trailer `Tests-For: verify`. It also carries the spec edits of the owner's answers and of `q71`, the design and the ledger. The red check: 14 tests red, each on an assertion of its finding, and three guard tests that passed, each failing under its break.
- `fb9a18b` test(ship): cover the late head and a lead with no place, with the trailer `Tests-For: verify`. It carries the spec edits of `q72`, `q73` and F14. The red check ran against the fix that was not committed yet: one test red, on its assertion of the time. The guard test of F14 failed under its break and passed alone; its run in the whole suite came with the suite of the fix commit.
- `41e502c` fix(ship): read the checks by their count and wait for the pushed head. The test lock held against `fb9a18b`, and the whole suite passed, 49 of 49.
- `88367c6` docs(ship): bring the docs in line with the fixes of the first pass. The test command (49 of 49) and the check command passed after it.

**Assumptions of the writers:**
- Test writer: the count of the checks is the length of the list `statusCheckRollup` of `gh pr view`, as the evidence file 04 shows it. A failure of git in several lines is made with real git and no stand-in (an unknown range, a blob in the place of a commit, a branch with no commit). The settle time of the scenario The wait is shorter than the settle time is 8 seconds in the test, to leave room for a machine under load. A negative wait value, a leading `+`, and a wait or a settle time of 0 are not tested: the spec says nothing about them.
- Code writer: with a count of zero the tool does not call `gh pr checks`. A value of `statusCheckRollup` that is no list is a failure of `gh`. The ask that shows the head is timed when it returns, so `checks: none` can only come later. An ask that answers with a conflict also counts as showing the head.
- Docs writer: the comments at the result gate belong to the Ship row of the capture design. `workflow.html` holds no sentence that the round made false, so it is unchanged.

**Bugs left:** none.

**Leads:** the 12 of pass 1, each a debt entry (D118 to D129). D129 is closed as fixed; the other 11 start no fix.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `41e502c` and `88367c6` (10 checks, 0 failed)

### Round 2, after pass 2

Pass 2, full, `3e2ec9f..204faec`: 14 findings of the change, 7 leads (debt entries D130 to D136) and 1 item answered by the owner's answer of round 1 (F42 by F14). No finding needed a test first, so the round has no tests commit.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F36: the changed requirement of the finding records still let any record of the two checks of Ship hold no place | fix | fixed | `8e2288c`: the sentence names a finding. It was the session's own leftover: round 1 wrote the owner's answer on F14 into the added requirement only |
| F37, F44, F48: the text of the record tool said that any record of the two checks needs no `--where` | fix | fixed | `8e2288c` (`skills/slice-build/findings.py`: the module text at both places and the comment on `NO_PLACE`; no behaviour changed) |
| F38: a restarted Ship reached the gate before the rule on a review that waits, and its own `started` hid the note | fix | fixed | `8e2288c`: the start of the ship skill reads the last event of the step before it appends `started`, and a new item 4 of the stage Final review asks what is unseen before the gate; the requirement says the same order. `c9930cd` brought `docs/reference/ship.md` in line |
| F39, F40: "when this lands" in the proposal and the design, a word that the glossary avoids for Ship | fix | fixed | `8e2288c`: "when this change is merged" |
| F41: after the archive, a conflict that the host reports stops for the owner with no finding, and no requirement asked for it | owner | answered | The owner kept the stop; `c9930cd` holds the requirement A conflict after the archive stops for the owner, and the two sentences on a conflict of the host now say "before the archive" |
| F43: no ledger entry replaced `q65` after the owner's answer on F14 | fix | fixed | `8e2288c`: `q74` replaces `q65`, by the owner, and `decisions.md` gained the section Changed in the build |
| F45: the README defined every owner gate by its criteria | docs | fixed | `c9930cd` (`README.md`, Words used here) |
| F46: the profile template listed three step commands | docs | fixed | `c9930cd` (`profiles/TEMPLATE.md`) |
| F47: the row of `workspace.openspec_store` named three commands that read `WORKSPACE.md` | fix | fixed | `8e2288c` (`skills/setup/CONFIG.md`; a sentence of a row, no key and no kind of value) |
| F49: three lists of stops in the Ship document left out the stop on `not pushed` | docs | fixed | `c9930cd` (`docs/reference/ship.md`) |
| F50: the scope line of the slice-build skill named no round that Ship starts | fix | fixed | `8e2288c` (`skills/slice-build/SKILL.md`, kept short: the body of that skill stands just under the limit of 24000 bytes that the tree check holds) |

**Question to the owner**, answered in the thread of the run on 2026-12-16:
- F41, what Ship does when the host says after the archive that the pull request no longer merges: "Keep the stop: Ship marks nothing ready and tells you, and you decide (written into the spec)".

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**Entries of the ledger that the round wrote:**
- `q74` replaces `q65` with the owner's answer on F14 (finding F43).
- `q75` replaces `q22` with the owner's answer on F41. The replace was more than the rule asks: the answer widened what `q22` settled and overruled nothing, and the replacement dropped the standing decision that Ship waits for the checks of the archive push. The choice `q76` of the session, opened by `q75`, states that decision again.

**What caused F43:** the session read the Owner route of the fix round cut off at 1500 characters. Its last sentence, on an answer that changes what the ledger settled, stood after the cut.

**Commits of the round:**
- `8e2288c` fix(ship): find a waiting review before the gate and correct stale text. It also carries the session's edits of the change folder: the two delta specs, the proposal, the design, the ledger and `decisions.md`. The test lock held against `204faec`, and the whole suite passed, 49 of 49.
- `c9930cd` docs(ship): describe a restarted ship and the stop on a lost push. It carries the edits of the owner's answer on F41, which came after the fix commit. The test command (49 of 49) and the check command passed after it.

**Assumptions of the writers:**
- Code writer: no command of the ledger tool prints the events of a run, so the ship skill has the session read `run.yaml` itself, the last entry of `events` with the step `ship`. A `stopped` event with another note than that of a final review is no review that waits. The check on a review that waits stands after the report of the last pass, which a restarted session shows once more.
- Docs writer: the skill says only that Ship stops on `not pushed`, so the docs say nothing on who starts it again. `workflow.html` holds no sentence that the round made false.

**Bugs left:** none.

**Leads:** the 7 of pass 2, each a debt entry (D130 to D136). Four of them say that fix round 1 made the command `checks` of the ship tool longer and harder to read. They start no fix.

**A review outside the flow:** on 2026-12-16 the owner asked, in a thread of its own, for a guided review of the branch against the default branch, and approved it at `204faec` with no comment. It is no outcome of the result gate: nothing was recorded in `gates.json` and nothing was pushed for it.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `8e2288c` and `c9930cd` (10 checks, 0 failed)

### Round 3, after pass 3

Pass 3, full, `3e2ec9f..24de079`: 9 findings of the change, 5 leads (debt entries D138 to D142) and 1 item outside the change (D137). No finding needed a test first, so the round has no tests commit. It is the third round, the last that verify runs by itself.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F55: after an approval with comments, a restarted Ship read the record of the gate before it looked for a review that waits, and sent that review a second time | fix | fixed | `3f2aeb2`: in the stage Final review of the ship skill, the check on a review that waits is item 3 and applies whether the record holds an outcome or not; the item that reads the record is item 4 and applies only when no review waits. `d2d37a1` brought `docs/reference/ship.md` in line |
| F57: three lists of stops in the Ship document left out the conflict after the archive, and one left out checks of the archive push that do not finish | docs | fixed | `d2d37a1` (`docs/reference/ship.md`) |
| F59: one sentence sent a red check and a conflict back to verify with no limit, also after the archive | docs | fixed | `d2d37a1` (`docs/reference/ship.md`, the text of the `<desc>` of `diagrams/ship-stages.svg`, one list entry of `workflow.html`) |
| F60, F61, F62, F63: the word "lands" in the con of an option of four ledger entries of the plan, a word that the glossary avoids for Ship | owner | answered | The owner keeps them: the ledger records each question as it was asked |
| F64: the choice `q76` named the id of another entry, so `decisions.md` held an id and the lint of the ledger tool exited 1 | owner | fixed | `3f2aeb2`: the owner had both entries taken out, and the lint exits 0 |
| F65: `q75` replaced a decision that the owner's answer on F41 did not overrule | owner | fixed | `3f2aeb2`: the three ledger files are restored to their state at `8e2288c`, so the decision on the checks of the archive push stands as the plan settled it. The answer on F41 stays in this report, under Round 2, and in the delta spec |

**Questions to the owner**, both answered in the thread of the run on 2026-12-16:
- F60 to F63, whether the four option lines stay: "Keep them: the ledger records each question as it was asked".
- F64 and F65, how to repair the two entries: "Take both entries out: restore the three ledger files to their state before them".

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**The ledger after the round:** `questions.yaml`, its hash file and `decisions.md` stand as the fix commit of round 2 (`8e2288c`) left them. The entries `q75` and `q76`, which the docs commit of round 2 (`c9930cd`) carried, are gone from the files and stay in that commit. The sentences on them under Round 2 of this report tell what was written then. The check, the settled check and the lint of the ledger tool pass.

**Two leads fixed with F55** (a choice of the session, told to the owner in the thread): F56 and F58 name the Exit 2 bullet of the item that reads the record of the gate, which gave no road for a failure of the tool. The fix of F55 had to rewrite that sentence, so it now says what every other Exit 2 of the skill says: show the line of the tool, append `stopped`, stop. The debt entries D141 and D142 are closed as fixed.

**What caused F57 and F59:** the owner's answer on F41 came after the docs writer of round 2 had finished, and the session wrote the new requirement into the spec with no second docs writer.

**Commits of the round:**
- `3f2aeb2` fix(ship): look for a waiting review before the record of the gate. It carries the ship skill and the three restored ledger files. The test lock held against `24de079`, and the whole suite passed, 49 of 49.
- `d2d37a1` docs(ship): name the stops after the archive and the new item order. The test command (49 of 49) and the check command passed after it.

**Assumptions of the writers:**
- Code writer: the sentence that `<waiting commit>` holds for the start of the session only stands in item 3 itself, beside the check that it limits. The code writer took the requirement and the interface sheet from its brief and did not read them in the change folder; the session read the diff against both before the commit.
- Docs writer: checks of the archive push that still run after four waits belong in the list of stops at the top of the Ship document too, because the stage Archive of the skill stops for the owner on them. Item 7 of Stage 3 of the document is item 6 of the stage Archive of the skill: the two number their items apart there, and the round changed neither.

**Bugs left:** none.

**Leads:** the 5 of pass 3 (D138 to D142), of which D141 and D142 are closed as fixed; the other 3 start no fix. One item outside the change (D137): the verify rules file of the repo still holds its user-story check inside comment marks.

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `3f2aeb2` and `d2d37a1` (10 checks, 0 failed)

### Round 4, after pass 4

Pass 4, full, `3e2ec9f..21e123f`: 10 findings of the change, 3 leads (debt entries D143 to D145) and 4 answered items (F73, F75, F76 and F77: the four ledger lines with "lands", which the owner kept after pass 3). All ten findings are in the text of skills and docs; the test command and the check command passed in the pass. No finding needed a test first, so the round has no tests commit. The three rounds that verify runs by itself were used up, so each finding went to the owner as a question first, and the owner's answers started this round.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F67: the plan gate of a refine for a requirement of the final review could pass at the autonomy `step` with no look of the owner | fix | fixed | `456f7e9`: the owner-gate skill holds the rule (The plan gate and the autonomy, step 2 of Apply a gate, The record): while the plan gate is on, that gate shows the changed plan at every value of the autonomy, and at `step` with no criterion its record holds `reviewed` and the source `owner`. The idea skill points to it. The idea-phase delta holds the requirement "The plan gate of a requirement from the final review shows the plan at every autonomy" |
| F68: a new session read a review that the owner had approved as one that still waits | fix | fixed | `456f7e9`: the start of the ship skill reads the `result` record of `gates.json` beside the last event. A review waits only when the record holds no outcome, or another commit than the commit of the note. The ship-phase delta holds the requirement "A review that the record holds as approved does not wait" |
| F69: a stop on exit 2 of the item on a review that waits lost the note of that review | fix | fixed | `456f7e9`: that stop appends `stopped` with the note `final review at <waiting commit>`, and so does each stop of item 1 while a review waits. The ship-phase delta holds the requirement "A stop while a review waits keeps the note of the review" |
| F70: before the archive, a commit that the owner had not seen sent the session back to the final review past the check that verify passed | fix | fixed | `456f7e9`: item 2 of the stage Archive goes back to the stage Final review at item 1. The scenario `Something is unseen before the archive` says so |
| F71: Ship could not be started again after a stop in the stage Archive, though the design said that it goes on from the wait | fix | fixed | `456f7e9`: the stage Archive holds the rule After the archive commit (a new start cannot take the change up; each stop names the two ways on), item 1 of the stage Final review has a road for exit 2, and the Risks of the design say what holds before and after the archive. The ship-phase delta holds the requirement "A stop after the archive names the ways on" |
| F74: two shortened calls of `ship.py unseen` in the Ship document fail as written | docs | fixed | `3cf9a90` (`docs/reference/ship.md`, items 3 and 4 of Stage 1) |
| F78: the readme named build and verify, and not ship, as the commands that stop at an old place | docs | fixed | `3cf9a90` (`README.md`) |
| F79: the description of the slice-build skill named the build and verify commands only | fix | fixed | `456f7e9` (`skills/slice-build/SKILL.md`, the description line) |
| F80: the table of the skills gave slice-build the phases build and verify only | docs | fixed | `3cf9a90` (`docs/reference/setup.md`, and the same row of `README.md`) |
| F82: seven stops of the ship skill named no note, which the ledger tool refuses | fix | fixed | `456f7e9`: each `stopped` of the ship skill names its note: the line of the tool for an exit 2, the answer of the owner where a question on the checks was not answered with green |

**Questions to the owner**, all answered in the thread of the run:
- Which pass is the last one (2026-12-16): "Pass 4 runs and is the last: what it leaves open comes to you as questions, and no further fix round or pass runs without your word".
- F67, whether the plan gate always shows the changed plan after a requirement of the final review (2026-12-17): "Fix: this plan gate always shows the plan".
- F68 (2026-12-17): "Fix: a review that the record holds as approved does not wait".
- F69 and F82 (2026-12-17): "Fix: each stop names its note".
- F70 (2026-12-17): "Fix: it goes back to the first item, which asks whether verify passed".
- F71, what should happen after a stop in the stage Archive (2026-12-17): "Correct the text: the same session goes on, or you mark the pull request ready by hand". The other options were to make the restart work, and to keep the text.
- F74, F78, F79 and F80 (2026-12-17): "Fix them".

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**Spec edits of the answers**, written by the session and carried by the fix commit:
- `specs/ship-phase/spec.md`: three new requirements ("A review that the record holds as approved does not wait", "A stop while a review waits keeps the note of the review", "A stop after the archive names the ways on") with eight scenarios, and the changed scenario `Something is unseen before the archive`.
- `specs/idea-phase/spec.md`: the new requirement "The plan gate of a requirement from the final review shows the plan at every autonomy" with two scenarios, and the changed scenario `The plan gate shows the changed plan`.
- `design.md`: the Risks line on checks that take long, and the new scenario names in the Delivers lines of S2, S3 and S6.

**The ledger after the round:** the owner's answer on F71 overrules a choice of the plan, so it is a replaced decision. The entry `q75` (phase `verify`, scope `product`, by the owner) replaces `q35`, which had settled that Ship "goes on from there when the owner starts it again" after checks that do not finish. That holds only before the archive now. The rest of `q35` stands and is in the spec: with no check Ship says so and goes on, after four waits it stops and tells the owner, and no key of `i2c.yaml` holds the wait. `decisions.md` shows the entry under Changed in the build, so the criterion `changed-decision` of the result gate holds for it. The doubt of `q35` left the section Least confident with the entry. The check, the settled check and the lint of the ledger tool pass. No other answer of the round changes what an entry settled.

**Choices of the session in this round**, told to the owner in the thread:
- "Always shows the plan" (F67) is read as: at every value of the autonomy, while the plan gate is on. A plan gate that is off stays off, and the owner's word to skip the gate still skips it. The record of such a gate at `step` names the source `owner`, the source that the gate already has for the owner's word "show me the plan".
- The sign of that refine is the last event of the step `ship`: `stopped` with a note that holds `requirement`. The two roads of a comment got a fixed word for their note for this, `result_gate` and `requirement`, in place of "a note that names the road".
- The rule that a stop keeps the note of a review that waits (F69) also covers item 1 of the stage Final review, one item earlier: a new session whose review waits can stop there when verify has not passed or the tool fails, and that stop would have lost the review in the same way. The session found it when it read the code writer's diff, wrote the scenario `A change is not verified while a review waits`, and sent the code writer back for that sentence.
- Item 1 of the stage Final review got a road for exit 2 (F71 names its absence): show the line of the tool, append `stopped`, stop.
- An addition of the code writer that the session kept: when the item that reads the record of the gate finds nothing unseen and `gates.json` has a change that no commit holds yet, the session commits the record first (item 8) and then goes on to Push and checks. Without it, a session that starts after an approval whose record was never committed would push with the record uncommitted. The Done when line of the stage asks that `gates.json` is committed.

**A hole that the round left:** item 2 of the stage Final review, which shows the report of the last pass, has no road for a failure of the record tool. The code writer named it. It is no finding of pass 4 and was not changed.

**What caused F68:** the fix of F55 in round 3 put the check on a review that waits before the item that reads the record, "whether the record holds an outcome or not", in the words of the session's own brief. No one walked the road of an approval that no stop follows. The briefs of this round gave the code writer seven roads to walk after the edit, and its report holds each walk.

**Commits of the round:**
- `456f7e9` fix(ship): close the restart holes and name the note of each stop. It carries four skill texts (`skills/ship/SKILL.md`, `skills/owner-gate/SKILL.md`, `skills/idea/SKILL.md`, `skills/slice-build/SKILL.md`), the two delta specs, `design.md` and the three ledger files. The test lock held against `21e123f`, and the whole suite passed, 49 of 49.
- `3cf9a90` docs(ship): follow the restart rule, the stop notes and the ways on. It carries `docs/reference/ship.md`, `docs/reference/idea.md`, `docs/reference/optional-parts.md`, `docs/reference/setup.md`, `README.md`, one list entry of `workflow.html` and the text of the `<desc>` of `diagrams/ship-stages.svg`. The test command (49 of 49) and the check command passed after it, and the two docs checks by machine print nothing.

**Assumptions of the writers:**
- Code writer: a start of Ship with no input after the archive says that there is no active change and names no way on, because the brief asked for no restart road. A missing `gates.json` or a missing `result` record counts as no outcome.
- Docs writer: item 4 of Stage 1 of the Ship document says that the session goes to item 8 first when `gates.json` has an uncommitted change, as the skill says. The Ship document numbers the items of Stage 3 apart from the skill (its items 6 and 7 are items 5 and 6 of the stage Archive), and the round changed neither numbering.

**Bugs left:** none.

**Leads:** the 3 of pass 4 (D143: a small duplication in the ship tool; D144: no step has a restarted session look for a verdict that the owner gave while no session ran; D145: the figure of the fix round has no box for the route Merge). None starts a fix.

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `456f7e9` and `3cf9a90` (10 checks, 0 failed)

### Round 5, after pass 5

Pass 5, full, `3e2ec9f..196c73c`: 7 findings of the change, 5 leads (debt entries D146, D147, D149, D150 and D151), 1 item outside the change (D148) and 4 answered items (F85 to F88: the four ledger lines with "lands", which the owner kept after pass 3). The test command and the check command passed in the pass. Each finding went to the owner as a question first, as after pass 4. The owner had three fixed and four kept. No finding needed a test first, so the round has no tests commit.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F83 (security): the ship skill had the session put the line of a tool, a git error or an answer of the owner into the note of a stop with no rule on quoting, and its example notes stood in double quotes, where a shell runs `$(...)` in a file name | fix | fixed | `a9ed4e8`: one rule in the ship skill, before the stages: each text that comes from a tool, from git, from the host or from the owner goes into a command in single quotes, and never in double quotes. The three example notes stand in single quotes. The ship-phase delta holds the requirement "Ship passes the text of a tool or of the owner as plain text" |
| F90: a sentence of the optional-parts document called the refine from the final review the one exception to a plan gate that passes with no criterion, and left out that the plan gate shows every plan at `run` | docs | fixed | `35f860f` (`docs/reference/optional-parts.md`, Owner gates) |
| F91: a sentence of the Idea document left out that the plan gate of that refine shows the plan only while the plan gate is on | docs | fixed | `35f860f` (`docs/reference/idea.md`) |
| F93: a new session that starts Ship on an archived change names "this session goes on" as a way on, and stops at the same item again when the owner says so | owner | kept | Debt entry D152 |
| F94: the item of the stage Final review that shows the report of the last pass has no road for a failure of the record tool | owner | kept | Debt entry D153 |
| F95: an answer of the final review with a comment for code and a new requirement appends two stops in no given order, and the plan gate of the refine reads its sign from the last one only | owner | kept | Debt entry D154 |
| F96: after feedback with no word to go on, a new session finds neither a waiting commit nor a record, and shows the whole diff in place of what changed since the review before | owner | kept | Debt entry D155 |

**Questions to the owner**, all answered in the thread of the run on 2026-12-17:
- F93, F94 and F96, three more holes in the restart rule: "Keep them: the follow-up change gives the rule to the ship tool, with tests".
- F95, a requirement that can miss the plan gate: "Keep it for the follow-up change".
- F83, a stop note that can run a command: "Fix it".
- F90 and F91, two doc sentences on the plan gate: "Fix them".
- Which pass follows the round: "A pass on the commits of the round only; the tests and the check command still run on the whole change".

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**The pass after the round:** the record tool makes a later pass full when the last full pass recorded at least `repo.verify.full_pass_at` findings, and 3 when the key is absent. Pass 5 recorded 7. On the owner's answer, `i2c.yaml` of this repo now holds `repo.verify.full_pass_at: 8` (`748c34e`), so the next pass reads the commits after `196c73c` only, and its mechanical checks still run on the whole change. The key stays in the repo until a later change takes it out.

**Spec edit of the answer on F83**, written by the session and carried by the fix commit: the requirement "Ship passes the text of a tool or of the owner as plain text" with the scenario `A file name that holds a command` in `specs/ship-phase/spec.md`, and the scenario name in the Delivers line of S1 of `design.md`.

**The ledger after the round:** no entry is new. No answer of the round changes what an entry settled. The check, the settled check and the lint of the ledger tool pass.

**What the kept findings share:** F93 to F96, with the leads D144, D149, D150 and D151, all name the rule on what Ship does when it stops or is started again. That rule is prose in two skills, and no test covers it. Five passes in a row found a hole in it, and each fix round that rewrote it closed one road and opened another (F38 in pass 2, F55 in pass 3, F68 to F71 in pass 4, F93 to F96 in pass 5). The owner's answer keeps the four for a follow-up change that gives the rule to the ship tool, with tests.

**Commits of the round:**
- `748c34e` chore(config): read only new commits in a later verify pass. It carries `i2c.yaml` only.
- `a9ed4e8` fix(ship): pass the text of a tool or the owner in single quotes. It carries `skills/ship/SKILL.md`, the ship-phase delta and `design.md`. The test lock held against `748c34e`, and the whole suite passed, 49 of 49.
- `35f860f` docs(ship): state the plan gate cases and the quoting of a note. It carries `docs/reference/optional-parts.md`, `docs/reference/idea.md` and one sentence of `docs/reference/ship.md`. The test command (49 of 49) and the check command passed after it, and the two docs checks by machine print nothing.

**Assumptions of the writers:**
- Code writer: the rule also names the host, because the name and the link of a check come from it, and the `--why` and `--cites` of a finding, which Ship fills with the conflicted files and the name of a failed check. The example of a note in the ledger skill holds a fixed text and is older than the change, so it stands.
- Docs writer: in the optional-parts document, "the exception at `step`" means that the refine is the exception to a plan gate that passes at `step`; at `run` it shows the plan as every plan gate that is on does.

**Bugs left:** none.

**Leads:** the 5 of pass 5. D146: a doubled assert in a test of the ship tool. D147: the ledger entry for the owner's answer on F71 replaced the whole earlier decision on the wait for the checks, so its parts that still stand show only in the spec and the design. D149: two stops after the archive that taking the item up again does not change. D150: the sign of a refine from the final review holds for a later refine too. D151: the same road as F93, seen from the item that names it. One item outside the change (D148): four older sentences say that the owner acts at the plan gate only when its criteria hold. None starts a fix.

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `748c34e`, `a9ed4e8` and `35f860f` (10 checks, 0 failed)

### Round 6, after pass 6

Pass 6, scoped, `196c73c..7fa17f1` (the four commits of round 5): 4 records of the kind finding for 3 faults, no lead and 1 item outside the change (F101, debt entry D156). The test command and the check command passed in the pass, on the whole change. Each finding went to the owner as a question first, as after the passes 4 and 5. The owner had two faults fixed and one kept. No finding needed a test or a code writer, so the round has a docs commit only.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F100 (unasked): the key `repo.verify.full_pass_at: 8` that round 5 wrote into `i2c.yaml` stays in the repo after the merge, so a later pass of every later change is full only from 8 findings on, in place of 3 | owner | kept | Debt entry D157. The key goes out right after the merge, in a pull request of its own |
| F102: the sentence on the quoting rule in the Ship document left out that each single quote inside the text is escaped | docs | fixed | `e097cd6` (`docs/reference/ship.md`, the box on the stops) |
| F103: the Program design of `design.md` still showed the note of a review that waits in double quotes | docs | fixed | `e097cd6` (`design.md`, the bullet "The event of a review that waits") |
| F104: the same line as F103, recorded by the reader of the check `openspec` | docs | fixed | `e097cd6`, the same edit |

**Questions to the owner**, both answered in the thread of the run on 2026-12-17:
- F100, the key that stays in `i2c.yaml`: "Take it out right after the merge, in a one-line pull request".
- F102, F103 and F104, two lines that round 5 left inexact: "Fix both, then a pass on that commit".

No past commit, no test-lock finding and no base failure came up, so no record line goes under Answers.

**The routes of F103 and F104:** both name one line of `design.md`, a file of the change folder that no code writer and no test covers. The docs writer made that edit with the edit of F102, on the owner's answer, so the docs commit carries it. The requirement behind it, "Ship passes the text of a tool or of the owner as plain text", stands as round 5 wrote it.

**The pass after the round:** scoped again, because the key of F100 is still in `i2c.yaml`: its readers read the commits after `7fa17f1`, and its mechanical checks run on the whole change.

**The ledger after the round:** no entry is new. No answer of the round changes what an entry settled.

**Commits of the round:**
- `e097cd6` docs(ship): name the escape of a quote and quote the design note. It carries `docs/reference/ship.md` and `design.md`. The test command (49 of 49) and the check command passed after it, and the two docs checks by machine print nothing.

**Assumptions of the docs writer:** the sentence of the Ship document now also names the `--why` and `--cites` of a finding, as the rule of the skill does, so that it holds each condition of the rule and nothing more.

**Bugs left:** none.

**Leads:** none in pass 6. One item outside the change (D156): at the plan gate, an older skill passes the reason of the owner to the ledger tool as `--why`, and the ledger skill shows that call in double quotes. It is the weakness of F83 at a place that this change did not write, and it starts no fix here.

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records

Check command: `python3 -I -B maintainer/check_tree.py`, through the runner, passed at `e097cd6` (10 checks, 0 failed)

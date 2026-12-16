---
name: ship
description: "Ship a verified OpenSpec change in the current repo: the final review, the push and the checks of the host, the archive, and the pull request ready for the owner to merge. Use it whenever the user asks to ship a change, after verify has passed."
argument-hint: "[change-name]"
---

Run the ship step of the Idea to Code flow in the current repo. A line of the check script that starts with `news:` is shown in the first answer, and the command goes on.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line. For this command, the input is a change name.

Where this command asks the owner or reports, follow the `idea-to-code:inbox` skill: it says where each goes and in what form, and "the session" is the agent that starts the sub-agents.

Where the folder that the session starts in is a workspace (its `i2c.yaml` holds the block `workspace`), read `WORKSPACE.md` of the `idea-to-code:grilling` skill first, before the checks of the start. It names the repo that holds the change, and the checks of the start and every command then run at the root of that repo.

Make the three checks of the start before any other write, in this order:

- **Old places.** Look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. Then the owner starts this command again.
- **The file.** With no `i2c.yaml` at the root of the repo, write nothing, stop and name `/idea-to-code:setup`.
- **The check script.** Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. The folder of the setup skill is the `setup` folder beside the folder of this skill. When the script does not exit 0, write nothing else: show the messages of the script and stop.

Done when the repo holds no old place and the check script exits 0.

Select the change first. When the input holds a name, use it. When there is no input, use the change that this conversation names. With none named, run `openspec list --json` and use the only active change. With several active changes, ask the owner which one, as one question in the form of the `idea-to-code:grilling` skill. With no active change, say so and stop: there is nothing to ship. Say which change you use.

Then start the run, with the change name as its `<name>`. Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder with the command it gives. Check A run in work as that file says, and run `ledger.py event` of the `idea-to-code:ledger` skill for the event `started`, with `--step ship`.

Run `ledger.py autonomy show` for the run before your first answer, and name the autonomy of the run and its place in that answer.

Find the default branch, once, with the lines of Default branch in the `CHECKS.md` of the `idea-to-code:slice-build` skill, and keep the name: it is `Base`.

Ship runs in four stages, in this order: Final review, Push and checks, Archive, and Ready and merge. A stage starts only when the stage before it is done.

## Final review

1. Ask whether verify passed on the head: run `python3 <folder of the slice-build skill>/ship.py verified --change <name>`, from the repo root. On exit 0, the line `verified: pass <n>` says that the change holds a pass with no open finding and no code commit after it, and the stage goes on. On exit 1, show the line of the tool, name `/idea-to-code:verify <name>`, which runs the checks again, and run `ledger.py event` with `--step ship --event stopped`, with a note that holds the line. Then stop: apply no gate and push nothing.
2. Show the report of the last pass: run `python3 <folder of the slice-build skill>/findings.py report --change <name> --pass <n>`, with the `<n>` of the line `verified: pass <n>`, from the repo root, and show its output to the owner as text, in your reply, word for word. The result gate starts only after that report is shown.
3. Read `gates.json` in the change folder, `openspec/changes/<name>/`. When its `result` record holds an outcome, the gate has its outcome: run `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --change <name>`, from the repo root.
   - Exit 0: nothing is unseen, or the record names no commit (the outcome `off` or `skipped`, or a record from before the field `commit`; the tool says so on standard error). Show no second review, and go on to the stage Push and checks.
   - Exit 1: the tool prints the path of each file that a commit after the approved commit changed, and the approval does not cover them. Show the owner a review of those commits only, as item 4 says, with the patch of `ship.py unseen --base <Base> --change <name> --patch` as its diff. Push nothing before the owner approves.
   - Exit 2: read the line of the tool, and when the `result` record holds no outcome, go to item 4.
4. When the `result` record holds no outcome, or item 3 asks for a review of the unseen commits, load the `idea-to-code:owner-gate` skill and apply the result gate. The session applies it itself, and no sub-agent applies it. Nothing but the plan commits is pushed before the gate ends, and the draft pull request stays a draft. The owner sees the review for every change while the gate is on: the criteria of the gate decide what its overview puts first, and never whether the owner looks.
5. While the review waits for the owner, run `ledger.py event` with `--step ship --event stopped --note "final review at <commit>"`, with the full hash of the head that the review showed (`git rev-parse HEAD`), before you end your turn. A session that starts Ship again with that event as the last one of the step reads the commit from the note and runs `ship.py unseen --base <Base> --since <commit>`: on exit 0 the review waits as before, and on exit 1 the review of the unseen commits is sent in its place.
6. When the owner's answer holds comments, each takes the road that step 4 of Apply a gate in the `idea-to-code:owner-gate` skill gives it. Go on as the road says:
   - **A finding of the check `result_gate`:** run `ledger.py event` with `--step ship --event stopped` and a note that names the road. The fix round of the `idea-to-code:slice-build` skill runs, then the next pass of verify, and after a passed verdict the stage Final review starts again at item 1, with the review of the new commits as the owner-gate skill says.
   - **A requirement:** run `ledger.py event` with `--step ship --event stopped` and a note that names the road. Then run the Idea command on the change, `/idea-to-code:idea <name>`, as a refine. The plan gate shows the changed plan, and the build, verify and Ship follow it.
   - **A requirement put off:** Ship does not stop and appends no event. The change goes on to item 7.
7. When the gate has its outcome, load the `idea-to-code:commit` skill and commit `gates.json`, with `--stage "Final review"` for the runner that runs the check command. That commit holds only `gates.json`, and `ship.py unseen` leaves it out, so it needs no review.

Done when the `result` record holds an outcome, `gates.json` is committed, and `ship.py unseen --base <Base> --change <name>` exits 0.

## Push and checks

1. Test the merge with the default branch, before any push: run `python3 <folder of the slice-build skill>/ship.py merge --base <Base>`, from the repo root. The tool writes nothing to the working tree, the index or a branch. What follows each answer:
   - **`merge: clean, behind <n>` (exit 0):** the branch merges, also when it is only behind the default branch. Merge nothing into the working branch, append no event, and go on to item 2.
   - **`merge: conflict` (exit 1):** the line is followed by the path of each conflicted file. Push nothing. Run `python3 <folder of the slice-build skill>/findings.py add --change <name> --pass <n> --check merge --kind finding --why <one sentence that names the conflicted files> --cites <the default branch and its commit>` once, with the `<n>` of the last pass. Run `ledger.py event` with `--step ship --event stopped` and a note that holds `merge`. Then run the merge round of the fix round of the `idea-to-code:slice-build` skill and the next pass of verify. The stage Final review starts again at item 1, so the final review comes before the next push.
   - **Exit 2:** show the line of the tool, run `ledger.py event` with `--step ship --event stopped`, and stop.
2. Load the `idea-to-code:pr` skill. Write the title and the body of the pull request as its Draft and Ship section says for Ship: the body comes from the built diff, the build report and the verify report, and it starts with the same box. Update the pull request with them (`gh pr edit`).
3. Run the push check of the `idea-to-code:owner-gate` skill, then push the working branch with the lease push of the `idea-to-code:pr` skill.
4. Ask the host for the checks: run `python3 <folder of the slice-build skill>/ship.py checks`, from the repo root. It waits for the checks itself and prints one line for each check and a last line. While it exits 3, run it again, up to four times in all. What follows each answer:
   - **`checks: green` (exit 0):** the stage is done.
   - **`checks: none` (exit 0):** say that the host reported no check. The stage is done, and Ship goes on to the archive.
   - **`checks: red` (exit 1):** run `python3 <folder of the slice-build skill>/findings.py add --change <name> --pass <n> --check host_check --kind finding --why <one sentence> --cites <the name and the link of the check>` once for each line with the bucket `fail`, with the `<n>` of the last pass. Archive nothing. Run `ledger.py event` with `--step ship --event stopped` and a note that holds `host_check`, then run the fix round of the `idea-to-code:slice-build` skill, which is a round of its own, and the next pass of verify. The stage Final review starts again at item 1, so the final review comes before the next push.
   - **`checks: conflict` (exit 1):** the host says that the pull request does not merge with the default branch. Archive nothing. Treat it as `merge: conflict` of item 1: write one finding of the check `merge`, with the conflicted files of `ship.py merge --base <Base>` in its `--why`, run `ledger.py event` with `--step ship --event stopped` and a note that holds `merge`, then run the merge round, the next pass and the stage Final review again.
   - **`checks: running` (exit 3) four times in a row:** run `ledger.py event` with `--step ship --event stopped` and a note that holds the names of the checks that still run. Tell the owner which checks still run, as a message in the form of the `idea-to-code:inbox` skill. Archive nothing, and stop.
   - **Exit 2:** the tool cannot ask the host: the session has no `gh` program, the repo is on another host than GitHub, or `gh` fails. Show the line of the tool and say that Ship cannot read the checks. Ask the owner whether they are green, as one question in the form of the `idea-to-code:grilling` skill. On the answer green, the stage is done. On any other answer, run `ledger.py event` with `--step ship --event stopped` and stop.

Done when `ship.py merge` answered `merge: clean`, `ship.py checks` answered `checks: green` or `checks: none`, or the owner answered that the checks are green, and the pull request is at the pushed head of the branch.

## Archive

1. Test the merge again: run `python3 <folder of the slice-build skill>/ship.py merge --base <Base>`, from the repo root. On `merge: clean` (exit 0), append no event and go on to item 2. On `merge: conflict` (exit 1), archive nothing and take the road of item 1 of the stage Push and checks for that answer: one finding of the check `merge`, the event `stopped` with a note that holds `merge`, the merge round, the next pass of verify, and the stage Final review again at item 1. On exit 2, show the line of the tool, run `ledger.py event` with `--step ship --event stopped`, and stop.
2. Ask again whether anything is unseen: run `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --change <name>`, from the repo root. On exit 0, go on to item 3. On exit 1, archive nothing: a commit that the owner has not seen stands on the branch. Go back to the stage Final review at item 3, which shows the owner a review of those commits only. Append no event here: item 5 of that stage appends `stopped` while the review waits. On exit 2, the tool refuses or git fails: show the line of the tool, archive nothing, run `ledger.py event` with `--step ship --event stopped`, and stop.
3. Archive the change with the repo's `openspec-archive-change` skill, which the repo holds and the plugin does not. The archive moves the change folder to `openspec/changes/archive/`, so after this item `ship.py verified` and `ship.py unseen --change` find no folder and answer with exit 2. Then load the `idea-to-code:commit` skill and make one archive commit with `--stage "Archive"`. It holds the archive and nothing else. Keep its full hash (`git rev-parse HEAD`) as `<archive commit>`.
4. Push the archive commit with the lease push of the `idea-to-code:pr` skill. Make no push check of the `idea-to-code:owner-gate` skill for this push: items 1 and 2 are its check, and the tool cannot read the archived folder.
5. Point the link of the pull request body to the archived folder, before the wait for the checks, so that a draft that Ship marks ready links no folder that the branch no longer holds. Load the `idea-to-code:pr` skill. Find the folder: run `ls -d openspec/changes/archive/????-??-??-<name>`, from the repo root. An archived folder is named with a date of ten characters, a dash and the whole name of the change, so the listing prints only the folders of that change. It prints the folder that the archive moved the change to, such as `openspec/changes/archive/2026-12-15-debt-skill`. When it prints two paths, the change name was archived twice: take the one that the archive commit made, with `git show --name-only --format= <archive commit> | grep -E -o -m1 'openspec/changes/archive/[0-9]{4}-[0-9]{2}-[0-9]{2}-<name>/'`. Read the body with `gh pr view --json body --jq .body`, and write it to a file outside the repo with that path in place of the link to `openspec/changes/<name>/`, as The body of the `idea-to-code:pr` skill asks. Keep the box first and every other line as it is. Then run `gh pr edit --body-file <file>`. When the listing prints no path, or `gh pr edit` fails, edit nothing more: run `ledger.py event` with `--step ship --event stopped` and a note that holds `archive link`, tell the owner as a message in the form of the `idea-to-code:inbox` skill, and stop. Mark nothing ready.
6. Ask the host for the checks of that push: run `python3 <folder of the slice-build skill>/ship.py checks`, from the repo root, and run it again while it exits 3, up to four times in all. The change is archived, so no answer writes a finding or starts a round. What follows each answer:
   - **`checks: green` or `checks: none` (exit 0):** the stage is done. On `none`, say that the host reported no check.
   - **`checks: red` or `checks: conflict` (exit 1):** mark nothing ready. Run `ledger.py event` with `--step ship --event stopped` and a note that holds `archive checks red`. Tell the owner, as a message in the form of the `idea-to-code:inbox` skill: the change is archived, so verify cannot take it back; show each line with the bucket `fail`, with its link, or the line `checks: conflict`; and the owner decides what the failed check means. Then stop.
   - **`checks: running` (exit 3) four times in a row:** mark nothing ready. Run `ledger.py event` with `--step ship --event stopped` and a note that holds the names of the checks that still run, tell the owner which checks still run as a message in the form of the `idea-to-code:inbox` skill, and stop.
   - **Exit 2:** show the line of the tool and say that Ship cannot read the checks. Ask the owner whether they are green, as one question in the form of the `idea-to-code:grilling` skill. On the answer green, the stage is done. On any other answer, run `ledger.py event` with `--step ship --event stopped` and stop.

Done when `ship.py merge` answered `merge: clean` and `ship.py unseen --change <name>` exited 0 before the archive, one archive commit holds the archive, the archive commit is pushed, the body of the pull request links the archived folder of the change, and the checks of that push are green or absent, or the owner answered that they are green.

## Ready and merge

1. Check the head: run `git rev-parse HEAD`. When it is `<archive commit>`, go on to item 2. When it is another commit, mark nothing ready. Run `git log --oneline <archive commit>..HEAD`, show the owner each commit it lists, run `ledger.py event` with `--step ship --event stopped` and a note that names the first of them, and stop.
2. Load the `idea-to-code:pr` skill. Mark the draft ready for review with `gh pr ready`, as Draft and Ship of that skill says. This is the last act before Merge.
3. Apply Merge of the `idea-to-code:pr` skill. It holds the merge rule: Ship merges nothing where the rule says that the owner merges, and says so, at every value of the autonomy.
4. Run `ledger.py event` with `--step ship --event ended`. Then report with the link of the pull request, as a message in the form of the `idea-to-code:inbox` skill. Ship ends here.

Done when the head is `<archive commit>`, the draft is marked ready, Merge of the `idea-to-code:pr` skill is applied, the event `ended` of the step `ship` is appended, and the owner has the link of the pull request.

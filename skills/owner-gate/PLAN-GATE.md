# The plan gate

The whole procedure of the plan gate, from the check of its criteria to the push of the plan and the draft pull request. `SKILL.md` holds the criteria, how to tell whether the gate is on, what both gates share while they show the work and wait, and the record.

## The plan gate and the autonomy

Read the autonomy of the run with `context-print autonomy --run <run folder>`, as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says.

- At `run`, a plan gate that is on shows the plan also when none of its criteria holds (step 2 of Apply the plan gate), and its record holds the outcome `reviewed` and the source `autonomy`, with no criterion.
- At `step`, the plan gate has the outcome `passed` when none of its criteria holds, except the plan gate of a refine from the final review (the next item).
- **A refine from the final review:** while the plan gate is on, the plan gate of a refine that a requirement of the final review started shows the changed plan at every value of the autonomy, also when none of its criteria holds. The sign of that refine is the `Last event:` line of `context-print resume --run <run folder>`: `stopped`, step `ship`, with a note that holds `requirement`. With no criterion at `step`, go to step 3: the record holds the outcome `reviewed` and the source `owner`, with no criterion, and never `passed`. At `run`, the rule above stands (the source `autonomy`). A plan gate that is off stays off, and the owner's word "skip the plan gate" still gives `skipped`.
- A plan gate that is off stays off at `run`: its outcome is `off`, and the session starts the build after Push and draft.
- **Park:** at `run`, the plan gate carries one question beside its review: approve and build, or approve and park. Approve and build lets the session start the build. Approve and park starts no build, at every value of the autonomy, and its record holds the result `approve`. An unanswered question counts as approve and build. A plan gate that the owner parks in words at `step` is parked the same way.

## Apply the plan gate

1. **Is the gate on?** Read it as `SKILL.md` says (Is the gate on?). For `off` and `skipped`, go to step 5. The owner's word "show me the plan" goes straight to step 3, source `owner`.
2. **Check every criterion of the gate** against the files and the answers of this conversation, never from memory of another session: the change folder. When none holds at the plan gate at `step`, the outcome is `passed`: go to step 5, except for a refine from the final review, which goes to step 3 (The plan gate and the autonomy). When none holds at the plan gate at `run`, the plan gate shows the plan anyway: go to step 3.
3. **Show the work.** State first which criteria held, and why, in one to three sentences.
   With the switch `on` and an Inbox tool in the session, the plan gate is a guided review with a verdict of the git diff of the plan commits from the default branch, which adds the change folder, and the session writes the guide. At `run`, the guided review also carries the question approve and build or approve and park, and the answer to the build-or-park question goes with the verdict.

   The overview of the guide opens with the section `## Least confident` of `decisions.md` in the change folder, before any other part of the plan. The summary in the chat opens with the section `## Least confident` of `decisions.md`, before it says what the change does. A change folder with no `decisions.md` has no such section. The file is the print of `context-print decisions`: read it as it stands in the change folder, and never rebuild a section of it from the log.

   Right after `## Least confident`, the overview and the summary show each critical behaviour with its criterion (`## Critical behaviours`, from the block `### Critical behaviours` of `decisions.md`), then each behaviour that the plan records as not proven by a test (`## Not proven by a test`): each row of `## Seam map` in `design.md` whose cell `Its tests go through` says `Not proven by a test`, and each question of the log whose answer says that the behaviour is not proven by a test, before they say what the change does. When the owner says that a marked behaviour is not critical, run `context-record add status --run <run folder> --about <id of the mark> --state dropped --by owner --why "<the owner's reason>"` (the `critical` record of that behaviour in `log.jsonl` holds the id); when the owner marks one, run `context-record add critical --run <run folder> --by owner` with its `--behaviour` (the name of a requirement of the change), `--criterion` and `--why`. Then run `context-print decisions --run <run folder> --out openspec/changes/<change>/decisions.md` in the same step, so that the plan commit that follows the correction holds the file printed from the corrected log, and `context-record check --run <run folder> --change openspec/changes/<change>` passes.

   The summary says what the change does, the criteria that held and where the files are. The one question has the form of the `idea-to-code:grilling` skill, with the three answers of step 4 as its options.
4. **Follow the owner's answer,** the verdict of the guided review, or the choice in the chat:
   - **Approve:** the result is `approve`.
   - **Approve with line comments** (the verdict holds line comments and a word to go on): the result is `approve-with-changes`. Make a change for each comment, then go on.
   - **Send feedback** (comments with no word to go on): make each change, then run step 3 again and send a new guided review.

   You make each change in the change folder and validate the change again as the write stage did. Each change is a further commit on the change's own branch, made with the `idea-to-code:commit` skill, and the next review shows the diff of the plan commits from the default branch. A comment that needs a decision is one question in the form of the `idea-to-code:grilling` skill.
5. **Record the outcome** (The record in `SKILL.md`), and name it in your report to the owner: the gate, the outcome and each criterion that held. Then go on with Push and draft.

Done when `gates.json` holds an outcome for the gate and Push and draft has opened the draft pull request, or, on a refine of a part-built change, the draft of the first plan gate stands.

## Push and draft

When the plan gate has its outcome, at every outcome (`off` and `skipped` included), the session pushes the branch and opens a draft pull request:

1. Commit `gates.json` with the `idea-to-code:commit` skill, on the change's own branch. The plan record is a plan commit too, made before the push so that the pushed branch carries the record.
2. Push the branch as the `idea-to-code:pr` skill says, and open the draft pull request with that skill: it holds what the draft carries and how it is titled.
3. On a refine of a part-built change (a change with a tests commit or a code commit on its branch), item 2 of this list does not apply: the session pushes nothing and opens no second pull request. The draft of the first plan gate stays, the build resumes at the first open slice, and Ship pushes the branch after the result gate. A refine of a requirement from the final review is such a refine: it pushes nothing either.
4. Then hand on as the After the plan gate and At run sections of the `AUTONOMY.md` of the `idea-to-code:grilling` skill say: a park ends the walk at every value; at `step` the Idea phase names `/idea-to-code:build <change>`.

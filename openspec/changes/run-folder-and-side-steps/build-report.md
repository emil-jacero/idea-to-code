# Build report: run-folder-and-side-steps

Base: main

Working branch: `build/run-folder-and-side-steps`, in a linked worktree. The branch `feat/run-folder-and-side-steps` holds the propose commit only, because the primary checkout keeps it.

## Slices

- S1 The run folder and its state
  - `0907446` test(maintainer): require the RUN.md pointer and run events
  - `1a5edc6` feat(skills): give each run a run folder with its state
- S2 The ledger in the run folder
  - `e57bdcb` test(maintainer): retire the old ledger path and require claims
  - `6a836b6` feat(skills)!: keep the ledger and its claims in the run folder
- S3 Side steps
  - `4e11fc1` test(maintainer): retire side-step scratch folders and self-numbering
  - `e4c4a8f` feat(skills)!: name each side-step folder from the session
- S4 Captures wait in the run folder
  - `7e3c837` test(maintainer): require the capture rule in domain-modeling and propose
  - `6ea8618` feat(skills): hold glossary and ADR captures in the run folder
- S5 Trial of two runs side by side (no tests commit: its seam is a trial run)
  - `0bb20dd` docs(openspec): record the trial of two runs side by side

## Owner answers in this build

- Test command: `python3 -I -B maintainer/check_tree.py`. Test file: `maintainer/check_tree.py`. Check command: the tree check, then `python3 -I maintainer/check_page.py`. The config names none of these.
- S5: first a stop before the slice, for a trial by hand. Then the owner chose a headless trial: `claude -p` sessions with the plugin of this branch, with the sub-agent as stand-in owner. The evidence and its limits are in `evidence/trial.md`.

## Assumptions of the writers

S1:
- Check 7 refuses the word "main" in `skills/`. What do the skills call the checkout root? "The primary checkout", the first `worktree` line. `WORKFLOW.md` and `README.md` say "main checkout".
- Does `name` in `run.yaml` change at the rename? Yes, propose sets it to the change name.
- A folder of the change name exists at the rename? Propose renames nothing and asks the owner.
- A command goes on after its own `stopped` in the same session? It appends a new `started` first.
- A failed fast-path check of propose? It writes only the `stopped` event, with the check as its note.
- Build finds the change already built? It appends `stopped` with a note, not `ended`.
- Does the run-in-work question get a ledger entry? No, it comes before any write.
- Where does a run start? Before step 1. Build and verify start it after they select the change.
- `CREDITS.md` gets one sentence for `RUN.md` in the grilling row, though no S1 task names it.
- `workflow.html`: "Explore writes no file." became "Explore commits no file."

S2:
- "Resume or new name" stands in the start paragraph of explore, before the run-in-work question of `RUN.md`.
- A resumed explore learns which claim changed from the `stopped` note of propose. No new ledger field.
- A claim with a side-step folder as its source keeps its mark (an accepted risk of the design).
- The last line of explore names `/idea-to-code:propose <name>`.
- Propose lists the runs with `ls "$M"/.i2c/runs/*/questions.yaml` when no name is given.

S3:
- The side-step folder rule has one home: the section "The folder of a side step" in `RUN.md`.
- A side step that starts after the change folder exists but before propose moves the ledger writes into the `evidence/` beside the ledger. Propose then moves it.
- A brief that names no folder has no fallback.
- A claim takes the same relative folder path in `source` as an entry in `evidence`.
- The grilling row of `CREDITS.md` and the `RUN.md` line of `WORKFLOW.md` changed too.

S4:
- Inside a run means: a step command printed its `Run folder:` line in this session.
- A capture file is named `captures/<term-or-decision>.md`.
- A write to two files is two captures.
- The capture step of propose is a new step 7. Steps 7 to 9 became 8 to 10.
- A capture for a file that exists holds only the text to add.
- Text that the change made false was fixed outside the named files: step (d) of `slice-build`, `grilling/SKILL.md`, the domain-modeling row of `CREDITS.md`, four places in `WORKFLOW.md`, one in `workflow.html`.

## Bugs, fix slices and leads

- Bug fixed (S2 writer, in S1 text): `RUN.md` had no rule for a run folder that exists but holds no `run.yaml`, which the `mv` line of `README.md` leaves. One sentence now covers it.
- Lead (S2): explore started with the name of a change that propose already wrote finds a run folder with no ledger. No text covers that case.
- Lead (S4): `Target: ADR folder` does not say which ADR folder to use in a repo with several contexts.
- Leads (S5 trial, see `evidence/trial.md`):
  - Propose ran a runnable check inline and cited its result with no side-step folder. The text does not say where a quick lookup ends and a side step begins.
  - One explore session did not run the fresh-base lines, but reported a fresh base.
  - Explore wrote and removed a helper script in `/tmp`.
- No fix slice.

## Tests

- Disputed tests: none.
- Guard test: `CAPTURE-ASK` (S4) keeps the question in `slice-build` on files that propose wrote. It guards "slice-build still asks about the files that propose wrote".
- S5 has no tests commit, red check or test lock: its seam is a trial run.

## Base and checkout failures

None. Both commands passed on the base before S1.

## Failed checks

None. Every red check was red for the right reason on the first test writer, every test lock held, and every test command and check command passed on the first run.

## Stops

- Before S5, on the owner's answer: a trial by hand. On the next answer the same session ran the trial headless, and the build went on. No resume.
- After the trial, on the owner's word: a pause before the S5 commit.

## Notes

- The title of `7e3c837` has 73 characters, one over the default limit. The flow does not amend.
- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`). Commits carry the `Co-Authored-By` line of the repo's history.
- Check command: `python3 -I -B maintainer/check_tree.py`, then `python3 -I maintainer/check_page.py`. Both passed at every code commit.

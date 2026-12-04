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

## Fix round

The fix round of the verify run of 2026-12-04. Base: main. Verify rules: none, by hand.

### Findings

- **A kept side step during propose.** Route: Owner, then Test first. The spec said "in the change folder" from the moment the change folder exists, and `skills/grilling/RUN.md` says "in the folder that holds the ledger". The owner's answer: change the spec to the skill text. Outcome: `specs/side-steps/spec.md` holds the new rule with one scenario for each side of the move; three guard tests; stale text corrected in `proposal.md`, `design.md` (S3), `WORKFLOW.md` and `workflow.html`. Closed.
- **A claim from a file that git does not track.** Route: Test first. `git diff --quiet <read_at> -- <file>` exits 0 for such a file, so the claim was never looked up again. Outcome: `skills/grilling/LEDGER.md` first runs `git ls-files --error-unmatch -- <file>`, and looks such a claim up again at every check; the same rule in `WORKFLOW.md` and `design.md`. Closed.
- **A capture in build or verify.** Route: Owner, then Test first. A capture waited in every step of a run, and no step after propose reads `captures/`. The owner's answer: a capture waits only while a propose still follows. Outcome: `specs/run-folder/spec.md` holds the new requirement "A capture waits only while propose can still write it"; `skills/domain-modeling/SKILL.md` writes a capture in explore and in propose until propose has written the captures, and the repo file at once in every other case; `skills/prototype/SKILL.md` and `skills/research/SKILL.md` take the one wording of "inside a run"; the same rule in `skills/CREDITS.md`, `skills/slice-build/SKILL.md`, `WORKFLOW.md`, `workflow.html` and `design.md` (the text of the captures and S4). Closed.
- **The attribution line on the 11 commits of the build.** Route: Past commit. The commit rules of the repo default to no attribution line. The owner's answer on each commit: keep it as it is. Closed by the records below.
- **The title of `7e3c837` has 73 characters.** Route: Past commit. The rule is a first line under 72 characters. The owner's answer: keep it as it is, in the same question as the attribution line of that commit. Closed by its record below.

### Commits of the round

- `b8947e2` test(maintainer): require the untracked-source and capture-wait rules (`Tests-For: verify`; it carries the two spec edits)
- `b19d884` fix(skills): bound the capture wait and recheck untracked sources

### Tests

- Red for the right reason, 8 lines: `LEDGER-UNTRACKED` and `LEDGER-EVERY-CHECK` in `skills/grilling/LEDGER.md`; `CAPTURE-WAIT` and `CAPTURE-AT-ONCE` in `skills/domain-modeling/SKILL.md`; `IN-A-RUN` in `skills/prototype/SKILL.md` and `skills/research/SKILL.md`; the retired string "a step command of the flow is at work" in the same two files.
- Guard tests, each with a passed break check: `SIDE-KEPT-RUN` and `SIDE-KEPT-CHANGE` in `skills/grilling/RUN.md` (scenarios A side step of explore, A side step before propose has moved the ledger, A side step after propose has moved the ledger); `SIDE-KEPT-MOVE` in `skills/propose/SKILL.md` (propose moves them with the ledger); `IN-A-RUN` in `skills/domain-modeling/SKILL.md` (scenario A term is captured outside a run).
- The test lock held against `b8947e2`. The test command passed after the code writer: 15 checks, 0 failed.

### Questions to the owner

1. Where does a kept side step write between the moment propose creates the change folder and the moment it moves the ledger? Answer: change the spec to match the skill text.
2. What happens to a glossary term or a decision record that the owner approves during build or verify? Answer: captures wait only while a propose still follows.
3. One question for each of the 11 commits of the build: does the commit stay as it is? Answer for each: keep it as it is.
4. What happens with the gap that no commit of build or verify carries a term approved there? Answer: leave it for a later change.
5. What happens with the gap that verify does not review a decision record written in verify? Answer: leave it for a later change.

### Assumptions of the writers

- Test writer: `skills/grilling/RUN.md` is the seam of the side-step folder rule, though the S3 seam line does not name it. The `domain-modeling` wording of "inside a run" is the one wording. The words of the untracked-source test come from the finding, because the delta spec has no scenario for such a file.
- Code writer: inside a run, the step is the step command that printed its `Run folder:` line last, also after that command has ended. A missing file and a file outside the repo count as "git does not track". A claim whose source is a side-step folder keeps its mark. The page does not need the claim rule.
- The session added the two new scenarios of the captures to the S4 Delivers line of `design.md`.

### Leads

- Bugs that the code writer left, both in text that `main` has too, and both left for a later change on the owner's answer: no commit of build or verify carries a term or a decision record approved there; verify does not review a decision record that verify itself writes.
- `specs/question-ledger/spec.md` has no scenario for a source file that git does not track. The rule follows from "differs between the commit of the claim and the checkout".
- Propose with a description takes the ledger of the only waiting run.
- The trial did not run the stop on a changed mark, the rename, the captures end to end, the question on several runs, a resume or a new name.
- `skills/grilling/RUN.md` says the rename comes "before its next write to the run", and propose renames in step 6.
- A run in work has no Done when line, and step 2 of propose still says "check four things, read-only".
- `skills/grilling/RUN.md` repeats the write rule of `LEDGER.md`.
- `skills/research/SKILL.md`: "of the run folder" can be read as bound to the kept note too.
- `maintainer/check_tree.py`: a second `read_at:` key, a twin of `SIDE-SCRATCH`, and a stale comment above `RUN_EVENTS`. `skills/prototype/UI.md` uses `$W` across shell calls. The "start the run" paragraphs of the step commands have no number.

### Rules and checks

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`). The commits of this round carry no attribution line, by the default of the commit rules.
- Check command: `python3 -I -B maintainer/check_tree.py`, then `python3 -I maintainer/check_page.py`. Both passed at the fix commit. Not run at the tests commit.

### Answers

- Answer: past | c1f568a1414ed6f72618cae194f1dda70b335d53 | keep | attribution line, the repo default is none | 2026-12-04T12:32Z
- Answer: past | 090744681bd70c3918e308d1931a4020999761e6 | keep | attribution line, the repo default is none | 2026-12-04T12:35Z
- Answer: past | 1a5edc6c018302c37a6735389e7cc09f13e0e23f | keep | attribution line, the repo default is none | 2026-12-04T12:35Z
- Answer: past | e57bdcbed5589e7f92ba3ba33485ad78a7b3e113 | keep | attribution line, the repo default is none | 2026-12-04T12:35Z
- Answer: past | 6a836b658aa7c2c5a6e4475c46bb941cc0fa3b15 | keep | attribution line, the repo default is none | 2026-12-04T12:36Z
- Answer: past | 4e11fc15bfdfa595173034d68d71ac13f52fdb52 | keep | attribution line, the repo default is none | 2026-12-04T12:36Z
- Answer: past | e4c4a8f2d9c5bb63414ecc13ba5bd8d9d528afe0 | keep | attribution line, the repo default is none | 2026-12-04T12:37Z
- Answer: past | 7e3c837a3c881ba135074547906dd85053f35564 | keep | attribution line, the repo default is none, and a title of 73 characters, the rule is under 72 | 2026-12-04T12:38Z
- Answer: past | 6ea8618d709913e4946e38315c92f030de63b4e1 | keep | attribution line, the repo default is none | 2026-12-04T12:39Z
- Answer: past | 0bb20ddf2fa27003127f2ddd3388c117cd50ec48 | keep | attribution line, the repo default is none | 2026-12-04T12:41Z
- Answer: past | a4cbc0eb45f89f4284dba08fe761777e2dcf74e3 | keep | attribution line, the repo default is none | 2026-12-04T12:42Z

# Build report: guided-review-stopped-on-you

Base: main

## Slices and commits

- **S1, a waiting gate stands under Stopped on you (text only).**
  - `8b3c1ec` feat(inbox): mark a waiting gate as stopped on you, with the trailer `Text-Only: S1`. Tasks 1.1 to 1.3.

The slice is a slice of text only: its row of the seam map says `Not proven by a test`. So the build ran no test writer, no red check and no test lock, and made no tests commit. One code writer wrote the text, and it loaded the `writing-for-agents` skill before its first edit.

Where each task is done:

- 1.1: the section `## A gate that waits` of `skills/inbox/SKILL.md`, after `## The question block`.
- 1.2: step 3 of Apply a gate in `skills/owner-gate/SKILL.md` (a new item of its list) and step 4 (the paragraph The item of the gate). A search of that file for `Stopped:` finds nothing.
- 1.3: the check command exits 0.

## Assumptions

Each assumption with the question it answered.

- **S1 code writer.**
  - Where does the pointer of step 4 of the owner-gate skill stand? Before the paragraph Review after feedback, because it applies to every verdict.
  - How is the id of an item written? As `<message id>/<key>`, as the interface sheet and the live check write it.
  - Does the form of the item need a line that forbids something? No: the section gives the form and the `Replaces:` rule as sentences.
- **Docs writer.**
  - Where does the new text of `docs/reference/optional-parts.md` stand? In the section on the owner gates, after the paragraph on a gate with Plannotator on and before the paragraph on the build-or-park question.
  - Does `docs/reference/idea.md` need the withdrawal of an open build-or-park question? Yes: it states the same rule as `docs/reference/optional-parts.md`.

## Bugs, fix slices and leads

None. The code writer reported no departure from a choice of the agent, no bug fixed and no bug left. The build added no fix slice.

## Disputed tests

None. The slice has no tests.

## Guard tests

None. The slice has no tests.

## Break checks

None. No behaviour of the change is marked as critical.

## Base and checkout failures

None.

## Failed checks

None. The test command and the check command passed at each run.

## Stops

- Before the build, the session merged `main` into the working branch (`b20de36`), because the verify change and the Ship change had merged since the plan gate. It then checked the plan against them and refined it: the requirement that the item of a new review replaces the item of a review that waits (`a3c3307`). The owner approved the plan gate of the refine on 2026-12-17 (`508daa7`).
- The build itself did not stop.

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: python3 -I -B maintainer/check_tree.py, passed at the code commit and at the docs commit (10 checks, 0 failed)

## Docs

- `669b534` docs(reference): describe the to-do of a waiting gate.
  - `docs/reference/optional-parts.md`, the section on the owner gates: a new paragraph on the to-do of a waiting gate, and the withdrawal of an open build-or-park question at the verdict.
  - `docs/reference/ship.md`, the stage Final review: the review that takes the place of a review that waits replaces its to-do.
  - `docs/reference/idea.md`, the plan gate: the withdrawal of an open build-or-park question at the verdict.
- The docs writer searched `README.md`, `GLOSSARY.md`, `docs/design/`, `docs/decisions.md` and `docs/reference/verify.md` and left them as they are. It did not read `workflow.html` and the files under `diagrams/` in full: its searches found no hit there.
- After the docs commit, `maintainer/test_reference_docs.py` and `maintainer/test_docs_checks.py` passed, and so did the whole suite and the check command.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |

The one slice has no tests, so the table has no row.

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 250 |
| Whole suite and docs | 169.2 |
| Whole suite and docs | 311.2 |

The whole suite ran three times: at Set-up, after the code commit and after the docs commit. Each run passed: 49 test files, 0 failed, 0 errored.

## Fix round

Base: main.

### Round 1, after pass 1

Pass 1, full, `aee3266..3cb7208`: 3 findings of the change, 2 leads (debt entries D159 and D160), no item outside the change.

| Finding | Route | Outcome | Where it is done |
| --- | --- | --- | --- |
| F3: the doc said that the thread stands under "Stopped on you" while the gate waits, also after a Done on the to-do with no verdict | docs | fixed | `030e198`: `docs/reference/optional-parts.md` says that the thread stands there while the to-do is open, and that after a Done, a Can't do it or a Skip with no verdict the agent says once that the verdict is still owed, sends no new to-do, and the thread leaves "Stopped on you" |
| F4: the reason of a ledger entry named a line of the owner-gate skill with no commit | fix | fixed | `3e3fb09`: the decision is recorded again with `ledger.py replace`, and its reason names the commit `013faa9`. The ledger deletes no entry, so the earlier entry stays in `questions.yaml` with the status `replaced` |
| F5: `decisions.md` printed the same reason with no commit | fix | fixed | `3e3fb09`: the tool printed `decisions.md` again from the new entry |

The fix of F4 and F5 is one call of the ledger tool. The session made it itself, with no code writer, because only the ledger tool writes the ledger. The decision is the same as before, so `decisions.md` now lists it under Changed in the build with the same text before and now.

No question went to the owner. No past commit and no test-lock finding came up, so no record line goes under Answers.

**Commits of the round:**

- `3e3fb09` fix(openspec): name the commit of a cited line in the ledger. The round has no tests commit, and the whole suite passed before it: 49 test files, 0 failed.
- `030e198` docs(reference): correct when a gate leaves stopped on you. The test command and the check command passed after it.

**Assumptions of the writers:**

- Docs writer: "no longer stands under Stopped on you" covers the thread after a Done, a Can't do it or a Skip, because the skill keeps the thread there only while the item is open. The sentences that the change added to `docs/reference/ship.md` and `docs/reference/idea.md` make no claim on "Stopped on you" and stay as they are.

**Leads:** the 2 of pass 1, each a debt entry. They start no fix.

- D159: the evidence script `find_ctx.py` takes five positional values with no names.
- D160: the rules of the to-do of a waiting gate are restated in three reference docs beside their one home in the `inbox` skill.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at `3e3fb09` and `030e198` (10 checks, 0 failed)

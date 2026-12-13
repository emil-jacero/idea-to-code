# Build report: tracking-item

Base: main

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A workspace names its tracker at version 6 | `2ea5725` test(setup): cover the workspace tracker and config version 6 | `9993e59` feat(setup): accept workspace.tracker at config version 6 |
| S2: A run of the workspace writes a tracking item | `4e62379` test(tracking): cover the item form and its write from a workspace run | `92d82d5` feat(tracking): add the skill and write an item from a workspace run |
| S3: Setup asks for the tracker of a workspace | `9612939` test(setup): cover the tracker question of a workspace | `c85178a` feat(setup): ask the tracker of a workspace and recommend it below |
| S4: A repo run joins a tracking item | `51febba` test(tracking): cover a repo run that joins an item | `2ff71d0` feat(tracking): let a repo run join an item with a Part of line |
| S5: The tick, the close and the Board initiative | `a9ffd24` test(tracking): cover the tick, the close and the board initiative | `34736c2` feat(tracking): tick and close an item on the owner's ask |
| S6: The tracking skill lists the open items and starts the next step | `a0a2e63` test(tracking): cover the list of open items and the pick | `ebd898f` feat(tracking): list the open items and start the next step of a pick |

Docs commits: `3583401` docs(reference): describe the tracking item and the tracking skill, and `082372c` docs(maintainer): move two old anchors to the new tracker headings (the second pass of the docs writer).

Each slice has one tests commit and one code commit; no test correction was needed.

## Before the first slice

- The Build change (emil-jacero/idea-to-code#62, config version 5) merged after the plan was approved. The fresh-base check gave `BEHIND: 1 commits of origin/main are missing` on the working branch, so the session merged `origin/main` into `tracking-item` (`2a811b2`, no conflict).
- The claim check listed 18 claims. A new lookup gave each the same mark, and `claim update` moved each `read_at`.
- The modified requirements of the config-migration delta still held the text of version 4, so the archive would have dropped the scenarios of version 5. The build stopped before the first writer for a refine: each modified requirement was copied again from its text of version 5 with the current version raised to 6, and the requirement "The fifth step changes only the line of the version" joined the modified list (plan commit `4b86a0a`). The owner approved the third plan review, recorded in `a509162`.
- The test command and the check command passed on the merged branch before the first writer: 2741 tests, OK (skipped 8); tree check 19 of 19.

## Assumptions of the writers

S1:
- Which existing tests move to version 6? Every fixture and inline text that stands for the current form; tests of version 5 as an old file stay at 5.
- Who writes the record `maintainer/fixtures/setup-version/6/`? The code writer, under task 1.6: the keys of version 5 plus `workspace.tracker.kind` and `workspace.tracker.place`, with the hashes of version 5.
- Does `--kind workspace` print the move of the tracker? Yes, as a move, as the interface sheet says.
- Does the step to the workspace overwrite an existing `workspace.tracker`? No: it keeps the existing key, as for `openspec_store`.
- Does `examples/i2c.yaml` show a sample of `workspace.tracker`? Yes, as a commented example.

S2:
- Where do the tests find the parts of `ITEM.md`? In sections named as on the interface sheet; the headings of the item's own form stand in a fenced block.
- Which existing tests pin the count of method skills? `test_inbox_skill` and `test_ledger_skill`; both moved to sixteen.
- The test of the record of version 4 compared its hash with the workspace guide of today; it now checks only that the record holds a hash, so that task 2.5 can edit the guide.
- Does the section Not affected stay when no repo is left alone? Yes, with the word `none`.
- How many local skills does `skills/CREDITS.md` count? Seven.

S3:
- Where does each tracker rule of setup stand? The workspace question is one bullet in The path of a workspace; the rule of a repo below stands in The steps.
- Does the reader column of `workspace.tracker.kind` and `.place` in `CONFIG.md` name setup too? Yes, so that the three rows agree.

S4:
- Which file holds the tests of the pr skill? `maintainer/test_idea_skill.py`, which already reads `skills/pr/SKILL.md`.
- Where does the `Part of` rule of the proposal stand? In the track item of `skills/idea/SKILL.md`, where the item is named.
- What form has the line of a repo after the draft? It ends ` · change <name> · <pull request link>`, from the interface sheet.

S5:
- What literal stands for a ticked line? `- [x]`, the ticked box of a task list.
- Where do the rules of the tick and the close stand? In the section Tick and close of `ITEM.md` only.
- Is the sentence that the owner may tick and close by hand in scope? Yes, it is part of the requirement.

S6:
- Which texts count as the start of a session? Every file under `hooks/`, `.claude-plugin/hooks.json` and the first act of the worker skill; two guard tests read them.
- How strict is the count `2 of 5 repos merged`? The form `<n> of <m> repos merged`.
- How is the count worked out? The lines of `## Repos, in merge order` that hold `- [x]`, against all of them.

Docs pass:
- Is the heading "A tracker issue for several repos" renamed? No: `maintainer/test_reference_set.py` requires it, so the heading and its anchor stay, and the prose says "tracking item".

## Bugs, fix slices and leads

- No bug fixed, no fix slice.
- Lead for verify: the two new bullets of `skills/inbox/SKILL.md`, The Board, say "item" where the inbox skill would read better with "tracking item".
- Lead for verify: the spec does not say what the pick does when the first line that is not merged names a change with no open draft pull request; no scenario covers it.

## Disputed tests and guard tests

- No disputed test.
- Guard tests:
  - S4 `TestAnEditOfOneLine.test_guard_no_script_and_no_hook_writes_an_item`: No script and no hook writes a tracking item.
  - S6 `test_guard_no_hook_of_the_plugin_lists_the_items` and `test_guard_the_first_act_of_a_worker_lists_no_items`: A session starts.

## Failures and checks

- No base failure and no checkout failure.
- No red check, test lock or check command failed, and the test command passed before each code commit.
- The test command failed once after the first docs commit `3583401` (2875 tests, 1 failure): `maintainer.test_check_page` `test_anchor_map_moves_each_old_anchor_to_a_reference_heading`, because the anchor map `maintainer/designs/workflow-md-anchors.md` still pointed the old anchors `#opening-the-issue` and `#closing-the-issue` at headings that the docs pass removed. A fresh docs writer pointed the two rows at `optional-parts.md#writing-the-item` and `#tick-and-close`, in the second docs commit `082372c`. After it, the test command passed: 2875 tests, OK (skipped 8).
- Red checks: S1 163 failures, S2 39, S3 11, S4 21, S5 19, S6 25; every failure an assertion, no error.
- Full suite before each code commit: 2763, 2797, 2807, 2829, 2848 and 2875 tests, each OK (skipped 8).

## Departures from the rules of the build

- The code writers of S1 and S2 ran the whole suite in the background and left a run and wait loops behind; the session stopped them. From S3 on, the brief of each code writer said to run only the modules it touched and the May affect files, in the foreground, and the session ran the whole suite itself before each code commit. The rule says the code writer runs the test command until it passes; the full suite still passed before each code commit.
- The S1 Delivers line does not name the requirement "The fifth step changes only the line of the version", which the refine added to the delta; task 1.3 covers it, and the S1 brief named it.

## Stops

- One stop before the first slice: the refine after the merge of the Build change. The owner approved the third plan review; the build then ran from S1.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules (no repo.rules.commit, so the commit defaults hold)

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed) before each code commit and the docs commit.

## Fix round

Base: main. Verify pass 1 reported 7 findings and 10 leads; the test command, the check command and the test lock passed.

| Finding | Route | Outcome |
| --- | --- | --- |
| D1. `README.md` said setup asks three questions in a workspace | Fix | Now four, with the tracker |
| D2. `diagrams/track-question.svg` showed the old question 3 | Fix | Question 3 reads "Is it part of an open item?" and leads to joining that item |
| D3. `skills/setup/CONFIG.md` named too few readers of `workspace.tracker` and `repo.tracker` | Fix | The tracking skill and the run of the workspace are named |
| D4. `skills/setup/MIGRATE.md`, version 6, said no other file changes, but the workspace guide changed | Fix | The part names the changed line of `## Workspace` and asks the owner before it changes it |
| D5. `profiles/TEMPLATE.md` asked for a label of tracker issues | Fix | Asks which place hosts the tracking items |
| U1. `skills/tracking/ITEM.md` kept `## Not affected` with the word `none`, unasked | Fix | Removed there and in `docs/reference/optional-parts.md` |
| U2. `skills/idea/SKILL.md` wrote the `Part of` line in a code span, unasked | Fix | Written as a plain line |

- No Test first, Owner or Past commit finding; no question to the owner in this round.
- Commit: `aa92623` fix(tracking): correct stale tracker text found by verify.
- Test lock against `5400746`: no test file changed. Full suite before the commit: OK (skipped 8). Check command: 19 checks, 0 failed.
- Leads for the owner (no rule cited): L1 the pick of a line whose change has no open draft; L2 "item" in two inbox bullets; L3 the skill also runs when the user asks for the list; L4 `setdefault` drops the other block's tracker without a line; L5 the step classes and the move blocks repeat one shape; L6 no glossary entry for Tracking item; L7 `WORKSPACE.md` does not point at the Board initiative; L8 the rule that a public tracker names no private repo lives only in the docs; L9 two long docstring lines of `migrate_config.py`; L10 `openspec/verify.md` still holds template comments, from before this change.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules (no repo.rules.commit, so the commit defaults hold)

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed).

## Fix round

Base: main. Verify pass 2 reported 3 findings and 14 leads; the test command, the check command and the test lock passed. The owner answered each finding and picked seven leads to fix in this round.

| Finding | Route | Outcome |
| --- | --- | --- |
| D1. `skills/setup/CONFIG.md` said the current version is 5 | Fix, by the owner's answer | Says 6 |
| U1. `skills/tracking/ITEM.md`, Write an item, offered `repo.tracker` as a place | Fix, by the owner's answer (only a workspace run writes an item) | The place is `workspace.tracker` |
| O1. `migrate_config.py --kind repo` did not list a `## Workspace` section that setup wrote at version 5 | Test first, by the owner's answer (the program also knows the old lines) | `VERSION_5_GUIDE_LINES` holds the two version 5 lines; `template_sections` adds the version 5 form of each section; the current match is unchanged |
| L2. two inbox Board bullets said "item" | Fix, owner's pick | "tracking item" |
| L6. no glossary entry for Tracking item | Fix, owner's pick | New entry; Run of the workspace names it |
| L7. `WORKSPACE.md` did not point at the Board initiative | Fix, owner's pick | The run of the workspace makes one initiative per item |
| L11. the workspace guide said "tracking issue" | Fix, owner's pick | "tracking item"; record `6/hashes.txt` and the version 6 part of `MIGRATE.md` follow |
| L12. `ship.md` put `Part of` after the breaking footer | Fix, owner's pick | `Part of` is the last line of the body before a squash footer |
| L13. `CONFIG.md` left setup out of the readers of `repo.tracker` | Fix, owner's pick | Setup named |
| L14. `setup.md` did not name the tracker recommendation in a repo below | Fix, owner's pick | Named beside the store recommendation |

- Tests commit: `249af30` test(setup): cover the cleanup of a workspace guide of version 5 (`Tests-For: verify`). Red check: 3 tests red on the behaviour, 0 errors; 1 guard green (the current guide is still listed).
- Code commit: `0481c2d` fix(setup): clean up an old workspace guide and fix tracker text.
- Test lock against `249af30`: no test file changed. Full suite before the commit: OK (skipped 8). Check command: 19 checks, 0 failed.
- Assumptions of the writers: the version 5 text lives in the fixture `workspace_guide_v5_in_repo` word for word, because the scratch copy does not last; only version 5 needs an old form, because the guide had one form before this change; a section that mixes a current line and a version 5 line does not count as setup's; the glossary entry avoids "Epic, umbrella issue".
- Leads left by the owner: L1, L3, L4, L5, L8, L9, L10.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules (no repo.rules.commit, so the commit defaults hold)

Check command: `python3 -I -B maintainer/check_tree.py`, passed (19 checks, 0 failed).

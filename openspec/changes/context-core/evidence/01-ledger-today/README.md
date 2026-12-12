# The ledger and log system today (main, 2026-12-12)

Read-only map. Paths are repo-relative; `<home>` is the home folder. L = skills/ledger/ledger.py unless a path is given. "Fact" = read in a file; "Judgement" = mine.

## 1. The data model

| File | Fields / content | Writer | Reader | Where it lives |
|---|---|---|---|---|
| `questions.yaml` (the ledger) | top: `idea`, `idea_history`, `claims[]`, `critical[]`, `entries[]` (skills/grilling/LEDGER.md:15-60; key order L:50-61). Claim: `id, claim, mark(true/false/open), source, read_at`. Critical mark: `behaviour, criterion(money/lost-data/security/public-contract), why, by, at, dropped_by/why/at`. Entry (~29 keys): `id, type(decision), phase, scope, kind, status, opened_by, replaces, asked(+via/message/key), question, background, options, pros, cons, recommended, reason, stakes, stopped, holds_up, predicted_answer, predicted_outcome, answer{choice,text,why,by,rule,at}, thoughts, evidence, leads_to, doubt, second_look, kept[], observed` | only `ledger.py` (write_ledger L:206-226; "no one edits by hand", SKILL.md:15) | ledger.py (every command), Idea WRITE stage, owner-gate (via decisions.md), slice-build (claims check), verify | Run folder `<home>/.i2c/runs/<project>/<name>/` until the Idea write stage; then moved to `openspec/changes/<change>/questions.yaml`, archived with the change (LEDGER.md:7; WRITE.md:7,22). Change with no OpenSpec folder: no ledger |
| `questions.yaml.sha256` | one hex digest + newline | ledger.py (L:224) | `check` | beside the ledger; moved with it |
| `decisions.md` | generated print: sections Least confident, Changed in the build, Product/Architecture/Program design, Slices and tests, Critical behaviours table (LEDGER.md:85-120; render L:1332-1487) | `decisions` command; re-printed by EVERY ledger write once the file exists (reprint_decisions L:228-233) | owner-gate (plan gate overview opens with Least confident, owner-gate/SKILL.md:48-50), slice-build BRIEFS.md:17,57, `lint`, `check` (must equal print) | starts beside the ledger (run folder), then change folder |
| `run.yaml` | `name, created, autonomy{value(step/run),source(owner/thread)}, events[]{at, step, event(started/ended/stopped), note, session}` (RUN.md:60-72) | only ledger.py: `event`, `rename`, `autonomy set` (write_atomic L:1521) | `event` (A run in work check), `autonomy show`, chief-of-staff SKILL.md:69, hooks/compaction.py:232 (newest event by session) | run folder only; never moved; "stays after the last step" (RUN.md:119) |
| `inbox/<thread>.json` | full Inbox read of a thread | `pull` (save_thread L:762-770), over the old file | nobody found in code but a human / later pull | run folder |
| `compactions/` | one summary file per compaction | hooks/compaction.py:239-250 (not ledger.py) | next session via hook | run folder; nothing removes it (RUN.md:68) |
| `evidence/<nn>-<name>/` | side-step output (research, prototype) | side step session, folder named by the main session (RUN.md:90-110) | cited by `--evidence` of an entry or `--source` of a claim | run folder, moved with the ledger at write stage |
| `scratch/<name>/` | temporary side steps | side step | nobody (moved to evidence/ when cited) | run folder |
| `captures/` | Markdown `Target: <path>` files for ADR/glossary/rule | domain-modeling skill, KEEP.md:17 (not ledger.py) | Idea WRITE.md step 8 writes them into the repo | run folder only until write stage |
| `.ledger.lock` | flock file (L:188-203) | ledger.py | ledger.py | beside the ledger |
| `build-report.md`, `i2c.yaml` | build answers that change nothing stay here (LEDGER.md:158); autonomy fallback chain reads workspace `i2c.yaml` (L:1650-1735) | build / owner | `autonomy show` | change folder / repo |

Run folder location is derived by a 4-line shell snippet copied into skills (RUN.md:14-20), with a fallback move from the old place `.i2c/runs/` inside the checkout.

## 2. The commands

ledger.py: 1,988 lines, 109 top-level `def`/`class`, one file, no package. Rough layout (fact): constants + YAML dump helpers L:1-165, load/lock/write L:165-240, `cmd_*` interleaved with renderers/validators, decisions.md rendering L:1332-1487, events/autonomy L:1490-1740, argparse `build_parser` L:1749-1973 (about 225 lines), `run_cli` L:1975. Commands and renderers are interleaved by feature, not by layer (judgement).

| Command | What it does | Lines |
|---|---|---|
| init | create ledger with the idea | 243-254 |
| claim add / claim update | record or re-look-up a fact with commit `read_at` | 265-285 / 343-365 |
| claims check | list claims whose source changed since `read_at` (git diff) | 386-395 |
| critical add / drop | mark behaviours critical; drop keeps the record | 296-318 / 319-342 |
| ask | write open entry, print the question (chat or inbox form) | 599-613 (helpers 396-598) |
| cards | print Inbox question blocks for open, unsent entries | 614-626 |
| place | record message id + key from an Inbox send | 627-640 |
| pull | read Inbox threads, settle answered entries, save thread JSON; shells out to `plannotator inbox call` (647-760) | 773-809 |
| choice | write a settled agent/rule choice, a `--con` per option not picked | 823-849 |
| doubt | write what could make an agent choice wrong | 850-866 |
| answer | settle an open entry (why rules, second-look mark) | 952-968 |
| replace | new entry replacing a settled one, optional answer | 969-996 |
| drop | retire an open entry | 997-1009 |
| keep | take second-look mark off, append to `kept` | 1010-1036 |
| settled | list open and second-look entries; exit 1 if any | 1160-1176 |
| check | parse, links, hash, decisions.md equals print, history | 1037-1152 |
| lint <change folder> | ids of entries/claims leaking into change files; critical names vs requirements; design.md section order and seam names | 1177-1330 |
| decisions | print decisions.md (exit 1 if agent choices lack a doubt) | 1474-1488 |
| event | append started/ended/stopped to run.yaml | 1533-1574 |
| rename | set name in run.yaml | 1575-1600 |
| idea | change idea wording, old into `idea_history` | 1601-1616 |
| autonomy set / show | write autonomy; resolve run.yaml > workspace i2c.yaml > repo i2c.yaml > default | 1617-1649 / 1709-1737 |

That is 25 leaf commands (22 top-level names). Four groups share one file: ledger entries, claims/critical, Inbox transport, run state (run.yaml + autonomy). The last two do not touch questions.yaml (judgement: they are separate systems in one tool).

## 3. The consumer matrix

Counts are lines matching `ledger|questions.yaml|run.yaml|decisions.md` (case-insensitive).

| File | Refs | Commands / files used | Step |
|---|---|---|---|
| skills/ledger/SKILL.md | 47 | all 25 commands, with examples; phases, why, Inbox round | the manual |
| skills/grilling/LEDGER.md | 16 | form of questions.yaml, claims, scopes, decisions.md, second look, after-the-plan | the schema |
| skills/grilling/RUN.md | 17 | run.yaml, run folder, layout, events, rename, side-step folders; autonomy set | start/end of every step command |
| skills/idea/SKILL.md | 18 | init, claim add/update, claims check, ask, choice, replace, event, autonomy show | Intake, spec sweep, grill, resume |
| skills/idea/WRITE.md | 12 | settled, claim add, check, lint, decisions, critical add/drop, event ended; moves ledger into change; captures | write stage steps 1-12 |
| skills/idea/LEVELS.md | 11 | ask, choice, replace, settled, keep, doubt, critical add | grill by level, second look, end of Program design |
| skills/idea/SECTIONS.md | 1 | ledger entry cited in a "Not proven by a test" row | design.md sections |
| skills/grilling/AUTONOMY.md | 4 | autonomy show / set | before first answer of each step |
| skills/grilling/SEAM.md | 4 | ask, choice | seam decisions |
| skills/grilling/CUT.md, SKILL.md | 1 each | ledger named in passing | cut into slices / grill form |
| skills/build/SKILL.md | 3 | event (started/ended), autonomy show | build start/end |
| skills/slice-build/SKILL.md | 5 | claims check, claim update (change-folder ledger) | step 7 "before the first slice" |
| skills/slice-build/FAILURES.md | 1 | ask, event stopped | build stops (design flaw) |
| skills/slice-build/FIX-ROUND.md | 1 | question form; `replace` per LEDGER.md | fix round, owner answer |
| skills/slice-build/BRIEFS.md | 2 | path of decisions.md put into writer briefs | writer briefs |
| skills/verify/SKILL.md | 4 | event started/ended/stopped, autonomy show | verify start/end |
| skills/owner-gate/SKILL.md | 3 | autonomy show, decisions.md Least confident + Critical behaviours, critical add/drop (owner correction) | plan and result gates |
| skills/inbox/SKILL.md | uses cards/place/pull (names not matched by the grep) | Inbox round | any ask |
| skills/chief-of-staff/SKILL.md | 1 | reads run.yaml of each run | status |
| skills/research, prototype | 1 each | evidence/ folder rule | side steps |
| skills/CREDITS.md | 4 | notes on claims commands | n/a |
| hooks/compaction.py | 2 | reads run.yaml/ledger, writes compactions/ | pre/post compaction |
| docs/reference/idea.md | 42 | prose copy of the Idea phase incl. keep | reader doc |
| docs/reference/README.md | 18 | ledger overview, critical add/drop | reader doc |
| docs/reference/build.md, verify.md; docs/decisions.md | 2, 1, 1 | mentions | reader docs |

No commands/ folder exists. About 26 files outside tests name the ledger; the four heaviest are SKILL.md, LEDGER.md, RUN.md and idea/SKILL.md. Word counts: ledger SKILL.md 3,085; LEDGER.md 3,110; RUN.md 1,903 (8,098 together, all loaded for a grill).

## 4. Tests

| File | Lines | Tests | Style |
|---|---|---|---|
| maintainer/test_ledger.py | 5,363 | 334 | CLI: `subprocess.run(python3 skills/ledger/ledger.py ...)` on temp run folders, temp HOME, `LEDGER_NOW` clock override, throwaway git repos |
| maintainer/test_ledger_inbox.py | 1,132 | 59 | CLI plus the fake `maintainer/fixtures/plannotator_fake/plannotator` (172 lines) |
| maintainer/test_keep_answer.py | 267 | 26 | CLI, second look / keep |
| maintainer/test_ledger_skill.py | 831 | 58 | text checks of skills/ledger/SKILL.md and callers |

Plus ledger mentions in test_pick_up, test_stage_maps, test_idea_skill, test_compaction_hooks, test_chief_of_staff_skill, test_owner_gate_skill, test_skill_links, test_design_flaw, test_writer_context and others (fact: they match the grep). Fixtures: maintainer/fixtures/ledger/ (7 files: strict, old_form, before_critical (+decisions), duplicate_id, other_type, replaced_no_successor). Total about 477 tests in 4 files, 7,593 lines (test code is 3.8x ledger.py). No test imports ledger.py (grep `import.*ledger` finds none; all are CLI). Timing (I ran only maintainer/test_ledger.py with unittest): 334 tests in 82 s, about 0.25 s per test, all subprocess starts. The other three ledger files were not timed.

## 5. Specs (openspec/specs/)

| Spec | Requirements | Ledger mentions |
|---|---|---|
| ledger-tool | 60 | 160 |
| question-ledger | 21 | 48 |
| run-folder | 12 | 14 |
| run-autonomy | 15 | 2 (autonomy rules) |
| side-steps | 7 | 12 |
| idea-phase | 48 | 31 (ledger inside the Idea stages) |
| compaction-hooks | 7 | 2 |
| chief-of-staff 15, slice-build 11, plugin-release 10 | | 1 each |

93 requirements are about the ledger and run folder directly (ledger-tool + question-ledger + run-folder + side-steps). Also maintainer/designs/question-ledger.md (271 lines) is the older design note.

## 6. Adjacent designs not on main

**origin/docs/capture-system** (docs/design/capture-system.md, about 2,950 words, "design in discussion, started 2026-12-06, nothing is built", ideal system with no cost limit). Goal: capture every decision, want, like, correction and fact in every phase and turn each into something that binds the next agent. One append-only log record per input (`type, words, by, source, about, status, output`), kept forever even if it became nothing, across all runs and in the ideal across repos. In-loop capture: skill text for asked inputs (as the ledger does), a hook on every owner message with a small model deciding whether it holds a decision/like/correction, a hook before compaction and at session end, and a sort at each phase end. Out-of-loop capture: read every review (PR comments, annotation reviews, gates, verify findings, reverts) and sort local vs general. A search tool finds similar records; two similar become a candidate for the owner, an "always/never" a candidate at once. Five outputs: spec requirement, decision record, rule, check, glossary term, with a usual input-to-output map. Rules carry `rule, scope, verified by, provenance, owner, predicted, counts, status`. Delivery by path, role and phase through hooks; rules read at review; a broken rule becomes a new correction; a skill keeps the rule set healthy. It replaces the "agent judges similarity" point of maintainer/designs/question-ledger.md. It still uses the old phase names explore/propose.

**origin/build/decision-log-tool**: stale. The 30 commits differ by hash from main, but main holds `67c372c feat(ledger): add a tool ... (#22)` (squash) and `aac1b35 chore(openspec): archive decision-log-tool (#32)`; the change folder is archived at openspec/changes/archive/2026-12-07-decision-log-tool. The branch's ledger.py is a small early version (`git diff --stat main origin/build/decision-log-tool -- skills/ledger` shows 943 lines removed from ledger.py, so main's tool is far larger). No unmerged idea found, though I did not read every commit.

**origin/fix/ledger-trial-findings**: merged. `git log main..` is empty, and main holds `118e805 Merge pull request #3` and its commits. Fully stale (Nov 27).

## 7. Complexity signals

1. Fact: Three prose documents (8,098 words) restate the same rules as the 1,988-line tool and its 60-requirement spec. Examples: second-look rules appear in LEDGER.md, SKILL.md and ledger-tool spec; the form block in LEDGER.md duplicates ENTRY_ORDER in L:50-61. A rule change touches 3 to 4 files plus tests.
2. Fact: The entry has about 29 keys, with 8 of them (`background, pros, cons, stakes, stopped, holds_up, predicted_answer, predicted_outcome`) required by `ask` and hand-checked in code (L:558-598). Judgement: one record type serves questions, agent choices, rule choices, delegated answers, replacements and build-time overrides, so every command branches on kind and `by`.
3. Fact: `decisions.md` is a derived print that every ledger write re-renders (L:228) and `check` compares byte for byte; `decisions` refuses without a `doubt`, but the re-print does not (need_doubt=False). Judgement: a view is coupled to the write path and has two modes of refusal.
4. Fact: Two systems live in one tool: the question ledger (questions.yaml + hash) and run state (run.yaml, autonomy, rename, with a config fallback chain reading i2c.yaml files, L:1650-1735). They share only `--run`.
5. Fact: Where the ledger lives changes mid-run (run folder, then change folder after the write stage, then archive), so `--run` means two different folders and skills must say which (SKILL.md:9; slice-build step 7 uses the change folder). The run-folder snippet is copied in prose, 4 shell lines, plus an old-place migration.
6. Fact: Legacy: `OLD_PHASES` explore/propose still read, `old_form` and `before_critical` fixtures, "an entry from before holds none" caveats throughout LEDGER.md. Judgement: migration clauses are a large share of the prose.
7. Fact: Inbox transport (`ask --format`, `cards`, `place`, `pull`, `call_plannotator`, ~230 lines, subprocess to an external CLI, 59 tests with a fake binary) is coupled to the ledger's entry fields (`asked.via/message/key`). The agent must call 3 commands around its own Inbox send.
8. Fact: Tests are CLI-only, 477 tests in 4 files, test_ledger.py 5,363 lines with a header listing assumptions per slice; single-file ledger.py has no import seam. Judgement: tests are the only module boundary, so the design cannot be refactored without rerunning a subprocess-heavy suite. Also: `captures/`, `inbox/*.json`, `compactions/` have no schema or reader in the tool (judgement: unowned parts of the data model).

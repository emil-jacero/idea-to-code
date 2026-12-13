# Phase 3: Verify

Verify checks the built change against the repo's checks, its written rules and the change folder.
The verify command, `/idea-to-code:verify`
([`skills/verify/SKILL.md`](../../skills/verify/SKILL.md)), starts it, in a fresh session at `step`. Every slice closed
on the working branch goes in, with nothing pushed but the plan commits and `build-report.md` committed. A verified
change comes out, or an open finding put to the owner
([Stage 5: Fix round](#stage-5-fix-round)).

The agent runs verify: a fresh session at `step`, a fresh sub-agent at `run`, plus fresh writers in the fix round. The owner acts
only on a condition: starts verify in a fresh session at `step`; reviews
the default-on result gate when its criteria hold ([Owner gates](optional-parts.md#owner-gates));
and answers any fix-round question or stop of a stage below.

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Repo checks](#stage-2-repo-checks)
3. [Stage 3: Review](#stage-3-review)
4. [Stage 4: Report and verdict](#stage-4-report-and-verdict)
5. [Stage 5: Fix round](#stage-5-fix-round)
6. [Stage 6: Result gate and hand-off](#stage-6-result-gate-and-hand-off)

![Verify stages](../../diagrams/verify-stages.svg)

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change name, or the active changes of the repo. |
| Who acts | The agent; the owner starts verify and picks the change when several are active. |
| Checks | No script check. |
| Comes out | The change to verify and a started run, in a fresh session. |
| Stops for the owner | No change is named and several are active; the run is in work. |

1. At `step`, the owner starts verify in a fresh session. At `run`, a fresh sub-agent runs it.
2. If no change is named and several changes are active: the session asks the owner which change
   to verify.
3. The session starts the run in its run folder ([The run folder](README.md#the-run-folder)). If
   the last event of the run is `started`, it asks the owner one question first: go on, or stop.
4. The verify command runs the repo checks and the review itself
   ([Stage 2: Repo checks](#stage-2-repo-checks), [Stage 3: Review](#stage-3-review)), and
   OpenSpec's `openspec-verify-change` for the comparison of code against specs, design, and
   tasks.

> [!IMPORTANT]
> **Stops for the owner when:**
> - no change is named and several changes are active: which change to verify;
> - the run is in work: go on, or stop.

## Stage 2: Repo checks

| | |
| --- | --- |
| Runs | Always |
| Goes in | The working branch and the repo's OpenSpec config. |
| Who acts | The agent. |
| Checks | The test command; the check command; the slice check script, if configured; the whole-branch test-lock check, in a repo with specs; the review of each added or changed ADR. |
| Comes out | The result of each check; each failure is a finding. |
| Stops for the owner | No default branch matches; `i2c.yaml` names no test command (or no check command in a repo without specs). |

1. The session resolves the default branch, as in the stage Set-up of the build
   ([Stage 2: Set-up](build.md#stage-2-set-up)), and names it `Base: <branch>` in its report.
2. The session runs the test command and the check command.
3. Optional: The session runs the configured slice check script
   ([Stage 3: Tests first](build.md#stage-3-tests-first)).
4. In a repo with specs, the session runs the whole-branch test-lock check (below).
5. If the change adds or changes an ADR: verify reviews it
   ([Glossary and decision records](idea.md#glossary-and-decision-records)).

> [!NOTE]
> At verify, the test lock checks the whole working branch (`<default branch>..HEAD`), with or
> without check scripts: no commit without a valid `Tests-For` trailer (slice name or `verify`)
> or a `Text-Only: S<n>` trailer (the one commit of a text-only slice) may touch a test file, and no uncommitted test-file change may sit in the tree
> ([`CHECKS.md`, Test lock at verify](../../skills/slice-build/CHECKS.md#test-lock-at-verify)).
> Because the flow never amends, an offending commit stays in history and only the owner's answer
> (keep or restore, recorded with its full hash in `build-report.md`) clears it for later passes.
> An uncommitted test change is never answered away. A recorded base failure stays non-blocking
> only if it still fails on the default branch.

> [!IMPORTANT]
> **Stops for the owner when:**
> - no default branch matches ([Stage 2: Set-up](build.md#stage-2-set-up));
> - `i2c.yaml` names no test command (or no check command in a repo without specs, [A repo without
>   specs](optional-parts.md#a-repo-without-specs)).

## Stage 3: Review

| | |
| --- | --- |
| Runs | Always |
| Goes in | The diff of the working branch, the repo's verify rules file and the change folder. |
| Who acts | The agent. |
| Checks | The repo's verify rules (the code review and the check for unasked work); OpenSpec's comparison of code against specs, design, and tasks. |
| Comes out | The findings of the review and of the comparison. |
| Stops for the owner | None |

1. The session applies the repo's verify rules file where it exists
   ([The verify rules file](#the-verify-rules-file); [Steering verify](setup.md#steering-verify)).
2. If the repo has no verify rules file: the session loads `code-review` once and checks for
   unasked work by hand.
3. Optional: With user stories, the session runs the user-story check
   ([The change folder](idea.md#the-change-folder)).
4. The docs check reads each doc that the diff touched or that names a changed thing.
5. OpenSpec's `openspec-verify-change` compares code against specs, design, and tasks.

### The verify rules file

The *verify rules file* (`openspec/verify.md`, never written by OpenSpec) holds the repo's own
verify rules and two verify checks:

- **The code review.** `idea-to-code:code-review`
  ([`skills/code-review/SKILL.md`](../../skills/code-review/SKILL.md)) reviews the change once per
  verify run against the repo's *written standards* (guide, standards files, and
  `repo.rules.written_standards` of `i2c.yaml`) and a fixed smell baseline only It is callable by hand.
- **The check for unasked work.** Every added behaviour must be asked for by a requirement,
  scenario, task, or Done when line; any unasked behaviour is a finding.

> [!NOTE]
> **Optional:** With user stories, the user-story check is a verify check too (the user-stories
> callout in [The change folder](idea.md#the-change-folder)).

> [!NOTE]
> **Open:** A repo whose verify rules file does not call the code review gets no code review at
> verify. The load by hand holds only in a repo with no verify rules file. Until this is decided,
> the profile records which repos have a verify rules file without the code review.

## Stage 4: Report and verdict

| | |
| --- | --- |
| Runs | Always |
| Goes in | The results of the repo checks, the review and the comparison. |
| Who acts | The agent. |
| Checks | No script check. |
| Comes out | The report to the owner, and the verdict: passed, or findings for the fix round. |
| Stops for the owner | None |

1. The session writes its report as text to the owner on every pass (including the second pass
   after a fix round), naming `Base: <branch>` and any previously answered offences or past-commit
   findings, before starting a fix round or result gate.
2. If no finding is open: verify passes.
3. If findings are open: one fix round runs ([Stage 5: Fix round](#stage-5-fix-round)).

> [!NOTE]
> A lead that the report lists does not keep verify from passing. This is a default
> ([The rules of every phase](README.md#the-rules-of-every-phase)): a rule of the repo guide may
> say that a listed lead is an open finding.

## Stage 5: Fix round

| | |
| --- | --- |
| Runs | Only when verify reports an open finding, or the owner asks for a round at the result gate |
| Goes in | The findings of the report. |
| Who acts | The agent: the session sorts and commits, fresh writers do the work; the owner answers each question of the round. |
| Checks | The red check; the test-lock check; the test command; the check command, which `commit` runs; verify once more. |
| Comes out | The fix commits, the round's report appended to `build-report.md`, and a second verify. |
| Stops for the owner | Each unanswered test-lock offending commit (keep edit or restore test); each unanswered past-commit finding (keep or stop); each question of [The fix round](#the-fix-round). |

1. The verify session loads `slice-build`
   ([`skills/slice-build/FIX-ROUND.md`](../../skills/slice-build/FIX-ROUND.md)) and sorts each
   finding into one of five routes ([The fix round](#the-fix-round)).
2. The session puts each Owner finding and each Past commit finding to the owner.
3. The round runs its five parts in order, for the Fix and Test first findings.
4. The session appends the round's report to `build-report.md`, commits it alone, and runs verify
   once more ([Stage 4: Report and verdict](#stage-4-report-and-verdict)).

> [!IMPORTANT]
> **Stops for the owner when:**
> - each test-lock offending commit is unanswered: keep the edit, or restore the test;
> - each past-commit finding is unanswered: keep, or stop;
> - a question of [The fix round](#the-fix-round) comes up.

### The fix round

The *fix round* is the single round after verify that resolves findings. The verify session loads
`slice-build` ([`skills/slice-build/FIX-ROUND.md`](../../skills/slice-build/FIX-ROUND.md)): fresh
writers do the work, the session commits, the retry defaults of
[When a part fails](build.md#when-a-part-fails) apply, and no bug becomes a fix slice.

The session sorts each *finding* into one of five routes:

- **Fix:** cites something written (unticked task, unmet requirement/scenario, unasked behaviour,
  or breached written standard; also a failed test or check command). Inside a change, refactoring
  happens only as a Fix finding citing a written standard.
- **Test first:** a Fix finding needing a test added or changed before production code.
- **Owner:** needs a spec change, is unasked behaviour worth keeping, is an unanswered base
  failure, or is a verify test-lock offence (restoring a test adds a `Tests-For: verify` tests
  commit; keeping records the answer in `build-report.md`).
- **Lead:** a smell with no cited rule, listed in the report only.
- **Past commit:** a commit-message rule breach in history (never amended; owner chooses keep,
  recorded in `build-report.md`, or stop, leaving it open).

Owner answers for `lock`, `past`, and `base` findings are recorded under `### Answers` in
`## Fix round` of `build-report.md`
([`CHECKS.md`, Answers in the build report](../../skills/slice-build/CHECKS.md#answers-in-the-build-report)).

![The fix round sorts each finding into one route, puts each Owner finding and each Past commit
finding to the owner, and runs the Fix and Test first findings in five parts.](../../diagrams/fix-round.svg)

*Figure:* The fix round sorts each finding into one route, and runs the Fix and Test first
findings in its five parts.

The round runs five parts in order:

1. One fresh test writer adds tests for Test first findings; red check runs; session makes a
   `Tests-For: verify` tests commit (carrying any owner-approved spec edits on the round's first
   commit).
2. One fresh code writer fixes every Fix and Test first finding across every matching place in the
   diff, with test files locked at the starting commit.
3. The test-lock check runs against that commit.
4. The test command passes; the session ticks each task box whose place the code writer's report
   gives, and commits the fix.
5. The session appends the round's report (findings, commits, questions, leads, `Project rules:`,
   `Check command:`, and any `lock`/`past`/`base` answers) to `build-report.md`, commits it alone,
   and runs verify once more.

An owner answer requesting a fix moves the finding to Fix; keeping unasked behaviour updates the
delta spec and closes it; changing the spec updates the delta spec and routes to Test first. Only
one fix round runs per verify (apart from a round triggered by the owner at the result gate;
[Owner gates](optional-parts.md#owner-gates)).

> [!IMPORTANT]
> **Owner:** The session puts each of these to the owner as one question:
> - a tests commit of an earlier fix round at the end of the working branch, before sorting;
> - each Owner finding other than a test-lock offence or past-commit finding (those are asked as
>   the frame of this stage says), before the code writer starts;
> - every bug on a `Bugs left` line;
> - any finding still open after the second verify ([Stage 2: Pull
>   request](ship.md#stage-2-pull-request) says what this blocks);
> - any stop from [When a part fails](build.md#when-a-part-fails), a failed check command on
>   `build-report.md`, or a handed-back owner decision.

> [!NOTE]
> **Optional:** A repo without specs ([A repo without
> specs](optional-parts.md#a-repo-without-specs)) changes verify and the fix round.

> [!NOTE]
> **Example:** Tests, check command, slice check, test lock, and OpenSpec comparison pass. Code
> review finds one written-standard breach (error text inline instead of in `upload/messages.py`)
> and one smell with no cited rule (Primitive Obsession). In the fix round, the breach is Fix and
> the smell is a lead. A fresh code writer moves the message to `upload/messages.py` with tests
> locked; test lock and `pytest` pass; commit 6 lands the refactor and commit 7 appends the fix
> round to `build-report.md`. Verify reruns, sees only the lead, and passes.

## Stage 6: Result gate and hand-off

| | |
| --- | --- |
| Runs | Always |
| Goes in | A passed verify. |
| Who acts | The agent; the owner at the result gate when its criteria hold. |
| Checks | No script check. |
| Comes out | A verified change, ready for the last phase. |
| Stops for the owner | Optional: at the result gate, when its criteria hold. |

1. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), the result gate
   follows a passed verify, and may stop for the owner.
2. The session appends `ended` to `run.yaml` and names the next phase, Ship
   ([`ship.md`](ship.md)). No step command starts Ship; at `run` the session ships by itself.

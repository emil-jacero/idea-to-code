# Phase 3: Verify

Verify checks the built change against the repo's checks, its written rules and the change folder.
The verify command, `/idea-to-code:verify`
([`skills/verify/SKILL.md`](../../skills/verify/SKILL.md)), starts it, in a fresh session at `step`. Every slice closed
on the working branch goes in, with nothing pushed but the plan commits and `build-report.md` committed. A verified
change comes out, or an open finding put to the owner
([Stage 5: Fix round](#stage-5-fix-round)). Verify ends at its verdict: it applies no owner gate, pushes nothing and marks no
pull request ready. The result gate is the first stage of Ship
([Stage 1: Final review](ship.md#stage-1-final-review)).

The agent runs verify. The session that runs the command runs no check of a pass itself, in a fresh session and in one that built
alike, a worker included: it starts the sub-agents of a *pass*, one *mechanical sub-agent* and one *reader* for each
reading check, and each records what it finds. Their briefs name the change, the working branch, the pass and its
commits, and nothing of the build. The mechanical sub-agent runs at the size `small` and each reader at the size
`large` ([`MODELS.md`](../../skills/grilling/MODELS.md)). In the fix round the session runs the red check, the test-file check, the whole suite and the test and check commands itself, and the round adds fresh writers. The owner acts
only on a condition: starts verify in a fresh session at `step`, and answers any fix-round question or stop of a stage below.
Verify has five stages and no gate of the owner: the result gate waits at Ship
([Owner gates](optional-parts.md#owner-gates)).

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Mechanical checks](#stage-2-mechanical-checks)
3. [Stage 3: Reading checks](#stage-3-reading-checks)
4. [Stage 4: Report and verdict](#stage-4-report-and-verdict)
5. [Stage 5: Fix round](#stage-5-fix-round)

![Verify stages](../../diagrams/verify-stages.svg)

Each stage starts with the call `context-send stage "<stage name>" --run <run folder>`, which
writes the `stage` record of the run: Intake, Mechanical checks, Reading checks, Report and verdict
and Fix round. The three stages of a pass are called again in every later pass. Mechanical checks
also sends a *stage opener* to the Inbox thread of the run, a diagram of the five stages with the
current one marked, so each pass opens in the thread. The other stages send no opener, and an opener
stops nothing ([The command `context-send`](README.md#the-command-context-send), [The stage
opener](README.md#the-stage-opener)).

A stage starts only when the stage before it is done, with one exception: the readers of Stage 3 start in the same
message as the mechanical sub-agent of Stage 2. Stages 2 to 4 make one pass. After each fix round the next pass runs
them again.

## Passes, finding records and the debt log

A *pass* is one run of the stages Mechanical checks, Reading checks and Report and verdict. The session starts it with
`findings.py pass` of the slice-build skill
([`skills/slice-build/findings.py`](../../skills/slice-build/findings.py)), which prints the number of the pass, its
kind and the range of commits that its readers read. The tool decides the kind, and the session follows it:

- A *full pass* reads the whole diff of the change, from the merge base of the default branch to `HEAD`. The first
  pass of a change is full. A later pass is full when the last full pass recorded at least `repo.verify.full_pass_at`
  findings of the change (3 when the key is absent). A lead and an item outside the change do not count.
- A *scoped pass* reads only the commits after the last commit of the pass before, as `ship.py unseen --base <Base> --since <from>
  --patch` prints them ([`skills/slice-build/ship.py`](../../skills/slice-build/ship.py)), so it reads nothing that the
  default branch brought in a merge. The mechanical checks still run on the whole change on every pass, a scoped pass
  too.

Each sub-agent writes what it finds as a *finding record* with `findings.py add`, and marks its check as run with
`findings.py done`, also when it found nothing. The records of a change stand in `findings.yaml` in the change folder.
A record has one of four kinds:

- **Finding:** it breaks something written, and its `cites` names it: the rule, the requirement, the scenario, the
  CWE id or the owner's answer. Only a finding keeps verify from passing.
- **Lead:** a smell or a suggestion that cites no written rule. It has a type, and it stays in the report.
- **Outside:** something that the reader met outside the change, such as a bug or a stale doc in code that the diff
  does not touch. It has a type.
- **Answered:** an item that the owner answered before, such as a past commit or a base failure, listed and no
  finding.

Each record names its place as a file and a line, except a record of the kind answered, and a finding of the check `host_check` or `merge`, which needs no place (a lead or an item outside the change of those checks still names one), and the commit at which it was written. The type of a lead and of an
outside item is `security`, `code`, `test` or `docs`. The records are the source of the report: no sub-agent writes the
report, and the session prints it with `findings.py report`, and the explained file of the pass with `findings.py explain`
([Stage 4: Report and verdict](#stage-4-report-and-verdict)).

Each record of the kind finding, lead or outside holds a *plain explanation*, the field `plain`: what is wrong and why
it matters, in two to four sentences, for a junior developer who has not seen the code, with no path, no id and no rule
name that needs the code to be understood. The sub-agent writes it with `findings.py add --plain <text>` or
`--plain-file <path>`. A finding needs one, and the call is refused, with exit 2 and nothing written, for a finding with none. On a record of any
kind it is refused for an empty one, one equal to its `--why`, both options at once, and a file that cannot be read. A lead
and an item outside the change get one too, and need none. A record from before the field holds none, and `report` and `explain` work on it as before.

The *debt log* holds each lead, each item outside the change and each finding that the owner chose to keep, so that
debt that no change fixes is not lost. The record tool adds an entry for each of them with the debt tool
([`skills/slice-build/debt.py`](../../skills/slice-build/debt.py)). An entry holds a type (`security`, `code`, `test` or
`docs`), one line of text, the place, one sentence on why, and where it was found: the time, the commit, the project (the folder name of the main checkout, which the debt tool takes
itself), the thread of the run in the Inbox (`thread_id` and `thread_name`, given with `--thread-id` and `--thread-name`
and empty with no thread), and the change, the pass, the check and the record. The thread stands only in the debt log,
in no file of the repo. The log of a project is `<home>/.i2c/debt/<project>/debt.yaml`, shared by
every worktree of the repo, and it writes no file inside the repo. It holds open and picked entries. `debt.py close` moves an open or a picked
entry to `debt.archive.yaml` beside it, as `fixed` or `dropped`, with a reason. `debt.py list` prints the open entries,
by type or by change, or with `--archive` the closed ones; `debt.py list --sorted` prints the open entries in the pick
order, in groups (security first, then one group per file, the file with the most entries first); it takes `--type` and `--change` and refuses `--archive`. `debt.py pick` marks
open entries as `picked`, with the branch of the work and, with `--thread-id` and `--thread-name`, the thread of the run that picks them (`picked: { at, branch, thread_id, thread_name }`, each `null` with no thread), and `debt.py release` puts picked entries back to `open`; a picked
entry stays in the log and `list` leaves it out. `debt.py issue` opens the GitHub issue of one entry and writes its link
into the entry, and `debt.py picked` prints each picked entry with the state of its branch and a proposal (`fixed`,
`release` or `keep`; a pull request closed unmerged gets `release` with no look at the refs, and a branch with no pull request is held when a local branch or a remote-tracking branch of any remote, a remote whose name holds a `/` included, stands). The debt skill ([The debt log](other-roads.md#the-debt-log)) runs these commands for the owner.

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change name, or the active changes of the repo. |
| Who acts | The agent; the owner starts verify and picks the change when several are active. |
| Checks | No script check. |
| Comes out | The change to verify and a started run, in a fresh session at `step` and in the session that built at `run`. |
| Stops for the owner | No change is named and several are active; the run is in work; no default branch matches; no command that the checks need is named. |

1. At `step`, the owner starts verify in a fresh session. At `run`, the session that built starts the sub-agents of
   the first pass by itself.
2. If no change is named and several changes are active: the session asks the owner which change
   to verify.
3. The session starts the run in its run folder ([The run folder](README.md#the-run-folder)). If
   the last event of the run is `started`, it asks the owner one question first: go on, or stop.
4. The session resolves the default branch, as in the stage Set-up of the build
   ([Stage 2: Set-up](build.md#stage-2-set-up)), and names it `Base: <branch>` in its report.
5. If `i2c.yaml` names no command that the mechanical checks need (the test command in a repo with specs, the check
   command in a repo without specs), the session asks the owner one question, with the command that it finds in the
   repo's build files as the recommended answer.

> [!IMPORTANT]
> **Stops for the owner when:**
> - no change is named and several changes are active: which change to verify;
> - the run is in work: go on, or stop;
> - no default branch matches ([Stage 2: Set-up](build.md#stage-2-set-up));
> - `i2c.yaml` names no test command (or no check command in a repo without specs, [A repo without
>   specs](optional-parts.md#a-repo-without-specs)).

## Stage 2: Mechanical checks

| | |
| --- | --- |
| Runs | Always, on every pass |
| Goes in | The working branch and the repo's OpenSpec config. |
| Who acts | The mechanical sub-agent, at the size `small`, started by the session. |
| Checks | The test command; the check command; the slice check script, if configured; the whole-branch test-lock check, in a repo with specs; the examples of the docs (`repo.commands.doc_examples`), if configured; the docs checks by machine; the `Scenario:` and `Fails when:` lines of the added tests; the libraries of the change; the owner's answers on past commits. |
| Comes out | A finding record for each failure, and each check marked as run. |
| Stops for the owner | A failure of the checkout, which the sub-agent reports and the session puts to the owner; the sub-agent starts again after the answer. |

1. The session starts the mechanical sub-agent in the same message as the readers of the next stage, so that they run
   side by side.
2. The sub-agent runs the test command and the check command through the command runner, with the stage name
   `Mechanical checks`. A failure that the default branch has too is a *base failure*: it is a finding unless a
   committed answer of the owner covers it.
3. Optional: It runs the configured slice check script
   ([Stage 3: Tests first](build.md#stage-3-tests-first)).
4. In a repo with specs, it runs the whole-branch test-lock check (below).
5. Optional: Where `i2c.yaml` names `repo.commands.doc_examples`, it runs that command. Each failing example is a
   finding that cites the doc that holds it.
6. It runs the docs checks by machine, `findings.py docs`: each line of a living doc that still names a retired
   name (the retired items of the `## Docs` section of the change's `design.md`) is a finding, and so is each link
   to a removed doc. The archive of changes, the ADR folder, the changelog and the change folder are records, and are
   not read. A file that matches a pattern of `repo.commands.test_files` is a test file and is not read either; a repo
   with no such key leaves out no file as a test file. When the tool exits 2 (a change folder with no `design.md` or no
   `## Docs` section), neither check gives a finding, and the note of both checks quotes the refusal.
7. In a repo with specs, each test that the diff adds with no `Scenario:` line, or with no `Fails when:` line, is a
   finding; two added tests with the same `Fails when:` line are one finding.
8. Each library that the diff adds to a dependency file, or whose version it changes, must stand in the `Libraries`
   section of the change's `design.md`; a library that does not is a finding.
9. It reads the committed answers of the owner on past commits in `build-report.md` and lists each as answered.

> [!NOTE]
> At verify, the test lock checks the whole working branch (`<default branch>..HEAD`), with or
> without check scripts: no commit without a valid `Tests-For` trailer (slice name or `verify`)
> or a `Text-Only: S<n>` trailer (the one commit of a text-only slice) may touch a test file, and no uncommitted test-file change may sit in the tree
> ([`CHECKS.md`, Test lock at verify](../../skills/slice-build/CHECKS.md#test-lock-at-verify)).
> Because the flow never amends, an offending commit stays in history and only the owner's answer
> (keep or restore, recorded with its full hash in `build-report.md`) clears it for later passes.
> An uncommitted test change is never answered away. A recorded base failure stays non-blocking
> only if it still fails on the default branch.

## Stage 3: Reading checks

| | |
| --- | --- |
| Runs | Always, on every pass |
| Goes in | The diff of the pass, the repo's verify rules file and the change folder. |
| Who acts | One reader for each reading check, at the size `large`, started by the session. |
| Checks | The code review; the smell check; the check for unasked work; the docs; the review of each added or changed ADR; the decisions; the verify rules of the repo; OpenSpec's comparison; the leads. |
| Comes out | The finding records of each reader, and each check marked as run. |
| Stops for the owner | None |

The session starts one reader for each check below, each with the common brief and the brief of its check
([`READERS.md`](../../skills/slice-build/READERS.md)). Each reads the diff of the pass: the whole diff on a full pass,
the output of `ship.py unseen --base <Base> --since <from> --patch` on a scoped pass, which holds the commits of the
range and nothing that the default branch brought in a merge.

1. **The code review** (`code_review`): the diff against the repo's *written standards* (the repo guide, the standards
   files and `repo.rules.written_standards` of `i2c.yaml`). `idea-to-code:code-review`
   ([`skills/code-review/SKILL.md`](../../skills/code-review/SKILL.md)) holds the brief, and it is callable by hand
   too. A breach of a written standard is a finding.
2. **The smell check** (`smell`): the code of the change against three lists, Fowler's 24 smells, the test smells and
   the CWE Top 25 weaknesses. It has a reader and a brief of its own. A smell that cites no written rule is a lead, and
   a lead goes to the debt log.
3. **The check for unasked work** (`unasked`): a requirement, a scenario, a task or a Done when line must ask for each
   behaviour that the diff adds; each behaviour that none of them asks for is a finding.
4. **The docs** (`docs`): each doc that the diff touched or that names a thing that it changed, and each sentence that
   the change made false, is a finding of type `docs`.
5. Only when the diff adds or changes a file in the repo's ADR folder: **the ADRs** (`adr`), each reviewed as
   [Glossary and decision records](idea.md#glossary-and-decision-records) says. The first question of
   that review, whether the record passes the five tests, passes for a record that `decisions.md` of
   the change shows as ticked by the owner on an ADR card: the owner chose to record it, whatever the
   card recommended. The other questions hold for such a record.
6. **The decisions** (`decisions`): the code is held to each answer of the owner in `decisions.md`, and to each
   choice of the agent that no later entry replaces.
7. Only when `openspec/verify.md` exists: **the verify rules** (`verify_rules`), each rule of the file
   ([The verify rules file](#the-verify-rules-file); [Steering verify](setup.md#steering-verify)).
8. **OpenSpec's comparison** (`openspec`): `openspec-verify-change` compares code against specs, design, and tasks.
9. Only on the first pass, and only where `i2c.yaml` names `repo.commands.coverage` or `repo.commands.planted_bugs`:
   **the leads** (`leads`). The reader runs each named command through the runner with the base, and judges the
   output with the diff. A changed line that no test ran and a planted bug that no test noticed are leads, listed and
   no finding.

### The verify rules file

The *verify rules file* (`openspec/verify.md`, never written by OpenSpec) holds the repo's own
verify rules, and the checks that the repo adds to the ones above. The template
([`examples/verify.md`](../../examples/verify.md)) holds no check of the code review and no check for unasked work:
each has a reader of its own in every pass. The migration to version 7 of the setup removes the two from a file
where they stand as the older template wrote them
([`MIGRATE.md`](../../skills/setup/MIGRATE.md), Version 7). The reader `verify_rules` runs only what the file
adds, and skips a check that it names and that another reader runs.

> [!NOTE]
> **Optional:** With user stories, the user-story check is a verify check too, kept in the verify rules file (the
> user-stories callout in [The change folder](idea.md#the-change-folder)).

## Stage 4: Report and verdict

| | |
| --- | --- |
| Runs | Always, on every pass |
| Goes in | The finding records of the pass, and each finding that an earlier pass left open. |
| Who acts | The session. |
| Checks | No script check. |
| Comes out | The explained file of the pass for the owner, and the verdict: passed, or findings for the fix round. |
| Stops for the owner | None |

1. The session runs `findings.py explain` ([The explained file of a pass](#the-explained-file-of-a-pass)), keeps its
   output in the run folder as `explained/pass-<n>.md` and shows that file to the owner word for word: with Plannotator
   on, in the thread of the run, as a file attached to one short message of `context-send say` that names the pass, the
   count of its findings and what comes next (a pass with no finding sends it too), and the chat holds one line that
   names the thread; with Plannotator off, as text in its reply. It changes no word and adds none, and the file is kept in no
   commit. The session shows it on every pass, also on a pass of the fix round, before starting a fix round.
   `findings.py report` stays the report that a tool or a gate reads for itself: it starts with the lines
   `Verify rules:`, `Base:` and `Pass:`, then come `## Findings`, with
   a section for each check that ran (a check with no finding says `No finding.`), `## Open from earlier passes` (each
   finding of an earlier pass that is still open, with its pass and the full `to` commit of that pass on its line, or
   `None.`), `## Leads`, `## Outside the change` and `## Answered`,
   and the notes of the checks.
2. If no finding of the change is open, one of this pass or one of an earlier pass (a record of the kind `finding`
   whose outcome is empty or `open`; the section `## Open from earlier passes` lists those of earlier passes): verify
   passes. A finding that the owner kept after the third round has the outcome `kept` and is no longer open.
3. If a finding is open, one of the pass or one of an earlier pass: the fix round runs ([Stage 5: Fix round](#stage-5-fix-round)), up to
   three rounds. After the third round, a finding that is still open goes to the owner, and no fourth round starts
   before the answers ([The rounds](#the-rounds)).

> [!NOTE]
> A lead that the report lists does not keep verify from passing. This is a default
> ([The rules of every phase](README.md#the-rules-of-every-phase)): a rule of the repo guide may
> say that a listed lead is an open finding.

### The explained file of a pass

The *explained file* is the print of one pass that the owner gets in place of the report. `findings.py explain --change
<name> --pass <n>` builds it from the records, writes no file and prints it in Markdown. It opens with the three first
lines of the report. Then each finding of the pass stands under a heading with its id and its check in plain words, with
its plain explanation (the one-sentence why of a record from before the field), the code lines of its place, a plain
sentence on its route or outcome, and the line of the record as `report` prints it. After the findings come one line of
the checks that ran with no finding, the open findings of earlier passes (each with its explanation and the code lines of
its place), the leads, the items outside the change, the answered items and the notes; a group with no record is left out.

The code lines of a place are the cited lines with three lines before and after, each with its number, read with git from
the commit that the pass of the record ended at and never from the working tree: at most forty lines, with a note that the
rest is left out, in a fence of backticks longer than any run of backticks in the lines. A place whose path is absolute,
leaves the repo, names no file of that commit or names a line that the file does not hold prints one sentence that the lines
could not be read and no line of any file, with exit 0. An unknown pass is refused with exit 2 and nothing on standard output.

### Leads in the context log

The debt log is the one list of leads ([Passes, finding records and the debt log](#passes-finding-records-and-the-debt-log)). The
run's context log holds a note of each: a `lead` record that names its debt entry (see [Lead](../../GLOSSARY.md)).
The note lets `context-print resume` and `context-search find` see the lead in the run; the debt log holds
the lead and its state, which `debt.py list` and `debt.py close` read and write.

After the explained file of a pass is shown, the session writes one note for each lead of the report and each item
outside the change that got a debt entry, once, with `context-record add lead --run <run folder> --text
"<text>" --file "<place>" --read-at <commit> --found-by "<check>" --debt D<n>`. `--read-at` is the commit at which the line of `file` was read (`git rev-parse HEAD` of the pass); `--debt` is the id of the entry in the debt log.
The call exits 1 when `--text`, `--file` or `--found-by` is missing, or when `--file` names a line and `--read-at` is missing. Before it writes, the session runs
`context-print resume --run <run folder>`: when a `Leads:` line names the id, the note exists and the
session writes no second one. A lead takes no status, so no `status` is written on a note, and a finding
that a fix round fixes is no lead and gets no note. A finding that the owner keeps after the third round gets
its debt entry from `findings.py set --outcome kept` and its note in the same way, with that id.

- **The note in the resume print:** `context-print resume --run <run folder>` lists each lead of the
  run under `Leads:` with its debt id, its text and its file.
- **The search:** `context-search find --run <run folder> <text>` ranks the earlier records that may say
  the same thing as a text, leads included, by keywords; `--all` reads every run of the project and
  `--rerank` asks a model to pick among the top 20. A hit is a suggestion and enforces nothing.

The owner reads the leads in the debt log, which the debt skill works through
([`skills/debt/SKILL.md`](../../skills/debt/SKILL.md)); a lead becomes an issue of the tracker with
`debt.py issue`. No file of the repo lists the leads.

## Stage 5: Fix round

| | |
| --- | --- |
| Runs | Only when a finding is open ([Stage 4](#stage-4-report-and-verdict)), or when Ship writes a finding: a comment of the owner at the final review, a red check of the host, a conflict with the default branch |
| Goes in | The findings of the report. |
| Who acts | The agent: the session sorts and commits, fresh writers do the work; the owner answers each question of the round. |
| Checks | The red check; the test-lock check; the test command; the check command, which `commit` runs; the next pass. |
| Comes out | The fix commits, the round's report appended to `build-report.md`, one short message to the thread of the run (or the chat) with `build-report.md` attached, and the next pass. |
| Stops for the owner | Each unanswered test-lock offending commit (keep edit or restore test); each unanswered past-commit finding (keep or stop); each finding still open after the third round; each question of [The fix round](#the-fix-round). |

1. The verify session loads `slice-build`
   ([`skills/slice-build/FIX-ROUND.md`](../../skills/slice-build/FIX-ROUND.md)), sorts each
   finding into one of six routes and writes the route into its record
   ([The fix round](#the-fix-round)).
2. The session puts each Owner finding and each Past commit finding to the owner.
3. The round runs its parts in order, for the Fix, Test first and Docs findings.
4. The session writes the outcome of each record, appends the round's report to `build-report.md`, commits it with `findings.yaml`, which holds the routes and the outcomes, and nothing else,
   sends one short message that the round ends to the thread of the run (or the chat), with `build-report.md` attached,
   and starts the next pass ([Passes, finding records and the debt log](#passes-finding-records-and-the-debt-log)),
   with new sub-agents and a report of its own.
5. A verify run runs up to three rounds this way. A finding still open in the pass after the third round goes to the
   owner ([The rounds](#the-rounds)). A bug that a code writer listed under Bugs left goes to the owner as one question
   after its round, and the work does not stop for the answer.

> [!IMPORTANT]
> **Stops for the owner when:**
> - each test-lock offending commit is unanswered: keep the edit, or restore the test;
> - each past-commit finding is unanswered: keep, or stop;
> - a finding is still open after the third round;
> - a question of [The fix round](#the-fix-round) comes up.

### The fix round

The *fix round* resolves each open finding of the change: the findings of the pass and those that an earlier pass left
open. The verify session loads
`slice-build` ([`skills/slice-build/FIX-ROUND.md`](../../skills/slice-build/FIX-ROUND.md)): fresh
writers do the work, the session commits, the retry defaults of
[When a part fails](build.md#when-a-part-fails) apply, and no bug becomes a fix slice. The test writer runs at the size
`large`, and the code writer and the docs writer at the size `medium`.

The session sorts each *finding* into one of six routes, and writes the route into its record with
`findings.py set --route`:

- **Fix:** a finding of code or tests that cites something written (unticked task, unmet requirement/scenario,
  unasked behaviour, or breached written standard; also a failed test or check command). Inside a change, refactoring
  happens only as a Fix finding citing a written standard.
- **Test first:** a Fix finding needing a test added or changed before production code.
- **Docs:** a finding of the check `docs`, `retired_name` or `removed_link`: a doc that names what the change made
  false, a retired name, a link to a removed doc. A finding of the check `result_gate` whose place is a doc takes this
  route too. A fresh docs writer corrects it, and no code writer changes a doc in the round.
- **Owner:** needs a spec change, is unasked behaviour worth keeping, is an unanswered base
  failure, or is a verify test-lock offence (restoring a test adds a `Tests-For: verify` tests
  commit; keeping records the answer in `build-report.md`).
- **Past commit:** a commit-message rule breach in history (never amended; owner chooses keep,
  recorded in `build-report.md`, or stop, leaving it open). The length of a commit title is a
  guideline of the commit skill and no such breach: verify reports no title for its length.
- **Merge:** a finding of the check `merge`: the working branch conflicts with the default branch. It takes the merge
  round ([The rounds](#the-rounds)), which the other routes do not join. The session writes the route with
  `findings.py set --route merge` before the round starts.

A *lead* is no finding and has no route: it is listed in the report only, with its entry in the debt log.

Owner answers for `lock`, `past`, and `base` findings are recorded under `### Answers` in
`## Fix round` of `build-report.md`
([`CHECKS.md`, Answers in the build report](../../skills/slice-build/CHECKS.md#answers-in-the-build-report)).

![The fix round sorts each finding into one route, puts each Owner finding and each Past commit
finding to the owner, and runs the Fix, Test first and Docs findings in its parts.](../../diagrams/fix-round.svg)

*Figure:* The fix round sorts each finding into one route, and runs the Fix, Test first and Docs
findings in its parts.

The round runs its parts in order:

1. One fresh test writer adds tests for Test first findings; red check runs; session makes a
   `Tests-For: verify` tests commit (carrying any owner-approved spec edits on the round's first
   commit).
2. One fresh code writer fixes every Fix and Test first finding across every matching place in the
   diff, with test files locked at the starting commit. It changes no doc.
3. The test-lock check runs against that commit.
4. The test command passes; the session ticks each task box whose place the code writer's report
   gives, and commits the fix.
5. For the Docs findings, one fresh docs writer, after the fix commit so that it reads the fixed code, corrects each
   Docs finding at every place of the diff that holds the same stale text. It gets the four lists of the `## Docs`
   section of the change's `design.md`: New, Changed, Retired, Removed. The session commits the docs, then runs the
   test command and the check command. When one fails, a fresh docs writer runs once more with the failure, and the
   session makes the docs commit again.
6. The session writes the outcome of each record (`fixed`, `answered` or `open`), appends the round's report
   (findings, commits, questions, leads, `Project rules:`, `Check command:`, and any `lock`/`past`/`base` answers) to
   `build-report.md`, commits it with `findings.yaml` and nothing else, sends one short message that the round ends with
   (what the round fixed, what stays open and what comes next, with `build-report.md` attached) with `context-send say`
   to the thread of the run, or to the chat with Plannotator off, and starts the next pass.

A round makes only the commits whose part ran: the tests commit, the fix commit, the docs commit and the commit of the
report.

An owner answer requesting a fix moves the finding to Fix; keeping unasked behaviour updates the
delta spec and closes it; changing the spec updates the delta spec and routes to Test first.

### The rounds

A verify run runs up to three rounds, one after each pass whose report holds an open finding, one of the pass or one
from an earlier pass ([Stage 4](#stage-4-report-and-verdict)). A later verify run counts from one
again, with a `## Fix round` section of its own in `build-report.md`. Three kinds of round are rounds of their own,
outside the count of three. Ship starts each of them, and the next pass of verify follows each:

- **The round of the final review.** A comment of the owner at the result gate of Ship
  ([Owner gates](optional-parts.md#owner-gates)) that asks for a change to code, a test or a doc starts it. The session
  writes each such change as a record of the kind `finding` of the last pass, with the check `result_gate` that cites the
  owner's comment, a plain explanation of what the owner asked for and the line of the comment as its place. A record whose place is a doc takes the Docs route. The round
  then sorts and routes the record as any finding and writes its outcome, and while the record is open, the report of
  the next pass lists it under `## Open from earlier passes`. After a passed verdict, the owner gets the reviews of the new
  commits, so a change never goes on with no second review.
- **The round of a check of the host.** A check of the host that failed for the pull request starts it. Ship writes
  one finding of the check `host_check` for each failed check, with a plain explanation and no place, and the round sorts it as a Fix finding.
- **The merge round.** A finding of the check `merge` starts it, also after the third round. The session starts the
  merge of the default branch in the working tree without a commit and keeps the lists of the conflicted, the staged
  and the untracked files. One fresh merge writer, at the size `medium`, resolves the conflicted files and no other
  file. The session restores each other file that the writer changed, runs the whole suite (a failure goes back to a
  fresh merge writer once, then to the owner as one question), stages the resolved files and makes the one merge commit
  of the round. The next pass of verify follows.

A bug that a code writer of a round listed under Bugs left goes to the owner as one question after that round, not
after the third; the verdict of the next pass does not wait for the answer. After the pass that follows the third round, each finding
still open goes to the owner as one question. With Plannotator on, all the questions go in one Inbox message. The
session starts no fourth round before the answers, and verify has not passed. Each answer is applied in turn:

- **Fix it:** the finding is routed again (Fix, Test first or Docs) and starts the next round.
- **Keep it:** the outcome of the record is set to `kept`, and that adds an entry to the debt log that names the record.
  A record with no place cannot be kept.

> [!IMPORTANT]
> **Owner:** The session puts each of these to the owner as one question:
> - a tests commit of an earlier fix round at the end of the working branch, before sorting;
> - each Owner finding other than a test-lock offence or past-commit finding (those are asked as
>   the frame of this stage says), before the code writer starts;
> - every bug on a `Bugs left` line, after the round whose code writer listed it;
> - any finding still open after the pass that follows the third round ([Stage 1: Final
>   review](ship.md#stage-1-final-review) says what this blocks);
> - any stop from [When a part fails](build.md#when-a-part-fails), a failed check command on
>   `build-report.md`, or a handed-back owner decision.

> [!NOTE]
> **Optional:** A repo without specs ([A repo without
> specs](optional-parts.md#a-repo-without-specs)) changes verify and the fix round.

> [!NOTE]
> **Example:** Tests, check command, slice check, test lock, and OpenSpec comparison pass. The code review
> finds one written-standard breach (error text inline instead of in `upload/messages.py`)
> and the smell check one smell with no cited rule (Primitive Obsession). In the fix round, the breach is Fix and
> the smell is a lead, with an entry in the debt log. A fresh code writer moves the message to `upload/messages.py` with tests
> locked; test lock and `pytest` pass; commit 6 lands the refactor and commit 7 appends the fix
> round to `build-report.md`. The next pass is scoped: it reads commits 6 and 7, records no finding, and verify passes.

## The end of verify

This section is no stage. Verify applies no owner gate, pushes nothing and marks no pull request ready.

1. When verify has passed, with the explained file of the pass that passed shown, the session appends the `event` of the kind `ended` to the log
   and names `/idea-to-code:ship <change>`. At `run`, the session then starts Ship itself, in the same session, with no
   word of the owner. At `step`, it starts no Ship: the owner starts it in a fresh session.
2. When a finding of the change is still open after the third round and waits for the owner's answer, the session
   appends `stopped`, with a note that names that finding, and names no Ship.

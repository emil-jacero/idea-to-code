# Phase 2: Build

Build builds the change slice by slice, tests first. The owner starts it with the build command,
`/idea-to-code:build` ([`skills/build/SKILL.md`](../../skills/build/SKILL.md)), or with a request in
words, which loads the build command ([Steering the build](setup.md#steering-the-build)). The change
folder with its Slices and task sections goes in (or task sections alone, [No Slices
section](other-roads.md#no-slices-section)). Every slice comes out closed on the working branch with
its tests and code commits, nothing pushed (the draft pull request holds the plan commits only), and the final report in `build-report.md` and a summary file for each slice ([Stage 6:
Report and hand-off](#stage-6-report-and-hand-off)).

The agent runs the build. The owner acts only on a condition: the owner starts the build, and
answers only on a stop of a stage below, a stop of [Trouble](#trouble) or a handed-back decision. The session writes no test or
code: for each slice it starts a fresh test writer, then a fresh code writer (a code writer only in
a repo without specs, [A repo without specs](optional-parts.md#a-repo-without-specs)).

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)). A stage that fails goes to
[Trouble](#trouble), a section after the stages and no stage of its own.

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Set-up](#stage-2-set-up)
3. [Stage 3: Tests first](#stage-3-tests-first)
4. [Stage 4: Code](#stage-4-code)
5. [Stage 5: Whole suite and docs](#stage-5-whole-suite-and-docs)
6. [Stage 6: Report and hand-off](#stage-6-report-and-hand-off)

![Build stages](../../diagrams/build-stages.svg)

Each stage starts with the call `context-send stage "<stage name>" --run <run folder>`, which writes
the `stage` record of the run. At Tests first and Code the call adds `--slice S<n>`, so that the
log says which slice the build works on and the checklist of the thread follows it. At Intake the
call also sends a *stage opener* to the Inbox thread of the run: the *slice diagram*, one box for
each slice of the `## Slices` section of `design.md` with the finished slices marked as done (a
change whose design holds no such section gets the six stages of the build with the current one
marked). The opener stops nothing. Set-up, Tests first, Code, Whole suite
and docs, and Report and hand-off send no opener
([The command `context-send`](README.md#the-command-context-send), [The stage opener](README.md#the-stage-opener)).

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change name, or the active changes of the repo; the commits of the working branch. |
| Who acts | The agent; the owner picks the change when several are active. |
| Checks | The resume check of the `Tests-For` trailers. |
| Comes out | The change to build, a started run, and the slice and part where the build starts. |
| Stops for the owner | No change is named and several are active; the resume trailers are ambiguous or do not match; the run is in work. |

1. The build command loads `slice-build`
   ([`skills/slice-build/SKILL.md`](../../skills/slice-build/SKILL.md)) and runs no generated
   skill of OpenSpec.
2. If no change is named and several changes are active: the session asks the owner which change
   to build.
3. The session starts the run in its run folder ([The run folder](README.md#the-run-folder)). If
   the last event of the run is `started`, it asks the owner one question first: go on, or stop.
4. The session reads the state of the change. A build can resume: slices whose boxes are all
   ticked are skipped, and a branch ending in tests commits resumes at the code writer of the slice
   named by their `Tests-For` trailer (never by commit title). Ambiguous or mismatched trailers
   stop for the owner
   ([`skills/slice-build/CHECKS.md#resume`](../../skills/slice-build/CHECKS.md#resume)).

> [!IMPORTANT]
> **Stops for the owner when:**
> - no change is named and several changes are active: which change to build;
> - the run is in work: go on, or stop;
> - the resume trailers are ambiguous or mismatched.

## Stage 2: Set-up

| | |
| --- | --- |
| Runs | Always |
| Goes in | The repo, its OpenSpec config and the chosen change. |
| Who acts | The agent; the owner answers each set-up question. |
| Checks | The fresh-base check; the baseline run of the test and check commands through the command runner. |
| Comes out | The session at the repo root on the working branch, with a clean tree and every question answered. |
| Stops for the owner | No default branch matches; an unrelated change sits in the tree; whether the first commit carries a term or decision record that the write stage wrote; an apply-guidance clash; an unconfigured required command; a claim whose mark changed. |

The session sets up once, before the first slice
([`skills/slice-build/BEFORE-FIRST-SLICE.md`](../../skills/slice-build/BEFORE-FIRST-SLICE.md)):

1. Optional: With many repos ([Many repos in one
   workspace](optional-parts.md#many-repos-in-one-workspace)), the session first resolves which repo
   the work is about. Started in a workspace (a folder whose `i2c.yaml` holds the block
   `workspace`), build and verify read
   [`skills/grilling/WORKSPACE.md`](../../skills/grilling/WORKSPACE.md) first, name the repo that
   holds the change, and run the start checks, every git and file command and every commit at the
   root of that repo, with that repo's own `i2c.yaml`. With owner gates ([Owner gates](optional-parts.md#owner-gates)), the session
   reads `gates.json` and does not start while an enabled plan gate has no outcome.
2. The session runs every git and file command from the repo root, and checks `git status`.
3. The session resolves the *default branch* (remote default, else `main`, else `master`; recorded
   as `Base: <branch>` in `build-report.md`) and runs the fresh-base check (a clean default branch
   fast-forwards; a behind default branch with local work stops the run). Exact shell commands
   live in [`CHECKS.md`, Default branch](../../skills/slice-build/CHECKS.md#default-branch) and
   [`CHECKS.md`, Fresh base](../../skills/slice-build/CHECKS.md#fresh-base).
4. The session switches to the *working branch*: the change's own branch, which the write stage of
   the Idea phase made and committed the plan on ([Stage 7: Write of
   idea](idea.md#stage-7-write)). It never commits on the default branch.
5. The session reads `operations.apply` guidance in `openspec/config.yaml` (`operationGuidance` of the CLI), and keeps `context` and `contextFiles` of the apply instructions for the briefs of the writers.
6. When the build starts at the first slice, the session checks the claims of the change. A claim
   whose mark changed stops the build before any test: it names the claim and
   `/idea-to-code:idea <change>`, and the change goes to a refine
   ([Refine a written change](idea.md#refine-a-written-change)).
7. The session runs the test and check commands once, the *baseline run*, each through the command
   runner (`runner.py run test` and `runner.py run check`, with `--run` and `--stage "Set-up"`),
   so pre-existing failures surface before any writer starts
   ([Trouble](#trouble)). The runner logs each run with its time in the run folder
   ([The command runner](#the-command-runner)).

> [!NOTE]
> The *test command* is `repo.commands.test` and the check command ([The repo's own
> files](setup.md#the-repos-own-files)) is `repo.commands.check` in `i2c.yaml`. Because `commit`
> runs the check command before every non-tests commit, the build does not repeat it. If
> `repo.commands.test` is absent (or `repo.commands.check` in a repo without specs), the session asks the
> owner once before the first slice with the command it found in build files as recommendation,
> never guessing.

> [!IMPORTANT]
> **Owner:** The session asks one question each for: a missing default branch, any unrelated
> working-tree change, whether the first commit carries a term or decision record that the write
> stage wrote (the change folder is committed already, as the plan commit), any clash with apply guidance (such as "one
> commit per section"), and any required command missing from `i2c.yaml` (such as the test
> command). Setup finishes once the session is at the repo root on the working branch with a clean
> tree and every question answered.

## Stage 3: Tests first

| | |
| --- | --- |
| Runs | Always |
| Goes in | One slice: its slice block in `design.md` and its task section in `tasks.md`. |
| Who acts | The agent: the session runs the gate, the checks and the commit; a fresh test writer writes the tests. |
| Checks | The gate; the red check (or the break check of a tests-only slice), run on the new tests through the command runner. |
| Comes out | The slice's tests commit, with the trailer `Tests-For: <slice name>`. |
| Stops for the owner | A blocked gate; a failed or unwritable tests commit trailer block; a writer hands back an owner decision or a design flaw. |

A slice of text only skips this stage: when every row that its `Seam` line names says
`Not proven by a test` in the seam map, the build builds it by the path of a repo without specs
([A repo without specs](optional-parts.md#a-repo-without-specs)), with no tests commit and no
`Tests-For` trailer, one commit that carries the trailer `Text-Only: S<n>`. Its checklist step
`Build: S<n>` is `doing` while the newest `stage` record names the slice, which the stage Code
records for it. Every other slice is built tests first.

One `slice-build` run builds every slice in order, never in parallel. A slice runs seven parts,
(a) to (g): this stage holds parts (a) to (d), and the stage Code holds parts (e) to (g). Each part
starts only when the part before it is done. A *writer* is a fresh sub-agent of the build or fix
round: the test writer writes only tests, and the code writer writes only code. Full part-by-part
rules and writer briefs live in
[`skills/slice-build/SKILL.md#per-slice`](../../skills/slice-build/SKILL.md#per-slice) and
[`skills/slice-build/BRIEFS.md`](../../skills/slice-build/BRIEFS.md).

![The seven parts of a slice, (a) to (g), each marked as the session, a sub-agent or a check,
and the two commits that close it: tests, then code.](../../diagrams/per-slice.svg)

*Figure:* The seven parts of a slice, which closes with two commits: tests first, then code.

1. **(a) Gate.** The session checks that every task box of every slice in `Depends on` is ticked;
   otherwise the build stops (for example, "S2 is blocked by S1").
2. **(b) Test writer.** A fresh sub-agent loads `tdd`
   ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) and writes tests at the slice's Seam for
   every delivered scenario and Done when line, taking expected values from the spec only. Where
   the design holds a seam map, the Seam of the slice names rows of that map, and the test writer
   builds the tests from the block of each such row on the interface sheet of the design; the code
   writer later keeps the names of that sheet for each function, command, option and key
   ([`skills/slice-build/BRIEFS.md`](../../skills/slice-build/BRIEFS.md)). It may
   add compile-only *stubs* (signatures and minimal wiring that raise the language's "not
   implemented" error and never return a value; exact stub rules in
   [`skills/slice-build/BRIEFS.md`](../../skills/slice-build/BRIEFS.md)). When deepening a module,
   it removes replaced tests (`codebase-design`).
   When the `Evidence` field of the slice names files, the test writer gets only the files with
   the words `outside tool`: the stand-ins and fixtures for that tool may follow them, and every
   expected value of the product still comes from the spec.
   Each test carries two lines before its first statement, `Scenario:` (the scenario of the spec)
   and `Fails when:` (the wrong behaviour that makes the test fail). A scenario that says never,
   always or every is a rule, and gets a test on each side of each of its edges. Where the repo
   names a property tool (`repo.property_tool`), a rule also gets a property test with that tool,
   and the writer adds no other tool or dependency.
3. **(c) Red check.** Every new test must fail before production code exists, on a behaviour
   assertion or a stub's "not implemented" error (never a syntax, build, import, or fixture
   error). A passing test or an uncovered scenario fails the *red check*. Exception: a *guard
   test* covers preserved pre-existing behaviour (passing by design, marked by the test writer and
   listed in the build report without asking the owner). A *tests-only slice* (`Delivers:` starts
   with `Tests only:`) runs a *break check* instead, briefly breaking the covered code to prove
   each guard test fails.
   The code writer also runs a break check for each test whose scenario belongs to a requirement
   with a critical mark: it makes the break that the `Fails when:` line names and shows that the
   test fails.
4. **(d) Tests commit.** The session commits only the test files, stubs, and uncommitted
   change-folder files (a term or decision record that the write stage wrote, from a ticked box or on the owner's yes,
   the summary file `slices/S<n>.md` of the slice before, and for a fix slice its new slice block and task section).
   A tests commit sends no message. The commit uses the repo's tests commit title form
   (default `test(<scope>): <what the tests cover>`) and ends with `Tests-For: <slice name>` (for
   example, `Tests-For: S1`), written and verified via git trailers. If the trailer block is wrong
   or git cannot write it, the build stops for the owner rather than amending (exact trailer
   command and verification mechanics in
   [`skills/slice-build/SKILL.md`](../../skills/slice-build/SKILL.md) and
   [`skills/commit/SKILL.md`](../../skills/commit/SKILL.md)). The session keeps the commit hash in
   its own notes.
5. If a test is corrected: each test correction adds one more tests commit before the code commit
   ([A disputed test](#a-disputed-test)).

> [!NOTE]
> OpenSpec's apply output is a flat task list, with no sections and no dependencies (OpenSpec
> 1.17.0 and 2.1.0), so the gate reads `design.md` and `tasks.md` directly.

> [!NOTE]
> **Optional:** Check scripts in place of checks by hand. Each script has its own key in
> `i2c.yaml`, and the key is its switch: a present key means that the repo has the script. A repo may
> provide a slice check script (`repo.commands.slice_check`, run in the write stage of the Idea phase,
> at verify, and as each slice's gate) and a test check script (`repo.commands.test_check`, run as each
> slice's red check and test-lock check). Verify and its fix round do not run the test check
> script (verify uses its own whole-branch test-lock check, and the fix round checks by hand).
> Without scripts, the session runs all checks by hand
> ([`skills/slice-build/CHECKS.md`](../../skills/slice-build/CHECKS.md)). Neither of the two
> scripts ships with the kit.

> [!IMPORTANT]
> **Stops for the owner when:**
> - the gate is blocked;
> - the tests commit trailer block is wrong, or git cannot write it;
> - a writer hands back an owner decision ([Who does what](README.md#who-does-what));
> - a writer hands back a design flaw, which stops the build (Stage 4: Code).

## Stage 4: Code

| | |
| --- | --- |
| Runs | Always |
| Goes in | The slice's tests commit and its task section. |
| Who acts | The agent: a fresh code writer writes the code; the session runs the checks and the commit. |
| Checks | The test-lock check; the *test list* of the slice, through the command runner; the CLI check of the ticks; the check command, which `commit` runs. |
| Comes out | The slice's code commit, with every box of its task section ticked: the slice is closed. Then a fresh drafter writes the summary file `slices/S<n>.md`, and the session sends the message of the finished slice. |
| Stops for the owner | A writer hands back an owner decision; a task with no place in the report after one retry; a task that still does not read `done` after the CLI check; a summary that the send command refuses a second time. |

1. **(e) Code writer.** A second fresh sub-agent replaces each stub and writes production code
   until the tests pass, doing every task of the section and nothing beyond. It may not edit, add,
   delete or rename any test file or fixture, and never special-cases a test input. For
   unexplained failures it may load `diagnosing-bugs`
   ([`skills/diagnosing-bugs/SKILL.md`](../../skills/diagnosing-bugs/SKILL.md)). It reports every
   bug it finds ([A bug found during the build](#a-bug-found-during-the-build)).
   It gets each file of the `Evidence` field of the slice, with what each settles: facts and exact
   values come from the file, and no code of a prototype or of a check script goes into the
   product. A slice with `none` or with no `Evidence` field gives the writers no such input; the
   code review, the docs writer, the mechanical sub-agent of verify and each reader of verify get no brief or prompt that names an evidence file.
2. **(f) Test-lock check.** Any test file changed, added, deleted or renamed since the slice's
   newest tests commit, committed or not, fails the *test-lock check* (details in
   [`skills/slice-build/CHECKS.md#test-lock`](../../skills/slice-build/CHECKS.md#test-lock)). No
   hook blocks edits: this check is the guard.
3. **(g) Code commit.** Once the test list of the slice passes (`runner.py run test_scope` with
   `--change`, `--slice` and `--base` exits 0), the session ticks a task only when the
   code writer's report says where it is done, then runs `openspec instructions apply --json` to
   confirm that each task of the slice reads `done`. It corrects a box once; a task that still
   does not read `done` stops the build with a question. It then commits the code and `tasks.md` via `commit` (which runs the check command).
   This *code commit* closes the slice. A fresh *drafter* then writes its summary, and the session sends it
   ([The slice summary](#the-slice-summary)).
4. If slices are left: the next slice starts at (a), in the stage Tests first. After the last
   slice, the build goes to [Stage 5: Whole suite and docs](#stage-5-whole-suite-and-docs).

> [!IMPORTANT]
> **Stops for the owner when** a writer hands back an owner decision
> ([Who does what](README.md#who-does-what)), a task has no place in the report after one retry,
> a task still does not read `done` after the CLI check of step (g), or the send command refuses a slice summary a
> second time.

> [!IMPORTANT]
> **A design flaw stops the build.** A writer hands back a *design flaw* (a seam that does not
> exist or cannot hold its tests, two requirements or scenarios that contradict, a task that needs a
> requirement changed, a slice that needs later code) as a hand-back of its own,
> beside the five owner kinds. The session starts no further writer or slice, writes the design flaw as an open question to the log and
> appends the `event` `stopped`. The change goes to a refine with `/idea-to-code:idea <change>`; at `run` the
> session starts the refine, and the build resumes after its plan gate.

> [!IMPORTANT]
> **The owner's answers bind a writer.** The column By of `decisions.md` says who decided. A writer
> departs from no answer of the owner, and hands back an answer that it cannot keep. A choice of
> the agent is a default: a writer may depart from it for a reason that it names, and ends its
> report with the section `Departures`, which lists each departure or says `none`. Before the code
> commit, the session records each departure in the log (`context-record add decision` with `--replaces`), and `decisions.md` shows it under
> Changed in the build. A library that the `Libraries` section of `design.md` does not name is a
> hand-back: the writer adds no library and changes the version of none, and the session asks the
> owner.

> [!NOTE]
> With Plannotator on, `context-send` builds the checklist of the thread at every send (a message
> goes with no checklist only when Plannotator refuses it), and at a stage that sends no message it
> replaces the checklist with no message, so the step of a slice shows `doing` from its first
> stage; the session writes none of it. From the first `stage` record of the build it holds one step
> `Build: S<n>` per slice: `done` when every box of the slice's section of `tasks.md` is ticked,
> `doing` while the newest `stage` record names the slice, `todo` otherwise. A step holds no commit
> hash. A fix slice that the build adds to `design.md` and `tasks.md` gets a step of its own. A list
> that would pass the twelve steps that Plannotator takes is folded around the slice in work, never
> into one step `Build`: first Verify and Ship into `Verify and ship`, then each run of two or more done slices in a row
> into a step of its own, `Build: S<first> to S<last>` (a lone done slice keeps its own step, and done
> slices split by an open slice give two or more such steps), the note of the last such step holding a progress line such as
> `S2 of 4 done · 7/16 tasks`, then the open slices furthest ahead into one last step. The message
> of each finished slice is sent with `context-send slice`
> ([The checklist of the thread](README.md#the-checklist-of-the-thread)).

### The slice summary

A build is quiet. The thread of the run gets the opener, the message of each finished slice, a question to the owner and
the hand-over, and nothing else: a tests commit and the start of a writer send no message, and nothing goes out between two
slices.

After the code commit of a slice, the session starts a fresh sub-agent in the foreground, the *drafter*, at the size
`medium` ([`skills/slice-build/BRIEFS.md`](../../skills/slice-build/BRIEFS.md)). It reads the commits of the slice, the
block of the slice in `design.md` and the lines of the build record for the slice, and writes the *slice summary*, the file
`slices/S<n>.md` in the change folder: what the slice built and why, in plain words, for a junior developer. The summary
keeps these limits: at most 250 words of prose, at most one diagram, at most one snippet of at most 15 lines (a diagram and a
snippet are no prose), and one line that starts with `Departures:`, which names each departure that the build record
shows for the slice (a decision that a writer replaced; an assumption of a writer is no departure and may stand in the
prose), or reads `Departures: none`. The drafter checks its own file with
`context-send slice S<n> --run <run folder> --print`, which refuses a file that breaks a limit, and commits nothing.

The session then runs `context-send slice S<n> --run <run folder>`. With Plannotator on, it sends the message of the
finished slice: a first line that names the slice and says that nothing is asked, the *slice diagram*, the summary and the
progress line `S<n> of <total> done · <done>/<all> tasks`; with it off, the message goes to the chat. The slice diagram is
one flowchart from left to right with one box `S<n>: <title>` for each slice of the change, the finished slices marked as
done and the slice of the message marked as current. A change whose design holds no `## Slices` section sends the message
with no diagram. The command is described in [The command `context-send`](README.md#the-command-context-send).

The summary file is no commit of its own: the next commit of the build carries it, which is the tests commit of the next
slice, or the one `Text-Only` commit when the next slice is a slice of text only (in a repo without specs, the one commit of
the next slice). The docs commit carries the summary of the last slice, or the commit of the build report when no doc changed. A summary that the send command refuses goes to a fresh drafter once, with the
lines of the refusal; after a second refusal the session puts the refusal to the owner as one question
([`skills/slice-build/FAILURES.md`](../../skills/slice-build/FAILURES.md)). A slice of text only gets its summary after its one commit, and that commit carries the summary of the slice before.

> [!NOTE]
> **Example:** The owner asks in words to build, loading `/idea-to-code:build`. The session sets
> `Base: main`, switches to `refuse-empty-file-name`, and runs S1: gate passes, test writer adds
> `test_empty_file_name_is_refused` at `POST /files`, red check sees `expected 400, got 201`,
> tests commit 1 carries `tests/test_upload.py` and the change folder with `Tests-For: S1`, code
> writer updates `upload/handler.py`, test-lock check and `pytest` pass, and code commit 2 ticks
> 1.1 and 1.2. S2 runs the same way (commits 3 and 4). The session then writes and commits
> `build-report.md` as commit 5 (it carries the summary file of the last slice when no doc changed):
>
> ```text
> test(upload): cover the empty file name refusal
> feat(upload): refuse an empty file name
> test(upload): cover a file name of only spaces
> feat(upload): refuse a file name of only spaces
> ```

## Stage 5: Whole suite and docs

| | |
| --- | --- |
| Runs | Always |
| Goes in | Every slice closed, with its commits, and the change folder. |
| Who acts | The agent: the session runs the commands; a fresh docs writer corrects the docs. |
| Checks | The whole suite, through the command runner, before and after the docs commit; the check command after it. |
| Comes out | A whole suite that passes, and the docs commit of the build (or the line that no doc changed). |
| Stops for the owner | The whole suite or the check command still fails after the second docs writer. |

A slice runs only its *test list* ([The command runner](#the-command-runner)), so the whole suite
runs here, once the last slice is closed.

1. The session runs the whole suite with `runner.py run test`, with `--run` and
   `--stage "Whole suite and docs"`. A failure goes to [Trouble](#trouble).
2. After the last code commit, the *docs pass* starts: one fresh docs writer reads the whole diff
   of the build and the change folder, and corrects each doc that the change made false or
   incomplete. It changes no code and no test file.
3. The session makes one *docs commit* for its work, before the commit of the build report. When no
   doc changed, the build makes no docs commit.
4. After the docs commit, the session runs the whole suite and the check command once more, each
   through the runner, with `--run` and `--stage "Whole suite and docs"`. When one fails, a fresh
   docs writer runs once more with the failure, and the docs commit is made again. A failure that
   stays after that goes to the owner, and the build report waits for the answer.

> [!IMPORTANT]
> **Stops for the owner when** the whole suite or the check command still fails after the second
> docs writer.

### The command runner

Each command of `repo.commands` runs through `runner.py` of the `slice-build` skill
([`skills/slice-build/runner.py`](../../skills/slice-build/runner.py)): the runner runs the command
of its key, logs the run with its time in the run folder, and gives back the exit code of the
command. A slice runs its *test list*, with `runner.py run test_scope`; a repo with no
`repo.commands.test_scope` runs the whole suite at each slice. The whole suite runs at Set-up and
twice in Whole suite and docs.

The test list has three sources, and `runner.py list` prints each test with its source:

- `tests commit`: a test file that a tests commit since the base added or changed;
- `may affect`: a path of the `May affect` line of the slice block in `design.md`;
- `added`: a file that the test writer names under `Added to the test list`, which the session
  passes with `--add`.

The runner passes each test to the command as one argument, with no shell, so a path that holds
a space or a `;` stays one argument. Where `repo.commands.test_scope.each` is `folder`, it passes
the folder of each test instead. When the whole suite fails in Whole suite and docs before the
docs writer starts, `runner.py find` names the first code commit where a failing test fails, and
so the slice that broke it. A failure after the docs commit goes to a fresh docs writer, and
`find` does not run. It runs only in a repo with a `repo.commands.test_scope`.

`runner.py numbers` prints the numbers of the build report from the log of the run folder and the
tests commits: for each slice, its scenarios, its tests and the seconds of its test list, and the
seconds of each run of the whole suite. The report carries them under `## Numbers`.

## Stage 6: Report and hand-off

| | |
| --- | --- |
| Runs | Always |
| Goes in | Every slice closed, with its commits, and the notes of the session. |
| Who acts | The agent. |
| Checks | The check command, which `commit` runs on the commit of `build-report.md`. |
| Comes out | The final report in `build-report.md`, committed with the summary file of the last slice when no doc changed; the hand-over to the owner; the next command. |
| Stops for the owner | The check command fails at the commit of `build-report.md`. |

1. After the docs pass of [Stage 5: Whole suite and docs](#stage-5-whole-suite-and-docs), the session writes the final report to `build-report.md` ([The final report](#the-final-report)). The docs commit carries the summary file of the last slice; when no doc changed, the commit of the report carries it.
2. The session commits `build-report.md`, alone or with the summary file of the last slice when no doc changed, after the last code commit
   ([`skills/slice-build/AFTER-LAST-SLICE.md`](../../skills/slice-build/AFTER-LAST-SLICE.md)).
   If the check command fails on the report commit, the session asks the owner to correct and
   recommit or stop.
3. The session ends the build with the *hand-over*, a message of three lines (what was built, the docs and the tests, and what comes next), sent with `context-send say` and `build-report.md` attached; with Plannotator off it goes to the chat. The docs pass and the whole suite send no message of their own.
4. The session appends the `event` of the kind `ended` to the log, names `/idea-to-code:verify <change>` for the owner
   to run in a fresh session ([`verify.md`](verify.md)), and does not start verify itself. At `run`, it starts the sub-agents of the first pass of verify.

### The final report

The final report records:

- `Base: <branch>`, each slice's commits (hash and title), the path of the summary file of each slice
  (`slices/S<n>.md`), and the `Project rules:` and `Check command:` lines once for the build;
- every assumption (with the question it answered), bug fixed, fix slice, lead, disputed test
  (ruling and correction commit), guard test, base/checkout failure (with owner answer), failed
  check, and stop (including resume point).

A build stopped before its last slice writes no `build-report.md`; the resumed run writes it.
Failed-check entries show when the test lock fired.

## Trouble

Trouble is the branch that any stage takes when a step fails, a writer disputes a test or a writer
finds a bug. It is no stage: it has no frame, no `Runs` row and no place in the stage list. The
build starts it from Set-up (a baseline run that fails), from Tests first (a failed red check or a
failed gate script), from Code (a failed test-lock check, a failed test list or check command, a
disputed test or a bug), and from Whole suite and docs (a failed whole suite or check command).
The build then goes back to the step that failed. The owner answers each stop of Trouble.

1. If a part fails: the session retries by the defaults of
   [When a part fails](#when-a-part-fails).
2. If the code writer disputes a test: the spec rules on it
   ([A disputed test](#a-disputed-test)).
3. If the code writer finds a bug: the session routes it
   ([A bug found during the build](#a-bug-found-during-the-build)).

### When a part fails

These defaults ([The rules of every phase](README.md#the-rules-of-every-phase)) hold when a part
fails (full retry and recovery rules in
[`skills/slice-build/FAILURES.md`](../../skills/slice-build/FAILURES.md)):

- **Baseline run:** pre-existing failures surface before any writer starts
  ([Stage 2: Set-up](#stage-2-set-up)).
- **Failed red check:** up to three fresh test writers follow the first, each given the failing
  test output.
- **Failed test-lock check:** the session restores test files from the newest tests commit,
  removes any added test files, and starts one fresh code writer with the finding.
- **Failed test list or check command:** one fresh code writer gets the output (after a
  failed check command, the session first unticks the slice's task boxes).
- **Base failure vs checkout failure:** when a command fails on an untouched test, the session
  checks a clean checkout of the default branch. If it fails identically there, it is a *base
  failure* (owner decides once: leave out, fix here, or run an approved alternate form; recorded
  in `build-report.md` for verify;
  [`CHECKS.md`, A failure that the default branch has too](../../skills/slice-build/CHECKS.md#a-failure-that-the-default-branch-has-too)).
  If a clean checkout of the current commit passes, it is a *checkout failure* caused by untracked
  local state, which the owner clears
  ([`CHECKS.md`, A failure of the checkout](../../skills/slice-build/CHECKS.md#a-failure-of-the-checkout)).
  Configured commands always run as written unless the owner approves a changed form.

> [!IMPORTANT]
> **Owner:** When the last retry still fails, the build stops and puts the failure to the owner as
> one question with the evidence.

### A disputed test

A *disputed test* is a committed test that the code writer says is wrong. The spec rules on it,
never the code writer. The steps below are defaults
([The rules of every phase](README.md#the-rules-of-every-phase); full mechanics in
[`skills/slice-build/FAILURES.md`](../../skills/slice-build/FAILURES.md)).

![A fresh test writer rules on a disputed test by the spec, the owner answers when the spec
cannot settle it or the test is disputed a second time, and the work then comes
back.](../../diagrams/disputed-test.svg)

*Figure:* A disputed test, from the dispute to the work coming back: two rulings by the spec,
and one answer by the owner.

1. The session restores test files and stashes the code writer's other edits.
2. A fresh test writer that has never seen the code reads the test, spec, and evidence and rules on
   each dispute: if the spec backs the code writer, it corrects the test; if the spec backs the
   test, the test stands.
3. Any correction passes the red check while code stays stashed and becomes a new tests commit.
4. The stashed work then returns and a fresh code writer runs part (e) with the rulings.

> [!IMPORTANT]
> **Owner:** When the spec is silent or unclear, or the same test is disputed a second time, the
> session puts the test, spec text, and both writers' evidence to the owner as one question. The
> owner's answer replaces the ruling; if it calls for a correction, a fresh test writer makes it.

> [!NOTE]
> **Optional:** A repo without specs ([A repo without
> specs](optional-parts.md#a-repo-without-specs)) has no spec to rule by, and its own rule for a
> disputed test.

### A bug found during the build

The code writer reports every bug it finds
([`skills/slice-build/BRIEFS.md`](../../skills/slice-build/BRIEFS.md)). These routes are defaults
([The rules of every phase](README.md#the-rules-of-every-phase)):

- **Reached by a test, or in new uncommitted code:** the code writer fixes it and lists it under
  `Bugs fixed` with a minimised repro, seam, and confirmed hypothesis; the final report records it.
- **Unreached, in code committed by an earlier slice of this change:** the code writer leaves it
  under `Bugs left`. After the current slice's code commit, the session appends a *fix slice* (a
  new slice block in `design.md` and one-task section in `tasks.md`, with `Done when` stating the
  minimised repro) and builds it next.
- **In code older than the change:** recorded as a *lead* (a finding listed in the report only).

> [!IMPORTANT]
> **Owner:** A bug in code from before the change goes to the owner as a scope question only when
> the slice cannot be done without the fix.

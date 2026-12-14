# Design

## Context

Today verify runs its checks in one session or one fresh sub-agent: the commands, the test lock, the ADR review, the docs check, the libraries, the two lines of each new test, the answered past commits, the verify rules with the code review, and OpenSpec's comparison. The report is text that the agent writes. Verify runs one fix round, and then once more: a finding still open goes to the owner. The code review judges the diff against the written standards and twelve smells of Fowler. A lead is listed in the report and is lost when the run ends. The docs check reads every doc that the diff touched or that names a changed thing, and in the fix round the code writer corrects the docs. The stages of verify, Intake, Repo checks, Review, Report and verdict, Fix round, and Result gate and hand-off, stand in `docs/reference/verify.md` and in the workflow-docs spec, which verify's reader checks; the tree check holds no stage table. The suite holds no word test: verify's reader checks a skill text against its spec. `i2c.yaml` is at version 6 on main, from the tracking item change.

Facts settled by side steps, each with its check:

- **Past verify passes.** In 19 builds of this repo, verify found 191 findings: 103 on the first pass, 30 on the second, 25 on the third, 25 on the passes after. 90 of the 191 were stale sentences in docs. See `evidence/01-past-verify-passes/`.
- **Code smells and the debt log.** The second edition of Fowler's Refactoring lists 24 smells, twelve beyond the code review of today, among them Long Function, Global Data and Loops. Test smells form a published catalogue (van Deursen et al. 2001, Meszaros 2007); two of them, Eager Test and Lazy Test, need the code that the test calls beside the test file. The CWE Top 25 of 2025 holds OS command injection (CWE-78), SQL injection (CWE-89), path traversal (CWE-22) and missing authentication for a critical function (CWE-306). A study of LLM reviewers found precision falls on subjective smells. See `evidence/02-code-smells-and-debt-log/` and its `CHECK.md`.
- **Coverage and planted-bug tools.** `diff-cover` reports only the changed lines of a coverage report, against `--compare-branch`; gremlins takes `--diff <ref>`, a branch or a commit; cargo-mutants takes `--in-diff <file>`. mutmut 3, Stryker JS and free PIT have no option to limit planted bugs to a diff. Most tools exit 0 when lines go untested or bugs go unnoticed, but cargo-mutants exits 2 on missed bugs and gremlins exits non-zero for other reasons, so an exit code says little. Each tool that takes a base takes it as the value of an option, as a word of its own. See `evidence/03-coverage-and-mutation-tools/` and its `CHECK.md`.
- **Nested sub-agents.** In Claude Code a sub-agent can start a sub-agent of its own when it waits for the reply; agy was not checked. The session starts the readers, so no text rests on nesting. See `evidence/04-nested-sub-agents/`.
- **A debt log.** SonarQube keeps a status for each issue and leaves accepted and false-positive issues out of its ratings, which is what the states fixed and dropped do here. Self-admitted debt splits into design, defect, documentation, requirement and test debt (Maldonado and Shihab 2015), and security debt is a kind of its own (Martinez et al. 2021) that cuts across code, docs and tests. See `evidence/05-tech-debt-log/` and its `CHECK.md`.

## Goals / Non-Goals

**Goals:**

- Each pass after the first reads only what changed since the last pass, unless the last full pass found many findings.
- Each reading check has one reader with one question and a fresh context.
- Each finding is a record that a later pass, the fix round and the owner read, and the report comes from the records alone.
- Nothing that a reader sees is lost: each lead and each item outside the change lands in the debt log.
- A docs finding is fixed by a docs writer with the lists of the plan.
- The owner sees each changed decision of Product design and Architecture design at the result gate.

**Non-Goals:**

- The debt skill: tidy, sort and pick up. Its own change after the Ship change.
- A threshold of coverage or of planted bugs.
- A fourth kind of pass, or a count of fix rounds that a repo can change.
- A tool of the kit for coverage or planted bugs: a repo names its own.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **A reader can judge wrong.** No test proves the judgement of a reader. Each finding cites what it breaks and says why, and the owner sees each one in the report. A smell is only a lead.
- **A scoped pass reads only the new commits.** A fix that breaks something in an older commit is seen only by a mechanical check or on the next full pass. The mechanical checks run in full on every pass, and three findings of the change in a full pass make the next pass full.
- **The smell reader will find leads in most changes.** Each lead goes into the debt log and keeps verify from passing in no case. The result gate keeps its criterion `open-finding`, so a lead in the report opens the gate, as today.
- **No test proves the skill texts.** The stages, the readers, the passes, the fix rounds and setup's questions are skill text, and the suite holds no word test. Verify's reader checks each rule against its spec, and the slices of text only close with the check command alone.
- **The debt log lives outside the repo.** A log on one machine is not on another, and no history brings back a lost entry. Each write is whole or nothing, under a lock.
- **The lead tools can be slow.** They run once per change, on the first pass.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The debt tool | its command line, with the home folder set to a temporary folder | each entry written to `debt.yaml`, the move to `debt.archive.yaml` on close, the filters of list, the refusal of an unknown type and of a duplicate, and that a failed write leaves the old files whole | when verify decides to write an entry, which the skill texts say | the file system, real, in a temporary folder; git, real, in a temporary repo for the project path |
| The verify record tool | its command line, on a change folder in a temporary repo | each record of a pass and of a finding in `findings.yaml`, the refusal of a finding with no why or no citation, the debt entry of a lead, and the answer of the count rule: full, or scoped from a commit | what a reader finds, and whether its judgement is right | git, real, in a temporary repo |
| The docs checks by machine | the command line of the verify record tool, on a temporary repo with a change folder | each retired name in a living doc, each link to a removed doc or section, and that the records are left out | a retired thing named in other words, and a stale sentence, which the docs reader judges | git, real, in a temporary repo |
| The runner | its command line, as today, with commands written into a temporary `i2c.yaml` | each new key run as written, the base added as its last argument, the stages of verify in the log, and the refusal of a lead tool with no base or of an unknown stage | what the coverage and planted-bug tools of a repo print | the commands of the repo: small stand-in commands written into the temporary config |
| The config check and the migration | their command lines, on fixture folders | each new key accepted with a right value and refused with a wrong one, the step to version 7, and its record under `maintainer/fixtures/setup-version/` | what a skill does with the value of a key | the file system, real, in a temporary folder |
| The skill texts | Not proven by a test | nothing | The stages, the readers, the scoped passes, the fix rounds, the debt entries, the result gate and setup's questions are skill text, and the suite holds no word test; verify's reader checks each rule against its spec | none |
| The judgement of the readers | Not proven by a test | nothing | A reader judges a diff, which no fixed test can hold; each finding cites what it breaks and says why, and the owner reads it in the report | none |

## Interface sheet

Settled at Program design.

### The debt tool

- Command: `python3 <folder of the slice-build skill>/debt.py <command> ...`, run inside a repo; `--root <folder>` names another repo. The log is `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the project of the run folder (`RUN.md` of the grilling skill): the path of the main checkout with each `/` turned into `-`, so every worktree of a repo writes one log.
- `path`: prints the path of the log.
- `add --type <security|code|test|docs> --text <one line> --where <path>:<line>[-<line>] --why <one sentence> --commit <hash> [--change <name> --pass <n> --check <check> --finding <id>] [--thread-id <id>] [--thread-name <name>]`: writes one open entry and prints its id, `D<n>`. The thread is the thread of the run in the Inbox, as the session gives it; the tool takes the project itself: the folder name of the main checkout.
- `list [--type <type>] [--change <name>] [--archive]`: prints one line per entry, `<id>  <type>  <where>  <text>`, sorted by id; with `--archive`, the closed entries.
- `close <id> --as <fixed|dropped> --why <one sentence>`: moves the entry from the log to `debt.archive.yaml`, and prints its id and state.
- An entry, as the files hold it: `id`, `type`, `state` (`open`, `fixed` or `dropped`), `text`, `where`, `why`, `found: { at, commit, project, thread_id, thread_name, change, pass, check, finding }`, where `thread_id` and `thread_name` are empty when the caller gives none, and `closed: { at, why }`, which is empty while the entry is open. The ids run `D1`, `D2` and on, and no id is used twice in a project, the archive included.
- Exit codes: 0 done; 1 a write that failed, with one line on stderr that starts with `debt:`, and each file whole: a failed write of the archive leaves both files as they were, and a failed write of the log after the archive leaves an id in both files, which counts as closed; 2 a refusal, with one line on stderr that starts with `debt:`, and nothing written: an unknown type or state, an empty text or why, a place with no line, no commit, an open entry with the same place and text, an id that is not open.
- Order: each write holds a lock and writes the whole file or nothing. A close writes the archive first, then the log; an id that stands in both files counts as closed, and the next write removes it from the log.
- It hides: the lock, the form of the YAML beyond the fields, and how it finds the project.

### The verify record tool

- Command: `python3 <folder of the slice-build skill>/findings.py <command> --change <name> ...`, run inside the repo. The file is `openspec/changes/<name>/findings.yaml`, and the archive keeps it with the change.
- `pass --change <name> --base <branch> --rules <openspec/verify.md|none>`: starts the next pass and prints `pass <n> <full|scoped> <from>..<to>`. Pass 1 is full from `git merge-base <branch> HEAD`. A later pass is full, from the same merge base, when the last full pass holds at least `repo.verify.full_pass_at` records of the kind `finding` (3 when the key is absent); otherwise it is scoped from the `to` commit of the pass before. `to` is `HEAD`.
- `add --change <name> --pass <n> --check <check> --kind <finding|lead|outside|answered> --why <one sentence> [--where <path>:<line>[-<line>]] [--cites <text>] [--introduced-by <commit>] [--type <security|code|test|docs>] [--thread-id <id>] [--thread-name <name>]`: writes one record and prints its id, `F<n>`. A `finding` needs `--cites`: the rule, the requirement, the scenario, the CWE id or the answer that it breaks. Each kind but `answered` needs `--where`. A `lead` and an `outside` need `--type`, and the call also adds a debt entry with the `to` commit of the pass and the thread, and prints its id after the id of the record. The thread goes to the debt entry only, and into no file of the repo.
- `done --change <name> --pass <n> --check <check> [--note <line>]`: marks a check as run on the pass; a note is printed at the end of the report, such as the `Project rules:` line of the code review.
- `set --change <name> --id <F<n>> [--route <fix|test-first|owner|past-commit|docs>] [--outcome <fixed|kept|answered|open>] [--type <type>] [--thread-id <id>] [--thread-name <name>]`: writes the route or the outcome of a record. The outcome `kept` needs `--type` and adds a debt entry that names the record, with the thread.
- `report --change <name> --pass <n>`: prints the report of the pass in Markdown: `Verify rules: <rules>`, `Base: <branch>` and `Pass: <n>, <full|scoped>, <from>..<to>` first; then `## Findings`, one section per check that ran, each record with its why, citation, place and the commit that brought it in, and `No finding.` under a check that ran with none; then `## Open from earlier passes`, each record of the kind `finding` of an earlier pass whose outcome is empty or `open`, and each line names `pass <n>` and the full `to` commit of that pass; then `## Leads`, `## Outside the change` and `## Answered`, each record with its debt entry; then the notes.
- `docs --change <name> --base <branch>`: the docs checks by machine, below.
- The checks, as `--check` takes them. Mechanical: `test`, `check`, `slice_check`, `test_lock`, `doc_examples`, `retired_name`, `removed_link`, `scenario_line`, `fails_when_line`, `libraries`, `past_commits`. Reading: `code_review`, `smell`, `unasked`, `docs`, `adr`, `decisions`, `verify_rules`, `openspec`, `leads`. Owner: `result_gate`, a change to code or tests that the owner asks for at the result gate, a record of the kind `finding` of the last pass that cites the owner's comment.
- `findings.yaml`: `passes`, each with `number`, `kind`, `base`, `rules`, `from`, `to`, `at`, `ran` and `notes`; and `findings`, each with `id`, `pass`, `check`, `kind`, `cites`, `why`, `where`, `introduced_by`, `type`, `route`, `outcome` and `debt`. A place stands at the `to` commit of its pass. The file holds no thread of the Inbox.
- Exit codes: 0 done; 1 for `docs` with a hit; 2 a refusal, with one line on stderr that starts with `findings:`, and nothing written: an unknown check, kind, route, outcome or type, a missing why, citation, place or type, a place with no line, a pass or an id that does not exist, a change folder that does not exist.
- Order: each write holds a lock, so readers that record side by side keep every record. `report` reads the records as they are.
- It hides: the lock, how it reads git, and how it calls the debt tool.

### The docs checks by machine

- Command: `python3 <folder of the slice-build skill>/findings.py docs --change <name> --base <branch>`.
- The retired names: each item of `### Retired` under `## Docs` of the design; an item that holds a code span gives the text of the span, and any other item gives its whole text. `none` gives nothing.
- The removed docs: each item of `### Removed`, a path or a path with `#<heading>`, and each doc that the diff from the merge base deletes.
- A living doc: a file that git tracks, that reads as UTF-8 and that holds no NUL byte, except the archive of changes (`openspec/changes/archive/`), the ADR folder (`repo.adr_folder`), `CHANGELOG.md`, the change folder, each main spec `openspec/specs/<capability>/spec.md` that a delta of the change names, and each file that matches a pattern of `repo.commands.test_files`, by the glob rules of the test lock (`runner.py` `matches`); with no such key, no file is left out as a test file.
- Output: one line per hit, `<path>:<line>: retired name <name>` or `<path>:<line>: link to removed <target>`; a link is an inline Markdown link whose target resolves, from its file, to a removed doc or section.
- Exit codes: 0 with no hit, 1 with a hit, 2 a refusal: a change folder with no design or no `## Docs` section.
- It hides: how it parses the Docs section and the links.

### The runner

- `run coverage --base <branch> [--run <run folder>] [--stage <stage>] [-- <word>...]` and `run planted_bugs ...` in the same form: run `repo.commands.<key>` through the shell, with each word after `--` and then the full hash of `git merge-base <branch> HEAD` added, each as one quoted argument; the base is always the last word.
- `run doc_examples [--run <run folder>] [--stage <stage>] [-- <word>...]`: runs `repo.commands.doc_examples` through the shell as written.
- `--stage` takes the six stages of the build and the six stages of verify: `Intake`, `Mechanical checks`, `Reading checks`, `Report and verdict`, `Fix round`, `Result gate and hand-off`.
- Exit codes: the exit code of the command; 125 for a key that `i2c.yaml` does not name, for `coverage` or `planted_bugs` with no `--base`, and for a stage that it does not take, with one line on stderr that starts with `runner:`, and nothing runs.
- It hides: how it finds the merge base, and the quoting.

### The config check and the migration

- Keys, each optional: `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, each text that is not empty; `repo.verify.full_pass_at`, a whole number of 1 or more. The block `repo.verify` holds no other key.
- `check_config.py`: exit 0 on a valid file, with a line of news for a file of version 1 to 6; exit 1 with one finding per key that names the key and the kind that it accepts. `--keys` lists each new key with its kind and `optional`.
- `migrate_config.py --root <folder> [--dry-run]`: on a file of version 6, exit 0, and the file differs only in the digit of the line of the version; on a file of version 7, exit 0 with the line that the file is current. It needs no `--set` value for this step.
- The version record: `maintainer/fixtures/setup-version/7/keys.txt` and `hashes.txt`. The current version stands in four places: `CURRENT_VERSION` of the check script, the last step of the migration program, the section `## Version 7` of `skills/setup/MIGRATE.md`, and `version: 7` in `examples/i2c.yaml`.
- It hides: how the file is parsed.

### The skill texts

- The stages of verify, in `skills/verify/SKILL.md` and `docs/reference/verify.md`: Intake, Mechanical checks, Reading checks, Report and verdict, Fix round (`Only when` a pass holds a finding), Result gate and hand-off.
- A pass: the session runs `findings.py pass`, then starts side by side one mechanical sub-agent (size `medium`) and one reader per reading check (size `large`), with the brief of its section of `skills/slice-build/READERS.md` and the line of the pass. Each records with `findings.py add` and ends with `findings.py done`. The session then runs `findings.py report` and shows it word for word. Verify has passed when no record of the kind `finding` of the change is open, one of this pass or one of an earlier pass.
- `skills/slice-build/READERS.md`: `## Every brief` (the change, the working branch, the pass and its commits, the record commands, the thread of the run; no evidence path and nothing of the build), `## The mechanical sub-agent`, `## Unasked work`, `## Docs`, `## ADRs`, `## Decisions`, `## Verify rules`, `## OpenSpec's comparison` and `## Leads`. A reader of a full pass reads the diff from the merge base; a reader of a scoped pass reads `<from>..<to>`. Each reader reports what it meets outside the change in its own reading as `outside`.
- `skills/code-review/SKILL.md`: `### The standards brief` and `### The smell brief`. The smell brief names Fowler's 24 smells, the test smells and the CWE Top 25; it reads in full each file that the diff touches, and for a test file the code that the test calls. A smell in the change is a `lead` of the type `code` or `test`; a weakness of the CWE Top 25 in the change is a `finding` of the type `security` that cites `CWE-<n>`, also where it is a smell of code or of a test too. In verify each brief is a reader of its own, with the checks `code_review` and `smell`; outside verify the review runs both and gives one report.
- The leads: on the first pass only, where `i2c.yaml` names one of the two commands, the lead reader runs `runner.py run coverage --base <Base>` and `runner.py run planted_bugs --base <Base>` and judges each line or bug with the diff; the exit code of a lead tool decides nothing.
- `skills/slice-build/FIX-ROUND.md`: up to three rounds in a verify run; the route `docs` beside the routes of today; the writers in the order test writer, code writer, docs writer (size `medium`, with the four lists of the plan and the docs findings), and the commits tests, fix, docs, report; `findings.py set` for the route before the writers and the outcome after; after the third round, one question per open finding, all in one Inbox message; an answer of fix starts the next round, and an answer of keep sets the outcome `kept`, with the thread of the run; a round that the owner's answer at the result gate starts records each change to code or tests that the owner asks for with `findings.py add --check result_gate` on the last pass, before its routes.
- `skills/owner-gate/SKILL.md`: the criterion `changed-decision` of the result gate: the ledger of the change holds an entry of the phase build or verify that replaces an entry of the scope `product` or `architecture`. A replaced entry of the scope `program-design` is listed in the summary.
- `skills/grilling/MODELS.md`: the mechanical sub-agent of verify, `medium`; each reader of verify, `large`.
- `skills/setup/SKILL.md` and `skills/setup/MIGRATE.md`: the three questions on `repo.commands.coverage`, `repo.commands.planted_bugs` and `repo.commands.doc_examples`, each with none as an answer, recommending a command that the repo shows; no question on `repo.verify.full_pass_at`.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The stages, the readers, the full and scoped passes, the finding records and the debt log, in `docs/reference/verify.md`.
- The four keys of verify, in `docs/reference/setup.md`.
- The terms reader, lead, finding record, debt log, full pass and scoped pass, in `GLOSSARY.md`.

### Changed

- The fix round: search `one fix round`, `once more`, `second pass`, `single round`.
- The stages of verify, Mechanical checks in place of Repo checks and Reading checks in place of Review: search `Repo checks`, `Stage 3: Review`, `stage-3-review`; the stage sections of `docs/reference/verify.md`, the stage list of `docs/reference/README.md`, `workflow.html` and the stage map `diagrams/verify-stages.svg`.
- The fix round's map: `diagrams/fix-round.svg`.
- The smell baseline of the code review: search `smell baseline`, `Fowler`.
- The criteria of the result gate: search `open-finding`.
- The docs check: search `docs check`.

### Retired

- `Repo checks`

### Removed

none

## Slices

### S1: A pass records a failed test run and a lead, and the lead lands in the debt log
Delivers: A pass is recorded; A finding of the change; The report of a pass; A lead of the change; The first entry of a project; An entry from verify; No file in the repo; A stage of verify; The thread stays out of the repo
Seam: The verify record tool; The debt tool; The runner; The skill texts
May affect: maintainer/test_runner.py, maintainer/test_verify_clean_context.py
Depends on: none
Done when: In a temporary repo, a pass started with `findings.py pass` records the failed test command, run at the stage `Mechanical checks`, as a finding, and a lead whose entry stands in `debt.yaml` under the temporary home, and `findings.py report` lists both.
Evidence: none

### S2: The debt log in full
Delivers: Two worktrees of one repo; The path of the log; An entry with no commit; An entry with no why; An unknown type; The same debt twice; An entry is fixed; An id that is not open; The next id after a close; A write that fails; Two writes at once; A close stopped between the two files; The open entries of one type; The entries of one change; The closed entries; An entry names its project and its thread; An entry with no thread
Seam: The debt tool
May affect: none
Depends on: S1
Done when: Each command of `debt.py` runs as its block of the interface sheet says, and a failed write leaves both files as they were.
Evidence: evidence/05-tech-debt-log/README.md (security as a type of debt, and the states of closed debt)

### S3: The finding records in full and the count rule
Delivers: A finding with no why; A finding with no citation; An unknown check; A lead with no type; A place with no line; A check with no finding; A note of a check; An answered offence; An item outside the change; Two readers record at once; Leads do not count; Findings of the change count; An answered record with no place; A change name that is a path is refused; A finding that an earlier pass left open
Seam: The verify record tool
May affect: none
Depends on: S1
Done when: `findings.py add`, `done`, `report` and `pass` run as the interface sheet says, and `pass` answers full or scoped from the records of the last full pass.
Evidence: none

### S4: The docs checks by machine
Delivers: A retired name in a living doc; A link to a removed doc; A retired name in a record; A retired name in a main spec with a delta; A design with no Docs section; A file that is no text; A retired name in a test file; A repo with no test-file patterns
Seam: The docs checks by machine
May affect: none
Depends on: S1
Done when: `findings.py docs` prints each retired name and each link to a removed doc in a living doc of a temporary repo, and nothing for the records.
Evidence: none

### S5: The keys of verify and version 7
Delivers: A repo with the three commands; A count of zero; A command that is no text; The keys of verify are listed; A file of version 6; A workspace file of version 6; A file of version 6 before its migration; The step to version 7; A file from before the version; A workspace file; A file of version 1; A trial run on a file of version 1; A file of version 2; A trial run on a file of version 2; A file of version 3; A workspace file of version 3; A repo file in a workspace; A repo file of version 4; A workspace file of version 4; A file of version 5; A workspace file of version 5
Seam: The config check and the migration
May affect: maintainer/test_check_config.py, maintainer/test_migrate_config.py, maintainer/test_setup_version.py, maintainer/test_setup_workspace.py, maintainer/test_tree_check_rules.py
Depends on: none
Done when: The check script accepts and refuses the four keys as the interface sheet says, the program takes a file of version 6 to version 7, and the record of version 7 stands, with `version: 7` in `examples/i2c.yaml` and the heading `## Version 7` in the migration guide.
Evidence: none

### S6: The runner runs the three commands, with the base for two
Delivers: The base reaches the planted-bug command; A lead tool with no base; The examples of the docs
Seam: The runner
May affect: maintainer/test_runner.py
Depends on: S1, S5
Done when: `runner.py run planted_bugs --base main` runs the command with the merge base as its last argument, and the runner refuses a lead tool with no base.
Evidence: evidence/03-coverage-and-mutation-tools/README.md (each tool takes the base as the value of an option, as a word of its own; outside tool)

### S7: The stages, the mechanical sub-agent and the readers of verify
Delivers: The verify skill names the six stages; A pass starts its sub-agents; The checks of each kind; The first pass; A pass after a full pass with three findings; A pass after a full pass with two findings; A repo that sets its own count; A scoped pass runs the test command; The build ends at run; A worker starts verify; Verify in a session that did not build; The sub-agents of a pass of verify; The docs writer and the verify sub-agent; A doc still names a removed flag; The docs are true; Verify runs the test command; A change with no Docs section at verify; A test with no Fails when line
Seam: The skill texts
May affect: maintainer/test_findings.py
Depends on: S3, S4
Done when: The verify skill runs each pass through `findings.py` with one mechanical sub-agent and one reader per reading check from `READERS.md`, and no test under `maintainer/` reads `skills/verify/SKILL.md`.
Evidence: none

### S8: The smell reader
Delivers: The smell brief names its lists; A long function in the change; A command built from input; Debt next to the change; A test file and the code it calls; Verify starts the two briefs as two readers; A review of a branch
Seam: The skill texts
May affect: none
Depends on: S7
Done when: The code-review skill holds the standards brief and the smell brief, and verify starts each as a reader of its own.
Evidence: evidence/02-code-smells-and-debt-log/README.md (Fowler's 24 smells of the second edition, the test smell catalogues and the CWE Top 25 of 2025)

### S9: The lead tools and the examples of the docs
Delivers: The first pass of a repo with a coverage command; A later pass runs no lead tool; A repo with no lead tool; A lead tool that exits non-zero; A failing example of the docs; No command for the examples; A file with none of the keys; A pass with only leads
Seam: The skill texts
May affect: none
Depends on: S6, S7
Done when: The lead reader of the first pass runs the two lead tools through the runner with the base, the mechanical sub-agent runs the examples of the docs on every pass, and each step is skipped where its key is absent.
Evidence: evidence/03-coverage-and-mutation-tools/README.md (what each tool reports, and that its exit code says little; outside tool)

### S10: The route and the outcome of a record
Delivers: The owner keeps a finding; The routes of a round; A change that the owner asks for at the result gate
Seam: The verify record tool
May affect: none
Depends on: S3
Done when: `findings.py set` writes the route and the outcome of a record, and the outcome `kept` adds a debt entry that names the record.
Evidence: none

### S11: The decisions reader and the criterion changed-decision
Delivers: Code that breaks an answer of the owner; A departure with no entry; A departure that the ledger records; A changed decision of Product design; A changed choice of Program design
Seam: The skill texts
May affect: none
Depends on: S7
Done when: The decisions reader holds the code to the decisions of the change, and the result gate holds `changed-decision` for a replaced decision of Product design or Architecture design.
Evidence: none

### S12: Setup's three questions
Delivers: The section of version 7; A repo that shows a coverage script; No tool for planted bugs; A repo that shows no command; A repo migrated from version 6; A fresh repo
Seam: The skill texts
May affect: none
Depends on: S5
Done when: Setup asks the three questions in a fresh repo and in a repo that it migrates from version 6, and the section of version 7 of the migration guide says so.
Evidence: none

### S13: Up to three fix rounds, with a docs writer
Delivers: A finding that a round left open; A finding fixed in the second round; A finding open after the third round; The owner asks for a fix; A stale sentence after a fix; A round with tests, code and docs findings; Verify finds a fault; A docs commit that breaks a test; A failure that stays after the second docs writer
Seam: The skill texts
May affect: none
Depends on: S7, S10
Done when: The fix round runs up to three rounds with a docs writer, writes the route and the outcome of each record with `findings.py set`, and then asks the owner.
Evidence: none

### S14: The verify rules template holds only the rules of a repo
Delivers: A fresh repo's verify rules; The verify rules of a migrated repo; A check that the repo changed
Seam: The skill texts
May affect: maintainer/test_setup_version.py
Depends on: S12
Done when: `examples/verify.md` and this repo's `openspec/verify.md` hold no check of the code review and no check for unasked work, the record of version 7 holds the new hash of `examples/verify.md`, and the section of version 7 of the migration guide tells the session to remove the two checks from a repo's `openspec/verify.md` where they stand as the template wrote them.
Evidence: none

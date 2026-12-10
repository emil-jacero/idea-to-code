# Design

## Context

See `proposal.md` for the why. This file holds what shapes the how.

- **The seams today.** The stage Slices and tests asks each seam as a question to the owner, after the cut. `skills/grilling/SEAM.md` holds the form of that question, and a seam entry has the scope `slices`. A spec requires both, and the write stage stops when a seam is still open.
- **Program design today.** `skills/idea/LEVELS.md` gives the level no topics and no result of its own: the agent settles what it finds, and marks its least sure choices at the end. The same file says that only an entry that replaces another can take a doubt, while the spec and the tool let every choice of the agent take one.
- **The ledger today.** The ledger holds the idea, its history, the claims and the entries. It has no record for a behaviour, and `decisions.md` is printed from the entries only. `lint` searches the change files for ids of the ledger and reads nothing else of a plan.
- **The plan today.** `design.md` ends with the Slices section, and each slice block holds five fields. The `Seam` field is an interface in words. No section says which docs a change touches.
- **The kit calls no outside service today.** Every script of the kit works on files of the repo. The script of the library check is the first that sends anything out.
- **The config file is being rewritten.** The change `config-form` is in its build. It gives the config file of a project a new form, and its last slice makes the tree check fail on any file that names a key of the old form. So this change adds no key and names none by its dotted name.
- **This plan is in the new form.** The flow of today plans this change and builds it. The plan still holds the four new sections below, so that the owner reads one plan in the form before approving the form. Each row of the seam map has a name that also reads as an interface in words, because the build of today reads the `Seam` line that way. The ledger tool of today has no command for a critical mark, so the critical behaviours of this change stand in `decisions.md` as one decision of Product design.

## Goals / Non-Goals

**Goals:**

- A plan says which behaviours are critical, where the tests of each part go, what those tests miss, and which behaviour no test proves.
- The owner gets a seam question only where a real alternative exists.
- A test writer finds the exact names of each interface in the plan.
- No library enters a plan without its public facts on one sheet, and no name of a private library leaves the machine.
- A change folder, a ledger and a run from before stay valid.

**Non-Goals:**

- No key of the config file, no switch for a topic, no test strategy document of a repo and no change of setup. They come with the change of the Build phase.
- Nothing that the build or verify does with the new parts of a plan: no break check for the tests of a critical behaviour, no rule that a writer adds no library, no comparison of the dependency files with the plan, no search of the docs by the four lists.
- No criteria of a project's own for a critical behaviour.
- No test that runs a session. The skill text is proven as text, as today.

## Decisions

The decisions of this change stand in `decisions.md`, each under the level that settled it.

## Risks / Trade-offs

- [`config-form` and `runbook-road` edit the same skill files, `skills/ledger/ledger.py` and `maintainer/check_tree.py`] → The change that merges second is rebased, and its plan is checked again by its claims. The new text of this change names no key of the config file by its dotted name.
- [The build of today builds this plan] → Its briefs name no seam map. The session that runs the build copies the block of each named row into the brief of the test writer. The briefs of the kit say it themselves from the next change on.
- [Three slices hold 21 or 22 scenarios each] → That is more than any slice of the change before. The lint of a plan came in with the gap check, after the cut was agreed. A tenth slice would have changed the cut and sent the four seam answers back to the owner, so the lint went into the slices that it checks.
- [The three services can change their form] → The tests run on saved answers and miss it. The script then reports each fact of that service as unknown and exits 3, and never reports a library as not found. The skill says how to save new answers.
- [The limit of 12 months flags a library that is finished and stable] → A flag is no stop: the reader says whether it is real, and the owner judges.
- [The reader can give a wrong all-clear on a look-alike name] → Nothing checks the reader. The sheet holds the facts that the reader used, and the owner sees both.
- [The four criteria are a closed list] → A project whose worst fault is none of the four gets no mark until the change of the Build phase brings a project's own criteria.
- [The lint takes a ledger with the list of marks as a plan of the new form] → A refine of an older change that adds a mark must then write the four sections. The write stage writes them in every repo, so the refine does.
- [A kept answer is written by a session, with no tool] → The seam map says that no test proves it. The plan commit holds the change of the file, and the owner reads it at the plan gate.
- [The skill text is proven as text only] → A test shows that a rule is written, and not that a session follows it. That is the limit of the seam that the owner chose, and the seam map states it.

## Findings of the side steps

- **What a script can fetch about a library.** The research read four public sources on the health of a library and probed the services on 2026-12-09. The service deps.dev gives the versions, the licences, the advisory ids, the source repository and its Scorecard for seven package systems. The vulnerability database OSV answers for one version of one package. The registries of PyPI and npm add the release dates, withdrawn and deprecated versions and, for npm only, the maintainers. No call needs a key. Two limits are written in a source: a release within the last 12 months, and more than one maintainer. The registry of PyPI gives no list of maintainers, so that fact reads as unknown there. The note and the saved answers are in `evidence/01-library-health-indicators/`.
- **The Go module proxy as the registry of Go.** A runnable check on 2026-12-10 showed that the proxy answers 404 for a module that does not exist, and gives the versions, the date of the latest version and the source repository of one that does, with no key. The check and its output are in `evidence/02-go-module-proxy/`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The command line of the ledger tool | `skills/ledger/ledger.py`, run as a command on a scratch run folder or a scratch change folder | What a session gets: the exit code, the written ledger, the printed decisions file, the output of the lint and each refusal | Which function inside the tool is wrong | None |
| The text of the skill files | Each skill file and each example config, read by a test | A rule that is missing, or that stands in the wrong file | Whether a session follows the rule | None |
| The command line of the library check script | `skills/library-check/library_check.py`, run as a command with a folder of saved answers | The sheet, each flag, the exit code of each case, and the address and the text of each request, with no network | A service that changed its form after the answers were saved | deps.dev, OSV and the registries of PyPI, npm and Go: real answers, saved once and read from a folder that an option names |
| The tree check on a copy of the repo | `maintainer/check_tree.py`, run on a copy of the repo tree with one planted fault | A reference document that breaks its form | Whether a sentence of a document is true | None |
| What the script of the library check sends in a header | Not proven by a test | Nothing | A header that names the user, the repo or the machine. The code review of verify reads the one function that sends | None |
| A kept answer in a file of written standards | Not proven by a test | Nothing | A rule that lands in the wrong file, or a line of the file that is lost. The plan commit holds the change of the file, and the owner reads it at the plan gate | None |

## Interface sheet

Settled at Program design. One block for each row of the seam map that is an interface.

### The command line of the ledger tool

**Names.**

- `ledger.py critical add --run <folder> --behaviour <name> --criterion <criterion> --why <text> [--by agent|owner]`
- `ledger.py critical drop --run <folder> --behaviour <name> --why <text> [--by agent|owner]`
- The values of `--criterion`: `money`, `lost-data`, `security`, `public-contract`.
- The value `rule` of `--leads-to`, on `answer`, `choice` and `replace`.
- In `questions.yaml`: the list `critical`, after `claims`. A record holds the keys `behaviour`, `criterion`, `why`, `by`, `at`, `dropped_by`, `dropped_why` and `dropped_at`. The last three hold `null` until the mark is dropped.
- In `decisions.md`: the block `### Critical behaviours`, the last block of `## Product design`. Its table has the columns `Behaviour`, `Criterion`, `Why` and `Marked by`. With no mark that stands, the block holds the line `No behaviour of this change is marked as critical.`
- `ledger.py lint <change folder>`, with three new checks: the marks, the `Seam` lines and the four sections.

**What a caller must know.**

- `--behaviour` is the name of a requirement, the text after `### Requirement:` in a spec of the change. `--by` is `agent` when it is left out.
- A behaviour holds at most one mark that stands. `critical add` on a behaviour whose mark was dropped adds a new record.
- `critical add` on a ledger with no list `critical` creates the list. `init` writes an empty list.
- A call that writes a mark prints `decisions.md` again where the file stands beside the ledger, as every write of the ledger does.
- A ledger with no list `critical` prints no block, and its `decisions.md` stays as an earlier version printed it.
- Exit 0: the mark is written. Exit 1, with nothing written: an empty behaviour; an empty why; a second mark on a behaviour whose mark stands; a drop of a behaviour that holds no mark that stands. Exit 2: a wrong call, such as an unknown criterion.
- `check` exits 1 on a mark with no behaviour, with a criterion that is none of the four, or with a `by` that is neither `agent` nor `owner`.
- `lint` exits 1 and names each hit: a mark that stands on a name that is no requirement of the change folder; a name on a `Seam:` line that is no row of the seam map, where `design.md` holds `## Seam map`; one of the four sections that is missing, out of order or after `## Slices`, where the ledger holds the list `critical` and `design.md` holds `## Slices`.
- A row of the seam map is named by its first cell. A semicolon divides two names on one `Seam:` line.
- `lint` reads no line of `design.md` that stands inside a fenced code block: such a line is no heading, no `Seam:` line and no row of the seam map.

**What it hides.** How the tool writes the ledger and its hash, how it reads the requirement names of a spec, and how it reads the table of the seam map.

### The text of the skill files

**Names.** The files that hold the new rules, and the headings that another file names.

| File | Holds |
| --- | --- |
| `skills/idea/LEVELS.md` | `## Critical behaviours`: the four criteria and the mark. `## The seam map`: when the seams are settled, and the gap check. `## The topics of Program design`: the four topics, the result of each, and the skill to load. `## The doubts`: every choice of the agent can take one. `## Side work`: the library check |
| `skills/grilling/SEAM.md`, with the new title `# The seam map` | `## A row of the map`, `## A row with a real alternative` and `## The gap check`: the form of a seam entry and of a seam question |
| `skills/grilling/KEEP.md`, a new file | `## The offer` and `## The capture`: when the agent offers to keep an answer, and how the rule waits |
| `skills/idea/SECTIONS.md`, a new file | `## Seam map`, `## Interface sheet`, `## Libraries`, `## Docs` and `## A small change`: the form of the four sections of a design |
| `skills/library-check/SKILL.md`, a new skill | `## Run the script`, `## The reader`, `## The sheet goes to the owner` and `## When the check does not run` |
| `skills/idea/SKILL.md` | The seams of the grill and the stops after it |
| `skills/idea/WRITE.md` | The steps keep their numbers. The step that writes the design writes the four sections and the `Seam` lines; the step of the captures writes a kept rule; the step that checks the change folder holds the two checks of the interface sheet |
| `skills/grilling/CUT.md` | A slice takes its seam from the seam map |
| `skills/grilling/MODELS.md` | The row of the reader of a library check |
| `skills/owner-gate/SKILL.md` | The overview of the plan gate: `## Critical behaviours` and `## Not proven by a test`, after `## Least confident` |
| `skills/slice-build/BRIEFS.md` | The two sentences on the seam map and the interface sheet |
| `skills/ledger/SKILL.md` and `skills/grilling/LEDGER.md` | The commands of a mark, the value `rule` and the new checks of the lint, each with an example line |
| `examples/openspec-config.yaml` and `openspec/config.yaml` | The rule for the design that names the four sections, and the `Seam` field as the rows of the seam map |

**What a caller must know.**

- A session reads `LEVELS.md` when the grill starts, `SEAM.md` when Architecture design settles the seams, `SECTIONS.md` when Program design starts and again in the write stage, `KEEP.md` after an answer of the owner on a topic of Program design, and the skill `library-check` when a plan wants a library.
- The form of each of the four sections stands in `SECTIONS.md` and nowhere else. `WRITE.md` and `LEVELS.md` point at it.
- A text of the kit that speaks of a key of the config file names it in plain words, such as "side steps are off" and "the list of written standards".

**What it hides.** The wording of each rule, and the order of the sentences inside a section.

### The command line of the library check script

**Names.**

- `python3 skills/library-check/library_check.py --system <system> --name <name> [--version <version>] --out <folder> [--answers <folder>] [--today <YYYY-MM-DD>]`
- The values of `--system`: `cargo`, `go`, `maven`, `npm`, `nuget`, `pypi`, `rubygems`.
- In the folder of `--out`: `sheet.md`, `facts.json` and the folder `answers/`.
- The headings of `sheet.md`: `# Library sheet: <system> <name> <version>`, then `## Real and the one meant`, `## Maintained`, `## Safe`, `## Comes with it` and `## Used by others`.
- The facts of `sheet.md`, one line each, as `- <fact>: <value>`:

| Group | Facts |
| --- | --- |
| Real and the one meant | `Registry`, `Source repository`, `First release`, `Look-alike name` |
| Maintained | `Last release`, `Release of this version`, `Maintainers`, `Withdrawn or deprecated` |
| Safe | `Known vulnerabilities`, `Scorecard`, `Security policy` |
| Comes with it | `Licence`, `Direct dependencies`, `All dependencies`, `Install scripts` |
| Used by others | `Stars`, `Forks` |

- A flagged line: `- FLAG <fact>: <value> (<source of the limit>)`.
- The line under the title of a sheet for a library that was not found: `NOT FOUND: <service> does not know <name>`, with the version where only the version is unknown.
- The keys of `facts.json`: `system`, `name`, `version`, `version_taken`, `checked`, `found`, `not_found_in`, `unknown_services`, `facts` and `flags`.
- The files of `answers/`, one for each call, each with the keys `url`, `request`, `status` and `body`:

| File | The call |
| --- | --- |
| `depsdev-package.json` | The package at deps.dev: its versions and its default version |
| `depsdev-version.json` | The version at deps.dev: its licences, its advisories, its source repository, and whether it is deprecated |
| `depsdev-dependencies.json` | The dependencies of the version at deps.dev, for `cargo`, `maven`, `npm` and `pypi` |
| `depsdev-project.json` | The source repository at deps.dev: its stars, its forks and its Scorecard |
| `osv-query.json` | The known vulnerabilities of the version at OSV |
| `registry-package.json` | `pypi` and `npm`: the package. `go`: the latest version of the module |
| `registry-version.json` | `pypi`: the version. `go`: the version of the module |
| `registry-list.json` | `go`: the list of the versions |

**What a caller must know.**

- `--name` is the name as the registry writes it. For `go` it is the module path, and for `maven` it is the group and the artifact with a colon between them.
- With no `--version`, the script takes the latest version: the one that the registry gives for `pypi`, `npm` and `go`, and the default version of deps.dev for the other systems. The sheet says that the script took it, and `version_taken` is `true`.
- `--today` is the day of the check. With none, it is the day of the call.
- Exit 0: the sheet is written, with or without a flag. Exit 1: the library or the version was not found, and the sheet says so under its title. Exit 2: a wrong call, and no sheet is written. Exit 3: a service gave no answer, and the sheet reads each fact of that service as `unknown` and names the service.
- For `pypi`, `npm` and `go` the registry decides whether a library exists, and deps.dev decides for the other systems. A not found of the deciding service gives exit 1 also when another service gave no answer. No answer of the deciding service gives exit 3, and never a not found. OSV never decides.
- A library that its registry knows and deps.dev does not: exit 0, each fact of deps.dev reads as `unknown`, and the sheet says that deps.dev does not know the library.
- A fact that the script does not read for a system reads as `not read`. A fact that no service gave reads as `unknown`. Neither gets a flag.
- Five facts can get a flag: `Last release`, when it is more than 12 months before the day of the check; `Maintainers`, when the registry names one; `Known vulnerabilities`, when the version has one, with each id; `Licence`, when none is declared; `Withdrawn or deprecated`, when the publisher withdrew or deprecated the version. The first two limits come from the Concise Guide for Evaluating Open Source Software of the OpenSSF, and the sheet names it.
- `Look-alike name` always reads `for the reader`: the script does not look for one.
- A request holds the system, the name and the version of the library, and nothing else of the project. `request` is the text that was sent, or `null` for a call that sends none.
- With `--answers`, the script calls no service. It takes a saved answer only when its `url` and its `request` equal what the script would send. A file that is missing or that differs counts as no answer.
- A call waits at most 20 seconds, and one check makes at most eight calls.

**What it hides.** Which address of a service gives which fact, how the script reads an answer, and how it waits.

### The tree check on a copy of the repo

**Names.**

- `python3 -I -B maintainer/check_tree.py [--tree <folder>]`
- The words that a stage of `docs/reference/idea.md` must hold: `critical behaviour` in `Product design`, `seam map` in `Architecture design`, `interface sheet` in `Program design`, and `seam map` in `Slices and tests`.
- The words that the `**Open:**` note of the stage `Slices and tests` must hold: `test strategy document`.

**What a caller must know.**

- With no `--tree`, the check reads the repo that holds it. With `--tree`, it reads the copy.
- A stage that does not hold its words fails the check. The line of the failure names `docs/reference/idea.md` and the stage, and the exit code is not 0.
- The words are found whatever their case, also where a line of the document breaks between them.

**What it hides.** How the check finds a stage and a note in a document.

## Libraries

Settled at Program design.

none

The script of the library check needs only Python.

## Docs

Settled at Slices and tests.

### New

- What a critical behaviour is, the four criteria, and that the owner corrects the marks at the plan gate: `docs/reference/idea.md`, stage Product design.
- The seam map, the row with a real alternative and the gap check: `docs/reference/idea.md`, stage Architecture design.
- The four topics of Program design, the interface sheet and the offer to keep an answer as a rule: `docs/reference/idea.md`, stage Program design.
- The library check: what the script fetches, what leaves the machine, the flags, the reader, and when the check does not run: `docs/reference/idea.md`, stage Program design, and the part on side steps in `docs/reference/optional-parts.md`.
- The four sections of a design, the four lists for docs, the two checks of the interface sheet and the lint of a plan: `docs/reference/idea.md`, stages Write, and Checks and gate.
- A repo that was set up before gets the four sections with no change of its config: `docs/reference/setup.md`.
- The skill `library-check` in the tables of skills: `README.md` and `docs/reference/setup.md`.
- The term Seam map: `GLOSSARY.md`. The plan commit holds it.

### Changed

- A seam is settled at Architecture design, and only a row with a real alternative is a question to the owner. Search for: `agreed seam`, `a seam is open`, `Stops for the owner`.
- The stage Slices and tests asks no seam question, and a slice takes its seam from the seam map. Search for: `Slices and tests`, `the cut as its parent`.
- The `Seam` line of a slice holds the names of rows of the seam map. Search for: `Seam:`, `Seam line`, `where its tests go`.
- The plan gate shows the critical behaviours and the behaviours that no test proves, after the least-confident choices. Search for: `Least confident`.
- The open note of the stage Slices and tests names the test strategy document of a repo. Search for: `**Open:**`, `test strategy`.
- The decisions file ends its section Product design with the critical behaviours. Search for: `decisions.md`.
- The kit holds fifteen method skills. Search for: `method skills`.

### Retired

- `one question per distinct seam`
- `The flow has no test strategy yet`
- `fourteen method skills`

### Removed

none

## Slices

### S1: A critical mark, from the text to the decisions file

Delivers: the idea-phase scenarios A behaviour that decides who may read a file, A change with no critical behaviour, Money, Lost data, Security, A public contract, The text names the four criteria; and the ledger-tool scenarios A mark is added, An unknown criterion, A mark on a ledger from before, A second mark on one behaviour, A mark with no why, Two marks, A mark prints the file again, A ledger from before, A mark with a broken criterion, A mark with no behaviour, A mark by an unknown name, A new ledger, A ledger exists, A new ledger holds an empty list of marks.
Seam: The command line of the ledger tool; The text of the skill files
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_ledger_inbox.py, maintainer/test_pick_up.py, maintainer/test_idea_skill.py, maintainer/test_writing_review.py
Depends on: none
Done when: the twenty-one scenarios pass, and a mark that `critical add` wrote stands in the table of a `decisions.md` that the same call printed

### S2: The seam map at Architecture design

Delivers: the idea-phase scenarios A change of three parts, No seam question after the cut, An outside system, A part inside another part, Two real options, One sensible option, A decision that no test can see, Every behaviour is caught, The grill ends at step, A small decided change; and the question-ledger scenarios A question that an answer opened, An entry of the write stage names its parent, A seam has the scope of Architecture design, A seam entry from before.
Seam: The text of the skill files
May affect: maintainer/test_idea_skill.py, maintainer/test_design_flaw.py, maintainer/test_writing_review.py, maintainer/test_ledger_skill.py, maintainer/test_skill_links.py
Depends on: S1
Done when: the fourteen scenarios pass, and no skill file says that the stage Slices and tests asks a seam

### S3: The four topics of Program design and the interface sheet

Delivers: the idea-phase scenarios The text names the four topics and their results, A point that a written standard settles, A point with one sensible option, A part behind a command line, The phase loads the design vocabulary, The agent made choices of its own, Every decision was the owner's, The text names every choice of the agent.
Seam: The text of the skill files
May affect: maintainer/test_idea_skill.py, maintainer/test_writing_review.py
Depends on: S2
Done when: the eight scenarios pass, and the tree check passes on the repo with the new file `skills/idea/SECTIONS.md`

### S4: The script of the library check

Delivers: the library-check scenarios A library that exists, A wrong call, No version is named, A Go module, A system with no registry of its own in the script, An invented name on PyPI, An invented Go module, A version that does not exist, A module that deps.dev does not know yet, The vulnerability database gives no answer, The registry gives no answer, The five groups, An invented name and a silent service, A version with a known vulnerability, An old release, One maintainer, No declared licence, A withdrawn version, A library with no bad fact, A check from saved answers, A missing saved answer, A saved answer for another address.
Seam: The command line of the library check script
May affect: maintainer/test_inbox_skill.py, maintainer/test_ledger_skill.py, maintainer/test_readme.py, maintainer/test_install_docs.py, maintainer/test_reference_tree.py, maintainer/test_reference_docs.py, maintainer/test_release_checks.py
Depends on: none
Done when: the twenty-two scenarios pass with no network, and the tree check passes on the repo with the new skill folder `skills/library-check/`

### S5: The library check as side work, and the libraries of a plan

Delivers: the library-check scenarios A library that is new to the repo, A changed version, The sheet goes with the question, Side steps are off, A library that the owner names as private, A repo with a registry of its own; the idea-phase scenarios A change that adds one library, A change that adds no library, The language already gives it, The repo already has a library for it, A name that the registry does not know, A library of a private registry; and the sub-agent-models scenarios The writers of a slice, A research run, The writer of the result-gate guide, The reader of a library check.
Seam: The text of the skill files
May affect: maintainer/test_models_table.py, maintainer/test_idea_skill.py, maintainer/test_writing_review.py
Depends on: S3, S4
Done when: the sixteen scenarios pass, and the example line of the script in `skills/library-check/SKILL.md` runs on saved answers with exit 0

### S6: An answer becomes a rule

Delivers: the idea-phase scenarios An answer on how errors are reported, An answer on one name, A repo with no file of written standards, A repo that lists a file, A kept rule writes no file of the checkout during the grill, The plan commit carries the rule; and the ledger-tool scenarios An answer with thoughts, evidence and a document, An answer with none of the three options, An answer that became a rule.
Seam: The command line of the ledger tool; The text of the skill files
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_idea_skill.py, maintainer/test_skill_links.py
Depends on: S3
Done when: the nine scenarios pass, and `check` exits 0 on a ledger whose entry holds `leads_to: rule`

### S7: A slice names rows of the seam map, and the write stage writes the four sections

Delivers: the idea-phase scenarios A slice names a row, A slice with tests at two interfaces, A slice with no row, A change with a design, Each section names its level, A row for each part, A behaviour that no test proves, A small change, A small change that adds a library, A change that touches no doc, A change that renames a command, A change that removes a feature with a page of its own, The example config names the sections; and the ledger-tool scenarios A Seam line that names a row, A Seam line that names no row, A Seam line with two rows, A design with no seam map is not checked, A new plan with the four sections, A new plan with a section missing, A plan from before is not checked, A small change with no design is not checked.
Seam: The command line of the ledger tool; The text of the skill files
May affect: maintainer/test_idea_skill.py, maintainer/test_openspec_config_example.py, maintainer/test_writer_context.py, maintainer/test_design_flaw.py, maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_autonomy_rule.py, maintainer/test_worker_skill.py, maintainer/test_chief_of_staff_skill.py
Depends on: S1, S2, S3, S5
Done when: the twenty-one scenarios pass, and `lint` exits 0 on the folder of this change

### S8: The checks before the plan gate, what the plan gate shows, and the briefs of the writers

Delivers: the idea-phase scenarios A scenario that the interface cannot show, An error with no scenario, A plan with two critical behaviours, The owner removes a mark; the ledger-tool scenarios A mark of the owner, The owner drops a mark, A mark that is dropped already, A behaviour that holds no mark, A drop with no why, A behaviour is marked again after a drop, A dropped mark, A mark on a requirement of the change, A mark on a name that no spec holds, A dropped mark on a name that no spec holds; and the slice-build scenarios A change with a seam map, The code writer keeps the names of the sheet, A design with no seam map.
Seam: The command line of the ledger tool; The text of the skill files
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_idea_skill.py, maintainer/test_owner_gate_skill.py, maintainer/test_owner_gate_inbox.py, maintainer/test_design_flaw.py, maintainer/test_models_table.py, maintainer/test_writer_context.py, maintainer/test_docs_pass.py, maintainer/test_slice_ticks.py, maintainer/test_autonomy_rule.py
Depends on: S1, S7
Done when: the seventeen scenarios pass, and a mark that the owner dropped is gone from the table of `decisions.md`

### S9: The reference documents and the tree check

Delivers: the workflow-docs scenarios Each stage holds its words, Words with a capital letter count, A stage Architecture design without the seam map fails check_tree.py, A stage Program design without the interface sheet fails check_tree.py, The stage Slices and tests holds the Open note, A stage Slices and tests without the Open note fails check_tree.py, An Open note that names no document fails check_tree.py.
Seam: The tree check on a copy of the repo
May affect: maintainer/test_phase_documents.py, maintainer/test_reference_set.py, maintainer/test_reference_docs.py, maintainer/test_reference_tree.py, maintainer/test_stage_maps.py, maintainer/test_design_flaw.py, maintainer/test_build_site.py
Depends on: S5, S6, S8
Done when: the seven scenarios pass, and the tree check passes on the repo

# Design

## Context

Three texts say today when a fact gets a side step, each in its own words:

- `skills/idea/SKILL.md` (the facts before the grill) sends a claim to a prototype only when it rests on what a library or a tool does at run time. A claim that stays open is an assumption only when the design rests on it.
- `skills/grilling/SKILL.md` (Facts are yours, decisions are the owner's) starts research for a wide search and a prototype when only running code can settle a fact.
- `skills/idea/WRITE.md` (the open assumption of the write stage) runs a side step for a fact that the design rests on and that only running code or a wider search can settle.

All three react to a fact that the session noticed. None asks the session to look for what it does not know.

A kept side step writes into `evidence/<nn>-<name>/`, and the write stage moves that folder into the change folder. The briefs of the build take the `context` text and the `contextFiles` paths of `openspec instructions apply`, which hold the proposal, the delta specs, the design and the tasks, and the path of `decisions.md`. No brief names an evidence file. A research run is a sub-agent of the size `small`, and nothing checks its note. A library check writes a sheet, its facts and, for a new library, the file of a reader into a folder of the evidence; the Libraries section of the design names the version of each library and the path of its sheet.

Two side steps of this run measured what follows from that. Their folders are part of this change:

- `evidence/01-evidence-reads-by-subagents/`: a scan of the sub-agents of past builds. Of 219 sub-agents whose change held evidence, 34 read a file of it. A brief that named a file led to a read by 28 of 32 writers; a brief that named nothing, by 3 of 167; a brief that named only the folder, by 3 of 13. A link in the design led to a read in 1 of 33 cases. Of the writers that read evidence, 5 of 15 test writers took a test value or a fixture from it, and 8 of 18 code writers took code or values.
- `evidence/02-context-volume-and-agent-quality/`: a source note on context and agent quality. A fact that a sub-agent lacks and that its work depends on helps it. Volume beyond such facts adds cost and often lowers quality. Files that an agent wrote and nobody checked scored below no files. A reviewer does best without the reasoning of the author, and a test writer needs the spec and not the reasoning behind it.

The slice block of a design has five fields on main: Delivers, Seam, May affect, Depends on and Done when. Setup copies `examples/openspec-config.yaml` into each repo it sets up, so a change of its rules raises the version of `i2c.yaml`, which stands at 2: the version raise lands in the slice that changes the example, because the record test of the version fails as soon as the file differs from its hash.

Constraints: the ledger tool stays as it is. `maintainer/check_tree.py` holds fixed phrases of the skill texts, so a sentence that carries one keeps it, or the phrase changes in the same task. The page `workflow.html` holds 2208 of its 2500 words.

## Goals / Non-Goals

**Goals:**
- The owner sees, before the first question, what the session did not know.
- Each unknown ends in one of two states that the owner can check: a claim with a source, or an open claim that the grill asks.
- A writer of the build reads the file that holds a fact its work depends on, because its brief names that file.
- No line of a research note reaches a writer before a second agent has opened its sources.
- No prompt and no brief of the code review, the docs writer or the sub-agent that runs verify names an evidence file; the evidence folder stays in the diff that they read.
- A repo that is set up learns of the new rules through version 3 and its migration guide.

**Non-Goals:**
- A change of `skills/ledger/ledger.py` or of the form of `questions.yaml`.
- A check of the files of a prototype, of a runnable check or of a library check.
- A budget of tool calls or of time for a research run.
- Giving a writer the whole evidence folder.
- A migration of the kit's own `i2c.yaml`: it stays at version 1 until a run of setup after the release.

## Decisions

Each decision of this change, with its reason and what was not chosen, stands in `decisions.md`.

## The live check

Verify runs it once, by hand, in a scratch repo with the plugin of this branch:

1. Start `/idea-to-code:idea` on a small idea that holds one written assumption and rests on one outside tool. The first answer must hold the `Unknowns:` list with a line for each, and the ledger must hold each line as a claim with the mark `open` before its lookup.
2. Let the run write its change, with one slice that rests on a research note and on a runnable check of the outside tool. The slice block must hold the `Evidence:` field as its sixth line, the note must have a `CHECK.md` beside it, and the runnable check must carry the words `outside tool`.
3. Build that slice. The brief of the code writer must name both files; the brief of the test writer must name the runnable check only.

The verify report gives each of the three points its result. A point that does not hold is a finding.

## Risks / Trade-offs

- [More research runs make the Idea phase slower and dearer] → reading comes first, a research run is a sub-agent of the size `small`, and the stop rule ends each line at a source or after one more pass.
- [A session writes `none` to skip the list] → the list stands in the first answer where the owner reads it, and the live check starts from an idea with a written assumption.
- [The check of a note is one more sub-agent of the size `large`] → it runs only for a note that a slice names, and only on the claims that the plan rests on.
- [A writer still copies code from a prototype] → the brief states the limit, and the code review reads the diff against the written standards as before.
- [The words `outside tool` are left out of a field] → the test writer then gets no evidence, which is the state of today, and the plan gate shows the field.
- [A repo that is set up keeps the rule of five fields] → its check script prints a line of news that names setup, the migration guide of version 3 names the two changed rules, and the build reads a block with no `Evidence` line as a slice with no evidence.
- [The kit itself stays at version 1 with a line of news] → a run of setup after the release migrates it; on main before the release, a file at version 3 would stop each session on the released plugin.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The rule of the unknowns | The text of the skill files: unit tests under `maintainer/` read `skills/grilling/UNKNOWNS.md` and the three texts that point at it | A rule that is missing, in the wrong file or stated twice | Whether a session writes the list | None |
| The Evidence field | The text of the files: unit tests under `maintainer/` read both OpenSpec configs, the write stage and the input of the build | A config rule or a reading rule that is missing or names the wrong count | Whether a session fills the field right | None |
| The check of a research note | The text of the files: unit tests under `maintainer/` read the research skill, the write stage and the table of the models | A check, its file or its size that is missing | Whether the sub-agent opens the sources | None |
| The evidence in the briefs | The text of the files: unit tests under `maintainer/` read the briefs, the input of the build, the code review and the rule on the verify sub-agent | An input that is missing, or evidence named in a brief that must hold none | Whether a writer reads the named file | None |
| The version 3 of setup | The command lines of `skills/setup/migrate_config.py` and `skills/setup/check_config.py`, run as commands on example files by tests under `maintainer/`, and the record test of the version | A step that changes more than the line of the version, a version that differs between its four places, a hash of the example that the record does not hold | What a session asks the owner during a migration | None: the files are local |
| What a real session does with the text | Not proven by a test | Nothing on each run | An automated trial would start a real session at each test run; one live check by hand at verify covers it once, as The live check says | A real session of the harness, by hand |

## Interface sheet

Settled at Program design.

### The rule of the unknowns

- Names: the file `skills/grilling/UNKNOWNS.md`; the list `Unknowns:` in the first answer of the Idea phase, beside `Checked claims:`; `ledger.py claim add --mark open` for each line.
- What a caller must know: each line is a claim with the mark `open`, worded as a guess, written before its lookup; the list holds `none` when nothing is unknown; a line ends as a claim with a source, or open and asked; with `repo.side_steps` `off` no side step starts.
- Hidden: how the session finds a topic with no claim.

### The Evidence field

- Names: the line `Evidence:` of a slice block, its sixth and last line; the same line under the heading of a tasks section in a change with no `## Slices` section.
- What a caller must know: the field holds paths inside the change folder, each with a few words on what it settles, or the one word `none`; the words `outside tool` mark a file on a library or a tool outside the repo; it names no file of a library check, and no note for a claim that the check of a note did not confirm. A block with no such field reads as `none`. A named path that is no file of the change folder is corrected before the plan commit.
- Hidden: how the write stage picks the files.

### The check of a research note

- Names: a fresh sub-agent of the size `large`; the file `CHECK.md` beside the `README.md` of the note; the marks `confirmed` and `not confirmed`.
- What a caller must know: it runs in the write stage, before a field names the note; its brief names the full path of the note and the claims of the ledger that cite it and that the plan rests on; it writes `CHECK.md` only, changes no word of the note and writes no ledger entry. A claim that it does not confirm goes back to `open`, gets one more research pass, and goes to the owner when that pass does not settle it.
- Hidden: the order in which the sub-agent opens the sources.

### The evidence in the briefs

- Names: one input line of the code writer that names each file of the `Evidence:` field; one input line of the test writer that names each file with the words `outside tool`.
- What a caller must know: each path is given from the repo root with what it settles; the code writer takes facts and exact values and no code; the test writer takes the shape of the answer of the outside tool for its stand-ins and fixtures, and every expected value still comes from the spec; a brief leaves the line out when the field holds `none`, when the block has no field, or, for the test writer, when no file carries `outside tool`. No prompt and no brief of the docs writer, the code review or the verify sub-agent names an evidence file.
- Hidden: how the session reads the field.

### The version 3 of setup

- Names: `python3 skills/setup/migrate_config.py <folder>` with its options `--set`, `--dry-run`; `python3 skills/setup/check_config.py --root <folder>`; the section `## Version 3` of `skills/setup/MIGRATE.md`; the record `maintainer/fixtures/setup-version/3/` with `keys.txt` and `hashes.txt`; the first line `version: 3` of `examples/i2c.yaml`.
- What a caller must know: on a file of version 2 the program writes `version: 3` and keeps each other byte; on a file of version 1 it goes through the steps to 2 and 3; it needs no value for this step and exits 0; `--dry-run` writes nothing and says the file would be at version 3. The check script exits 0 on a file of version 1 or 2 with one line that starts with `news:` and names `/idea-to-code:setup`, exits 0 with no news on version 3, and exits 1 on version 4 and names the update of the plugin.
- Hidden: the code of the step.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- What the list of unknowns is and how each line ends: `docs/reference/idea.md`.
- The field `Evidence:` of a slice, and the check of a research note: `docs/reference/idea.md`.
- Which evidence each writer of the build gets and what it may take from it: `docs/reference/build.md`.
- Version 3 and what its migration shows the owner: `docs/reference/setup.md`.

### Changed

- When a side step runs: search the docs for "only running code" and "wider search" (`docs/reference/idea.md`, `workflow.html`).
- The count of the fields of a slice block: search the docs for "five fields" and "May affect".
- The current version of `i2c.yaml`: search the docs for "version 2".

### Retired

none

### Removed

none

## Slices

### S1: The unknowns

Delivers: the unknowns scenarios An idea with a written assumption, A topic with no claim, Nothing is unknown, A decided small change, The guess comes first, The lookup settles the guess, Reading settles it, Reading does not settle it, An experiment can run, Side steps are off, A source is found, The sources conflict, The second pass does not settle it, A new unknown in the write stage and A text of the flow settles a fact; the side-steps scenarios An assumption shows up in the write stage and A finding overturns a settled entry; and the question-ledger scenario An unknown before its lookup.
Seam: The rule of the unknowns
May affect: maintainer/test_idea_skill.py, maintainer/test_ledger_skill.py, maintainer/test_inbox_skill.py, maintainer/test_skill_links.py, maintainer/test_workflow_html.py, maintainer/test_check_page.py
Depends on: none
Done when: the text tests find the list, the guess before the lookup, the three ways to settle a line and the stop rule in `skills/grilling/UNKNOWNS.md`, find its name in the three texts that settle a fact, and find the stop rule in no other skill file

### S2: The sixth field in the config, with version 3

Delivers: the evidence-for-writers scenario The example config; the config-migration scenarios A file from before the version, A workspace file, The section of version 3, The stale rules of version 3, The step to version 3, A file of version 1, A trial run on a file of version 1, A file of version 2, A file of version 2 with comments, A trial run on a file of version 2 and A file of version 2 before its migration; and the setup-command scenario A fresh repo.
Seam: The Evidence field; The version 3 of setup
May affect: maintainer/test_openspec_config_example.py, maintainer/test_setup_version.py, maintainer/test_migrate_config.py, maintainer/test_migrate_guide.py, maintainer/test_check_config.py, maintainer/test_setup_choices.py, maintainer/test_ledger_skill.py, maintainer/test_writer_context.py
Depends on: none
Done when: both OpenSpec configs name the six fields with `Evidence:` last, the check script, the migration program, the migration guide and `examples/i2c.yaml` all hold version 3, the record of version 3 holds the hash of the new example, and the program takes a file of version 2 to version 3 with no other byte changed

### S3: The field in the write stage and the build

Delivers: the evidence-for-writers scenarios A slice that rests on a research note, A slice with no evidence, A file on an outside tool, A named file is missing, A slice that uses a checked library, A small change and A plan with five fields.
Seam: The Evidence field
May affect: maintainer/test_idea_skill.py, maintainer/test_writer_context.py, maintainer/test_build_progress.py, maintainer/test_slice_ticks.py, maintainer/test_design_flaw.py
Depends on: S2
Done when: the text tests find the field and its check of named paths in the write stage, the sentence that names no library check, and the sentence of the build that reads a block with no such field as a slice with no evidence

### S4: The check of a research note

Delivers: the evidence-for-writers scenarios A note that a slice rests on, A note that no slice names, The files of a runnable check, The folder of a library check, The note stays as it was written, One claim is not confirmed, The field leaves the claim out and The second pass on a claim that was not confirmed; and the sub-agent-models scenario The check of a research note.
Seam: The check of a research note
May affect: maintainer/test_models_table.py, maintainer/test_idea_skill.py, maintainer/test_library_check_skill.py
Depends on: S3
Done when: the text tests find the check before the field names a note, its brief, the file `CHECK.md`, the size `large` in the table of the models, the claim that goes back to `open`, and that the check covers no prototype, runnable check or library check

### S5: The evidence in the briefs

Delivers: the evidence-for-writers scenarios A slice with evidence, A slice with none, The limit on what the code writer takes, A slice with a file on an outside tool, A note on the design, Expected values stay with the spec, The code review of a change with evidence and The docs writer and the verify sub-agent.
Seam: The evidence in the briefs
May affect: maintainer/test_writer_context.py, maintainer/test_design_flaw.py, maintainer/test_docs_pass.py, maintainer/test_models_table.py, maintainer/test_reference_docs.py
Depends on: S3
Done when: the text tests find the evidence input with its limit in the brief of the code writer, the input for files on outside tools in the brief of the test writer, and no path under `evidence/` in the brief of the docs writer, in the prompt of the code review and in the rule on the brief of the verify sub-agent

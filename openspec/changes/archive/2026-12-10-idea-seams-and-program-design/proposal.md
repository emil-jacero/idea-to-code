## Why

The Idea phase settles a design in four levels, but three of them leave their main work to the build. Nothing in a plan says which behaviours cost most when they are wrong. The seam of each part is the last decision of the design, so the code layout bends to the tests before anyone has decided where the tests go, and a decision that no test can see is written down nowhere. The test writer meets no exact names, so it decides signatures alone. A writer can still meet the need for a new library in the middle of a slice, with no facts on that library. The owner answers the same kind of question again in every change. The docs writer gets the whole diff and no list of places.

The owner decided each of these points on 2026-12-09, in the review of the four phases. This change builds the part of that review that belongs to the Idea phase and that the change before it, the stages and the linked ledger, did not hold.

## What Changes

- **Critical marks.** At Product design the agent marks each behaviour of the change that is critical, by one of four written criteria: money, lost data, security, a public contract. A mark is a record of the ledger. The decisions file prints the marks under Product design, and the owner corrects them at the plan gate.
- **The seam map.** The seam of a part is settled at Architecture design, as one table: a row per part, with the interface that its tests go through, what those tests catch and miss, and what stands in for each outside system. Only a row with a real alternative is a question to the owner. Every other row is a choice of the agent. A critical behaviour, or an answer of the owner, that no row catches is closed by a new row or a new scenario, or the plan says that no test proves it.
- **The topics of Program design.** Program design works through four topics, each with a fixed result in the plan: interfaces, libraries, errors, layout and names.
- **The interface sheet.** One block per row of the seam map: the exact names, what a caller must know, what the part hides. The Idea phase loads the `codebase-design` skill for it. Before the plan commit, the agent holds the sheet against the scenarios in two checks.
- **Libraries.** The plan names every library that the change adds or changes. A new method skill, `library-check`, holds a script that fetches the public facts of a library and prints a library sheet with a flag on each bad fact. A reader judges what a script cannot. The sheet goes with the question to the owner.
- **An answer becomes a rule.** After an answer of the owner on a point of Program design that a later change could meet again, the agent offers once to keep it as a rule of the repo, in a file of its written standards.
- **Slices and docs.** The `Seam` line of a slice names the rows of the seam map that its tests go through, and the stage Slices and tests asks no seam question any more. The design gains four sections before its Slices section: Seam map, Interface sheet, Libraries and Docs. The Docs section holds four lists: New, Changed, Retired and Removed. The lint of the ledger tool checks the `Seam` lines and the four sections of a new plan.
- **The plan gate** shows the critical behaviours, and each behaviour that no test proves, right after the least-confident choices.
- **One lead from the change before this one.** The text of the levels says that only a replacing entry of the agent takes a doubt. The spec lets every choice of the agent take one, and the text follows the spec.

Out of scope:

- A switch for each topic of Program design, the test strategy document of a repo and its first version by setup. The owner moved them to the Build change, because another change is rewriting the form of the config file. Until then every topic is on, and the seam map picks its seams from the tests that the repo holds.
- Everything that the build and verify do with the new parts of a plan: the break check for the tests of a critical behaviour, the rule that a writer adds no library, the comparison of the dependency files with the plan, the search of the docs by the four lists, and the two checks of verify on a retired name and a removed doc.
- A project's own criteria for a critical behaviour. They come with the test strategy document.
- A new key of the config file. This change adds none.

## User stories

- As an owner, I want the plan to say which behaviours are critical, so that I can correct the list before the build spends its care.
- As an owner, I want a seam question only where a real alternative exists, so that I stop only where a decision is open.
- As an owner, I want the facts of a library on one sheet with the question, so that I decide on a new dependency with evidence.
- As an owner, I want to keep an answer as a rule of the repo, so that the next change does not ask me again.
- As a test writer, I want the exact names of each interface in the plan, so that I do not decide a signature alone.
- As a docs writer, I want four lists that say where the docs need work, so that my task has an end.

## Capabilities

### New Capabilities

- `library-check`: the check of a library that a plan adds or changes: the script and the facts it fetches, the flags, the library sheet, the reader, and when the check runs.

### Modified Capabilities

- `idea-phase`: the critical marks, the seam map at Architecture design, the topics of Program design, the interface sheet and its two checks, the libraries of a plan, the offer to keep an answer as a rule, the four sections of the design, and what the plan gate shows. The requirement that the seams are asked after the cut is removed.
- `ledger-tool`: the record of a critical mark with its two commands, its table in the decisions file, the lint of a mark, of the `Seam` lines and of the four sections of a plan, and the value `rule` for the document that an answer leads to.
- `question-ledger`: the entry of a seam takes the scope of Architecture design.
- `slice-build`: the brief of a writer says that the `Seam` line names a row of the seam map, and that the tests are built from the interface sheet.
- `sub-agent-models`: the reader of a library check has the size `medium`.
- `workflow-docs`: the reference document of the Idea phase tells the test work of each level, and the open note of the stage Slices and tests names the part that is still missing: the test strategy document of a repo.

## Impact

- Skill text: `skills/idea/` (`SKILL.md`, `LEVELS.md`, `WRITE.md`, and a new file for the form of the four sections), `skills/grilling/` (`SEAM.md`, `CUT.md`, `LEDGER.md`, `MODELS.md`, and a new file for the offer to keep an answer), `skills/ledger/SKILL.md`, `skills/owner-gate/SKILL.md`, `skills/slice-build/BRIEFS.md`, and the new skill folder `skills/library-check/`.
- Code: `skills/ledger/ledger.py`, the new script `skills/library-check/library_check.py`, and `maintainer/check_tree.py`.
- Config examples: `examples/openspec-config.yaml` and `openspec/config.yaml` gain one rule line for the design.
- Docs: `docs/reference/idea.md`, the tables of skills in `README.md` and `docs/reference/setup.md`, `skills/CREDITS.md`, and the term Seam map in `GLOSSARY.md`.
- Outside services: the script of the library check sends the name and the version of a library to three public services, and to nothing else. It needs no key. With side steps off, it is not called.
- Dependencies: none. The script needs only Python.
- A change folder written before this change stays valid: the build reads its `Seam` line as an interface in words, and a ledger with no list of marks prints the decisions file as before.
- The change `config-form` is in its build and edits many of the same files. The new text of this change names no key of the config file by its dotted name, so neither change must rename text of the other.

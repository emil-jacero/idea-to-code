# Design

## Context

The owner-gate skill loads at four points: after the plan commit, before the first slice of a build, at the final review of Ship and before each push of a change. Its `SKILL.md` holds one numbered procedure, Apply a gate, whose steps mix the rules of the plan gate and of the result gate. Its body holds 20,855 characters. A session at one gate reads the rules of the other gate too, and a session that only makes the build check or the push check reads both.

The idea command takes five kinds of input. Only the name of a written change starts a refine, and the last section of its `SKILL.md`, A written change, holds the rules of a refine: about 4,200 of the 19,581 characters of the body.

The tree check, `maintainer/check_tree.py`, is the check command of this repo. It prints one line for each check and one summary line, and it exits 1 only when a check fails. Two rules of the repo shape this change:

- The suite holds no test that searches the prose of a Markdown file, and the tree check fails on no wording. So no test proves where a sentence of a skill stands.
- The folder of a step command may hold only the files that a list of the tree check names. For the idea command these are `SKILL.md`, `LEVELS.md`, `WRITE.md` and `SECTIONS.md`.

One hard limit exists already: the Antigravity validator warns when the body of a `SKILL.md` is over 24,000 bytes, because the harness loads only the first 24,000, and the tree check fails on that warning. The size line of this change is an early note below that limit. The bodies of `slice-build` and of `ledger` stand within 20 bytes of it.

The tree check fails on a link whose anchor is no heading of its target. Two links of the reference documents point at the heading Push and draft of `skills/owner-gate/SKILL.md`, so they change in the same commit as the move of that section.

One research note stands behind the figure: `evidence/01-skill-size-guidance/README.md`. Anthropic's documentation advises a body of under 500 lines and under 5k tokens for a `SKILL.md`, sets no limit for a reference file, and says to link each reference file directly from `SKILL.md`, because a file that another reference file points to may be read only in part. The documentation gives no rate of characters to tokens. The figure of 20,000 characters stands for 5k tokens at 4 characters a token, which is an assumption of this plan.

Sizes were read on the default branch at the commit `91cb192`.

## Goals / Non-Goals

**Goals:**

- A session at one gate reads `SKILL.md` and the file of that gate, each from top to bottom, and no rule of the other gate.
- A run of the Idea phase that is no refine reads no rule of a refine.
- No rule changes its meaning in the move.
- A writer sees, at every commit, each `SKILL.md` whose body is over the figure.

**Non-Goals:**

- A `SKILL.md` under the figure for its own sake. A part that every run needs stays where it is.
- A change to what a gate does, to what a refine does or to what a check of the tree check fails on.
- A count of tokens. The size line counts characters.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **The text changes before the build.** Two other works rewrite `skills/owner-gate/SKILL.md` and `skills/idea/SKILL.md` before this change is built: the run Skills audit fixes, and the context system. The plan names each part by its section and by the condition under which a run needs it. When the sections of that day no longer divide in this way, the build stops on a design flaw and the change is refined.
- **A pointer in words is missed.** Other skills name a section in words, and no test finds such a pointer. The slices search for each moved section name, and the readers of verify hold each pointer against its new file.
- **A session does not read the file of its gate.** A rule that moved is a rule that a session can skip. `SKILL.md` names the file of the gate in the step that every gate passes, with the condition in the same sentence, and each gate file is linked directly from `SKILL.md`.
- **The figure is rough.** Skill text with many paths and code spans may hold more than one token for 4 characters. The size line states characters and claims no count of tokens.
- **A printed line is easy to ignore.** The owner chose a line that fails nothing over a test that fails, so that no writer cuts a rule to reach a number.
- **Four files stay over the figure.** `slice-build`, `setup`, `ship` and `ledger` get a size line at every run of the check command until other work changes them.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The size line of the tree check | the command line of `maintainer/check_tree.py`, called as a process on a scratch copy of the tree, as the tests of the tree check call it now | a line for a file over the figure, no line for a file at or under it, a front matter that is not counted, a reference file that is not measured, and an exit code and a summary line that stay | whether 20,000 characters is near 5k tokens | none |
| The files of the idea folder | the command line of `maintainer/check_tree.py`, called as a process on a scratch copy of the tree | a failure that the check reports for `skills/idea/REFINE.md`, and another new file in that folder that the check lets pass | what the file says | none |
| The text of the owner-gate skill | Not proven by a test | nothing | Which file holds a rule of a gate, and whether a pointer names it, is text that a session reads. A rule of the repo bars a test of prose. The tree check still fails on a link that does not resolve. | none |
| The text of the idea command | Not proven by a test | nothing | Which file holds a rule of a refine, and whether a pointer names it, is text that a session reads. A rule of the repo bars a test of prose. The tree check still fails on a link that does not resolve. | none |

## Interface sheet

Settled at Program design.

### The size line of the tree check

The exact names that a caller uses:

- The command `python3 -I -B maintainer/check_tree.py`, with the option `--tree DIR` for a copy of the tree.
- The size line: `NOTE  size     <path>  <count> characters, over 20000`, for example `NOTE  size     skills/ship/SKILL.md  22740 characters, over 20000`.

What a caller must know:

- The script prints one size line for each `SKILL.md` directly in a folder under `skills/` whose body holds more than 20,000 characters. It prints none for a body of 20,000 characters or fewer, and none for any other file.
- The body is the text after the closing line of the front matter. A file with no front matter counts as a whole. The count is of characters, not of bytes.
- `<path>` is the path of the file as the tree shows it, also with `--tree DIR`.
- The size lines stand after the lines of the checks and before the summary line, in the order of their paths.
- A size line is no check. The summary line counts the same checks, failed checks and failures as without it.
- Exit 0: no check failed, with or without a size line.
- Exit 1: a check failed, and the size lines are still printed; or `--tree` names no folder, and the script prints one `FAIL` line and no size line.
- Exit 2: the call is wrong. The script prints its usage line and no size line.

What the part hides: how it finds the front matter, how it counts, and the name of the constant that holds the figure.

### The files of the idea folder

The exact names that a caller uses:

- The folder `skills/idea/` and its five files: `SKILL.md`, `LEVELS.md`, `WRITE.md`, `SECTIONS.md` and `REFINE.md`.

What a caller must know:

- The tree check reports no failure for one of the five files.
- Any other file in the folder gives a `FAIL` line that names the file, and the script exits 1.

What the part hides: the list in the script that names the files.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- A maintainer must learn that the tree check prints a size line for each `SKILL.md` whose body is over 20,000 characters, what the line holds and that it fails nothing: `maintainer/README.md`.
- A reader must learn that the owner-gate skill has one file for each gate, and which file a session reads at which point: `docs/reference/optional-parts.md`, in its part on the owner gates.
- A reader must learn that the rules of a refine stand in `skills/idea/REFINE.md`: `docs/reference/idea.md`, where it describes a refine.

### Changed

- The place of the section Push and draft of the owner-gate skill. Search the docs for `push-and-draft` and `Push and draft`.
- The place of the rules of a refine. Search the docs for `A written change` and `refine`.
- The files of the folder of the idea command, now five. Search the docs for `SECTIONS.md` and `LEVELS.md`.
- What the tree check prints. Search the docs for `check_tree` and `ten checks`.

### Retired

none

### Removed

none

## Slices

### S1: The tree check prints the size of a large skill file
Delivers: A skill file over the figure; A skill file at the figure; The front matter is not counted; A skill file with no front matter; Two skill files over the figure; A size line fails nothing; A failed check with a size line; A reference file is not measured; A wrong call prints no size line; A tree that is no folder prints no size line
Seam: The size line of the tree check
May affect: maintainer/test_tree_check_rules.py, maintainer/test_tree_check_files.py, maintainer/test_tree_check_ship.py, maintainer/test_idea_skill.py, maintainer/test_skill_links.py
Depends on: none
Done when: On a copy of the tree where the body of one `SKILL.md` holds 20,001 characters, `python3 -I -B maintainer/check_tree.py --tree <copy>` prints a line that starts with `NOTE`, names that file, `20001 characters` and `over 20000`, and ends with the exit code and the summary line of the same copy without the large body.
Evidence: evidence/01-skill-size-guidance/README.md (outside tool: the figure that Anthropic's documentation gives for the body of a `SKILL.md`, and that it sets no limit for a reference file)

### S2: The tree check takes the refine file of the idea folder
Delivers: The refine file in the folder of the idea command; Another file in the folder of the idea command
Seam: The files of the idea folder
May affect: maintainer/test_idea_skill.py
Depends on: none
Done when: On a copy of the tree that holds `skills/idea/REFINE.md`, the tree check prints no `FAIL` line that names that file.
Evidence: none

### S3: The rules of a refine move to their own file
Delivers: The input names a written change; A run that is no refine; No rule of a refine is lost; A pointer to the rules of a refine
Seam: The text of the idea command
May affect: none
Depends on: S2
Done when: `skills/idea/REFINE.md` holds the rules of a refine, `skills/idea/SKILL.md` holds no heading `A written change`, and the check command of the repo exits 0.
Evidence: none

### S4: The owner-gate skill gets a file for each gate
Delivers: A session at the plan gate; A session at the result gate; A session at the build check or the push check; No rule of a gate is lost; A pointer to a moved section of the owner-gate skill
Seam: The text of the owner-gate skill
May affect: none
Depends on: S1
Done when: `skills/owner-gate/` holds `SKILL.md`, `PLAN-GATE.md` and `RESULT-GATE.md`, the check command of the repo exits 0, and it prints no size line for `skills/owner-gate/SKILL.md`.
Evidence: evidence/01-skill-size-guidance/README.md (outside tool: Anthropic's documentation says to link each reference file directly from `SKILL.md`)

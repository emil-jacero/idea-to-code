# Design: the quiet build and the explained verify

## Context

Two words used below. **The send command** is the program `context-send`, which sends each message of a run to its thread. **The findings tool** is the program `findings.py`, which holds each problem that verify finds as one record.

What exists today:

- A build sends one message for each finished slice. It names the commit of the slice and one progress line.
- The skill on writing already says that a finished slice gets a short summary and that a tests commit sends nothing. The build skill does not do that yet.
- The build opens with a diagram of its six stages. No code draws the slices.
- At its end a build writes `build-report.md`. No build skill orders a closing message to the thread.
- A record of a finding holds one sentence on why, a place and what it breaks. It has no room for a longer explanation.
- After each pass, verify attaches the report of the pass to a message, word for word.
- Three kinds of caller write a finding: the sub-agents of a pass, Ship, and the session for a comment of the owner at the final review.

## Goals / Non-Goals

**Goals:**

- The owner can follow a build from the thread without reading a diff.
- The thread holds no message of a build that the owner does not need.
- The owner understands each finding of verify before approving a fix.

**Non-Goals:**

- A message when a writer starts, or at a tests commit.
- A time estimate in any message.
- A check of how good a summary or an explanation is. No test reads prose.
- A word of the send command for a verify pass or for the hand-over. Each is a text with one attached file.
- A change to the writer of the review guide of the final review.

## What a build sends

```mermaid
sequenceDiagram
  participant B as Build session
  participant D as Drafter
  participant C as Send command
  participant O as Owner, in the thread
  B->>C: stage Intake
  C->>O: the opener, with the slice diagram
  loop each slice
    B->>B: tests commit (no message, the checklist step turns to in work)
    B->>B: code commit
    B->>D: draft the summary of the slice
    D->>C: slice S<n> with --print, to check its file
    D-->>B: slices/S<n>.md is written
    B->>C: slice S<n>
    C->>O: the slice diagram, the summary, the progress line
  end
  B->>C: say, with build-report.md attached
  C->>O: the hand-over, in three lines
```

The summary file of a slice rides on the next commit that the build makes. The build makes no commit for a summary alone.

## What a verify pass sends

```mermaid
flowchart LR
  R[A caller finds a problem] --> A[Findings tool, add: the record with its plain explanation]
  A --> E[Findings tool, explain: the explained file of the pass]
  E --> S[Send command, say: a short message, the file attached]
  S --> O[Owner, in the thread]
```

The explained file takes the place of the report wherever a person reads the report today: after each pass, and at the start of Ship before the final review. The report stays as a print of the tool.

## Decisions

The decisions of this change stand in `decisions.md`.

## Risks / Trade-offs

- A drafter in the foreground makes each slice take longer. A drafter in the background could report after the next slice has started.
- The limits of a summary are counts. A summary can pass each count and still say little.
- The line on departures proves that the line is there, not that it names every departure.
- The three lines of the hand-over are a rule in words, because the hand-over has no word of its own in the send command.
- A build stops for the owner when two drafters in a row write a summary that the send command refuses.
- Every caller that writes a finding must now give a plain explanation. A caller that the change misses fails with a refusal, which is loud and easy to find.
- A change of eight slices attaches eight summary files beside the final review.
- The owner's own Inbox rule for the Build phase asks for messages during a build. Only the owner can change it.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The send command | The command line of `context-send`, run on a temporary run folder and change folder, with a stand-in program for Plannotator that `CONTEXT_PLANNOTATOR` names | The slices drawn with the finished ones marked, the opener of a build that draws the slices, each refusal of a summary with its line on standard error and its exit code, and the body and the key of the message that goes out | How the Inbox draws the message, and whether a summary is good | Plannotator, with a stand-in program |
| The findings tool | The command line of `findings.py`, run on the change folder of a temporary git repo | Each refusal of a plain explanation with its exit code, the record that is written, the explained file with the code lines of each place, a place outside the repo that prints no code line, and a findings file from before the change that still prints | Whether an explanation is good | none |
| The text of the skills | Not proven by a test | Nothing | No seam reaches what a session sends and when: that a build stays quiet, that the drafter runs after each code commit, that the summary file rides on the next commit, that each caller gives a plain explanation, that a pass and a fix round send their message, the three lines of the hand-over, and the files that Ship attaches before the final review | none |

## Interface sheet

Settled at Program design.

### The send command

The exact names that a caller uses:

- `context-send slice S<n> --run <run folder> [--print]`
- The summary file `slices/S<n>.md` in the change folder of the run, `openspec/changes/<name of the run folder>/`.
- `context-send stage Intake --run <run folder>` in a build, which opens the build as today.

What a caller must know:

- The word `slice` takes the run and the name of the slice, and no file option. It reads the summary from its fixed place.
- The message holds, in this order: one first line in bold that names the slice and says that nothing is asked, the slice diagram, the text of the summary, and the progress line `S<n> of <total> done · <done>/<all> tasks`.
- On a send it prints one line: the word `slice` and the message id.
- With `--print`, in a shell that names no session, and with `global.plannotator` off it prints the body of the message on standard output and sends nothing. The checks run all the same.
- The message carries a key made from the name of the run, the slice and the text of the summary. A second run with the same summary posts no second message.
- The limits of a summary: at most 250 words of prose; at most one diagram; at most one snippet; at most 15 lines in the snippet; one line that starts with `Departures:`.
- Prose is every line outside a fenced block, and a word is a run of characters between spaces that holds a letter or a digit. A diagram is a block fenced as `mermaid`. A snippet is any other fenced block, and its lines are those between its fences.
- The slice diagram is one Mermaid flowchart from left to right, with one box for each slice of the `## Slices` section of `design.md`, each with its number and its name. A slice whose section of `tasks.md` has every box ticked is marked as done. In the message of a finished slice, that slice is marked as current in place of done.
- A change whose design holds no `## Slices` section gets no slice diagram: the message of a finished slice holds the summary and the progress line, and the opener of its build draws the six stages as today.
- The opener of a build draws the slice diagram in place of the stages, then the text of `--file`.

Errors and exit codes:

| Exit | Cause |
| --- | --- |
| 0 | The message was sent, or printed. |
| 1 | No summary file; a name that is no slice of the change; a slice with an open task; a summary that breaks a limit, with one line for each cause on standard error; a send that Plannotator refused. Nothing is sent. |
| 2 | A wrong call: no `--run`, no run folder, a name that has not the form `S<n>`, an unknown option. |

What the part hides: how the slices are read, how the diagram is drawn, how the words are counted, and the call to Plannotator.

### The findings tool

The exact names that a caller uses:

- `findings.py add ... --plain <text>` or `--plain-file <path>`, beside the options of today.
- `findings.py explain --change <name> --pass <n>`
- The field `plain` of a record in `findings.yaml`.

What a caller must know:

- The plain explanation says what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code.
- A record of the kind `finding` needs one of the two options, whoever the caller is and whatever the check. A record of another kind may hold one.
- `explain` prints the explained file of a pass in Markdown on standard output, and writes no file. The caller keeps the print where it needs it.
- The explained file opens with the three first lines of the report: `Verify rules:`, `Base:` and `Pass:`.
- Each finding stands under a heading with its id and its check in plain words. Under it stand the plain explanation, the place with its code lines, a plain sentence on what its route or its outcome means where the record holds one, and the line of the record as `report` prints it.
- The code lines are the cited lines with three lines before and after them, each with its number, read from the commit that the pass of the record ended at. A place of more than forty lines shows forty and says that the rest is left out. The fence of the block is longer than any fence in the lines. The working tree is never read for them.
- After the findings stand one line that names the checks with no finding, the open findings of earlier passes, the leads, the items outside the change, the answered items and the notes. A record of these kinds shows its plain explanation where it holds one.
- A record with no plain explanation, from before the change, shows its one-sentence why in that place.
- `report` and `set` work as today, also on a file from before the change.

Errors and exit codes:

| Exit | Cause |
| --- | --- |
| 0 | The record was written, or the explained file was printed. A place whose lines cannot be read is no error: the file holds one sentence in place of the lines. |
| 1 | A write or a read of `findings.yaml` that failed. |
| 2 | A refusal, with nothing written: a finding with no plain explanation, an empty one, one equal to its why, both options at once, a file of `--plain-file` that cannot be read, an unknown pass, and each refusal of today. |

The lines of a place cannot be read when its path is absolute, leaves the repo with `..`, names no file of the commit, or names a line that the file does not hold.

What the part hides: how a record is stored, how the code lines are read from git, and the plain name of each check.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The slice summary, its file `slices/S<n>.md`, its limits and its drafter: `docs/reference/build.md`.
- The word `slice` of the send command, what it sends and what it refuses: `skills/context/REFERENCE.md` and the section on the send command of `docs/reference/README.md`.
- The slice diagram, in the opener of a build and in the message of a finished slice: `docs/reference/build.md`.
- The plain explanation of a finding and the explained file of a pass, with the command `explain`: `docs/reference/verify.md`.
- The five terms that the glossary gains: Slice summary, Drafter, Slice diagram, Plain explanation and Explained file.

### Changed

- What a build sends when a slice closes. Search for: `closed slice`, `progress line`, `context-send say`.
- What the opener of a build draws. Search for: `stage opener`, `Intake`, `six stages`.
- What a build sends at its end. Search for: `final report`, `hand-over`.
- What a verify pass shows to the owner. Search for: `word for word`, `findings.py report`.
- What a fix round sends when it ends. Search for: `Fix round`, `Report to the owner`.
- What a caller gives when it writes a finding. Search for: `findings.py add`, `--why`.
- What Ship shows before the final review. Search for: `report of the last pass`.

### Retired

none

### Removed

none

## Slices

### S1: The summary of a finished slice goes out
Delivers: The second of four slices is finished; A second run posts no second message; The print mode sends nothing; A summary with Plannotator off; No summary file; A name that is no slice of the change; A slice with an open task; A name that has not the form of a slice; A shell that names no session; Plannotator refuses the message of a slice
Seam: The send command
May affect: maintainer/test_context_send.py, maintainer/test_context_inbox.py, maintainer/test_reference_docs.py
Depends on: none
Done when: `context-send slice S2` sends one message that holds the summary of `slices/S2.md` and the progress line, and refuses a missing summary file, a name that is no slice and a slice with an open task, with nothing sent.
Evidence: none

### S2: The limits of a summary
Delivers: A summary of 251 words of prose; A diagram and a snippet are not counted; Two diagrams; Two snippets; A snippet of 16 lines; No line on departures; Two causes at once
Seam: The send command
May affect: maintainer/test_context_send.py
Depends on: S1
Done when: `context-send slice S1` exits 1 with one line for each cause on a summary that breaks a limit, also with `--print`, and sends a summary of 250 words of prose with one diagram and one snippet of 15 lines.
Evidence: none

### S3: The slice diagram
Delivers: The second of three slices is finished; A change with no Slices section; The build opens; A build that resumes opens; The build of a change with no Slices section opens
Seam: The send command
May affect: maintainer/test_context_send.py, maintainer/test_reference_docs.py
Depends on: S1
Done when: the message of the second finished slice of three marks S1 as done and S2 as current, and the opener of a build draws the slices of the change in place of the six stages.
Evidence: none

### S4: The quiet build
Delivers: The drafter runs after a code commit; A slice that kept to the plan; A departure is named; A slice of text only; The summary of the first slice; The summary of the last slice; A tests commit; Between two slices; The drafter checks its own file; A second refusal; A build of four slices ends; The second of four slices closes; A slice closes; The drafter of a slice; The table names the drafter; The hand-over of a build has three lines; A design of three slices; The build leaves the design as it is
Seam: The text of the skills
May affect: none
Depends on: S1, S2, S3
Done when: the skills of the build hold the drafter with its brief after each code commit, the word `slice` in place of the one-line message, the summary file on the next commit, no message at a tests commit, and the hand-over of three lines.
Evidence: none

### S5: The plain explanation of a finding
Delivers: A finding with a plain explanation; A plain explanation from a file; A finding with no plain explanation; A plain explanation that repeats the why; Both options at once; A file that cannot be read; A lead with no plain explanation; A finding of Ship with no plain explanation; A finding of the change; The report of an older file; An older record gets its outcome
Seam: The findings tool
May affect: maintainer/test_findings.py, maintainer/test_finding_records.py, maintainer/test_finding_routes.py, maintainer/test_ship_tool.py, maintainer/test_docs_checks.py
Depends on: none
Done when: `findings.py add` writes a finding with its plain explanation, exits 2 on a finding with none, and `report` and `set` still work on a `findings.yaml` whose records hold no plain explanation.
Evidence: none

### S6: The explained file of a pass
Delivers: A pass with two findings; The code lines of a place; A place of many lines; Code lines that hold a fence; The checks with no finding stand in one line; A finding with a route; An open finding of an earlier pass is explained; A lead with a plain explanation; An unknown pass; The explained file of an older file; A place that leaves the repo; A place with an absolute path; A file that the commit does not hold; A line past the end of the file
Seam: The findings tool
May affect: maintainer/test_findings.py, maintainer/test_finding_records.py
Depends on: S5
Done when: `findings.py explain` prints each finding of a pass with its plain explanation above the code lines of its place at the last commit of the pass, and prints one sentence and no line of any file for a place outside the repo.
Evidence: none

### S7: The explained verify
Delivers: A pass with findings; A pass with no finding; A pass with Plannotator off; A reader records a finding; The mechanical sub-agent records a finding; Ship records a conflict; The owner asks for a change at the final review; A round that fixed two findings; A round with Plannotator off; The report went to the thread; The report with Plannotator off; The summaries of the slices are attached
Seam: The text of the skills
May affect: none
Depends on: S5, S6
Done when: the part that every brief of verify shares orders the plain explanation, each other caller of `findings.py add` gives one, and the skills of verify, of the fix round and of Ship send the explained file where they send the report today.
Evidence: none

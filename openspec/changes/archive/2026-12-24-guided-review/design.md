# Design

## Context

The result gate of Ship is one guided review of the diff of the working branch, which a fresh sub-agent writes and sends with no rule for its chapters (`skills/owner-gate/RESULT-GATE.md`, the step Show the work). In the try-out of 10 December, a patch with one diff for each part of the build, each under its own path prefix, gave each slice its own chapter (`evidence/02-ship-tryout/README.md`). On 2026-12-17 the owner shaped the form of the review in seven rounds of mock reviews of the merged debt skill change, and approved round 7 in three parts: code, tests and docs. The settled form is `evidence/05-form-rounds/the-form.md`. The rounds also showed what Plannotator draws in the text of a guide (`evidence/05-form-rounds/README.md`): headings, bullet lists, bold, code spans and a WARNING callout, and no table, numbered list or Mermaid block.

## Goals / Non-Goals

Goals:

- The final review shows the code of a change first, in the order of the build, and the tests and the docs in reviews of their own.
- Every guided review of the flow follows one form, which a check proves before the send.
- The cut of a built change into its review patches is a tool, not a writer's hand work.

Non-goals:

- How messages and reports of a run are written in general: the releases 0.16.0 to 0.18.0 settled that, and this plan follows them.
- A comment on the overview or on one chapter text alone.
- A new key in `i2c.yaml`.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- The cut reads the parts from the trailers of the build and from the report commits. A build that stops and resumes, or a fix round with no report commit before the next, can merge two parts. The review then shows a wider part, and nothing is lost.
- The default branch is merged into a build branch often. The cut shows nothing that a merge brought, and shows what was changed by hand in it as a part of its own.
- The session keeps the list `approved` from skill text. A session that forgets to take a kind off the list after a new review would pass the gate too early.
- When Ship starts again with new commits while a review waits, the new review of that kind takes its place, as the released rule says. The owner then gives one verdict, on the newest review of the kind.
- A doc that the plan's Docs section forgot, and that a code commit changed, lands in the code review. That is the safe side: the owner still sees it first.
- Three reviews cost the owner three verdicts. A review with no file is not sent, and a kind that a fix did not change keeps its approval.
- The form rests on what the rounds showed in Plannotator 0.29.30. Version 0.29.51 was not tried again. A version that draws tables would make one rule of the check stricter than it needs to be, and nothing worse.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The review cut | the command line of the ship tool, run as a process on a temporary git repo with a built change, as `maintainer/test_ship_tool.py` runs it | the parts and their prefixes, a merge of the default branch, a commit with no trailer, the sort of each file into the code, test and docs patch, the change folder with no prefix, the cut since a commit, each refusal with exit 2, and exit 1 with nothing to review | what the writer makes of the patches | git, real, in a temporary repo; the file system, real, in a temporary folder |
| The guide check | the command line of the ship tool, run as a process with a patch, a guide and a message in a temporary folder | a file out of place, a note outside its hunk, more than ten chapters, a guide that is badly built, each break of the form, a message without its kind or its item, the overview of a code review out of its words or headings, and a short later review that passes | whether the text of a guide is true | the file system, real, in a temporary folder |
| The writer's brief and the text of the gates | Not proven by a test | nothing | The three reviews and their order, the list `approved`, the later reviews, the files linked before a review, the plan gate's chapters and the map that each writer draws are text that the session and its writers carry out; the suite holds no word test, and verify's readers check each rule against its spec | none |

## Interface sheet

Settled at Program design.

### The review cut

- Command: `python3 skills/slice-build/ship.py review --base <branch> --change <name> --out <folder> [--since <commit>] [--test-files <pattern>]...`, run from any folder of the repo.
- Writes into `<folder>`: `code.patch`, `tests.patch` and `docs.patch`, each only when it holds a file, and `parts.json`, a list of the parts in the order of the build, each with `prefix` (`S<n>`, `docs-pass`, `fix-<n>` or `merge-<n>`), `name`, `from`, `to` and `files` (each with `path`, `kind` and the added and removed lines).
- Each file of a part stands in its patch as `<prefix>/<path>`. The diff of the change folder without its `gates.json`, from the parent of the first slice commit or from `--since`, stands in `code.patch` with no prefix.
- Every file outside the change folder that the branch changed since that start stands in one of the patches. What a merge of the default branch brought stands in none.
- Prints one line per patch written: `review: code <n> files`, `review: tests <n> files`, `review: docs <n> files`.
- Exit 0: at least one patch written. Exit 1: nothing to review, no file written. Exit 2: a refusal, one line on standard error that starts with `ship:`, and no file written: no change folder of that name, no commit with `Tests-For: S1` or `Text-Only: S1`, a `--since` that is no ancestor of the head, an `--out` inside the repo, or a value that git could read as an option.
- `--test-files`, given once for each pattern, holds the test-file patterns of a repo whose `i2c.yaml` states no `repo.commands.test_files`. With both, or with neither, the tool refuses with exit 2.
- Hides: how it reads the trailers, the report commits and the merges, and how it parses the Docs section.

### The guide check

- Command: `python3 skills/slice-build/ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]`.
- `--later` says that the review shows what changed since an earlier review: at the kind `code`, an overview under 200 words and a missing heading are then no fault.
- Prints one line per fault, `guide: <fault>`, naming the file, the chapter or the text it found in.
- The item it looks for is the `:::action` block of the message. Its first line holds `the plan of`, `the code review of`, `the test review of` or `the docs review of`, by the kind.
- A guide that is JSON and badly built (no object, no `sections`, a part of the wrong type, a field that is missing) has a fault for each such part.
- Exit 0: no fault. Exit 1: at least one fault. Exit 2: a file that cannot be read, or a guide that is no JSON, with one line on standard error that starts with `ship:`.
- Hides: how it counts words and finds a table, a numbered list or a chapter number in Markdown.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How the final review is cut into the code, test and docs reviews, the order they come in, that the session sends them, and that the gate passes when the newest review of each kind is approved: in `docs/reference/ship.md`, the stage Final review.
- The form of a guided review (title, intent, Markdown that Plannotator draws, chapters named, the shared map) and the two commands `review` and `guide-check` of the ship tool: in `docs/reference/ship.md`.
- The chapters of the plan gate's guided review, and the message before it that links every file of the plan: in `docs/reference/idea.md`, the plan gate.
- The list `approved` of the result record: in `docs/reference/optional-parts.md`, the owner gates.

### Changed

- The result gate is one guided review: search `a review of the`, `guide of a review` and `result gate` in `docs/reference/ship.md`, `docs/reference/optional-parts.md`, `docs/reference/verify.md` and `docs/reference/README.md`.
- The thread holds one open to-do of the gate: search `one open to-do` in `docs/reference/ship.md` and `docs/reference/optional-parts.md`.
- A later review shows the patch of `unseen`: search `--patch` and `unseen commits` in `docs/reference/ship.md`.
- The sub-agent of the result gate sends its guide: search `the sub-agent that writes the guide` in `docs/reference/README.md`.

### Retired

none

### Removed

none

## Slices

The summary of each slice stands in `slices/S<n>.md` of the change folder after its build.

### S1: The review cut of the slices
Delivers: A change with slices and a fix round; Skill text is code; No slice commit; An out folder inside the repo; No change folder; A base that starts with a dash
Seam: The review cut
May affect: maintainer/test_ship_tool.py
Depends on: none
Done when: In a temporary repo whose branch holds the slices S1 and S2 with their trailers, `ship.py review --base main --change upload --out <folder>` writes a code patch with the prefixes `S1/` and `S2/` and the change folder, and a test patch with the test files of both slices.
Evidence: evidence/02-ship-tryout/README.md (a patch with one diff per part, each under its own prefix, gives each part its own chapter; outside tool); evidence/04-debt-skill-case/README.md (the parts of a real build and their files)

### S2: The docs pass, the fix rounds and the cut since a commit
Delivers: Since an approved commit; Nothing to review; Only the gate record changed; A since that is no ancestor; A repo with no patterns in its config; Patterns in the config and on the command line; No patterns at all
Seam: The review cut
May affect: none
Depends on: S1
Done when: In a temporary repo with a docs pass and two fix rounds, the review cut writes the parts `docs-pass/`, `fix-1/` and `fix-2/`, puts a doc that the Docs section names into the docs patch, and with `--since` the head it writes nothing and exits 1.
Evidence: evidence/04-debt-skill-case/README.md (fix rounds and a docs pass in a real build)

### S3: Merges and commits with no trailer
Delivers: A clean merge of the default branch; A merge with a conflict solved by hand; A commit with no trailer; The review cut writes only outside the repo
Seam: The review cut
May affect: none
Depends on: S2
Done when: In a temporary repo whose branch merged the default branch twice, once with a conflict solved by hand, no patch holds a file that only the merges brought, the part `merge-1/` holds the change made by hand, and a commit with no trailer stands under the part before it.
Evidence: none

### S4: The guide check of the placement
Delivers: A guide with no fault; A file placed twice; A file placed in no chapter; A file that the patch lacks; A note outside its hunk; Eleven chapters; A guide that is no JSON; A patch that cannot be read; A guide that is no object; A guide with no chapters; A part of the wrong type; A diff, a note and a diagram with a missing field; A text that is missing
Seam: The guide check
May affect: maintainer/test_ship_tool.py
Depends on: none
Done when: `ship.py guide-check` exits 0 on a guide that places each file of its patch once with each note inside a hunk, and exits 1 with a line naming the file when a file stands twice.
Evidence: evidence/03-outside-tools/README.md (at most ten chapters, a file in one chapter, a note inside one hunk; outside tool)

### S5: The guide check of the writing rules
Delivers: A table in the overview; A numbered list and a fenced block; A chapter named by its number; A title and an intent out of form; A map with no Legend; A message without its kind; A message without its item; A short overview of a code review; A short review of a fix
Seam: The guide check
May affect: none
Depends on: S4
Done when: `ship.py guide-check` exits 1 and names the fault for a table in the overview, the words `Chapter 6` in a chapter text, a message with no action item, and a code overview of 150 words, and exits 0 on that overview with `--later`.
Evidence: evidence/05-form-rounds/README.md (what Plannotator draws in the text of a guide; outside tool)

### S6: The form and the brief of the guide writer
Delivers: A title of a code review; A pointer to a chapter; A list in a text; A critical behaviour with no test; Where the owner can stop; A fix round and an open lead; A code review after feedback; The map of a slice chapter; The map of a test chapter; A writer of a guide; A session at the build check or the push check; No rule of a gate is lost; A pointer to a moved section of the owner-gate skill
Seam: The writer's brief and the text of the gates
May affect: none
Depends on: S1, S5
Done when: `skills/owner-gate/REVIEW.md` holds the form of a guided review, the overview of the code review, the chapters of each review, the shared map with its colours, tags, legend and its explanation, and the use of `ship.py guide-check`, `SKILL.md` of the owner-gate skill links it, and the check command passes.
Evidence: evidence/05-form-rounds/the-form.md (the form that the owner approved in round 7)

### S7: The final review in the skill text
Delivers: Three reviews in their order; A change with no doc change; One of three reviews approved; The last review approved; A fix that leaves the approved code alone; A fix that changes the approved code; A fix that changes code and a test; The test review after feedback; A review after feedback; The owner asks for the whole diff again; Ship starts again after a new commit; Plannotator is off; The result gate in the Inbox; Three reviews of the result gate wait; A review takes the place of a review that waits; The result gate waits; A later review of the result gate waits; The owner approves and leaves the item alone; The documents of the docs review; A session at the result gate; The result gate is off; The owner skips the gate for a change; The review waits for the owner; Ship starts again and nothing is unseen; An approved review; A second approval; A gate that is off; An approval with comments; The result gate waits at Ship; A sub-agent of the build; The item of the review that waits is closed already; The owner sends feedback; A verdict is saved when it arrives; A fix that changes a test and the records; Feedback on one of three reviews; Feedback that changes no file of its review; The review cut refuses; Two writers fail the check; A review sent from its files
Seam: The writer's brief and the text of the gates
May affect: none
Depends on: S3, S6
Done when: `RESULT-GATE.md` and `SKILL.md` of the owner-gate skill, `skills/ship/SKILL.md` and `skills/inbox/SKILL.md` hold the three reviews, their order and who sends them, the list `approved`, the later reviews cut with `ship.py review --since`, an item that names each review and the message that links the documents, and the check command passes.
Evidence: evidence/05-form-rounds/the-form.md (the three reviews and the verdict of each)

### S8: The plan gate in the skill text
Delivers: A plan with three spec folders; A requirement named by its slice; Too many spec folders; The files of a plan with two specs; A session at the plan gate; The plan gate in the Inbox; The gate in the chat; The plan gate at run carries the build-or-park question; The plan gate waits; The plan gate of a refine waits; The gate in the chat has no item; The build-or-park question is still open
Seam: The writer's brief and the text of the gates
May affect: none
Depends on: S6
Done when: `PLAN-GATE.md` of the owner-gate skill holds the chapters of the plan gate's review in their order, the message that links every file of the plan and the run of `ship.py guide-check` before the send, `skills/writing-for-owner/SKILL.md` names both messages, and the check command passes.
Evidence: evidence/05-form-rounds/the-form.md (the form that the plan gate takes over)

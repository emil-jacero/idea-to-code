# Design

## Context

The result gate of Ship is one guided review of the diff of the working branch, which a fresh sub-agent writes with no brief for its chapters (`skills/owner-gate/SKILL.md`, the step Show the work). In the try-out of 10 December, a patch with one diff for each part of the build, each under its own path prefix, gave each slice its own chapter (`evidence/02-ship-tryout/README.md`). On 2026-12-17 the owner shaped the form of the review in seven rounds of mock reviews of the merged debt skill change, and approved round 7 in three parts: code, tests and docs. The settled form is `evidence/05-form-rounds/the-form.md`. The rounds also showed what Plannotator draws in the text of a guide (`evidence/05-form-rounds/README.md`): headings, bullet lists, bold, code spans and a WARNING callout, and no table, numbered list or Mermaid block.

## Goals / Non-Goals

Goals:

- The final review shows the code of a change first, in the order of the build, and the tests and the docs in reviews of their own.
- Every guided review of the flow follows one form, which a check proves before the send.
- The cut of a built change into its review patches is a tool, not a writer's hand work.

Non-goals:

- How messages and reports of a run are written in general: the run Improve reporting rewrites that, and this change is refined against it before it is built.
- A comment on the overview or on one chapter text alone.
- A new key in `i2c.yaml`.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- The cut reads the parts from the trailers of the build and from the report commits. A build that stops and resumes, or a fix round with no report commit before the next, can merge two parts. The review then shows a wider part, and nothing is lost.
- A doc that the plan's Docs section forgot, and that a code commit changed, lands in the code review. That is the safe side: the owner still sees it first.
- Three reviews cost the owner three verdicts. A review with no file is not sent, so a small change gets fewer.
- The form rests on Plannotator 0.29.30. A later version that draws tables would make one rule of the check stricter than it needs to be, and nothing worse.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The review cut | the command line of the ship tool, run as a process on a temporary git repo with a built change, as `maintainer/test_ship_tool.py` runs it | the parts and their prefixes, the sort of each file into the code, test and docs patch, the change folder with no prefix, the cut since a commit, each refusal with exit 2, and exit 1 with nothing to review | what the writer makes of the patches | git, real, in a temporary repo; the file system, real, in a temporary folder |
| The guide check | the command line of the ship tool, run as a process with a patch, a guide and a message in a temporary folder | a file placed in no chapter or twice, a file the patch lacks, a note outside its hunk, more than ten chapters, a table, a numbered list or a fence in a text, a chapter named by number, a long intent, a title without the thread, a diagram with no Legend, a message without its kind, and the overview of a code review out of its words or headings | whether the text of a guide is true | the file system, real, in a temporary folder |
| The writer's brief and the text of the gates | Not proven by a test | nothing | The three reviews and their order, the approved list of the result record, the later reviews cut in three, the plan gate's chapters and the map that each writer draws are text that the session and its writers carry out; the suite holds no word test, and verify's readers check each rule against its spec | none |

## Interface sheet

Settled at Program design.

### The review cut

- Command: `python3 skills/slice-build/ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]`, run from any folder of the repo.
- Writes into `<folder>`: `code.patch`, `tests.patch` and `docs.patch`, each only when it holds a file, and `parts.json`, a list of the parts, each with `prefix` (`S<n>`, `docs-pass` or `fix-<n>`), `name`, `from`, `to` and `files` (each with `path`, `kind` and the added and removed lines).
- Each file of a part stands in its patch as `<prefix>/<path>`. The diff of the change folder, from the parent of the first slice commit or from `--since`, stands in `code.patch` with no prefix.
- Prints one line per patch written: `review: code <n> files`, `review: tests <n> files`, `review: docs <n> files`.
- Exit 0: at least one patch written. Exit 1: nothing to review, no file written. Exit 2: a refusal, one line on standard error that starts with `ship:`, and no file written: no change folder of that name, no commit with `Tests-For: S1` or `Text-Only: S1`, a `--since` that is no ancestor of the head, an `--out` inside the repo, or a value that git could read as an option.
- Hides: how it reads the trailers and the report commits, and how it parses the Docs section.

### The guide check

- Command: `python3 skills/slice-build/ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name>`.
- Prints one line per fault, `guide: <fault>`, naming the file, the chapter or the text it found in.
- Exit 0: no fault. Exit 1: at least one fault. Exit 2: a file that cannot be read, or a guide that is no JSON, with one line on standard error that starts with `ship:`.
- Hides: how it counts words and finds a table, a numbered list or a chapter number in Markdown.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How the final review is cut into the code, test and docs reviews, the order they come in, and that the gate passes when each review sent is approved: in `docs/reference/ship.md`, the stage Final review.
- The form of a guided review (title, intent, Markdown that Plannotator draws, chapters named, the shared map) and the two commands `review` and `guide-check` of the ship tool: in `docs/reference/ship.md`.
- The chapters of the plan gate's guided review: in `docs/reference/idea.md`, the plan gate.

### Changed

- The result gate is one guided review: search `a guided review with a verdict` and `the result gate` in `docs/reference/ship.md` and `docs/reference/verify.md`.
- The review after feedback: search `review after feedback` and `new commits only` in `docs/reference/ship.md`.

### Retired

none

### Removed

none

## Slices

### S1: The review cut of the slices
Delivers: A change with slices and a fix round; Skill text is code; No slice commit; An out folder inside the repo; No change folder
Seam: The review cut
May affect: maintainer/test_ship_tool.py
Depends on: none
Done when: In a temporary repo whose branch holds the slices S1 and S2 with their trailers, `ship.py review --base main --change upload --out <folder>` writes a code patch with the prefixes `S1/` and `S2/` and the change folder, and a test patch with the test files of both slices.
Evidence: evidence/02-ship-tryout/README.md (a patch with one diff per part, each under its own prefix, gives each part its own chapter; outside tool); evidence/04-debt-skill-case/README.md (the parts of a real build and their files)

### S2: The docs pass, the fix rounds and the cut since a commit
Delivers: Since an approved commit; Nothing to review; A since that is no ancestor
Seam: The review cut
May affect: none
Depends on: S1
Done when: In a temporary repo with a docs pass and two fix rounds, the review cut writes the parts `docs-pass/`, `fix-1/` and `fix-2/`, puts a doc that the Docs section names into the docs patch, and with `--since` the head it writes nothing and exits 1.
Evidence: evidence/04-debt-skill-case/README.md (fix rounds and a docs pass in a real build)

### S3: The guide check of the placement
Delivers: A guide with no fault; A file placed twice; A note outside its hunk; A guide that is no JSON
Seam: The guide check
May affect: maintainer/test_ship_tool.py
Depends on: none
Done when: `ship.py guide-check` exits 0 on a guide that places each file of its patch once with each note inside a hunk, and exits 1 with a line naming the file when a file stands twice.
Evidence: evidence/03-outside-tools/README.md (at most ten chapters, a file in one chapter, a note inside one hunk; outside tool)

### S4: The guide check of the writing rules
Delivers: A table in the overview; A chapter named by its number; A message without its kind; A short overview of a code review
Seam: The guide check
May affect: none
Depends on: S3
Done when: `ship.py guide-check` exits 1 and names the fault for a table in the overview, the words `Chapter 6` in a chapter text, a message whose first line names no kind in bold, and a code overview of 150 words.
Evidence: evidence/05-form-rounds/README.md (what Plannotator draws in the text of a guide; outside tool)

### S5: The brief of the guide writer
Delivers: A title of a code review; A pointer to a chapter; A list in a text; A critical behaviour with no test; Where the owner can stop; The map of a slice chapter; The map of a test chapter
Seam: The writer's brief and the text of the gates
May affect: none
Depends on: S1, S3
Done when: `skills/owner-gate/REVIEW.md` holds the form of a guided review, the overview of the code review, the shared map with its colours, tags, legend and its explanation, and the use of `ship.py review` and `ship.py guide-check`, and the check command passes.
Evidence: evidence/05-form-rounds/the-form.md (the form that the owner approved in round 7)

### S6: The gates in the skill text
Delivers: Three reviews in their order; A change with no doc change; One of three reviews approved; The last review approved; A fix that changes code and a test; The test review after feedback; A plan with three spec folders; A requirement named by its slice; Too many spec folders
Seam: The writer's brief and the text of the gates
May affect: none
Depends on: S2, S4, S5
Done when: `skills/owner-gate/SKILL.md`, `skills/ship/SKILL.md` and `skills/inbox/SKILL.md` hold the three reviews and their order, the `approved` list of the result record, the later reviews cut in three, the message that names its kind and the plan gate's chapters, and the check command passes.
Evidence: evidence/05-form-rounds/the-form.md (the three reviews, the verdict of each and the plan gate's chapters)

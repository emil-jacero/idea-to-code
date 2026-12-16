# Brief: write a guided review by slice (a try-out)

You write a guided review of one built, verified and merged change, in a form that we try for the first time. The owner of the repo reads it in the Plannotator Inbox, beside the diff. You write one file, `guide.json`, and a short report. You send nothing to anyone: the session that started you sends the guide.

Folder of the try-out, called T below: `<home>/.i2c/research/idea-to-code/phases-review/ship-tryout`. Write only into `T/out/`.

## The case

- The repo is a git worktree at `<home>/dev/idea-to-code/.claude/worktrees/idea-stages-and-ledger`. Read it, change nothing in it, and never `cd` to another folder. It is the Idea to Code plugin: a flow for coding agents. Its product is skill text (`skills/`), one Python tool (`skills/ledger/ledger.py`), maintainer checks and tests (`maintainer/`) and reference documents (`docs/reference/`).
- The change is `idea-stages-and-ledger`. Its folder is `openspec/changes/archive/2026-12-10-idea-stages-and-ledger/`:
  - `proposal.md`: why and what.
  - `design.md`: the decisions, and `## Slices` with the eleven slices (Delivers, Seam, Depends on, Done when).
  - `build-report.md`: the table of the slices with their commits, the assumptions of each writer, what the build stopped for, and two sections `## Fix round`.
  - `specs/`: the requirements and scenarios.
- An earlier review of the same change, ordered by topic and checked by the session: `<home>/.cache/claude-tmp/claude-1000/s/649890874617/scratchpad/result-gate/guide.json`. Its facts hold. Take facts and wording from it where they fit. Its line numbers do not fit the new patch.
- The three verify reports: `<home>/.cache/claude-tmp/claude-1000/s/649890874617/scratchpad/verify-1-report.md`, `verify-2-report.md` and `verify-3-report.md` in the same folder.

## What is new in this form

Plannotator shows a file in one chapter only. In this change 20 of 36 files were changed by more than one slice, so a review by slice could not show what each slice did.

The patch of this try-out, `T/out/review.patch`, solves that. It holds one diff for each part of the build, and each part has its own path prefix:

- `S1/` to `S11/`: the eleven slices. `S2/skills/ledger/ledger.py` is what slice S2 changed in `skills/ledger/ledger.py`, and nothing else.
- `text-pass/`: one commit that reworded skill text after S10.
- `docs-pass/`: the docs commit after the last slice.
- `fix-1/` and `fix-2/`: the two fix rounds after verify.
- The last files have no prefix. They are the change folder `openspec/changes/idea-stages-and-ledger/`: what changed in the plan after the owner approved it.

`T/out/parts.json` lists each part with its two commits (`from`, `to`) and its files. A prefix is not a real folder. Say once, in the overview of the guide, how to read it.

## The form of the guide

First run `plannotator inbox call get_guide_brief '{}'` and read all of it: the method, the schema, the rules. The guide must fit the schema. Where that brief and this one differ on the order and the cut of the chapters, this one wins: the owner asked for chapters in the order of the build.

The owner's words on what they want:

- "It starts with and overview over the whole change. It is supposed to give the reviewer an understanding of what has changed overall, WHY and what are the parts, what are the risks. This leans more on visuals and text than code."
- "Then it goes into each vertical slice. Explain with diagrams and text and shows select bits of the code that is important to understand, BUT there should be a way to read the full code diff for that slice."
- "Then reviewing the documentation."
- The OpenSpec change stands apart, so that it does not mix into the other chapters.

### Title and intent

- `title`: `Idea stages and the linked ledger: the review by slice (a try-out)`
- `intent`: one or two sentences on why the change exists.

### The overview (`overview.text`, Markdown, 350 to 450 words)

Open with this line, word for word: `**This is a try-out of the form.** The change is merged. Your verdict here changes nothing.`

Then, each under a `##` heading:

1. `Why`: three or four bullets, from `proposal.md`.
2. `What it does now`: five to seven bullets on the behaviour, in plain words.
3. `What differs from the plan`: what the build and the fix rounds changed against the plan that the owner approved. `build-report.md` holds it: the eleventh slice, the owner's answers in the build, and the answers of the two fix rounds.
4. `What verify did`: the three passes and the two fix rounds, with their numbers.
5. `What is open`: the leads that are still open, most important first, and what is not proven. The tests of the skill text check that a sentence stands in a file. They do not show that an agent follows it.
6. `How to read this review`: one chapter for each slice, in the order of the build. A path starts with the part that changed the file, so `S2/skills/ledger/ledger.py` is the diff of slice S2 alone. Chapter 8 is the documentation, chapter 9 the changes after the slices, chapter 10 the plan.

### The ten chapters, in this order, with exactly these files

Every file of the patch stands in the chapter of its prefix. `unplacedFiles` is `[]`.

| Chapter | Files with the prefix |
| --- | --- |
| 1. S1: every new entry names its parent | `S1/` |
| 2. S2: a second look after a replacement | `S2/` |
| 3. S3: a choice with its reasons and its doubt | `S3/` |
| 4. S4 and S5: the decisions file | `S4/`, `S5/` |
| 5. S6 and S7: the eight stages, and the second look in the skill | `S6/`, `S7/` |
| 6. S8: the cut and the tests a slice may affect | `S8/` |
| 7. S9: the write stage, the plan gate and the briefs | `S9/` |
| 8. The documentation: S10, S11 and the docs pass | `S10/`, `S11/`, `docs-pass/` |
| 9. After the slices: the text pass and the two fix rounds | `text-pass/`, `fix-1/`, `fix-2/` |
| 10. The plan: what changed after you approved it | no prefix, `openspec/changes/...` |

Word the titles yourself, on the level of the idea, but keep the slice names in them (`S1`, `S4 and S5`).

In each chapter:

- `overview`, 2 to 6 sentences: what the slice makes true (from its Delivers and Done when lines in `design.md`), its tests commit and its code commit (short hashes, from the table of `build-report.md`), and the part to read slowly. Where a fix round later changed the same lines, say so in one sentence and point to chapter 9. A lead of a report goes into the chapter of its file.
- `diagram`: one Mermaid diagram where the chapter holds a flow of three or more steps. Chapters 2, 4, 5 and 7 need one. Use `flowchart LR` and a handful of boxes. Chapter 1 may show the tree of entries.
- For each file, a `summary` of one or two short sentences: what this part changed in this file. For a file with a small change, one clause.
- `notes`: in each of chapters 1 to 7 and 9, two to four notes on the lines that matter most to understand the slice. A note says why the lines are there: a decision of the design, a risk, or an assumption of a writer from `build-report.md`. At most one note on a test file in a chapter, on the most telling test. Chapter 8 and chapter 10 may hold one or two notes.

A note needs line numbers of the patch, on the new side, inside one hunk. Get them with the tool:

```text
python3 <home>/.i2c/research/idea-to-code/phases-review/ship-tryout/find_lines.py S2/skills/ledger/ledger.py "def mark_second_look"
python3 <home>/.i2c/research/idea-to-code/phases-review/ship-tryout/find_lines.py S2/skills/ledger/ledger.py x --hunks
```

Chapter 8: say what a reader of the documents now finds, and what the docs pass put back. No reader has read the documents for this review: write no remark of a reader.

Chapter 10: what changed in the plan after the plan gate, grouped by the reason (the eleventh slice, the owner's answers, the two fix rounds, the reports).

## Rules for every text

- Short sentences, 25 words at most, one idea each. Plain words.
- Code names in backticks, two in a sentence at most.
- No verdict words ("elegant", "robust", "simply", "importantly").
- No em dash, no en dash, no double hyphen as a dash. No emoji. No at-sign.
- The levels are always written `Product design`, `Architecture design`, `Program design`: never the first word alone.
- Describe a decision in words. Never write an id of the ledger (a `q` and a number).
- State only what you found in the files above. When you cannot check a thing, leave it out and name it in your report.
- `**Bold**` at most once in an overview. A callout line (`> [!WARNING]`) only for the one part that carries most of the risk.

## Check your work

Run this until it prints `ALL OK`:

```text
python3 <home>/.i2c/research/idea-to-code/phases-review/ship-tryout/check_guide.py
```

It reads `T/out/guide.json`. It checks the ten chapters, that each file stands once and in the chapter of its prefix, that each note sits in one hunk, and the text rules.

The shell of this worktree refuses some chained commands. Run one plain command at a time. When you need a script, write it into `T/out/` and run it with one command.

## What you hand back

- The file `T/out/guide.json`.
- A report of at most 200 words: the counts that the check printed, each thing that you could not verify, and each place where this form made the writing hard or the result odd. This is a try-out: such a place is a finding that we want.

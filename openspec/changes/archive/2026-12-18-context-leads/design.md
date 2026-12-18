## Context

The context system keeps every record of a run in an append-only log outside the repo. Changes 1 to 4 build the core, the record command, the Inbox reader, the extractor, the hooks, the proposer and the batch. This change adds the last parts that read the log: the lead type and its list, the search, and the outputs.

The type file of `lead`, the print of leads and the card form follow The record types of the first release, The prints and The outputs in `docs/design/context-system.md`. The search follows the measurement of `../context-core/evidence/06-proto-similarity-search/README.md`: keywords alone put an earlier occurrence in the top five for 9 of 17 groups with a precision of about 0.19, and a rerank by a small model lifts the precision to about 0.6. Three groups that shared no words were missed by every method, so a match is a suggestion and never a rule.

Risks:

- A list in `docs/` that changes with every verify run makes noisy diffs, and `docs/` may be the wrong home for a working list. The print is deterministic, so a run with no new lead changes nothing.
- The search finds about half of the repeats. Nothing may depend on a match, and no scenario of this change does.

## Goals / Non-goals

**Goals:**

- Keep each lead until the owner settles it, and list it where the owner reads.
- Send a lead to the tracker only when the owner chooses.
- Show an earlier record that may say the same thing, in the batch and in the net.
- Turn a confirmed output into a draft in `captures/`.

**Non-goals:**

- Delivering a rule at the moment it applies.
- A sweep of all summaries for repeats.
- Moving skills to the new commands (change 6).

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The record command | Its command line on a scratch run folder: each record type, the refusals with exit 1 and 2, the output an agent reads | A lead with a missing field, a status with a state the lead does not have, the exit codes | The wording of an error message beyond its cause | none |
| The search | Its command line on a fixture corpus with known repeat groups, with the stub model for the rerank | Ranking, stemming, the fields that are read, the filters, the may-repeat output, the fallback | Real recall, which the prototype measured: about half of the repeats | The model command, replaced by a stub |
| The prints | Their command line on fixture logs, compared with expected files: decisions, leads, resume summary, phase-end batch cards; each print checked for no home path and no message text beyond the owner quotes it is meant to show | The content and order of the leads list, the lead cards, the May repeat line of a batch card, the privacy mark | Layout taste | none |
| The outputs | The command line that applies the owner's answers of a phase-end batch to confirmed records and writes the drafts of rule, check, decision record or glossary term into the run folder | Which confirm becomes which draft, the Target line, once per confirm, the issue text and its refusals | The quality of the drafted text | `gh`, which no test reaches: the issue print calls nothing |
| The proposer and the transcript net | Their command line with a stub model command named by an environment variable | That a candidate that the search picks is dropped and any other becomes a proposal | The quality of the model, which is an evaluation run by hand | The model command, replaced by a stub |
| The Inbox reader | Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed | That an answered lead card becomes a `status` on its lead | Releases of Plannotator newer than the fixtures | Plannotator's files, as fixture copies |

## Interface sheet

Settled at Program design.

### The record command

```text
context-record add lead   --run <run folder> --text <text> --file <path[:line]> --found-by <text>
                          [--why-left <text>] [--phase <phase>] [--by <by>] [--source <kind>:<ref>]
context-record add status --run <run folder> --about <lead id> --state planned|fixed|sent|kept|dropped
                          [--why <text>] [--ref <text>]
```

- `lead`: its required body fields are `text`, `file` and `found_by`; `why_left` is optional. Its states for a status are `planned` (to be fixed in a later change), `fixed`, `sent` (sent to the tracker as an issue), `kept` (accepted as it is, no fix) and `dropped`. A lead names no record in `about`.
- A lead is open until a status names it. A status of a later run names the lead by its bare id. No status means open. `fixed` is written by the run that fixes the lead, naming it.
- Exit 0: the record is written. Exit 1: a required field is missing, or the state is not one of the lead's; the log is unchanged. Exit 2: an unknown option, or no run folder.

It hides the line format, the id form and the type check.

### The search

```text
context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank] [<text>]
```

- `<text>`: the text to match; from standard input when left out.
- `--all`: every run of the project, not only this run.
- `--limit`: default 5.
- `--rerank`: one model call picks the matches among the top 20 keyword hits.
- Output: one line per hit, best first: `<id> <run> <type> <score> <summary or first words>`. With `--rerank`, only the model's picks, marked `may repeat`.
- Exit 0: done, with or without hits; a rerank whose model is off falls back to keywords and says so in one line. Exit 2: no run folder, or an unknown option.

It hides the index, the stemming, the ranking and the rerank prompt. It writes nothing.

### The prints

```text
context-print leads --run <run folder> [--all] [--cards] [--out <file>]
context-print batch --run <run folder> [--phase <phase>] [--chat]
```

- `leads`: a Markdown table with the columns Run, Phase, File, Status and Lead, open leads first, then the others in the order of their records. With `--all`, every run of the project. With `--cards`, one card per open lead in place of the table, in the form of the `idea-to-code:inbox` skill: the first line holds the lead text and its file, and the choices are fix it later, send as an issue, keep as it is, and drop.
- `--out`: write the print to the file in place of standard output.
- `batch`: a card of a waiting proposal holds a `May repeat` line when the search, run at print time over the project, finds an earlier record, and none otherwise. The proposer leaves the field `may_repeat` of a proposal empty in this release.
- `resume`: also lists the open leads of the run, each with its file.
- Exit 0: done; `--cards` prints nothing when no lead is open. Exit 1: the print would hold a home path; nothing is written. Exit 2: no run folder; a folder of `--out` that does not exist.

It hides the replay, the layout of each print and the first line of each card.

### The outputs

```text
context-output draft --run <run folder>
context-output issue --run <run folder> --lead <id>
```

- `draft`: writes one file per confirm with an output and no draft, into `<run folder>/captures/`, named after the summary in kebab case; the first line is its `Target:` line, as the domain-modeling skill writes a capture: the repo guide (`AGENTS.md`, else `CLAUDE.md`) for a rule or a check, the file of `repo.glossary` (else `GLOSSARY.md`) for a glossary term, and `ADR folder` for a decision record. It appends a `status` `drafted` on the confirm, with the path in `ref`. It prints each path.
- `issue`: prints a title line, a blank line and the body, for `gh issue create`. It creates nothing. It prints a lead that is open, `planned` or `kept`, and a `sent` lead whose status holds no issue in `ref` yet.
- Exit 0: done. Exit 1: the lead is `fixed` or `dropped`, or `sent` with an issue in `ref`; a draft or an issue text would hold a home path. Exit 2: no run folder; no such id.

It hides the draft templates and the map from a confirm to an output.

### The proposer and the transcript net

- `context-propose transcript` asks the search, with the types `decision` and `question` of the run and the rerank, whether a candidate is already recorded. A candidate that the rerank picks is dropped; each other candidate becomes a `proposal`. The net always has a model, so the rerank pick is the match, with no keyword threshold.

It hides how the net builds the query from a candidate.

### The Inbox reader

The command line of `context-inbox read` does not change. It now matches an answered card by its first line against the lead cards of the leads of the run too, and writes a `status` by `owner` on the lead, with the note as `why`, one to one: "fix it later" gives `planned`, "send as an issue" gives `sent`, "keep as it is" gives `kept`, "drop" gives `dropped`. A lead card is matched, so it is never the fault of a card that matches nothing.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The commands `context-search` and `context-output`, and the `leads` print, with the states of a lead and the choice on each lead card: in `docs/reference/verify.md`, for a reader who ends a verify run.
- The file `docs/leads.md` that Verify prints and commits: in `docs/reference/verify.md`.

### Changed

- `skills/context/REFERENCE.md`, kind reference, reader the agent and the owner: add the part of this change, from the code, in the form of the parts of changes 1 to 4: the type file of `lead`, `context-print leads`, `context-search` (`find`, `--rerank`), `context-output` (`draft`, `issue`), the lead card match of `context-inbox read`, the open leads of the resume print, the `May repeat` line of a batch card and the search in the net's lookup; and move each of them out of its list "Not built yet".

### Retired

none

### Removed

none

## Slices

### S1: A lead from record to issue text

Delivers: A lead is added; A lead from record to issue text.
Seam: The record command; The search; The prints; The outputs
May affect: none
Depends on: none
Done when: A lead added with `context-record` is listed by `context-print leads`, found by `context-search find` and turned into issue text by `context-output issue`.
Evidence: none

### S2: The state of a lead and the order of the list

Delivers: A lead with no file is refused; A status with a state a lead does not have; A lead with no status; A status sets the state; The newest status wins; Open leads come first; Each row shows its run, phase, file and status; A run with no lead.
Seam: The record command; The prints
May affect: none
Depends on: S1
Done when: The list shows each lead with its newest status, open leads first, and the record command refuses a lead with no file and a state that a lead does not have.
Evidence: none

### S3: The list over every run, and in a file

Delivers: One run by default; Every run of the project; A status from a later run; The list goes to a file; A folder that does not exist; Leads print with no run folder.
Seam: The prints
May affect: none
Depends on: S2
Done when: `context-print leads --all --out` writes the list of every run of the project to a file, and the exit codes 2 hold for a missing folder.
Evidence: none

### S4: Lead cards and the home path check

Delivers: One card per open lead; A card names the lead and its file; No open lead; A home path in a lead; The resume print lists the open leads.
Seam: The prints
May affect: none
Depends on: S2
Done when: `context-print leads --cards` prints one card per open lead, and a print that would hold a home path exits 1 and writes nothing.
Evidence: none

### S5: Keyword search

Delivers: A repeat in other words is found; Words with a shared stem match; The best hit is first; The text comes from standard input; No hit; A word of the quote that the summary dropped; A field that the type file marks; A field that the type file does not mark; This run only; Every run; The default limit; A given limit; A type filter; Search with no run folder; An unknown option.
Seam: The search
May affect: none
Depends on: S1
Done when: `context-search find` ranks the records of one run or of every run by keywords, with the limit and the type filter, and exits 2 on a wrong call.
Evidence: ../context-core/evidence/06-proto-similarity-search/README.md: the method, its precision and its limits

### S6: The rerank

Delivers: The model picks among the hits; The model picks none; The model gets the text on standard input; The model is off; The model command fails; The log is unchanged.
Seam: The search
May affect: none
Depends on: S5
Done when: `context-search find --rerank` prints only the picks of the stub model marked `may repeat`, falls back to keywords with one line when the model is off, and writes nothing.
Evidence: ../context-core/evidence/06-proto-similarity-search/README.md: one call over the top 20 lifts the precision from about 0.19 to about 0.6

### S7: The search in the batch card and the net

Delivers: A proposal that repeats an earlier record; A proposal with no earlier record; A proposal does not repeat itself; A choice that is recorded in other words; A choice that is not recorded.
Seam: The prints; The search; The proposer and the transcript net
May affect: none
Depends on: S6
Done when: A batch card shows a `May repeat` line for a proposal that repeats an earlier record of the project, and the net drops a candidate that the search picks.
Evidence: ../context-core/evidence/06-proto-similarity-search/README.md: a match is a suggestion for the owner and enforces nothing

### S8: Drafts of confirmed outputs

Delivers: A rule draft; A check draft; A decision record draft; A glossary term draft; The first line; The file name; The name exists.
Seam: The outputs
May affect: none
Depends on: S1
Done when: `context-output draft` writes one file in `captures/` for each confirm that names an output, with a `Target:` line first and a name taken from the summary.
Evidence: ../context-core/evidence/08-proto-rule-delivery/README.md: why the drafts stop in `captures/` and nothing is delivered at the moment a rule applies

### S9: A draft once, and no draft for the rest

Delivers: The confirm is marked; A second run writes nothing; Keep as it is; Dropped; No confirm; A home path in a quote.
Seam: The outputs
May affect: none
Depends on: S8
Done when: A confirm gets one draft and a status `drafted`, a confirm with no output gets none, and a draft that would hold a home path exits 1 and writes nothing.
Evidence: none

### S10: The issue text and its refusals

Delivers: The issue text; A planned or kept lead is printed; A lead the owner chose to send is printed; Nothing is created; A lead that was fixed; A home path in the lead; No such id; Issue with no run folder.
Seam: The outputs
May affect: none
Depends on: S1
Done when: `context-output issue` prints the text for an open, planned or kept lead and for a lead the owner chose to send, creates nothing, and refuses a lead that is fixed, dropped or sent with an issue, a home path and a missing id with the exit codes of the sheet.
Evidence: none

### S11: The owner's choice on a lead card becomes a status

Delivers: Each choice of a lead card gives its state; A send card lets the issue be printed; A lead card is no fault.
Seam: The Inbox reader
May affect: none
Depends on: S4
Done when: `context-inbox read` on a fixture thread with answered lead cards writes one `status` per card on its lead, with the state that the pick gives one to one, and no fault.
Evidence: ../context-core/evidence/10-plannotator-research/README.md: the question record and how a sent answer holds the pick and the note (outside tool)

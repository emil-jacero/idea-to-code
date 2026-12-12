## Why

Verify finds things that the run does not act on, and today they die in a report. The owner wants each such lead kept, listed in the repo, and sent to the tracker as an issue only when the owner chooses. The owner also gives the same rule or correction twice, in other words, and nothing shows the second time that the first one exists. Last, an answer that the owner confirms in a batch as a rule, a check, a decision record or a glossary term has no draft, so it is lost until someone writes it.

This is change 5 of 6 of the context system. It rests on changes 1 to 4, which are not archived yet, and it adds only requirements on its own capabilities.

## What Changes

- The type file of `lead`, with its states, so that `context-record` writes leads and statuses on them.
- `context-print leads`: the list of leads of one run or of every run of the project, open leads first, written to `docs/leads.md` with `--out`; and one card per open lead for the Verify end report with `--cards`.
- `context-search find`: keyword search over the records of a run or of the project, with an optional rerank by the model command. It shows "may repeat" and enforces nothing.
- `context-output draft`: a draft of a rule, check, decision record or glossary term for each confirm that names an output, written into `captures/` of the run folder.
- `context-output issue`: the text of a tracker issue for a lead, printed only when the owner chose to send it.
- The search plugged into two places: the "May repeat" line of a batch card, and the transcript net's lookup of choices that are already recorded.
- The Inbox reader maps an answered lead card to a `status` on its lead, and `context-print resume` lists the open leads.

Out of scope:

- Delivering a rule at the moment it applies. The prototype could not show that delivery beats a rule in the guide, and found agents editing through the shell, past an edit hook.
- A sweep of every summary for repeats, which cost four times as much for three more groups.
- Moving any skill to the new commands, and the converter. Change 6 does that.

## User stories

- As an owner, I want each finding that a run did not act on kept in a list, so that no lead is lost between runs.
- As an owner, I want to choose per lead to fix it later, send it as an issue, keep it as it is or drop it, so that the tracker gets only what I want there.
- As an owner, I want a card to say when I gave the same rule before, so that I do not record it twice.
- As an owner, I want a confirmed rule, check, decision record or glossary term drafted for me, so that the write stage can take it into the repo.
- As an agent, I want to search earlier records before I ask, so that I do not ask what was settled.

## Capabilities

### New Capabilities
- `context-leads`: the lead record, its states, the list of leads and the lead cards.
- `context-search`: keyword search with a rerank, and its two uses in the batch card and the transcript net.
- `context-output`: drafts of confirmed outputs and the text of a tracker issue.

### Modified Capabilities

None. Requirements of earlier changes of the stack are not touched.

## Impact

- New files in `skills/context/`: `context-search.py`, `context-output.py`, the type file `lead` under `context_core/types/`, and the `leads` print in `context-print.py` (the file of change 1).
- A small hook in `context-print batch` (change 4) and in `context-propose transcript` (change 4) to call the search; the lead card match in `context-inbox.py` (change 2); the open leads in `context-print resume` (change 1).
- Tests under `maintainer/` and fixtures under `maintainer/fixtures/context/`.
- No new library, no change to `i2c.yaml`, no migration.

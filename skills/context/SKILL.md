---
name: context
description: Record the questions, decisions, answers, wants and events of a run in its log, and convert the old ledger of a run at work. Use whenever a step command or a skill asks, decides, answers, starts or ends a step, or when a run at work still holds an old ledger.
---

# The context log

The log of a run, `log.jsonl` in its run folder, holds what the run asked, decided, heard and did. Every command below takes `--run <run folder>`, the full path that the `Run folder:` line of the run rules prints, and runs as `python3 <plugin root>/skills/context/<command>.py`. The form of each record, field and command is in [REFERENCE.md](REFERENCE.md).

## The rules

Each rule names the command that follows it.

- A question goes into the log before it is shown: `context-send ask --run <run folder> --file <JSON file>` writes each question of the file, then sends the round, or prints the lettered text of `context-print cards --chat` when Plannotator is off. Use `context-record add question` only for a question that no round sends.
- Every choice between options that a later session or a reviewer could need is a decision, written when it is made, in every phase: `context-record add decision`, with its reason and, for a choice of the agent, its doubt.
- Each answer that the owner types in the chat is recorded with `context-record answer`, by the owner, with the why and the quote in the owner's words.
- A want, a like or a correction that the owner says plainly is recorded at once with `context-record add want`, `like` or `correction`, by the owner, with the quote. The proposer is the net for what the agent misses, never the first way.
- In Verify, each debt entry that a pass put in the debt log (a lead: a smell or a suggestion that cites no written rule; or a finding that the owner kept) gets one note in the log, once, after the explained file of the pass is shown: `context-record add lead` with `--text`, `--file`, `--read-at` (the commit at which the line of the file was read), `--found-by` and `--debt`, the id of its debt entry. A lead takes no status, and a finding that a fix round fixes gets no note.
- A step starts with `context-print resume` and a `context-record add event` of the kind started; it ends with a `context-record add event` of the kind ended, or of the kind stopped with the note of what it waits for.
- The start of a stage is a `context-send stage "<stage name>"`, which writes the `stage` record of the run and, at a stage that has an opener, sends it to the thread. A stage record is no event, so the step still starts and ends with its events.
- The first Inbox send of a run links its thread: `context-record add event --kind thread`, with the thread id and name.
- Before acting on an Inbox reply, run `context-inbox read`. With the hooks on it has already run, and it finds nothing new.

## A run at work with an old ledger

`context-convert --run <run folder>` turns the old ledger and run file of the run into its log. Run it once for a run at work. When the ledger stands in the change folder, name it with `--ledger <ledger file>`. `--dry-run` prints the count for each record type and writes nothing. It refuses a run that already holds a log, and it leaves the old files as they are. Leave the ledger of an archived change alone: it stays a frozen record.

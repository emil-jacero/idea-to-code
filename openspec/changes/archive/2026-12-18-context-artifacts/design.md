## Context

The context system records, in one log per run, the place of every artifact that a message or a session names, and never its content. Change 1 builds the core and the record command, and change 2 builds the Inbox reader and the type file of `artifact`, with attachments as the first artifacts. This change adds the extractor that finds the other mentions in a text, with no model. The design is `docs/design/context-system.md`, section "The artifact extractor"; its prototype read 907 Inbox records and 5 transcripts, and settled the false-hit rules below.

This change rests on changes 1 and 2, which are not archived yet. It adds a command and one call from the Inbox reader, and changes no requirement of theirs.

Risks:

- Paths reach about 90% precision. The loss is bare file names that match many files, which the record marks `ambiguous` instead of dropping.
- The commit and bare-name rules need the repo at the time of the scan. A scan in a folder that is not the repo finds fewer commits and names.
- A third of the paths and two fifths of the attachments that messages named were gone when the prototype read them, so the stamp is taken at the scan and never later.
- A thread named by its title, "the PR above" or "the last commit" is not found. A bare `#45` with no `PR` word is skipped on purpose.

## Goals / Non-goals

**Goals:**

- Record each mention of a URL, path, commit, pull request, issue, claude.ai artifact link, Inbox message id and session id by its place, with the stamp of its state at the time of the mention.
- Keep the false hits out by the rules of the prototype, and mark what may be an example instead of dropping it.
- Run with no model and no network in tests: a scratch git repo and a stub `gh`.
- Let the Inbox reader hand each new message body over, so the owner's messages and the agents' messages reach the log.

**Non-goals:**

- The hooks that run `scan` on a prompt and `transcript` at the end of a phase (the capture hooks change).
- Attachments, which the Inbox reader writes.
- The content of any artifact, the text around a mention, and a fetch of any URL.
- A mention that only a model can find.

## Decisions

The decisions of the six changes of the context system are in `openspec/changes/context-core/decisions.md`; the design is `docs/design/context-system.md`.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The artifact extractor | Its command line on fixture Inbox lines, a fixture transcript and a scratch git repo; a stub `gh` named by `CONTEXT_GH` stands in for GitHub, and the real `gh` is reached by no test | Each kind, the normalization, the existence stamp, and the state stamp with a failing, slow or missing `gh` | Forms that are not in the fixtures; what the real `gh` prints on a new release or without a network | git, in a scratch repo; the file system; GitHub, through `gh`, as a stub |
| The Inbox reader | Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed | A format change and a wrong record | Releases of Plannotator newer than the fixtures | Plannotator's files |

## Interface sheet

Settled at Program design.

### The artifact extractor

```text
context-artifacts scan --run <run folder> --source <kind>:<ref> --author owner|agent|tool
                       [--repo <folder>] [--no-stamp]
context-artifacts transcript --run <run folder> [--session <id>] [--since <time>] [--repo <folder>]
context-artifacts stamp --run <run folder>
```

- Run as `python3 <plugin root>/skills/context/context-artifacts.py`, like every command of the system.
- `scan`: the text on standard input.
- `--no-stamp`: run no `gh`, and record each pull request or issue with the `state` `pending`. The `prompt` hook and the Inbox reader pass it, since they run in a waiting hook.
- `stamp`: for each pull request or issue of the run whose newest record holds `pending`, one `gh` call and one later `artifact` record of the same place that names the pending one in `about`, with the state or `unknown`. The `async` hook and the `stop` hook run it.
- `transcript`: the transcript file of the session and those of its sub-agents, found by the session id in Claude Code's project folder under the home folder; `--session` defaults to `CLAUDE_CODE_SESSION_ID`; `--since` defaults to the time of the phase's newest `started` event. The author of each record comes from the line: `owner` for a user line of the session's own file, `agent` for an assistant line and for a user line of a sub-agent's file, `tool` for a tool result, `session` for a `pr-link` line. A harness line writes nothing: a user line marked `isMeta` or `isCompactSummary`, one whose `origin` kind is not `human` (a task notification, another session's message, a message a plugin relays: the Inbox reader records those from Plannotator's own log), and a text that starts with `<task-notification>`. The transcript is looked for under the `projects` folder of `CLAUDE_CONFIG_DIR`, else of `<home>/.claude`. It reads the log once for each run, not once for each line. The source of each record is `transcript:<session id>#<line>`, or `transcript:<session id>/<sub-agent id>#<line>` for a sub-agent's line. It stamps at once.
- `--repo`: the checkout in which commits and bare file names are resolved; default the current folder's checkout.
- Environment: `CONTEXT_GH`, the `gh` command, split into words and run with no shell; default `gh`. A stub in tests. It runs `pr view <N> --repo <owner/repo> --json state` and, when that fails, `issue view` with the same arguments, with a time limit of 5 seconds per call. Past the limit, or with no working `gh`, the `state` is `unknown`. `CONTEXT_NOW` sets the clock, as everywhere.
- The repo: `owner/repo` comes from the `origin` remote of the checkout. With no GitHub remote, a known commit and a `PR #N` are still recorded, with no `repo` key and no stamp: the commit as its full hash, the reference as `#N`.
- The record: one `artifact` record for each location and source, written through the core. Its body holds `kind`, `location` (as written), `normalized`, the `author`, and the fields that apply: `subkind`, `in_fence`, `maybe_example`, `ambiguous`, `candidates` (the list of tracked paths), `repo_assumed`, `repo`, `exists`, `mtime`, `is_dir` and `state`. It holds no text of the message.
- Normal forms: a path drops its anchor (a `#` and what follows), and a JSON escape of a line break or a tab ends a word; a pull request or issue is `owner/repo#N`; a commit is the repo as `owner/repo`, an at sign and the 40-character hash; a path is relative to the repo, or `<home>/...` under the home folder and outside the repo; a claude.ai link has no query; an Inbox message id is `inbox:<id>` and a session id is `session:<id>`.
- Output: one line per record written, `<id> artifact <kind> <normalized>`. A text with no new mention prints nothing.
- Exit 0: done. It never refuses a text. Exit 2: no run folder; no repo at `--repo`; a `--source` that is not `<kind>:<ref>` with a source kind of the core, checked before the text is read; no transcript for the session; a `--since` that is not a time.

It hides the matchers, the false-hit rules, the normalization and the stamps.

### The Inbox reader

The command line of `context-inbox read` does not change. For each new message of a linked thread it now calls `scan --no-stamp` with the subject and the body as the text, the source `inbox:<message id>`, and the author `owner` when the author of the message is a person and `agent` otherwise. It hides this call, as it hides the rest of its work.

- A scan that exits other than 0 writes one `status` `fault` with part `inbox`, the message id in `ref` and the exit in `why`, once for each message (source `inbox:<message id>`); it does not change the reader's exit; the record lines the failed scan printed are printed still.
- With `--budget`, a scan starts only while the budget is not spent, and a scan that has started runs to its end. The messages not handed over are kept as `unscanned` (a list of message ids) in `inbox-cursor.json`, and the next read hands them over first, from their newest line in the run folder's `inbox/<thread id>.jsonl`. A kept id whose line is gone from that folder leaves the list with one `status` `fault` with part `inbox` and the id in `ref`, once for each message, also over a read that stopped before it wrote its cursor; the read still exits 0.
- Its output lines are the reader's own `<id> <type> <kind>` and the extractor's `<id> artifact <kind> <normalized>`.

## Libraries

Settled at Program design.

none. The standard library only; `git` and `gh` are commands outside the repo, run as subprocesses.

## Docs

Settled at Slices and tests.

### New

- `skills/context/REFERENCE.md`, kind reference, reader the agent and the owner: every record type and its fields, every command with its flags, output and exits, and the functions of the core library, for the changes built so far (added in fix round 1; each later change adds its own part in its docs pass).

### Changed

none

### Retired

none

### Removed

none

## Slices

### S1: A path in a message
Delivers: A tracked path in a message; A text with no mention; No run folder; No repo
Seam: The artifact extractor
May affect: none
Depends on: none
Done when: `scan` on a text that names a tracked file of a scratch repo writes one `artifact` record of kind `path` with its stamps and prints its line, and exits 2 for a missing run folder or repo.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (the record form, the normal forms and the stamps at capture)

### S2: Commits
Delivers: A short hash of a known commit; A hex word that is no commit; A commit link of GitHub; A commit with no GitHub remote
Seam: The artifact extractor
May affect: none
Depends on: S1
Done when: a short hash of a commit of the scratch repo is recorded as the repo, an at sign and the full hash, and a hex word that no commit has writes no record.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (the `cat-file` rule is the strongest rule)

### S3: URLs and claude.ai links
Delivers: A plain URL; A path inside a URL is not a path; A claude.ai artifact link; An example URL
Seam: The artifact extractor
May affect: none
Depends on: S1
Done when: a text with a URL, a claude.ai link with a query and a localhost URL gives three records of the right kinds and no record of kind `path` for a path inside a URL.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (rules 8 and 9: mask URLs, flag examples)

### S4: Pull requests and issues
Delivers: A reference with a repo; A PR word with no repo; A bare number is skipped; A GitHub pull request link; An example reference; A PR word with no GitHub remote
Seam: The artifact extractor
May affect: none
Depends on: S3
Done when: `acme/tools#42`, `PR #7` and a pull request link each give one record of kind `pr_or_issue` in the form `owner/repo#N`, and `see #45` gives none.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (one kind for both, resolved at read time)

### S5: The state of a pull request or issue
Delivers: The stub reports a state; The stub fails; No gh command; A gh call past its time limit; A scan with no stamp; The stamp of a pending mention; A second stamp writes nothing
Seam: The artifact extractor
May affect: none
Depends on: S4
Done when: with `CONTEXT_GH` naming a stub that prints a state, the record holds that state; with a failing, missing or slow command it holds `unknown` and the exit is 0; and `scan --no-stamp` writes `pending` that a later `stamp` settles with one record.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (outside tool: `gh pr view` gives the state with network and auth; `gh issue view` resolves a number that is a merged pull request)

### S6: Path rules and normalization
Delivers: A placeholder, a glob and a date; A glob stem; A slice prefix; An absolute fragment; An absolute path inside the repo; A path under the home folder; A path that is gone; A folder
Seam: The artifact extractor
May affect: none
Depends on: S1
Done when: the placeholder, glob, date, stem and fragment texts write no record, and an absolute path inside the repo, a path under the home folder, an absent path and a folder are recorded in their normal forms with their stamps.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (false-hit rules 2 to 6, and the stamp at capture)

### S7: Bare file names
Delivers: One tracked file; Several tracked files; No tracked file
Seam: The artifact extractor
May affect: none
Depends on: S6
Done when: a bare name of one tracked file is recorded with its path, a name of three tracked files is recorded `ambiguous` with three candidates, and a name no file has writes no record.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (rule 7: the bare-name rule lifts recall to about 95%)

### S8: Fences, repeats and ids
Delivers: A mention in a fence; A location named twice; A second scan of the same text; An Inbox message id; A session id
Seam: The artifact extractor
May affect: none
Depends on: S6
Done when: a fenced mention is marked `in_fence` and an inline one is not, a location named twice or scanned twice gives one record, and a `msg_` id and a UUID are recorded as kind `other`.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (rule 10: inline code is no sign of an example; one record for each location)

### S9: The transcript
Delivers: User, assistant and tool lines; Paths in tool output; A pr-link line; Lines before the start time; A sub-agent's transcript; No transcript for the session
Seam: The artifact extractor
May affect: none
Depends on: S2; S3; S4; S6
Done when: `transcript` on the fixture transcript records the mentions of each line with the author of the line, records only commits, pull requests, issues and artifact links from a tool result, and exits 2 for a session with no transcript.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (rule 11: tool output counts only for four kinds; the `pr-link` record)

### S10: The Inbox reader hands over each message
Delivers: A message of the owner; A message of an agent; A message read again
Seam: The Inbox reader; The artifact extractor
May affect: none
Depends on: S2; S6
Done when: `context-inbox read` on fixture Inbox lines writes the artifact records of a person's message and of an agent's message with the right authors, and a second read from the start writes none.
Evidence: ../context-core/evidence/04-plannotator-log/README.md (the message record holds its body and its author kind); ../context-core/evidence/09-proto-artifact-mentions/README.md (run the extractor on each new Inbox message)

### S11: No private content
Delivers: No text around the mention; A home path in a mention; Shell characters in a text
Seam: The artifact extractor
May affect: none
Depends on: S6
Done when: after a scan of a message with made-up private words, a home path and shell characters, no line of the log holds the words or the home folder and no file made by the shell characters exists.
Evidence: ../context-core/evidence/09-proto-artifact-mentions/README.md (records hold locations only, no message text)

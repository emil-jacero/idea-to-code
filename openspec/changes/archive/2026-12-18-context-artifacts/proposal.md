## Why

The owner wants the system to know where every artifact that a message or a session names is, and where it was named, without keeping any content. A path, a commit or a pull request is often gone or changed a week later, so its place and its state must be written down at the time of the mention. Today only attachments reach the log, and only from the Inbox reader. This change adds the extractor that finds the other mentions, with no model.

## What Changes

- A new command, `context-artifacts`, with three subcommands.
  - `scan` reads a text on standard input and writes one `artifact` record for each location that the text names: URLs, paths, commits, pull requests and issues, claude.ai artifact links, and Inbox message and session ids.
  - `transcript` reads the transcript files of a session and of its sub-agents and does the same for each line, by the kind of the line.
  - `stamp` stamps the state of each pull request or issue that a waiting hook recorded as `pending`.
- It normalizes each location: `owner/repo#N` for a pull request or issue, the repo, an at sign and the full hash for a commit, a path relative to the repo, a claude.ai link without its query.
- It applies the false-hit rules of the prototype, so that hex words, placeholders, globs, dates and bare names that match many files are not recorded as artifacts.
- It stamps what is known at the time of the mention, and no content: whether a path exists, its time of change and whether it is a folder; the state of a pull request or issue, from the command named by `CONTEXT_GH`, with a time limit of 5 seconds per call. In a waiting hook it runs no `gh`: the mention is `pending` until `stamp` runs from the `async` hook or at `stop`.
- A commit or `PR #N` in a checkout with no GitHub remote is still recorded, with no `repo` key and no stamp.
- The Inbox reader hands each new message body to `scan --no-stamp`, with the message as the source and its author as the author.
- Tests under `maintainer/` on a scratch git repo, fixture Inbox lines, a fixture transcript and a stub `gh`.

Out of scope:

- The hooks that call `scan` on the owner's prompt, and the phase-end call of `transcript` (the capture hooks change calls them).
- Attachments: the Inbox reader writes them from Plannotator's structured fields.
- A thread named by its title, "the PR above" or "the last commit": no model is used.
- A bare `#45` with no `PR` word: skipped on purpose.
- Any content of an artifact, and any text around a mention.

## Capabilities

### New Capabilities

- `context-artifacts`: the artifact extractor: what it finds in a text or a transcript, how it normalizes and stamps each mention, and how the Inbox reader hands it each new message body.

### Modified Capabilities

None. The capabilities of the core, record command and Inbox reader changes are not archived yet, so this change adds only its own.

## Impact

- New: `skills/context/context-artifacts.py` and its tests `maintainer/test_context_artifacts.py`, with fixtures under `maintainer/fixtures/context/artifacts/`.
- New: `skills/context/REFERENCE.md`, the reference of every field, command and function of the context system built so far (asked for by the owner in fix round 1).
- Changed: the Inbox reader of change 2 calls `scan` for each new message body, writes a fault for a failed scan, and keeps its hand-over to `--budget`.
- No new library. No change to `i2c.yaml`, so no new config version.

## User stories

- As the owner, I want each path, commit, pull request and link that a message names to be recorded by its place, so that a resumed session finds where things were without reading old messages.
- As the owner, I want the state of a path or a pull request recorded when it is named, so that I can tell later whether it was already gone or still open.
- As an agent, I want false hits such as hex words and placeholders kept out, so that the list of artifacts is short and true.
- As a maintainer, I want the extractor to need no model and no network in tests, so that its tests are fast and run anywhere.

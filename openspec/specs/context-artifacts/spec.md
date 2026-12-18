# context-artifacts Specification

## Purpose

TBD - created by archiving change context-artifacts. Update Purpose after archive.

## Requirements

### Requirement: A scan records the paths a text names

`context-artifacts scan` SHALL read a text on standard input and append one `artifact` record to the log of the run for each path that the text names. A record of a path MUST hold the kind `path`, the location as written, the normalized location, the author, and the stamps `exists`, `mtime` and `is_dir` taken at the time of the scan. The command SHALL exit 0 for every text, also a text with no mention, and SHALL exit 2 for a wrong call: a missing run folder, a missing repo or a wrong source.

#### Scenario: A tracked path in a message
- **WHEN** a text names `docs/guide.md`, a file of the scratch repo, and `scan` runs with the source `inbox:msg-1` and the author `owner`
- **THEN** the log holds one `artifact` record of kind `path` with the normalized location `docs/guide.md`, `exists` true, `is_dir` false, a `mtime`, the author `owner` and the source `inbox:msg-1`, and the command prints one line `<id> artifact path docs/guide.md`

#### Scenario: A text with no mention
- **WHEN** `scan` runs on a text that names no artifact
- **THEN** it writes no record, prints nothing and exits 0

#### Scenario: No run folder
- **WHEN** `scan` runs with a `--run` folder that does not exist
- **THEN** it exits 2 and writes no record

#### Scenario: No repo
- **WHEN** `scan` runs with a `--repo` folder that holds no git repository
- **THEN** it exits 2 and writes no record

### Requirement: A wrong source is a wrong call

`scan` SHALL check its `--source` before it reads the text, and SHALL exit 2 and write no record when the source is not `<kind>:<ref>` with a source kind of the core, so that no text makes it exit 1.

#### Scenario: A wrong source
- **WHEN** `scan` runs with the source `nowhere`, or with the source `mail:msg-1`
- **THEN** it exits 2 and writes no record

### Requirement: A commit counts only when the repo knows it

The extractor SHALL record a hash as a commit only when `git cat-file` finds the commit in the repo, and SHALL normalize it to the repo as `owner/repo`, an at sign and the full 40-character hash, resolved from a short hash. A hash that the repo does not know MUST NOT be recorded. A GitHub commit link SHALL be recorded as a commit from the link, with the repo the link names.

#### Scenario: A short hash of a known commit
- **WHEN** a text names the first 9 characters of a commit of the scratch repo
- **THEN** the log holds one `artifact` record of kind `commit` whose normalized location is the slug of the repo, an at sign and the full hash, with `exists` true

#### Scenario: A hex word that is no commit
- **WHEN** a text holds the words `deadbeef1` and `facade12` and the repo knows no such commit
- **THEN** no record is written

#### Scenario: A commit link of GitHub
- **WHEN** a text holds `https://github.com/acme/other/commit/<40 hex>` for a repo other than the scratch repo
- **THEN** the log holds one `artifact` record of kind `commit` with the normalized location of repo `acme/other`, an at sign and that hash, and no record of kind `url`

### Requirement: URLs are masked and kept apart from paths

The extractor SHALL mask each URL before any other matcher runs, so that a path or a hash inside a URL is not recorded twice. A URL SHALL be recorded with the kind `url` and the normalized location with no trailing slash. A claude.ai artifact link SHALL be recorded with the kind `claude_artifact` and the normalized location without its query. A URL with `localhost`, `127.0.0.1` or `example.` in it SHALL be recorded and marked `maybe_example`.

#### Scenario: A plain URL
- **WHEN** a text holds `https://docs.acme.test/guide/`
- **THEN** the log holds one record of kind `url` with the normalized location `https://docs.acme.test/guide`

#### Scenario: A path inside a URL is not a path
- **WHEN** a text holds `https://docs.acme.test/skills/build/SKILL.md`
- **THEN** the log holds one record of kind `url` and no record of kind `path`

#### Scenario: A claude.ai artifact link
- **WHEN** a text holds `https://claude.ai/artifact/abc123?tab=files`
- **THEN** the log holds one record of kind `claude_artifact` with the normalized location `https://claude.ai/artifact/abc123`

#### Scenario: An example URL
- **WHEN** a text holds `http://localhost:8080/health`
- **THEN** the log holds one record of kind `url` marked `maybe_example`

### Requirement: Pull requests and issues share one kind

The extractor SHALL record a pull request and an issue with the kind `pr_or_issue` and the normalized location `owner/repo#N`, because both share one number space. It SHALL find `owner/repo#N`, a GitHub pull request or issue link, and `#N` after the word `PR`, `pull request`, `pull` or `issue`. A reference with no repo SHALL take the repo of the checkout and be marked `repo_assumed`. `owner/repo#123` SHALL be marked `maybe_example`. A bare `#N` MUST NOT be recorded.

#### Scenario: A reference with a repo
- **WHEN** a text holds `acme/tools#42`
- **THEN** the log holds one record of kind `pr_or_issue` with the normalized location `acme/tools#42`

#### Scenario: A PR word with no repo
- **WHEN** a text holds `PR #7` and the repo's `origin` is `https://github.com/acme/scratch.git`
- **THEN** the log holds one record of kind `pr_or_issue` with the normalized location `acme/scratch#7`, marked `repo_assumed`

#### Scenario: A bare number is skipped
- **WHEN** a text holds `see #45` and `3 of 10 done`
- **THEN** no record is written

#### Scenario: A GitHub pull request link
- **WHEN** a text holds `https://github.com/acme/tools/pull/42`
- **THEN** the log holds one record of kind `pr_or_issue` with the normalized location `acme/tools#42`, and no record of kind `url`

#### Scenario: An example reference
- **WHEN** a text holds `owner/repo#123`
- **THEN** the log holds one record of kind `pr_or_issue` marked `maybe_example`

### Requirement: A path with an anchor is no pull request

The extractor MUST NOT record an `owner/repo#N` whose owner part is a top folder of the checkout as a pull request or an issue, since it is a path with an anchor. A path SHALL be normalized without its anchor: a `#` and what follows it are removed.

#### Scenario: A path with an anchor
- **WHEN** `docs` is a top folder of the scratch repo and a text holds `docs/guide#2`
- **THEN** no record of kind `pr_or_issue` is written, and the log holds one record of kind `path` with the normalized location `docs/guide`

#### Scenario: A file path with an anchor
- **WHEN** a text holds `docs/guide.md#intro`
- **THEN** the log holds one record of kind `path` with the normalized location `docs/guide.md` and `exists` true

### Requirement: The state of a pull request or issue is stamped through gh

The extractor SHALL stamp the `state` of a pull request or issue (`open`, `closed` or `merged`) with the command named by `CONTEXT_GH`, run with no shell, and `gh` when it is unset. Each call SHALL have a time limit of 5 seconds. When the call runs past it, exits non-zero, prints no state or the command is missing, the `state` SHALL be `unknown` and the command SHALL exit 0. No test SHALL reach the real `gh`.

#### Scenario: The stub reports a state
- **WHEN** `CONTEXT_GH` names a stub that prints a merged state for `acme/tools#42` and a text holds `acme/tools#42`
- **THEN** the record of kind `pr_or_issue` holds the `state` `merged`

#### Scenario: The stub fails
- **WHEN** `CONTEXT_GH` names a stub that exits 1
- **THEN** the record is written with the `state` `unknown` and the command exits 0

#### Scenario: No gh command
- **WHEN** `CONTEXT_GH` names a command that does not exist
- **THEN** the record is written with the `state` `unknown` and the command exits 0

#### Scenario: A gh call past its time limit
- **WHEN** `CONTEXT_GH` names a stub that sleeps for 10 seconds
- **THEN** the call is stopped after 5 seconds, the record holds the `state` `unknown`, and the command exits 0

### Requirement: A scan in a waiting hook never runs gh

`scan --no-stamp`, which the prompt hook and the Inbox reader pass, SHALL run no `gh` and SHALL record each pull request or issue with the `state` `pending`. `stamp` SHALL, for each place of the run whose newest record holds `pending`, make one `gh` call under the time limit and append one later `artifact` record of that place that names the pending one in `about` and holds the state, or `unknown`.

#### Scenario: A scan with no stamp
- **WHEN** `scan --no-stamp` runs on a text that holds `acme/tools#42`, with `CONTEXT_GH` naming a stub that records its calls
- **THEN** the record holds the `state` `pending` and the stub was not called

#### Scenario: The stamp of a pending mention
- **WHEN** the log holds a pending record of `acme/tools#42` and `stamp` runs with a stub that prints a merged state
- **THEN** the log holds one later `artifact` record of `acme/tools#42` with the `state` `merged` that names the pending record, and the replayed state of the place is `merged`

#### Scenario: A second stamp writes nothing
- **WHEN** `stamp` runs again with no new pending record
- **THEN** it calls no `gh`, writes no record and exits 0

### Requirement: A commit or a reference with no GitHub remote is still recorded

When the checkout has no GitHub remote, the extractor SHALL still record a known commit and a `PR #N` reference, with no `repo` key and no stamp: a commit with the full hash as its normalized location, and a reference as `#N`, not marked `repo_assumed`, since no repo was assumed.

#### Scenario: A commit with no GitHub remote
- **WHEN** the scratch repo has no remote and a text names a short hash of one of its commits
- **THEN** the log holds a `commit` record whose normalized location is the full hash, with no `repo` key and no `state`

#### Scenario: A PR word with no GitHub remote
- **WHEN** the scratch repo has no remote and a text names `PR #7`
- **THEN** the log holds a `pr_or_issue` record whose normalized location is `#7`, with no `repo` key, no `state` and no `repo_assumed`

### Requirement: A path that is a false hit is not recorded

The extractor SHALL NOT record a path that holds a placeholder sign (`<`, `>`, `*`, `{`, `}`, `$`, `|` or `...`), a path of a date or fraction shape, a path whose last stem ends in `_` or `-`, or an absolute path whose root is not one of `/home`, `/var`, `/tmp`, `/etc`, `/usr`, `/opt`, `~` or `<home>`. A relative path SHALL be recorded only when its top folder is a top folder of the repo or it has a known extension. A diff slice prefix `S<n>/` SHALL be removed before the check.

#### Scenario: A placeholder, a glob and a date
- **WHEN** a text holds `skills/<name>/SKILL.md`, `maintainer/test_*.py`, `2026/12/12` and `a/b...c.md`
- **THEN** no record is written

#### Scenario: A glob stem
- **WHEN** a text holds `maintainer/test_`
- **THEN** no record is written

#### Scenario: A slice prefix
- **WHEN** a text holds `S2/skills/build/SKILL.md`
- **THEN** the log holds one record of kind `path` with the normalized location `skills/build/SKILL.md`

#### Scenario: An absolute fragment
- **WHEN** a text holds `/foo/bar/baz.md`
- **THEN** no record is written

### Requirement: JSON escapes and the repo root are not paths

The extractor SHALL remove the JSON escapes at the end of a word before the path checks: one or more backslashes, each alone or before a letter, as in `plan.md\` and `plan.md\\n`. A JSON escape of a line break or a tab (`\n`, `\r` or `\t`, after one or more backslashes) inside a word SHALL end the word, and the text after it SHALL be read as a word of its own. It MUST NOT record a path whose normal form is the root of the repo, `.`.

#### Scenario: JSON escapes at the end of a word
- **WHEN** a text holds `docs/guide.md` followed by a backslash and the letter `n`, and `docs/notes.md` followed by one backslash
- **THEN** the log holds the normalized locations `docs/guide.md` and `docs/notes.md`, and no location that ends in a backslash or in `n`

#### Scenario: A JSON escape inside a word
- **WHEN** a text holds `docs/guide.md` followed by a backslash, the letter `n`, a backslash, the letter `n` and the word `Next`, with no space
- **THEN** the log holds one record of kind `path` with the normalized location `docs/guide.md`

#### Scenario: A path after a JSON escape
- **WHEN** a text holds `docs/guide.md` followed by a backslash, the letter `n` and `docs/notes.md`, with no space
- **THEN** the log holds two records of kind `path`, with the normalized locations `docs/guide.md` and `docs/notes.md`

#### Scenario: The root of the repo
- **WHEN** a text names the absolute path of the root of the scratch repo
- **THEN** no record of kind `path` is written

### Requirement: Paths are normalized and stamped at capture

The extractor SHALL normalize a path to a path relative to the repo when it lies inside the repo, and to a path under `<home>/` when it lies under the home folder and outside the repo. A path that does not exist at the time of the scan MUST still be recorded, with `exists` false and no `mtime`. A folder SHALL be recorded with `is_dir` true.

#### Scenario: An absolute path inside the repo
- **WHEN** a text names the absolute path of `docs/guide.md` in the scratch repo
- **THEN** the log holds one record of kind `path` with the normalized location `docs/guide.md`

#### Scenario: A path under the home folder
- **WHEN** a text names the path `notes/plan.md` under the home folder, written with the tilde form of the home folder
- **THEN** the log holds one record of kind `path` with the normalized location `<home>/notes/plan.md`

#### Scenario: A path that is gone
- **WHEN** a text names `docs/moved.md`, which the scratch repo does not hold
- **THEN** the log holds one record of kind `path` with `exists` false and no `mtime`

#### Scenario: A folder
- **WHEN** a text names `docs/`, a folder of the scratch repo
- **THEN** the log holds one record of kind `path` with `is_dir` true

### Requirement: A bare file name counts only when the repo tracks it

The extractor SHALL record a bare file name (a name with a known extension and no folder) only when `git ls-files` lists a file of that name. With one such file, the normalized location SHALL be its path. With several, the record SHALL be marked `ambiguous` and SHALL list the paths as `candidates`.

#### Scenario: One tracked file
- **WHEN** a text names `AGENTS.md` and the scratch repo tracks one file of that name
- **THEN** the log holds one record of kind `path` with the normalized location of that file

#### Scenario: Several tracked files
- **WHEN** a text names `design.md` and the scratch repo tracks three files of that name
- **THEN** the log holds one record marked `ambiguous` with three `candidates`

#### Scenario: No tracked file
- **WHEN** a text names `gates.json` and the scratch repo tracks no such file
- **THEN** no record is written

### Requirement: Fences, repeats and ids

The extractor SHALL mark a mention inside a fenced code block `in_fence`, and MUST NOT mark one inside inline code. It SHALL write one record for each location and source. It SHALL record an Inbox message id as kind `other` with the subkind `inbox_message_ref`, and a session id as kind `other` with the subkind `session_id`.

#### Scenario: A mention in a fence
- **WHEN** a text holds `docs/guide.md` in a fenced block and `skills/build/SKILL.md` in inline code
- **THEN** the record of the first is marked `in_fence` and the record of the second is not

#### Scenario: A location named twice
- **WHEN** one message names `docs/guide.md` three times
- **THEN** the log holds one record for it

#### Scenario: A second scan of the same text
- **WHEN** `scan` runs twice on the same text with the same source
- **THEN** the second run writes no record and prints nothing

#### Scenario: An Inbox message id
- **WHEN** a text holds a `msg_` id of 26 characters
- **THEN** the log holds one record of kind `other` with the subkind `inbox_message_ref`

#### Scenario: A session id
- **WHEN** a text holds a UUID
- **THEN** the log holds one record of kind `other` with the subkind `session_id`

### Requirement: A transcript is read by the kind of its line

`context-artifacts transcript` SHALL read the transcript file of a session and those of its sub-agents, and apply the matchers to each line at or after `--since`, with the author of the line: `owner`, `agent` or `tool`. From a tool result it SHALL record only commits, pull requests, issues and claude.ai artifact links. It SHALL record a `pr-link` line with the author `session`. It SHALL exit 2 when the session has no transcript.

#### Scenario: User, assistant and tool lines
- **WHEN** the fixture transcript names a path in a user line, a path in an assistant line and a commit in a tool result
- **THEN** the log holds a path record with the author `owner`, a path record with the author `agent` and a commit record with the author `tool`, each with a source of the session and its line

#### Scenario: Paths in tool output
- **WHEN** a tool result of the fixture transcript lists `docs/guide.md` and `docs/notes.md`
- **THEN** no record of kind `path` is written for that line

#### Scenario: A pr-link line
- **WHEN** the fixture transcript holds a `pr-link` line for `acme/scratch` and number 9
- **THEN** the log holds one record of kind `pr_or_issue` with the normalized location `acme/scratch#9` and the author `session`

#### Scenario: Lines before the start time
- **WHEN** `--since` is the time of the second line and the first line names a path
- **THEN** no record is written for the first line

#### Scenario: A sub-agent's transcript
- **WHEN** the session has one sub-agent whose transcript names a commit of the scratch repo in an assistant line
- **THEN** the log holds a commit record with the author `agent` and a source of the sub-agent's file and line

#### Scenario: No transcript for the session
- **WHEN** `transcript` runs with a session id that has no transcript file
- **THEN** it exits 2 and writes no record

### Requirement: A transcript credits the owner only with the owner's own lines

`transcript` SHALL give the author `owner` only to the text of a user line of the session's own file, and the author `agent` to the text of a user line of a sub-agent's file, since the agent that started the sub-agent wrote it. It MUST NOT record a harness line: a user line marked `isMeta` or `isCompactSummary`, a user line whose `origin` holds a `kind` other than `human`, and a user text that starts with `<task-notification>`.

#### Scenario: Harness lines
- **WHEN** the fixture transcript holds, each naming a path of the scratch repo, a user line marked `isMeta`, one marked `isCompactSummary`, one whose `origin` kind is `task-notification`, one whose `origin` kind is `peer`, one whose `origin` kind is `plugin`, and a user text that starts with `<task-notification>`
- **THEN** no record is written for those lines, and a user line whose `origin` kind is `human` still gives a record with the author `owner`

#### Scenario: A sub-agent's prompt
- **WHEN** the first user line of a sub-agent's transcript names a path of the scratch repo
- **THEN** the log holds a path record with the author `agent` and a source of the sub-agent's file and line

### Requirement: The transcript is found through the folder of Claude Code

`transcript` SHALL look for the session's transcript in the `projects` folder of `CLAUDE_CONFIG_DIR` when that is set, else in that of the `.claude` folder of the home folder. It SHALL exit 2 and write no record when `--since` is not a time.

#### Scenario: The folder of Claude Code from the environment
- **WHEN** `CLAUDE_CONFIG_DIR` names a folder whose `projects` folder holds the session's transcript, and the home folder holds none
- **THEN** `transcript` reads that file and writes its records

#### Scenario: A start time that is no time
- **WHEN** `transcript` runs with `--since yesterday`
- **THEN** it exits 2 and writes no record

### Requirement: The Inbox reader hands each new message body to the extractor

`context-inbox read` SHALL hand the subject and the body of each new message of a linked thread to `context-artifacts scan --no-stamp`, with the source `inbox:<message id>` and the author `owner` for a message of a person and `agent` for any other. A message that the reader reads a second time MUST add no second record for the same location.

#### Scenario: A message of the owner
- **WHEN** the fixture Inbox lines hold a new message of a person in a linked thread whose body names `docs/guide.md`
- **THEN** after `context-inbox read` the log holds one `artifact` record of kind `path` with the author `owner` and a source that names that message

#### Scenario: A message of an agent
- **WHEN** the fixture Inbox lines hold a new message of an agent whose body names a commit of the scratch repo
- **THEN** after `context-inbox read` the log holds one `artifact` record of kind `commit` with the author `agent`

#### Scenario: A message read again
- **WHEN** the reader starts from the beginning of the fixture lines a second time
- **THEN** it writes no second `artifact` record for a location of a message it already handed over

### Requirement: A failed scan of a message is a fault

When the scan of a message fails (the extractor exits other than 0), `context-inbox read` SHALL write one `status` `fault` with part `inbox` whose `ref` is the message id, once for each message, and that failure alone SHALL NOT make the reader exit other than 0. The reader SHALL still print each record line that the failed scan printed.

#### Scenario: A scan that fails
- **WHEN** the extractor exits 1 for a new message of a linked thread
- **THEN** the log holds one `status` `fault` with part `inbox` and the message id in `ref`, the reader exits 0, and a second read from the start writes no second fault

#### Scenario: A scan that fails after it wrote a record
- **WHEN** the extractor prints one record line and then exits 1 for a new message of a linked thread
- **THEN** the reader's output holds that line and the line of the fault

### Requirement: The hand-over keeps to the budget

With `--budget`, `context-inbox read` SHALL start the scan of a message only while the budget is not spent; a scan that has started runs to its end. A message that it did not hand over SHALL be kept in `inbox-cursor.json`, and the next read SHALL hand it over first, with the subject and the body of its newest line in the run folder's `inbox/<thread id>.jsonl`.

#### Scenario: A budget spent before a scan
- **WHEN** three new messages of a linked thread wait and the budget is spent while the first scan runs
- **THEN** the reader scans only the first message and exits 0, and the next read scans the other two first, with their own sources

### Requirement: A kept message whose line is gone is a fault

When the next read finds no line in the run folder for a message that an earlier read kept, `context-inbox read` SHALL write one `status` `fault` with part `inbox` whose `ref` is the message id and drop the message from the kept list; that alone SHALL NOT make the reader exit other than 0.

#### Scenario: A kept message whose line is gone
- **WHEN** a read kept a message for the next read, and the run folder's copy of its thread no longer holds its line
- **THEN** the next read writes one `status` `fault` with part `inbox` and that message id in `ref`, scans nothing for it, keeps it no longer and exits 0

#### Scenario: A kept message whose line is gone, read again
- **WHEN** a read wrote the fault of a kept message whose line is gone, and the next read starts from the same `inbox-cursor.json`, as after a read that stopped before it wrote its cursor
- **THEN** that read writes no second fault for the message

### Requirement: Artifact records hold metadata only, never content

An `artifact` record SHALL hold the place and the metadata of a mention and never the content of the artifact, the message text or the text around the mention. A home path in any field SHALL be written as `<home>/`. The command SHALL pass message text only to its own matchers, and SHALL run no part of a text.

#### Scenario: No text around the mention
- **WHEN** `scan` runs on a message whose sentence around `docs/guide.md` holds the made-up phrase `private plan words`
- **THEN** no line of the log holds that phrase

#### Scenario: A home path in a mention
- **WHEN** a text names an absolute path under the home folder of the test
- **THEN** no line of the log holds the home folder, and the location is written under `<home>/`

#### Scenario: Shell characters in a text
- **WHEN** a text holds `$(touch marker)` and backticks around a command
- **THEN** no file `marker` exists afterwards and the command exits 0

### Requirement: The stamp keeps to a budget
`context-artifacts stamp` SHALL take `--budget <seconds>`. With it, the stamp SHALL check the time left before each `gh` call and start no call past the budget. A mention it did not reach SHALL stay pending, for the next stamp. Without `--budget`, the stamp SHALL have no limit, as before.

#### Scenario: The stamp stops at its budget
- **WHEN** `context-artifacts stamp --budget 5` runs on a run with three pending pull request mentions and a stub `gh` that takes 2 seconds per call
- **THEN** it exits 0 within 7 seconds, the mentions it reached have a later artifact record with their state, and the rest stay pending

# Artifact mentions: can a deterministic extractor find them?

Files: `extractor.py` (stdlib only, runs in 2 s), `mentions.jsonl` (every hit, locations only, no message text), `run-output.txt` (counts).

## Record form

`{kind, location, normalized_location, source, message_or_session_id, author_kind, at, in_code_block}`

- `kind`: attachment, url, path, commit, pull_request, issue, claude_artifact, other. `other` has a `subkind`: inbox_message_ref (a `msg_` id), inbox_thread_link (the Inbox's own URL), session_id (UUID), claude_session.
- `author_kind`: owner, agent, tool (transcript tool output), session (the transcript `pr-link` record).
- Extra fields that earned their place: `code_kind` (inline or fenced), `thread_id`, `ambiguous` and `candidates` (a bare file name matching several tracked files), `repo_assumed` (`PR #N` without a repo). Attachment records add `name`, `file_kind`, `size`, `sent_sha256`, all from structured fields.
- Normal forms: `owner/repo#N` for PR and issue; `owner/repo@<40-hex>` for commits (short sha resolved by `git rev-parse`); repo-relative paths; claude.ai artifact URL without query.
- PR and issue share one number space and prose rarely says which. Store one kind (`pr_or_issue`) and resolve at read time: `gh issue view` resolved a number called an issue that was a merged PR.

## Counts (907 Inbox records after last revision; 5 transcripts)

Transcripts: four by size and spread, plus one chosen because it holds the only claude.ai artifact link (biased in, so artifact frequency is unknown).

| kind | hits | unique | Inbox | transcript |
|---|---|---|---|---|
| attachment | 165 | 135 | 165 | 0 |
| path | 2727 | 361 | 2410 | 317 |
| commit | 650 | 297 | 558 | 92 |
| pull_request + issue | 173 | 30 | 116 | 57 |
| url (other than GitHub/Inbox) | 17 | 15 | 16 | 1 |
| claude_artifact | 2 | 1 | 0 | 2 |
| other (message refs, sessions, Inbox links) | 211 | 65 | 187 | 24 |

Inbox hits by author: owner 190, agent 3262. Agents write nearly every location; the Inbox records what agents say, not what the owner points at. Of 135 unique attachments, 79 still exist on disk (the rest were scratchpad files since cleaned).

## Precision

Random sample of 60 non-attachment hits from the final run, judged by hand.

- 54 correct, 6 not usable: all bare file names (`README.md`, `design.md`, `decisions.md`, `gates.json`) that match many tracked files or name a file type in a rule. Commits, PR/issue and URLs: 0 false. Precision about 90% strict, about 100% once ambiguous bare names are flagged and set aside.
- A first sample on the earlier rules found 2 false hits: the glob stem `maintainer/test_` and the placeholder `owner/repo#123`. Rules 2, 5 and 9 handle them.
- Of 110 unique paths absent on disk, most were real: moved, archived, planned or partial references (`build/SKILL.md` for `skills/build/SKILL.md`). About 6 were fragments (a `S2/` slice prefix, a path cut at a space, a tail after a placeholder); rules 4 and 6 fix them.
- 4 of 60 were directories. True mentions; the record needs `is_dir` at resolve time.
- 241 of 345 unambiguous unique paths exist now (70%). The rest are real mentions of absent files: record "mentioned, absent now", not an error.

## Recall

10 random Inbox messages over 250 characters, read in full.

- First version (paths with a slash only): 21 of 27 artifacts, 78%. Misses were bare file names (`i2c.yaml`, `AGENTS.md`, `CLAUDE.md`, `ledger.py`) plus a thread id and a session UUID.
- After rules 7 and 8, and the two other kinds: all found. Recall about 95%; with 10 messages the interval is 85 to 100%.
- Not findable without a model: a thread named by its title, "the PR above", "the last commit", "the ledger skill". I saw a few in the 10 messages.
- Deliberately skipped: a bare `#45` with no `PR` word, because headings and counts look the same.

## False-hit rules, by effect

1. A sha counts only if `git cat-file -e <sha>^{commit}` finds it. This is the strongest rule; without it, hex words and ids swamp the commits. It needs the repo.
2. Reject paths with `<`, `>`, `*`, `{`, `}`, `$`, `|` or `...`.
3. Reject date and fraction shapes and `and/or`; a path needs a known top directory, a known extension, or an absolute root.
4. An absolute path starts with `/home`, `/var`, `/tmp`, `/etc`, `/usr`, `/opt`, `~` or `<home>`; other shapes are fragments.
5. Reject stems ending in `_` or `-`.
6. Strip a diff slice prefix `S<n>/`.
7. A bare file name counts only if `git ls-files` has a file of that name; with several, flag `ambiguous`.
8. Mask URLs before the other matchers run.
9. Flag, do not drop, `owner/repo#123`, `localhost` and `example.` as `maybe_example`.
10. Fenced code is a weak example flag. Inline backticks are not: 2311 of 2727 paths and nearly all shas sit in backticks, and they are real. Agents here backtick everything.
11. Tool output in a transcript counts only for commit, PR, issue and artifact; paths there are file listings.

## Metadata found without reading content (read-only samples)

- Commit: `git cat-file -e` for existence; `git show -s --format='%H %cI %an'` for full sha, commit date, author. 3 of 3 worked; an unknown sha fails cleanly. Needs the same clone.
- PR or issue: `gh pr view N --json state,mergedAt,mergeCommit,createdAt,author,url` gave state, merge time and merge sha for 3 of 3. Needs network and auth.
- Path: `stat` gives exists, size, mtime, is_dir. Attachments already carry `sent_sha256`, `size`, `sent_mtime`, so "changed since sending" is answerable by re-hashing, with no content stored.
- Claude artifact: the claude-artifacts `get_artifact` tool returns title, version and read mode without the body (from its description; not called). The link gives the id.
- URL: nothing without a fetch.
- Session and message refs: the transcript file is named by the uuid; the Inbox log gives thread and author.

## Verdict: holds with limits

Commits, PRs, issues, URLs, claude.ai links and attachments are found deterministically at about 100% precision. Paths reach about 90% precision (the loss is ambiguous bare names) and about 95% recall after the bare-name rule. Limits:

1. The commit and bare-name rules need the repo at extraction time. Resolve at capture and store the normalized form.
2. Claude artifact links are rare here (1 unique link in 5 transcripts); commits, paths and attachments dominate.
3. Volume: 2727 path hits for 361 unique paths. Key by `(kind, normalized_location)` with a list of mentions, or the ledger is mostly repeats.
4. 30% of paths and 41% of attachments are gone already. Capture must stamp existence and mtime when the mention is made.

## Recommendations

- Run the extractor in capture, not as a model step: on each new Inbox message and at session end over the transcript.
- Record `exists_at_capture`, `mtime_at_capture` and, for PRs, `state_at_capture`, each optional.
- Add inbox_message_ref and session_id to the owner's list: they give the thread graph at no cost, and are the largest class outside it.
- Keep ambiguity as data (`ambiguous`, `candidates`, `repo_assumed`) and resolve at read time.
- Use fenced-only as the example flag; never filter on inline code.

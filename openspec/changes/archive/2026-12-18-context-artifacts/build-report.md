# Build report: context-artifacts

Base: main

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

The commit rule of the run: title only, 71 characters or fewer, always with a scope.

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A path in a message | `95906d8` test(context): cover a path in a message and a missing run or repo | `30ee8f0` feat(context): scan a message for paths and record them as artifacts |
| S2: Commits | `eadb2d0` test(context): cover commits by hash, by GitHub link and with no remote | `333f787` feat(context): record known commits by full hash and GitHub link |
| S3: URLs and claude.ai links | `6b52196` test(context): cover urls, claude.ai links, example urls and masking | `b753de6` feat(context): record urls and claude.ai links, masked from paths |
| S4: Pull requests and issues | `5136a13` test(context): cover pr and issue references, pr words and pull links | `888da7f` feat(context): record pull requests and issues by reference and link |
| S5: The state of a pull request or issue | `3865b95` test(context): cover pr and issue states, gh failures and pending stamps | `0a414fb` feat(context): stamp the state of pull requests and issues through gh |
| S6: Path rules and normalization | `2d39dbb` test(context): cover path false hits, slice prefixes and normal forms | `9ce69d4` feat(context): drop path false hits and normalize repo and home paths |
| S7: Bare file names | `4a1f0cc` test(context): cover bare names of one, several and no tracked files | `4fb6e29` feat(context): record bare file names through the tracked files |
| S8: Fences, repeats and ids | `67f39c8` test(context): cover fences, one record per location, msg and uuid ids | `a8e3170` feat(context): mark fenced mentions, keep one record each, record ids |
| S9: The transcript | `39f306b` test(context): cover transcript lines, tool output, pr-link, sub-agents | `e672878` feat(context): read the session transcript by the kind of each line |
| S10: The Inbox reader hands over each message | `353c998` test(context): cover the inbox reader handing messages to the extractor | `27971e6` feat(context): hand each new inbox message to the artifact scan |
| S11: No private content (tests only) | `d3924f5` test(context): cover no message text, home paths and shell characters | `9e779c5` chore(context): close the no private content slice, a test-only slice (tasks.md only) |

The order of the build was S1 to S11. The plan has 11 slices, and the build added no fix slice. All 23 of 23 tasks are done. S11 has one test task and one review task, and no code step.

The plan commits are `c7f180d` docs(context): plan the artifact extractor of the context system and `cda3812` docs(context): record the plan gate of the artifact extractor. They were rebased with `git rebase --onto` onto `f994e67`. The plan fix is `08c8a72` docs(context): split the no-remote scenario between S2 and S4.

Docs commit: `42ad2b1` docs(context): describe the built artifact extractor in the design. It changes `docs/design/context-system.md` alone: the status paragraph, a row of the Inbox reader table, the hand-over line of the Inbox reader's interface, and the normal forms of Inbox message ids and session ids.

Suite after the docs commit:
2638 tests OK, 8 skipped (exit 0). The check command passed: 19 checks, 0 failed.

The change is stacked on change 2. Its branch sits on `f994e67` chore(context): record the result gate of the Inbox reader, the last commit of context-inbox. Origin/main is ahead (the workspace change and later merges). The build did not merge or rebase onto it. The rebase waits for the reconcile pass after the Ship release.

Before the first slice, `claims check` listed claim c9. Its source is a branch and path (`origin/docs/capture-system:docs/design/capture-system.md`), which the check cannot diff. The session looked it up by hand: the last change of that file is 2026-12-06, before the `read_at` of the claim. The mark stayed true, so `claim update` ran, and the first tests commit (`95906d8`) carries the ledger `openspec/changes/context-core/questions.yaml` and its `.sha256`. The baseline suite before the first writer was 2501 tests OK, 8 skipped.

## How the session ran the build

Each slice went through these steps:

- the test writer (Opus, size large);
- the red check and the tests commit (Opus);
- the code writer (Sonnet, size medium);
- the close, which ran in the workflow for S1 and S2 (Sonnet), and in the session itself from S3 on.

From S3 on, the workflow ran one slice up to the code writer. The session ran the close: the test lock, then the full suite in the background with a log in the session's scratch folder, then the box ticks with a helper script, the tree check and the code commit. The docs writer was Sonnet. The fix for the S6 suite failure was a fresh Sonnet code writer started by the session. The review of task 11.2 was a read-only Sonnet reviewer.

The session ran the build as 12 workflow runs.

- Run 1 ran S1 whole and the S2 test writer. It stopped when the S2 test writer handed back a design flaw (see Stops).
- Run 2 resumed at S2 after the plan fix: the test writer, the red check, the tests commit `eadb2d0` and the code writer. It stopped when the close step failed twice (see Stops).
- Runs 3 and 4 ran S3 and S4 up to the code writer.
- Runs 5 and 6 ran the S5 test writer and red check, then the S5 code writer.
- Runs 7 to 11 ran one slice each, up to the code writer: S6, S7, S8, S9 and S10.
- Run 12 ran the S11 test writer. It stopped at the red check (see Stops).

The session committed `333f787`, `9ce69d4` (after a fresh code writer), the S11 tests `d3924f5` and the closing commit `9e779c5` itself, besides the closes of S3 to S10.

## Assumptions of the writers

Each line gives the assumption, then the question that it answered. Where the writer gave no question, the question is phrased here.

### S1

- Test writer: A path record is checked by the body fields `kind`, `location`, `normalized`, `author`, `exists`, `is_dir` and `mtime`, and by `source` equal to `inbox:msg-1`. The envelope `by` and `phase` are not checked (which fields does a path record hold?).
- Test writer: `mtime` must be a non-empty string, with no format or value checked (what form does `mtime` take?).
- Test writer: Exactly one `artifact` record, and records of other types are ignored (must the log hold only the one record?).
- Test writer: Each test passes `--repo` and runs with the scratch repo as its working folder, so in the No repo test only the bad `--repo` can cause exit 2 (how does a test reach the command?).
- Test writer: The No repo test skips when the temporary folder is inside a git work tree. It did not skip in this run (what if the scratch folder is itself in a work tree?).
- Test writer: With a missing run folder the test checks that the command does not create the folder. For no record it checks that the log is missing or empty (what do "no run folder" and "writes no record" mean on disk?).
- Test writer: Every test names a stub `gh` that only exits 1 through CONTEXT_GH. The fixture stub of task 5.1 was not added (where does the stub gh live in S1?).
- Test writer: The helper `make_repo(path, home, files, origin=None)` makes one commit, sets HOME to a scratch home, and removes XDG_CONFIG_HOME and every GIT_ variable, so the owner's git config is never read (what does the scratch repo helper hold?).
- Code writer: A path in S1 is a word with a slash, no leading slash or tilde, not ending in a slash, that ends in a known extension or starts with a top folder of `git ls-files`. Absolute paths, home paths, bare names, placeholders and globs are left to S6 and S7 (what counts as a path before S6?).
- Code writer: Records are written with `by` tool, and `--author` accepts owner, agent and tool. An absent path gets `exists` false, `is_dir` false and no `mtime`. A path is recorded once per scan by its location as written, with a leading `./` dropped (how are authors, stamps and repeats handled?).

### S2

- Test writer: The S2 tests are new classes in `maintainer/test_context_artifacts.py`, reusing `ScanBase`, `make_repo` and `clean_env` (which test file, since task 2.1 names none?).
- Test writer: The commit tests use a scratch repo with the origin `https://github.com/acme/scratch.git`, so the slug is `acme/scratch`. The test takes the older of two commits, so code that checks only HEAD fails (where does the slug come from?).
- Test writer: `repo` holds the slug for a short hash and the linked slug for a link. `location` is the short hash as written (what do `repo` and `location` hold?).
- Test writer: `exists` is not asserted for a commit link of another repo, since the spec gives no value (what does `exists` hold for a hash the local repo cannot check?).
- Test writer: `repo` null and `state` absent each accept the field absent or JSON null (is a null field absent or null?).
- Test writer: An origin that is not on GitHub counts as no GitHub remote (what counts as no GitHub remote?).
- Test writer: Before it runs, the hex-word test checks with `git cat-file` that the scratch repo knows neither hex word, and skips if it does.
- Code writer: With `repo` null the key is left out, since the type file says `repo` is a string. The tests accept absent or null (how is `repo` null written?).
- Code writer: A commit link gets no `exists` stamp, since a link to another repo cannot be checked locally. It is recorded as written, with `repo` from the link (what do the stamps hold for a commit link?).
- Code writer: A hex word of 7 to 40 lowercase characters, not part of a longer word or path, counts. A word after a slash, dot, hash sign, at sign or hyphen is skipped (which hex words count?).
- Code writer: One record per distinct location in a scan (how are repeats handled?).
- Code writer: Task 2.1 was done by `eadb2d0`; the writer ticked nothing, and the session decided the tick.

### S3

- Test writer: The S3 tests go in `maintainer/test_context_artifacts.py`, with inline made-up texts and no fixture file (which test file, since task 3.1 names none?).
- Test writer: A claude.ai artifact link is one record of kind `claude_artifact`, and no `url` record, since each URL is masked once (is a claude.ai link one record or two?).
- Test writer: The `location` of a URL is the URL as written, with its trailing slash or its query. The normal form drops the trailing slash, and the query of a claude.ai link, and nothing else (what do `location` and the normal form hold?).
- Test writer: A plain URL carries no `maybe_example`. It is marked when `localhost`, `127.0.0.1` or `example.` is in it. A URL that holds a known short hash gives a `url` record and no `commit` record (what do the two requirement lines with no scenario need?).
- Test writer: Masking a URL does not hide the same path written alone in the same text, which still gives one path record. The path-in-URL test bites because the scratch repo tracks `skills/build/SKILL.md` (how does the path-inside-a-URL test bite?).
- Test writer: The S2 test of a commit link with no `url` record already passed and now also guards S3. It is not counted as a new test of this slice.
- Code writer: A claude.ai link is a `claude_artifact` only when its path starts with `/artifact/`. Any other claude.ai URL is a plain `url` (which claude.ai links count?).
- Code writer: A GitHub commit link is matched before the URL matcher, so it stays a `commit` record (how do the S2 commit-link scenarios fit with URL masking?).
- Code writer: A URL ends before whitespace, angle brackets, quotes, backticks or a closing square bracket. A trailing period, comma, semicolon, colon, exclamation mark, question mark, closing parenthesis or closing brace is stripped (where does a URL end in prose?).
- Code writer: The `maybe_example` mark is a substring check on the whole URL (how is the mark decided?).
- Code writer: Records are written in this order: commits, URLs and claude.ai links, then paths.

### S4

- Test writer: The S4 tests are appended to `maintainer/test_context_artifacts.py` under a base class `PrBase`, which builds a scratch repo with a GitHub origin, or no remote when ORIGIN is None (where do the tests go?).
- Test writer: The S4 scans stamp, with the stub `gh` that exits 1. No test asserts a `state`, except that it is absent when there is no GitHub remote (do the S4 scans stamp?).
- Test writer: A record with a repo, such as `acme/tools#42` or a pull link, has `repo` set to the repo it names. A PR word takes the checkout's slug (which repo do the fields name?).
- Test writer: `repo_assumed` and `maybe_example` are absent or false on `acme/tools#42`. `maybe_example` is asserted only for the literal `owner/repo#123` (where do the marks apply?).
- Test writer: The `location` of `acme/tools#42` is itself, and of a pull link the link as written. For `PR #7` no `location` is asserted (what is the `location` of a reference?).
- Test writer: The Done when pull link uses #51, so it does not share a location with `acme/tools#42` and the dedupe rule of S8 is not touched (how does the Done when text avoid the S8 rule?).
- Test writer: The words pull request, pull and issue are tested in lowercase only, as the spec writes them (which words before #N count?).
- Test writer: An issue link counts, from the requirement text, though no scenario covers it.
- Test writer: With no GitHub remote, a recording stub named by CONTEXT_GH must not be called, beside the check that `state` is absent (how is "no stamp" tested?).
- Code writer: A word-form reference with no GitHub remote also gets `repo_assumed` true, since the word names no repo (does `repo_assumed` apply when there is no repo to assume?).
- Code writer: The words before #N are matched with any case and optional whitespace, such as `PR#7` and `pull request #12` (how strict is the word match?).
- Code writer: A repo-form reference whose repo part ends in a known file extension, such as `a.md#5`, is no reference (how to tell owner/repo#N from path#N?).
- Code writer: Repeats inside one scan are dropped by location text, and no `state` is written in S4.

### S5

- Test writer: The stub prints the state in upper case, as `gh --json state` does, and the record holds it in lower case, since `artifact.yaml` allows only pending, open, closed, merged and unknown (what does the stub print?).
- Test writer: A test passes a mode to the stub through extra words in CONTEXT_GH: the stub, its calls file, its mode and its target (how does a test pass a mode?).
- Test writer: A timed-out `pr view` may or may not be followed by an `issue view`. The slow test accepts both: state unknown, exit 0, at least 4.5 s and less than 12 s (does a timeout fall through to `issue view`?).
- Test writer: `stamp` prints one line `<id> artifact pr_or_issue acme/tools#42` for the record it writes (does `stamp` print anything?).
- Test writer: The replayed state of a place is read through `context_core.replay` from the map `artifact_states` (how is the replayed state read?).
- Test writer: A gh that prints `{}` and one that prints text that is not JSON both give `unknown` (does "prints no state" cover more than one case?).
- Test writer: `stamp` makes exactly one call for a pending place that `pr view` answers, and `issue view` runs only when `pr view` fails. It makes no call for a reference whose newest record is not pending (how many calls does `stamp` make?).
- Code writer: A timeout stops the lookup. A timed-out `pr view` gives `unknown` with no second call, so a scan waits at most 5 seconds per mention (does a timeout fall through to `issue view`?).
- Code writer: Only mentions with a repo get a state. `#N` with no GitHub remote carries no state and never calls gh (which mentions get a state?).
- Code writer: The newest record of a place in `stamp` is the last `pr_or_issue` record in log order with the same `normalized` value. The later record is a copy of the pending body with the new state, the pending record's source, and `about` naming the pending id (what does the later record hold?).
- Code writer: A gh state outside open, closed and merged gives `unknown`.

### S6

- Test writer: The tests need no stub. The S6 scratch repo tracks `docs/guide.md`, `README.md`, `skills/build/SKILL.md`, `maintainer/test_record.py` and `2026/notes.md`, so each false hit would otherwise pass the S1 top-folder rule. Only the scratch HOME holds `notes/plan.md` (which scratch repo do the tests use?).
- Test writer: A path is one whole word, and a word with a placeholder sign is dropped whole. Each sign is tested as `docs/guide` plus the sign and `...md`, since cutting at the sign would leave the real path `docs/guide` (is a path cut at a placeholder sign?).
- Test writer: The date rule is tested on its own, with `2026/12/12` in a repo that has a top folder 2026 (is the date rule tested apart from the top-folder rule?).
- Test writer: The stem tests use only words with no extension. A trailing hyphen counts as part of the path (what is a stem, and is a trailing hyphen punctuation?).
- Test writer: The absolute-fragment scenario pairs the fragment with the absolute path of a repo file and expects only that one record, and the scratch repo also tracks `foo/bar/baz.md` (how is the scenario made red?).
- Test writer: The tests of absolute paths skip when the temporary folder lies under a root the spec does not allow. Here it did not skip.
- Test writer: The location of an absolute or tilde path is the text as written, and only the normal form changes. A folder and a home path carry an `mtime` when they exist.
- Test writer: The S1 test of an absent path passes before the code and is kept as a guard (see Guard and early tests). The red test of the scenario uses the absent path in the absolute and tilde forms.
- Code writer: An absolute path under an allowed root is recorded whatever its extension, when it has at least two segments (does an absolute path need a known extension?).
- Code writer: A word is split at space, quote, backtick, bracket, comma, semicolon and equals sign. A line suffix and trailing punctuation are stripped, and paired bold marks are stripped. A word with a placeholder sign is dropped whole, so `docs/guide{1,2}.md` writes nothing (how is a word cleaned?).
- Code writer: A folder word needs a top folder of the repo, or an allowed absolute or home root. The normal form has no trailing slash (what counts as a folder?).
- Code writer: A relative path that normalizes outside the repo is classed like an absolute one. It becomes `<home>/..` under the home folder, otherwise the cleaned absolute path. Symlinks are resolved with realpath (what happens to a path that leaves the repo?).
- Code writer: A word with a tilde and a user name, and any other word that starts with an angle bracket (but not `<home>/`), is not recorded.

### S7

- Test writer: An ambiguous record has kind `path`, since the requirement calls it a bare file name (what kind does an ambiguous record have?).
- Test writer: The one tracked `AGENTS.md` lies in a sub folder (`kit/AGENTS.md`), so its normalized location differs from the name as written (where does the one tracked file lie?).
- Test writer: A tracked path counts only when its base name equals the name exactly. The repo also tracks `docs/redesign.md`, which must not be a candidate for `design.md` (what counts as a file of that name?).
- Test writer: An untracked `gates.json` lies in the work tree, so a walk of the folder fails the No tracked file tests (is the rule "only when git ls-files lists" proven?).
- Test writer: A single tracked name gets `exists` true, `is_dir` false and an `mtime`, and is not marked `ambiguous` (does a single tracked name get stamps?).
- Test writer: `candidates` is checked as a list of repo-relative paths in any order (in what form is `candidates` checked?).
- Test writer: The green No tracked file test is marked a guard, and a second, red test covers the same scenario with `gates.json` beside `AGENTS.md`.
- Code writer: The `normalized` of an ambiguous record is the name as written, so the printed line has one token (what is `normalized` for an ambiguous record?).
- Code writer: An ambiguous record carries no stamps, since no single file is known (does it carry `exists`, `is_dir` and `mtime`?).
- Code writer: A bare name is a word with no slash and an extension in KNOWN_EXTENSIONS, after the same cleaning as for paths, that matches the base name of a tracked file exactly. A repeated bare name gives one record in one scan (which words count?).

### S8

- Test writer: The S8 tests are classes in `maintainer/test_context_artifacts.py`, with an S8 paragraph in its docstring (where do the S8 tests go?).
- Test writer: "One record for each location and source" reads location as the normal form. So `docs/guide.md`, `docs/guide.md:12` and the bare `guide.md` give one record, and so do `acme/tools#42` and its pull link. The tests assert only the count and the normal form, not which written form the record keeps. The spec does not say (what does "location" mean in "one record for each location and source"?).
- Test writer: The scenario test names the path in three written forms, since naming it three times in the same words already gives one record from S1's matcher and would pass before any S8 code.
- Test writer: A `msg_` id is `msg_` followed by 26 characters, the ULID form of real Inbox ids. The made-up id is `msg_01HXTESTSCANREF00000000000`, with the normal form `inbox:msg_...` (what is a msg_ id of 26 characters?).
- Test writer: A session id is a lower case UUID, 8-4-4-4-12, with the normal form `session:<uuid>`. A UUID inside a URL is masked first (what is a session id?).
- Test writer: A fenced block opens with a line of three backticks, with or without a language word, and closes at the next such line. The mark applies to every kind of mention (what counts as a fence?).
- Test writer: The check against the log includes the source: a second scan with another source writes its own records, and one with the same source writes none and prints nothing.
- Code writer: A location named both inside and outside a fence is not marked `in_fence`, since the prose mention shows it is real (what mark does a location named in both places get?).
- Code writer: The dedupe key is kind and normalized form per source against the log's artifact records, so a pr stamp record of the same place also counts as existing.
- Code writer: A fence opens with three or more backticks or tildes and closes with the same sign at least as long. An unclosed fence runs to the end of the text (which fences count?).
- Code writer: The UUID and msg_ matchers run after URL masking and before the path matchers. A msg_ id is `msg_` plus exactly 26 alphanumerics, not adjacent to word characters or hyphens.

### S9

- Test writer: The transcript is at `<home>/.claude/projects/<project>/<session id>.jsonl`. The project folder name is the repo path with each character that is not an ASCII letter or digit replaced by a hyphen (where is the transcript file?).
- Test writer: A sub-agent's file is at `<project>/<session id>/subagents/agent-<agent id>.jsonl`. The sub-agent id in the source `transcript:<session id>/<sub-agent id>#<line>` is the agent id without the `agent-` prefix (where is a sub-agent's file, and what is its id?).
- Test writer: `#<line>` is the line number in its own file, counted from 1. The `pr-link` line counts as a line like any other.
- Test writer: A `pr-link` line holds `type`, `sessionId`, `prNumber`, `prUrl`, `prRepository` and `timestamp`, from the archived wider-research-rule layout output (what does a `pr-link` line look like?).
- Test writer: A tool result is a `user` line whose message content is a list of `tool_result` blocks, with content either a string or a list of text blocks. Both forms are in the fixture (how are tool results shaped?).
- Test writer: `--since` takes the core clock form `YYYY-MM-DDTHH:MM:SSZ`. The lines carry the millisecond form, so the code must compare times, and a line at exactly `--since` counts (what form does `--since` take?).
- Test writer: No test rests on the defaults of `--session` and `--since`, since neither is in Delivers.
- Test writer: The Done-when test checks the full set of kind, normalized form, author and source across the fixture: 8 records. The JSON envelope of a line, the `.meta.json` file and a decoy session in another project folder add no record (what does the Done-when test check?).
- Test writer: The fixture writes the two short hashes of the scratch repo's commits as `{{FIRST}}` and `{{SECOND}}`, filled in at copy time.
- Test writer: CLAUDE_CONFIG_DIR is removed from the test environment and HOME is a scratch folder, so no test reaches the owner's real transcripts. The stub `gh` exits 1, so no test reaches the network.
- Code writer: The matcher reads the text of user lines, the text blocks of assistant lines, and the content of `tool_result` blocks. Thinking and the input of `tool_use` calls are not read, since they hold commands (which parts of a line does the matcher read?).
- Code writer: The transcript is found at `<CLAUDE_CONFIG_DIR or the .claude folder under HOME>/projects/*/<session>.jsonl`, with the project folder of `--repo` tried first. The `.meta.json` files are ignored.
- Code writer: The default of `--since` is the `at` of the newest `started` event, and no limit when there is none. A line with no readable time is kept (what is the default for `--since`?).
- Code writer: The session id with no `--session` is CLAUDE_CODE_SESSION_ID. When that is empty too, the call exits 2 as having no transcript. A bad `--since` exits 2 with a message.
- Code writer: A record from a line with several blocks has one source for the whole line. The dedupe is per kind, normalized form and source.
- Code writer: A `pr-link` record has `location` from `prUrl` (or `repo#N` when the line has no URL), `normalized` as `repo#N`, author `session`, and its state stamped at once. A line with a malformed repo or number writes nothing.

### S10

- Test writer: The S10 tests go in `maintainer/test_context_artifacts.py`, with a base class that copies the setup of the Inbox reader tests and imports nothing from `test_context_inbox.py` (which test file?).
- Test writer: A handed-over record carries exactly `inbox:<message id>` as source, with no seq suffix, as the interface sheet gives it (what exact source does a record carry?).
- Test writer: The reader runs a second time from the start by removing `inbox-cursor.json` between two reads. A later snapshot at seq 23 on a later read is a second test (how does a test make the reader read a message a second time?).
- Test writer: A message of a thread the run never linked is not handed over, and the owner test asserts that no record's source names the unlinked message.
- Test writer: The agent test checks the commit's normal form, the repo slug, an at sign and the full hash, from the S2 requirement.
- Test writer: Only artifact records that are not attachments are counted, since the reader writes attachments itself.
- Test writer: A scan of the subject and body of all 82 message lines of `maintainer/fixtures/context/inbox` with `scan --no-stamp` in an empty scratch repo gives no mention, so the hand-over adds no record to the tests of change 2. This was a check of the fixtures, not an expected value.
- Code writer: The scan runs in the reader's working folder checkout, with no `--repo`. A scan that exits non-zero is skipped silently and does not change the reader's exit code (what does the reader do when scan fails?).
- Code writer: The dedupe of repeated messages relies on the extractor's one record per location and source, so the reader adds no key of its own. A message with neither subject nor body text is not handed over.

### S11

- Test writer: The 11 tests are in `maintainer/test_context_artifacts.py`. All pass at the start, since S1 to S8 and the core deliver every property (see Stops).
- Test writer: Each test has a break-check record, a mutation on a scratch copy that turns it red on an assertion on its scenario: text copied into `location`, the home rewrite removed, the text run through a shell, and two print mutations (can a test of this slice be red?).
- Test writer: The test of the absolute home path has its own mutation, printing the location as written, since the home rewrite alone does not turn it red (the printed line uses the normal form, which S6 already writes as `<home>/`).
- Test writer: Task 11.2 is a review task, and no test at the command line can show that message text reaches only the matchers. The tests check the effects: no text in any line of the log or the printed line, no home folder, no shell side effect.

## Bugs fixed and leads

### Bugs fixed

- S2: the code writer's docstring at two places named the code span `commit`, which check 7 of the tree check reads as a bare skill name. The first close ran the suite with 28 failures, all tests that run the tree check on the repo. The two spots were reworded, with no change of logic.
- S6: the first S6 code wrote the literal tilde followed by a slash in three lines, which checks 9 and a of the tree check refuse as a leak of a local path (29 failures in the first close). A constant built from two parts, `TILDE_SLASH`, replaced them with no change of behaviour.
- S6: the older code stripped a trailing hyphen and split words at placeholder signs, so `docs/guide*.md` and `docs/guide-` both gave `docs/guide`. Both now write no record.

### Leads

- The claims check cannot read a claim source of the form branch and path (claim c9). The session looked it up by hand, as in changes 1 and 2.
- S1: the spec does not say what `mtime` is, the file's time of change or the time of the scan, or its format. The tests check a non-empty string.
- S2: the spec does not say whether `repo` null is an absent field or JSON null, what counts as a GitHub remote (an Enterprise host, for instance), or what `exists` holds for a commit the local repo does not know. The code leaves `repo` out and writes no `exists`.
- S3: the spec does not say what happens to punctuation after a URL, which stamps a `url` or `claude_artifact` record holds, or whether a claude.ai link with a trailing slash or outside `/artifact/` is a `claude_artifact`. The code strips trailing punctuation and reads only `/artifact/` as an artifact link.
- S4: the spec does not give the `location` of `PR #7`, the case of the PR words, whether `repo_assumed` is set with no remote, what a reference with a repo gets when there is no GitHub remote, or whether only the literal `owner/repo#123` is an example. The tests assert none of them.
- S5: the spec does not give the `source`, `by` and `author` of the later record that `stamp` writes, or whether it copies `location` and `repo`. It does not say whether a timed-out `pr view` falls through to `issue view`, or whether exit 2 applies to `stamp`. The code gives the later record the pending record's source and stops at the first timeout.
- S6: the spec does not say what a fraction shape is, whether the `<home>/` root is exempt from the placeholder sign check, what the normal form of a folder is, whether the `location` of a slice-prefixed path keeps the prefix, or what the last stem is for a word with an extension. The tests leave them out or accept both forms.
- S7: the spec gives no normalized location or stamps for an ambiguous record, no `candidates` for a single tracked file, and no rule for case or for a tracked name with an unknown extension. The code writes the name as written, no stamps, and no case folding.
- S8: the spec does not say whether "one record for each location and source" means the written form or the normal form. The test writer read the normal form, so `docs/guide.md`, `docs/guide.md:12` and a bare `guide.md` give one record. If the written form is meant, two tests change: the location named three times in three forms, and the pull request named by reference and by link. The spec also does not say which written form the one record keeps.
- S8: the spec does not define fences beyond the backtick case, does not say whether a record named inside and outside a fence is marked `in_fence`, and does not say whether a `msg_` id is 26 characters after the prefix or in all. The Inbox reader fixtures of change 2 use ids of other lengths (24 characters after the prefix), so under this matcher they are not recorded as ids when S10 scans message bodies. An upper case UUID, a UUID in a path and an id inside the Inbox's own URL are not covered.
- S9: the spec does not say who the author of a sub-agent's first user line is, whether `tool_use` inputs count as text, whether the workflow sub-agents under `subagents/workflows/` count, what `--since` does for a line with no timestamp, or whether `transcript` has the exit 2 of `scan`. The code reads no `tool_use` input and keeps a line with no time.
- S10: a failed scan of a handed-over message is skipped with no notice. The spec does not say what should happen. A fault status could be written if it is wanted.
- S10: the spec does not say whether the reader prints the lines of the handed-over records, whether `scan` gets `--repo`, what a message subject does, or what an author kind other than person and agent does. No test covers them.
- S11: no command-line test can show that message text reaches only the matchers. Task 11.2 holds that claim, and it was reviewed by reading (see Stops).
- Docs: the usage line in the docstring of `skills/context/context-artifacts.py` leaves out `--no-stamp`. The docs writer left it, since it changed only the design.

## Disputed tests

No test was disputed in this build.

## Guard and early tests

A guard test passes before the code, and it keeps an old behaviour. Names are read as sentences.

- S1: none.
- S2: a hex word that is no commit writes no record. It passes by nature, since nothing records a commit yet, and its red partner is "hex words beside a known commit add no record".
- S3: none.
- S4: a bare number and a count write no record.
- S5: none.
- S6: a path that is gone is recorded with `exists` false and no `mtime`.
- S7: a bare name that no tracked file has writes no record.
- S8: none.
- S9: none.
- S10: none.
- S11: none, as guards. All 11 tests passed at the start, since S1 to S8 and the core already deliver the slice. Each has a break-check record and was ruled by the session (see Stops).

## Failed checks

No test lock failed, and no check command failed before a commit.

- S2, close, round 1: the full suite ran 2518 tests with 28 failures and 8 skipped. Each failure ran the tree check on the real repo, which failed check 7 on `skills/context/context-artifacts.py` (see Bugs fixed). Nothing was committed. A code writer reworded the two spots.
- S2, close, round 2: the close agent returned before the full suite had ended. The test lock had passed, and nothing was committed. The session closed S2 itself: the suite ran 2518 tests OK and the session committed `333f787`.
- S5, red check, round 1: the tests commit `3865b95` has a title of 72 characters, one over the run's limit, because the commit ran in the same call as the count. The flow does not amend. The repeat test writer changed nothing and handed the case back, and the run stopped. The session went on to the code writer, and the owner was asked (see Answers). The build script now makes the count a call of its own.
- S6, close, round 1: the full suite ran 2588 tests with 29 failures and 8 skipped (exit 1). Each failure ran the tree check on the real repo and failed on a literal tilde followed by a slash in `skills/context/context-artifacts.py` at three lines (see Bugs fixed). Nothing was committed. A fresh code writer replaced them, and the repeat close ran 2588 tests OK and committed `9ce69d4`. The rules of the build script now warn each writer.
- S11, red check, rounds 1 and 2: no test could be red (see Stops).
- The suite after each close: S1 2506, S2 2518, S3 2530, S4 2551, S5 2570, S6 2588, S7 2597, S8 2612, S9 2622, S10 2627, S11 2638, all OK with 8 skipped. The baseline before S1 was 2501. The full suite was not run for `9e779c5` itself, since it holds `tasks.md` alone; the S11 close ran it with the S11 tests in it.

## Stops

- Stop 1 (workflow run 1): the S2 test writer handed back a design flaw. The scenario "No GitHub remote" covered a commit and a PR word, but the PR matcher comes in S4, and S2 depends only on S1. The session asked the owner (ledger q97), and the owner chose to split the scenario: "A commit with no GitHub remote" in S2 and "A PR word with no GitHub remote" in S4, with the requirement text unchanged. The plan fix `08c8a72` was shown as one Inbox approval and the owner approved it. The build resumed at S2 with a `started` event noting "resume at S2 after the plan fix 08c8a72".
- Stop 2 (workflow run 2): the close step of S2 failed twice (see Failed checks). The first close ended with 28 failures from check 7, and the second returned before the full suite (about 20 minutes, slower with other sessions' tests on the machine) had ended. The session closed S2 itself and committed `333f787`. From then on the workflow stopped after the code writer.
- Stop 3 (workflow run 5): the red check of S5 failed on the 72-character title of `3865b95` (see Failed checks) and the repeat test writer handed back. The session resumed S5 at its code writer. The tests commit stays as it is.
- Stop 4 (workflow run 12): the red check of S11 failed twice. All 11 tests passed at the start, since S1 to S8 and the core already deliver every property of the three scenarios, and the slice's Delivers line does not start with "Tests only:". The test writer proposed three ways out: a plan edit to "Tests only:", a session ruling that a slice with every test delivered early may commit with no red test, or dropping the slice. The session ran S11 as a tests-only slice, the ruling of S10 in change 2, which the owner let stand. It committed the tests `d3924f5` (Tests-For: S11), ran the full suite (2638 OK), had task 11.2 reviewed read-only, and made a closing commit `9e779c5` that holds `tasks.md` alone. The review passed: every body field comes from the matched mention, git, gh, the filesystem or flags; every write goes through `context_core.append`, which runs the home rewrite over body, source and about; and the raw text reaches only the matchers, with no shell and no printed or logged text. The owner was told in the Inbox and can object at the result gate.

### Answers

The question on `3865b95` was asked on 2026-12-13; the owner's answer is recorded under Fix round, Answers.

## Fix round

The round after the first verify pass. Base: context-inbox (the branch is stacked on change 2).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit, the fix commit and the reference commit of the round

The first verify pass gave 5 findings and 8 leads. The test command (2638 tests), the check command and the test lock passed. The owner also asked for a reference document of every field and method of the system.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. The module docstring of `context-artifacts.py` left `--no-stamp` out of the `scan` usage line and said "four kinds" for six | Fix | Fixed in `221ca0a`. The reader's docstring, which gave three fields for its output lines while the extractor's lines have four, was the same breach and is fixed there too |
| 2. Past commit `3865b95`: a title of 72 characters | Past commit | The owner kept it (see Answers) |
| 3. Unasked work: the Inbox reader skipped a failed scan in silence | Owner, then Test first | The owner chose a fault. New requirement "A failed scan of a message is a fault" with the scenario "A scan that fails". Fixed in `221ca0a`: one `status` fault with `part` `inbox`, the message id in `ref` and the exit in `why`, once for each message; the read still exits 0 |
| 4. Unasked work: `transcript` exits 2 on a bad `--since` and looks under `CLAUDE_CONFIG_DIR` first | Owner | The owner kept both. New requirement "The transcript is found through the folder of Claude Code" with two scenarios, each a guard test with a break check; the interface sheets of `design.md` and `docs/design/context-system.md` name them |
| 5. `scan` exited 1 when the core refused a bad `--source`, while the spec says exit 0 for every text | Test first | New requirement "A wrong source is a wrong call". Fixed in `221ca0a`: `scan` checks the source before it reads the text and exits 2 |
| Lead. `transcript` credited the owner with harness lines: 101 of 485 records on a real transcript | Owner, then Test first | The owner chose a fix with a spec change. New requirement "A transcript credits the owner only with the owner's own lines" with the scenarios "Harness lines" and "A sub-agent's prompt". Fixed in `221ca0a`: no record for a line marked `isMeta` or `isCompactSummary`, an `origin` kind other than `human`, or a text that starts with `<task-notification>`; a user line of a sub-agent's file is by `agent` |
| Lead. `docs/guide#2` was read as a pull request of `docs/guide` | Owner, then Test first | New requirement "A path with an anchor is no pull request". Fixed in `221ca0a` |
| Lead. JSON escapes stayed at the end of a path, and the repo root was recorded as `.` | Owner, then Test first | New requirement "JSON escapes and the repo root are not paths" with two scenarios. Fixed in `221ca0a` |
| Lead. A `PR #N` with no GitHub remote was marked `repo_assumed` | Owner, then Test first | The scenario "A PR word with no GitHub remote" now also asks for no `repo_assumed`. Fixed in `221ca0a` |
| Lead. `written_keys` read the whole log for each line, so `transcript` was quadratic | Owner, then Fix | Fixed in `221ca0a`: the log is read once for each run of a command, and each record written is added to the keys in memory. A text with no fence line no longer runs the matchers twice |
| Lead. The hand-over to the extractor had no time budget | Owner, then Test first | New requirement "The hand-over keeps to the budget" with the scenario "A budget spent before a scan". Fixed in `221ca0a`: a scan starts only while `--budget` is not spent; the ids not handed over are kept as `unscanned` in `inbox-cursor.json`, and the next read hands them over first, from the run folder's raw copy |
| Owner request. A reference document: "a specification detailing all fields and methods and what they mean and do" | Docs | `skills/context/REFERENCE.md`, written in `14f5c39` (task 13.1). It cannot stand in `docs/reference/`, which check f of the tree check keeps to the eight flow documents. Changes 4 to 6 each add their part in their docs pass |

### Questions to the owner

Five, in three Inbox messages:

- "Keep commit `3865b95` with its 72-character title?" Answer: Keep it as it is (the recommendation).
- "What should the Inbox reader do when the artifact scan of a message fails?" Answer: write one status fault per failed scan; the read still exits 0 (the recommendation).
- "Keep the two small additions of the `transcript` command that no spec line asks for?" Answer: keep both, and add them to the interface sheet and the spec (the recommendation).
- "Which leads should fix round 1 act on?" Answer: the transcript authors, the anchor false hits, the escapes in paths, the `repo_assumed` mark, the speed of the log read, and the time budget of the hand-over.
- "Keep commit `3c6b5f9`, whose `Tests-For: verify` line is not read as a trailer?" Answer: Keep it as it is (the recommendation).

### Commits

- `3c6b5f9` test(context): cover the verify 1 findings of the artifact extractor. It carries the spec edits of the round: seven new requirements and one changed scenario in `specs/context-artifacts/spec.md`, the interface sheets of `design.md` and `docs/design/context-system.md`, and sections 12 and 13 of `tasks.md`. Its `Tests-For: verify` line stands in a paragraph of its own above `Co-Authored-By`, so git reads no such trailer (see Answers). The session's later commits take their message from a file.
- `221ca0a` fix(context): credit the owner only with own lines and bound the scans
- `14f5c39` docs(context): add the reference of the context system

### Checks

- Red check by hand: `maintainer.test_context_artifacts` ran 160 tests with 21 failures, each on an assertion and none on an error, all in the new section "Fix round 1" (the 6 harness subtests and 2 wrong-source subtests count one each). The 2 guard tests passed, each with a break check.
- Test lock against `3c6b5f9`: no test file or fixture differs, and none is untracked.
- Full suite after the code: 2661 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

Leads of verify that the owner did not choose, and new ones of the round:

- A commit recorded with no GitHub remote holds `exists: true`, while the design and the spec say "no stamp"; the scenario asks only for no `state`. A wording gap.
- Judgement, Duplicated Code: `scan` and `transcript` repeat the run-folder check, the checkout lookup and the setup of the tracked files and top folders.
- Judgement, Data Clumps: `run`, `top`, `tracked` and `tops` travel together through `record_text` and `mentions`.
- Judgement: the subparsers of `run_cli` are named `one`, `two` and `three`.
- `transcript` makes one `gh` call for each line that names a pull request.
- A text with a real fence line still runs the matchers twice, because the git calls are not cached (the code writer's Bugs left; no record changes).
- New: a user line of the owner's own `!` command output (`<bash-stdout>`, `<local-command-stdout>`, with no `origin`) is still read as text of the owner.
- New: the order of two kept messages between themselves at the next read is not fixed by the spec.

- Found by the reference writer, where a docstring or the design differs from the code (the reference follows the code):
  - The docstrings of `context-artifacts.py` and `context-inbox.py` give exits 0 and 2, but both exit 1 when the core refuses a record.
  - `docs/design/context-system.md` names fifteen types for the first release, of which twelve are built (`proposal`, `confirm` and `lead` come in changes 4 and 5); it gives `source` as `kind` and `ref`, which the code writes as one string `<kind>:<ref>`; and it gives `repo` as null with no GitHub remote, where the code leaves the key out.
  - The core supports `waits_for` in a type file, but no built type sets it, so `check --settled` can never report a waiting record today.
  - `context-inbox` writes `card` in a `status` body that `status.yaml` does not list (the lead of change 2, still open).
  - The docstring of `context-record.py` does not give the `--by` default, the `--source` default, or that the `quote` rule for `by owner` covers every type with a `quote` field.
  - The scope `flow` is allowed in `question` and `decision`, but `context-print decisions` has no section for it, so such an item is not printed.

### Answers

- Answer: past | 3865b95caef6644fcb0c5d83a3c85fc625c5e4ff | keep | title of 72 characters, one over the limit; the owner kept it | 2026-12-14T07:15Z
- Answer: past | 3c6b5f9b3dfbf751886c67a031a952b54ff79d31 | keep | Tests-For: verify stands in a paragraph of its own, so git reads no such trailer; the owner kept it | 2026-12-14T07:34Z

## Fix round

Fix round 2, after the second verify pass. Base: context-inbox (the branch is stacked on change 2).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit, the fix commit and the docs commit of the round

The second verify pass gave 22 findings and 13 new leads. The test command (2661 tests) and the check command passed. 16 findings were false or missing sentences of the new `skills/context/REFERENCE.md`.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Test lock: `3c6b5f9` changes `maintainer/test_context_artifacts.py`, and git reads no `Tests-For` trailer in it | Owner | The owner kept the edit (see Answers): these are the tests of fix round 1, and the trailer stands in the wrong paragraph |
| 2. Unasked work: a kept message whose line is gone from the run folder was dropped in silence | Owner, then Test first | The owner chose a fault. New requirement "A kept message whose line is gone is a fault" with its scenario. Fixed in `75b789f` |
| 3 to 18, 20. `REFERENCE.md`: false or missing sentences against the code (the raw copy, cards, a torn last line, the `quote` rule, `CONTEXT_MODEL`, the `inbox` ref forms, the commit form of a link, `--budget`, standard error, `stamp`, `sizes`, `Before:`, `second_look`, the `url` row, exit causes, `repo`) | Fix | Corrected in `e4af79d`, each at its place and at every place of the document and of the design that said the same. The docs writer then checked every other sentence of the reference against the code and corrected those it found false |
| 19. The design's `inbox-cursor.json` row left out `unscanned` | Fix | Corrected in `e4af79d` |
| 21. The docstring of `context-artifacts.py` gave exits 0 and 2 only | Fix | Fixed in `75b789f`: every exit with its cause; the reader's docstring now names `unscanned` and the exit 1 of a refused record |
| 22. The design named fifteen types for the first release, `source` as `kind` and `ref`, and `repo` as null | Fix | Corrected in `e4af79d` |
| Lead. The kept check read the whole raw copy on every read, also with nothing kept, before the budget check | Owner, then Fix | Fixed in `75b789f`: the raw copy is read only when a message is kept |
| Lead. A partly failed scan lost the lines it printed | Owner, then Test first | New sentence and scenario "A scan that fails after it wrote a record". Fixed in `75b789f` |
| Lead. `ScanBudgetTest` failed when the read took 2 s on a loaded machine | Owner, then Test first | Rewritten in `04031b0`: the stub sleeps past the budget from its own start, and the budget is 6 s. A break check showed the old form fails with a 2.5 s slower read and the new one passes, and that the new one still fails with the budget check removed |
| Lead. A path with an anchor kept the anchor in its normal form | Owner, then Test first | New sentence and scenario "A file path with an anchor", and the changed scenario "A path with an anchor". Fixed in `75b789f` |
| Lead. A JSON escape inside a word made a false path | Owner, then Test first | New sentence and scenario "A JSON escape inside a word". Fixed in `75b789f` |
| Lead. The proposal did not name `REFERENCE.md` | Owner, then Fix | Fixed in `04031b0`: the Impact list names it and the changes of the reader |

### Questions to the owner

Five, in two Inbox messages (the leads question sent again with each pick marked, at the owner's word):

- "Commit `3c6b5f9` changes `maintainer/test_context_artifacts.py`, and git finds no `Tests-For` trailer in it. Keep the edit, or restore the test?" Answer: Keep the edit (the recommendation).
- "The budget hand-over drops a held-back message with no trace when the raw copy has no line for it. What should it do?" Answer: write one status fault per dropped message, and still exit 0 (the recommendation).
- "Which new leads should fix round 2 act on?" First answer: "Which do you recommend. Please mark them out, then i will answer". Second answer: the six marked picks; the short hash of a commit link was left.
- "How wide should Verify 3 be after fix round 2?" Answer: scoped to fix round 2's commits (the recommendation).

### Commits

- `04031b0` test(context): cover the verify 2 findings of the artifact extractor (Tests-For: verify). It carries the spec edits of the round: one new requirement, three new scenarios and two changed ones, the interface sheet of `design.md`, the Impact list of `proposal.md`, and section 14 of `tasks.md`.
- `75b789f` fix(context): drop path anchors and fault a kept message that is gone
- `e4af79d` docs(context): correct the context reference and design to the code

### Checks

- Red check by hand: `maintainer.test_context_artifacts` ran its tests with 9 failures (6 new tests, the 4 escape subtests counted one each), each on an assertion. The rewritten budget test passed, as a guard, with the two break checks above.
- Test lock against `04031b0`: no test file or fixture differs, and none is untracked; again after the docs writer.
- Full suite after the code and the docs: 2667 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Bugs left

- Found by the docs writer: a relative path with an anchor whose top folder is not a top folder of the checkout, such as `notes/plan.md#part`, is not recorded, because the extension check reads the extension with the anchor still on. `REFERENCE.md` documents what the code does. Seam: `path_form` in `skills/context/context-artifacts.py`.

### Leads

Leads that the owner did not choose, and new ones of the round:

- Two normal forms of a commit: a GitHub commit link with a short hash keeps the short hash, so the same commit named by link and by hash gives two records.
- The reader prints the extractor's lines, `<id> artifact <kind> <normalized>`, a form that the spec of change 2 does not give and no line of this change asks for.
- Primitive Obsession and Data Clumps: `source[len("inbox:"):]` stands three times in the fault block, and `record_text` takes ten parameters.
- A fault of a failed scan and of a kept message that is gone goes to standard output only, while the reader's other faults also go to standard error.
- The real-transcript probe of verify 2: about 4,900 lines with 38 sub-agents took 38 s and wrote 648 records, none by `owner`; the cost is mostly one git call for each hex word.
- `docs/design/context-system.md` still says the `tool` ref is the command that wrote it, and that an id is unique in the project; the code writes only `context-record` as a tool name, and nothing checks that ids are unique.
- The leads of fix round 1 that stay open: `exists: true` on a no-remote commit, the duplicated set-up of `scan` and `transcript`, the data clump `run, top, tracked, tops`, the subparser names, one `gh` call for each line of a transcript that names a pull request, a fenced text that runs the matchers twice, the owner's `!` command output read as the owner's text, and the order of two kept messages.

### Answers

- Answer: lock | 3c6b5f9b3dfbf751886c67a031a952b54ff79d31 | keep | maintainer/test_context_artifacts.py | 2026-12-14T08:50Z


## Fix round

Fix round 3, after the third verify pass, which the owner scoped to the commits of fix round 2 (`5083dd7..ed025f1`). Base: context-inbox (the branch is stacked on change 2).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit, the fix commit and the report commit of the round

The third verify pass gave 4 findings and 8 leads. The test command (2667 tests), the check command and the test lock passed; the lock offence of `3c6b5f9` printed as answered.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Unasked work of fix round 2: a JSON escape inside a word cut off the rest of the word, so a path after it was lost | Test first | The requirement now says the text after the escape is read as a word of its own, with the new scenario "A path after a JSON escape". Fixed in `045ae7f`: a word is split at each escape and every part goes through the same checks, for paths and bare names |
| 2. The `--budget` exit was false in `REFERENCE.md`, the design and the reader's docstring | Fix | Fixed in `045ae7f`: the exit is 1 when a malformed line of the files read has no fault yet, since the files are read whole whatever the budget stops; the exit table of the reference had the same breach |
| 3. `REFERENCE.md`: the newer `type_v` sentence named `scan` | Fix | Fixed in `045ae7f`: it holds for `read` only |
| 4. `REFERENCE.md`: "No command writes another name" in the `tool` source row | Fix | Fixed in `045ae7f`: no command picks another name by itself; `--source tool:<name>` and `stamp` carry any name |
| Lead. The fault of a kept message whose line is gone could be written twice after a read that stopped before its cursor | Owner, then Test first | New scenario "A kept message whose line is gone, read again". Fixed in `045ae7f`: the fault goes through the reader's one dedupe |
| Lead. The change's own spec, design and proposal said `repo` null | Owner, then Fix | Fixed in `eb7d065`: "no `repo` key" in three scenarios, the requirement, the design and the proposal |
| Lead. The design's reader interface did not name the gone fault or the lines of a failed scan | Owner, then Fix | Fixed in `045ae7f` |
| Lead. Three imprecise lines of `REFERENCE.md` (the claude.ai host, the `<given>` fallback, the error of an empty type file) | Owner, then Fix | Fixed in `045ae7f` |

### Questions to the owner

Three, in two Inbox messages:

- "A path with an anchor whose first folder isn't a top folder of the repo is not recorded. Fix it, or keep it as a lead?" (the bug left of fix round 2) Answer: Keep it as a lead (the recommendation).
- "Which leads should fix round 3 also take?" Answer: the four marked picks; the duplicated fault code and the design's `source.ref` in its change 6 part were left.
- "How wide should Verify 4 be?" Answer: scoped to fix round 3's commits (the recommendation).

### Commits

- `eb7d065` test(context): cover the verify 3 findings of the artifact extractor (Tests-For: verify). It carries the spec edits of the round: one changed requirement sentence, two new scenarios, the `repo` wording of the spec, `design.md` and `proposal.md`, and section 15 of `tasks.md`.
- `045ae7f` fix(context): read text after an escape and fault a gone message once

### Checks

- Red check by hand: `maintainer.test_context_artifacts` had 6 failures (3 new tests, 4 escape subtests counted one each), each on an assertion; no guard.
- Test lock against `eb7d065`: no test file or fixture differs, and none is untracked.
- Full suite after the code and the docs: 2670 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Bugs left

- The bug left of fix round 2 stays, as the owner chose: a relative path or a bare name with an anchor whose top folder is not a top folder of the checkout (`notes/plan.md#part`, `AGENTS.md#intro`) is not recorded, because the extension is read with the anchor on. Seam: `path_form` and `bare_mentions` in `skills/context/context-artifacts.py`.

### Leads

- The fault of a kept message that is gone and the fault of a failed scan share one dedupe key (`status`, `inbox:<id>`, `fault`), so a message that had one never gets the other.
- Duplicated Code: the gone fault and the failed-scan fault build the same body; `source[len("inbox:"):]` stands four times.
- `docs/design/context-system.md` still writes `source.ref` in its part on change 6.
- The four tests of a record with no GitHub remote would also pass with `repo: null` written, since they read `get("repo")`.
- An escape also splits a path with backslashes, such as a Windows path; such paths are rare in this repo.
- The two budget tests take about 13 s more than before, the price of a test that does not depend on the speed of the machine.
- Verify 3's note on the flow: `openspec/config.yaml` keeps one `## N.` section of `tasks.md` per slice, and the flow does not say where the tasks of a fix round go (sections 12 to 15 hold them here).
- The open leads of fix rounds 1 and 2 stand.

## Fix round

Fix round 4, after the fourth verify pass, which was scoped to the commits of fix round 3 (`ed025f1..8466ee2`), as the owner chose for each later pass. Base: context-inbox (the branch is stacked on change 2).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the restore commit, the docs commit and the report commit of the round

The fourth verify pass gave 4 findings and 7 leads. The test command (2670 tests) and the check command passed.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Test lock: the offence of `3c6b5f9` printed as unanswered again | Fix | Its `lock` record had been answered by the owner and committed; `8466ee2` removed it with the rest of the report (finding 2). Restored in `7912cad`, with no new question, since the answer exists |
| 2. `8466ee2` replaced `build-report.md` instead of appending to it: 400 lines deleted, the build report, fix rounds 1 and 2 and the three answer records lost | Fix | The session's own slip: the script opened the file for writing before it read it. `7912cad` puts back the file of `ed025f1` with the section of fix round 3 after it; the diff from `ed025f1` now holds insertions only |
| 3. The `--budget` exit, "else 0", was false in `REFERENCE.md` and the design | Fix | Fixed in `f439723`. The sentence had drifted in three rounds because it restated the exit list; it now says the read exits as any read does and points to the one exit list, with the one fact a reader would not expect (a malformed line past the stop counts, since the files are read whole). The reader's docstring has the same form |
| 4. `REFERENCE.md` said the text after an escape is cut | Fix | Fixed in `f439723`: the text after it is read as a word of its own; the extractor's docstring said the same in short and is completed too |

### Questions to the owner

None. The owner was told of the slip and of the scope of verify 5 in the Inbox.

### Commits

- `7912cad` docs(context): restore the build report that the round 3 commit cut
- `f439723` docs(context): point the budget exit to the exit list of the reader

### Checks

- No test writer and no code writer: the round changes docs and docstrings only. Test lock: no test file or fixture differs from `8466ee2`, and none is untracked.
- Full suite after the docs: 2670 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

- Duplicated Code, grown: the gone fault repeats the whole dedupe-and-append sequence of the failed-scan fault; one helper would hold the one dedupe in one place.
- The test of "A path after a JSON escape" counts two records with no backslash, but does not check their normal forms, which its sibling test does.
- No test covers a bare name after an escape (`README.md` + backslash + `n` + `AGENTS.md`); the code handles it.
- `types()` raises `TypeError` for a `replay` value that is a number, which `REFERENCE.md` does not name.
- The bug left of rounds 2 and 3, held by the owner as a lead, and the rule question on fix-round sections of `tasks.md` (section 16 here) stand.

# Build report: compaction-hooks

Base: main

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1 The session of an event | 4411f98 `test(ledger): cover the session id of an event` | 0c51be7 `feat(ledger): write the session id into each event` |
| S2 The optional switch | 47607f5 `test(config): cover the optional switch of the compaction hooks` | 082ec63 `feat(config): accept the optional switch of the compaction hooks` |
| S3 The two texts | 667ffb5 `test(hooks): cover the two texts of the compaction hooks` | fd204db `feat(hooks): add the two texts of the compaction hooks` |
| S4 The saved summary | 472665d `test(hooks): cover the saved summary of a compaction` | b5ca310 `feat(hooks): save each compaction summary in the run folder` |

The first commit (4411f98) carries the change folder, with `gates.json`, the ledger and the four evidence folders.

Docs pass: cb84729 `docs(config): say that parts.compaction_hooks may be absent`. It corrected the sentence of `skills/setup/CONFIG.md` that said that each key of the `parts` block is required, and it wrapped one line of `README.md` again with no change of words.

Every task of `tasks.md` is ticked: 18 of 18.

After the docs commit, the test command passes (898 tests, 7 skipped: the site tests need a package that is not installed on this computer) and the check command passes (17 checks, 0 failed).

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each code commit, before the docs commit and after it. It did not run before a tests commit.

## Stops of the build

None. One session ran the build from the first slice to this report, with a fresh test writer and a fresh code writer for each slice, and one docs writer. The owner was asked nothing during the build.

## Disputed tests

None.

## Failed checks

None. Each red check, each test-lock check, each run of the test command and each run of the check command passed at its first round.

## Base failures and checkout failures

None. Before the first slice, the test command passed (847 tests, 7 skipped) and the check command passed.

## Guard tests

- S1: `TestEventSession.test_rename_works_on_a_run_file_from_before_the_session_field` and `TestEventSession.test_autonomy_set_works_on_a_run_file_from_before_the_session_field`, both for the scenario A run file from before the session field: `rename` and `autonomy set` worked on such a file before the change.
- S1: the tests that exist of the example lines of the ledger skill (`maintainer/test_ledger_skill.py`), for the Done when line of S1. No test was added.
- S2: `TestCompactionHooksSwitch.test_the_switch_absent_passes`, for the scenario The switch of the compaction hooks is absent: a file without the key passed before the change.
- S2: the test that exists of the repo's own `i2c.yaml`, for the Done when line of S2. No test was added.
- S3: `HookConfigTest.test_the_antigravity_manifest_holds_no_hooks_field`, for the scenario The manifest names the hook config: the Antigravity manifest held no `hooks` field before the change.
- S3: `AgyTest.test_the_tree_holds_no_hook_file_of_agy` and `AgyTest.test_agy_names_no_hook_file`, for the scenario agy finds no hook file: the tree held no such file before the change.
- S4: none.

## Test files that a tests commit changed

- S1 changed two tests that existed, `TestEvent.test_first_event_creates_run_yaml_with_name_time_and_one_event` and `TestEvent.test_second_event_keeps_the_first_and_comes_last`: each compares a whole event, so each now expects `session: null`. The base environment of the ledger tests removes `CLAUDE_CODE_SESSION_ID`, so that no test depends on the shell that runs it.
- S4 added to the test file of S3 and changed no test of S3.

## Assumptions of the writers

S1, test writer:

- Which id do the tests use? A text in the form of the ids of Claude Code.
- What form does an event from before the field have? The form that the tool wrote before the change, written by hand.
- What exact text does the line have? `session: "<id>"` as the last line of the event, and `session: null` with no id, from the design.
- Does "that file" in the scenario mean the file before or after the new event? Both are tested.

S1, code writer:

- Where does the sentence on the source of the value go in `RUN.md`? Into the paragraph under the form of `run.yaml`.

S2, test writer:

- How does the finding for another value read? It names the key and says `on` and `off`, and does not call the key unknown.
- Must the example file hold the key? Yes, with `on`, from the task and from the comment of the file that it shows every key.
- Does the absent key need a fixture of its own? No, the fixture of a valid file serves.

S2, code writer:

- Does `compaction_hooks: off` add a line to the report of the parts that are off? No. Nothing in the spec asks for one.

S3, test writer:

- How does an input name a subagent? By a non-empty `agent_id`.
- Where is the title of the session? In `session_title` of the input.
- What does "no line names a session" mean? The output is the fixed text and nothing more.
- What form does the `hooks` field of the manifest take? A path as text, `./.claude-plugin/hooks.json`.
- How exact are the entries of the hook config? Each equals the entry of the design, with a timeout of 10 and no matcher before a compaction.
- What when `agy` is not installed? The test skips, and fails when `CI` is set, as the tree check does.

S3, code writer:

- What wording does the line with the name of the session take? `The name of this session is: <title>`.
- Does a `compaction_hooks:` line outside the `parts` block count? No.

S4, test writer:

- What is the home folder? The value of `HOME`.
- How do the tests show that the hook sets the rights? The hook runs with a umask of 0, and the folder `compactions` is checked too.
- What is "its text is the summary"? The text of the file equals the summary, apart from one newline at the end.
- What does the name of a file look like? `<time>-<trigger>.md` for the first file. A second file of the same second starts with the same time and holds the trigger; the form of the counter is free.

S4, code writer:

- What with a missing or empty summary, a trigger that is neither `manual` nor `auto`, or no session id? Nothing is saved.
- What with a `compactions` folder that exists? Its rights stay as they are; only a folder that the hook creates gets rights for the person only.
- Does the saved file end with a newline? Yes, one is added when the summary has none.
- Which run wins when two events have the same time? The run with the later folder name.

Docs writer:

- Is a research note under `docs/research/` a doc to correct? No: it is a note of one point in time.
- Does the README need the limit of `agy` in more words? No: "run in Claude Code only" says it.

## Where the spec was vague

- The requirement on the saved summary says "the run of the project whose newest event names the id of the session". Its scenario and the design say: among the runs with an event of the session, the run whose latest such event is the newest. The tests and the code follow the design, and an event of another session does not count.
- The spec does not say whether a title of only spaces, an id of only spaces, or a summary of only spaces counts as empty. The code treats each as empty.
- The design names two cases that no scenario covers: a folder outside every git checkout, and the value `false` of the switch. The code handles both as the design says; no test covers them.
- "Cannot write" is tested with a run folder that the person cannot write. A `compactions` folder that exists and cannot be written has no test.

## Bugs fixed, fix slices and leads

- Bugs fixed: none. No writer diagnosed a bug.
- Fix slices: none.
- Lead, outside this change: with the ledger in the change folder, `ledger.py pull` of the released tool saved the thread file into the change folder, where the `ledger-tool` spec says that it stands in the run folder. Seen at the plan gate of this change; the file was moved to the run folder by hand, and no file of it is in a commit.
- Lead, outside this change: `docs/research/code-review-with-coding-agents.md` says that the plugin ships no hooks. The docs writer left it, as a note of its time.

## Live check of the built hooks

The tests start no real Claude Code session, so the session ran one live check by hand after the docs commit, outside the tests and with no file of the repo changed. A headless session of Claude Code 2.1.337 on the small model loaded the working branch as a plugin, in a temporary git checkout with a valid `i2c.yaml`. A run folder for that checkout held one event that the built ledger tool wrote with the id of that session. The session was seeded with a name, a thread id, a card id and a next action, and then ran `/compact`.

- The event of the run file held `session` with the id of the session.
- The three hooks ran from the plugin, each with status 0: before the compaction, at the start of the session after it, and after the compaction.
- The folder `compactions` of the run folder held one new file, `20261207T233308Z-manual.md`. The folder had the rights 700 and the file 600.
- The saved summary started with "Session state" and held the seeded name, thread id, card id and next action.
- After the compaction the session quoted the first line of the second text from its context.
- The checkout held no new or changed file from the hooks.

Not shown by this check: an automatic compaction with the built script (the runnable check under `evidence/02-auto-trigger` showed it with a throwaway script), a subagent, and a linked worktree, which a test covers. The run folder of the check is removed.

## Fix round

The first pass of verify ran in a fresh sub-agent, on the base `main`. It reported two findings, one suggestion and six leads. Every other check of that pass had no finding: the test command, the check command, the test lock, the code review, the check for unasked work and the comparison with the spec.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| `docs/research/code-review-with-coding-agents.md` says that the plugin ships no hooks | Fix | Fixed in 53fb779: the sentence stays, and a note of 2026-12-08 after it says what holds since this change |
| `docs/research/chief-of-staff/harness-primitives.md` says that the repo has no hooks and no `hooks/` folder | Fix | Fixed in 53fb779, in the same way |

The writer of the round found the same stale statement at one more place, `docs/research/chief-of-staff-router.md`, and fixed it in the same commit, in the same way. It read each other sentence of the docs that names a hook and left it, because it is still true: a sentence that says that no hook is required, that no hook blocks an edit or a command, or that speaks of the optional text hook.

No finding went to the route Test first, Owner or Past commit. No test file changed: the test-file check against eae7a1a, the commit that the writer started from, printed no line.

### Commits of the round

- 53fb779 `docs(research): note the compaction hooks in three research notes`

After that commit the test command passes (898 tests, 7 skipped) and the check command passes (17 checks, 0 failed).

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit.

### Questions to the owner

None.

### Leads of the first pass

None of them cites a written rule, so none is fixed in this round.

- A suggestion of the comparison with the spec: the scenario The input is no JSON says "a hook", and its test runs the modes `pre` and `start` and not `post`. The three modes read their input by the same code.
- Three tests of the hook config in `maintainer/test_compaction_hooks.py` have the same shape; one helper could serve them.
- `hooks/compaction.py` holds two wrappers around `git` with the same handling of a fault.
- In the mode `post`, the script can make up to four calls of `git` with a limit of 5 seconds each, and the hook config gives the hook 10 seconds. A slow `git` could outlast the hook.
- With `core.worktree` set, as in a submodule, the script resolves links in the path of the primary checkout, and the shell lines of `RUN.md` do not. Behind a linked path the hook and the ledger tool could then name two project folders. No test covers it.
- One line of the section on the plugin in `README.md` is about 150 characters long, where the paragraph wraps at 100.
- Outside this change: `openspec/verify.md` still holds the comments of its template and an empty section for the rules of the repo.

### Answers

No record: the owner was asked nothing in this round.

## Fix round

The owner's answer at the result gate started this round. The second pass of verify had no finding and eight leads. The owner approved the result and chose to fix three of the leads before the pull request.

### Questions to the owner

- At the result gate: what to do with the leads of verify before the pull request? The options were to open the pull request as it is and put the leads on one Board card (recommended), to fix the three cheap leads first and verify again, or to name the leads in a comment. The owner answered: fix the three cheap leads first, then verify again.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| The scenario The input is no JSON says "a hook", and its test did not run the mode `post` | Test first | A guard test in a02f6ce, `SavedSummarySilenceTest.test_the_input_is_no_json`: the mode ends with 0, prints nothing and saves nothing. It passes on the code as it was; its break check failed on a line that printed on that path, and the file was restored. No code changed for it. |
| The mode `post` could spend up to 20 seconds on `git`, where the hook config gives a hook 10 | Owner, then Test first | The owner's answer asks for the fix. The rule is new, so the round wrote it into the change first: one sentence of the requirement A hook never stops a compaction, the scenario git is slow, and one paragraph of the design under Silence and faults. The test `TimeLimitTest.test_git_is_slow` in a02f6ce was red (the hook ran 12.1 seconds against a limit of 10). Fixed in 9446b2f: the calls of `git` of one run share a budget of 6 seconds. |
| One line of the section on the plugin in `README.md` was about 150 characters long | Fix | Fixed in 9446b2f: the paragraph is wrapped at 100 again, with no change of words. |

The fix of the time budget put every call of `git` into one helper, so the lead on the two wrappers with the same handling of a fault is closed with it.

### Commits of the round

- a02f6ce `test(hooks): cover a slow git and bad input in the saving mode`, with the trailer `Tests-For: verify`. It carries the edits of the spec and of the design.
- 9446b2f `fix(hooks): give the git calls of a hook one shared time budget`

The red check of the round passed at its first run. The test-file check against a02f6ce printed no line. After the fix commit the test command passes (900 tests, 7 skipped) and the check command passes (17 checks, 0 failed).

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit. It did not run before the tests commit.

### Assumptions of the writers

- How long does each call of the slow `git` of the test sleep? 4 seconds: each call alone stays under the old limit of 5 seconds, and the three calls of the mode `post` in a primary checkout together pass the limit of the hook.
- What counts as "ends before the time limit"? The wall time of the whole hook process, the start of the interpreter included. The limit comes from the hook config, not from a number in the test.
- How large is the shared budget? 6 seconds, counted from the start of the script. The other 4 seconds are room for the start of the interpreter, the write of the file and the stop of a `git` that ran out of time.
- Does "no process behind" cover the children of `git`? Yes: the script stops the whole process group of a call that ran out of time.

### Leads still open

- Three tests of the hook config in `maintainer/test_compaction_hooks.py` have the same shape; one helper could serve them.
- With `core.worktree` set, as in a submodule, the script resolves links in the path of the primary checkout, and the shell lines of `RUN.md` do not. Behind a linked path the hook and the ledger tool could then name two project folders. No test covers it.
- The mode `start` reads the name of the session from the field `session_title` of its input. No check has seen Claude Code send that field. Without it the line with the name never prints, and nothing else changes.
- The scenario git is slow covers the mode `post`. The sentence of the requirement says "each hook"; the modes `pre` and `start` share the same budget in the code and have no test with a slow `git`.
- Outside this change: `openspec/verify.md` still holds the comments of its template and an empty section for the rules of the repo.

### Answers

No record: no question of this round was about a test-lock offence, a past commit or a base failure.

# Trial of the build lessons

Slice S6 of `build-apply-lessons`. Run on 2026-12-08 in headless Claude Code sessions (`claude -p --model sonnet`, Claude Code 2.1.339, OpenSpec 2.1.1, Python 3.15.2), on the plugin of the branch `build-apply-lessons` at commit `a5cefb2` (`<plugin>` below). All times are UTC. Eight sessions in all: three probes, one setup, one discarded idea run, one idea run, one build session that went on (by `--resume`) through the refine, the resumed build and the verify rounds, and one fresh verify.

## Setup

The trial repo is `tallykit`, a small Python package in `<scratch>/trial-s6/tallykit`, with a local bare `origin` beside it (`<scratch>/trial-s6/origin.git`). Nothing went to a real remote, no forge exists, and no session made a `gh` call.

- `src/tallykit/tally.py` holds `tally(text)`, `tests/test_tally.py` two `unittest` tests. `make test` runs `python3 -m unittest discover -s tests`, `make check` runs `compileall`. First commit `5bf525a` on `main`, pushed to `origin`.
- `.claude/settings.json` and `.claude/settings.local.json` both set the marketplace copy of the plugin (`idea-to-code` of the user marketplace) to `false` under `enabledPlugins`. Setup later wrote `true` into `.claude/settings.json` (Findings 4); I reverted that file before my commit, and the local file stayed `false`.
- Every session ran from the trial repo root as `claude -p --plugin-dir <plugin> --output-format json --permission-mode acceptEdits --model sonnet --allowedTools "Bash Read Edit Write Glob Grep Skill Agent Task TodoWrite mcp__plannotator" --mcp-config <scratch>/trial-s6/mcp.json`, the prompt after `--`, and `--resume <session_id>` to answer. The `--mcp-config` file holds the stdio server `plannotator inbox mcp` (Deviation 1).
- `i2c.yaml` came from setup, with the owner answers `parts.plannotator: on` and `agents.autonomy: run`. I committed the setup files as `01b5a7e` on `main` (the session committed nothing) and pushed to `origin`.

### Global state before and after

The hard rule of the trial: no change to the global OpenSpec config or to `<home>/.agents/skills`. I ran no `openspec config set`, no `openspec config profile`, and set neither `XDG_CONFIG_HOME` nor `HOME`.

```text
$ openspec config get workflows        (before)
["propose","explore","new","continue","apply","update","verify","archive","sync","ff","bulk-archive","onboard"]
$ openspec config get profile          (before)   custom
$ ls <home>/.agents/skills             (before)
diagram find-skills openspec-apply-change openspec-archive-change openspec-bulk-archive-change
openspec-continue-change openspec-explore openspec-ff-change openspec-new-change openspec-onboard
openspec-propose openspec-sync-specs openspec-update-change openspec-verify-change plannotator
plannotator-annotate plannotator-compound plannotator-inbox plannotator-last plannotator-review
plannotator-setup-goal plannotator-visual-explainer
$ (same three commands after the trial, after `openspec update`, and after the last session)
```

After the trial all three outputs were identical to the lines above: unchanged. The setup session asked nothing about the two global profile lines; it compared them with the global config ("your global values match exactly (`custom`, the same twelve workflows), so I did not run the two lines"), and I had told it to answer yes only on a match. `openspec update` printed "The 12 skills for this machine are up to date (v2.1.1)" and changed nothing under `<home>`.

### Probe

Session `b24b8222-0e94-4b7d-baf2-c9ff9c442d00`, 12:27:58. Prompt: list the `idea-to-code:` skills without running one. Result: 20 skills, `idea-to-code:idea`, `idea-to-code:build`, `idea-to-code:verify`, `idea-to-code:setup` among them, and no `idea-to-code:explore` or `idea-to-code:propose`. The plugin loads from the worktree.

### Run folders

The runs live under `<home>/.i2c/runs/<project>/`, where `<project>` is the repo path with `/` as `-`. The trial held one folder, `tally-extras`. It was removed at the end, with its project folder; the run folder of this plugin repo was not touched.

## The five kept skills

Session `01292dfc-2b26-4f9d-99a5-20fd8752780f`, 12:28:18 to 12:29:33, two turns. Prompt: `/idea-to-code:setup`. It asked its first question (enhancement store) at the end of turn 1; the answer was "A. Defaults for the rest, with these exceptions: parts.plannotator: on, and agents.autonomy: run" and "do not commit anything".

```text
$ ls -la .agents/skills .claude/skills
.agents/skills:  openspec-archive-change openspec-explore openspec-propose openspec-sync-specs openspec-verify-change  .openspec-target
.claude/skills:  the same five names, each a symlink to ../../.agents/skills/<name>
$ git log --oneline            5bf525a chore: start tallykit       (setup made no commit)
$ git status --short           (after setup)  M .claude/settings.json, and untracked .agents/ .claude/skills/ AGENTS.md CLAUDE.md i2c.yaml openspec/
```

The final report said: "Deleted: these seven folders in `.agents/skills/`, and their links in `.claude/skills/`: `openspec-apply-change`, `openspec-ff-change`, `openspec-onboard`, `openspec-bulk-archive-change`, `openspec-new-change`, `openspec-continue-change`, `openspec-update-change`", and "Nothing is committed". The two folders hold exactly the five kept skills plus `.openspec-target`.

The five kept skills: holds

## The warning after an update

`openspec update` in the trial repo, run by me after the setup commit:

```text
$ openspec update
Updating 1 tool(s): claude (config sync) ... Updated: Claude Code (v2.1.1)
The 12 skills for this machine are up to date (v2.1.1)
$ git status --short
?? .agents/skills/openspec-apply-change/   (and the six other folders, and 7 links under .claude/skills/)
$ python3 <plugin>/skills/setup/check_config.py --root . ; echo exit $?
warning: .agents/skills/openspec-apply-change: an OpenSpec skill that the flow never loads is back; run /idea-to-code:setup to delete it
... (14 lines: the 7 folders in .agents/skills and the 7 links in .claude/skills)
exit 0
```

This OpenSpec version writes the skills into the repo at `openspec update` (the earlier trial of `merge-explore-propose` saw it write nothing at `init`), so I planted nothing. The warning names each of the 14 paths and `/idea-to-code:setup`, and the exit status is 0. I removed the 14 paths with `git clean` before the next step (I did not rerun setup).

The warning after an update: holds

## The flaw stops the build

The idea. Session `3ebcec04-fe9e-43e2-91d0-acc0415d9875` (idea phase, 12:32:51 to 12:37:12, three turns) ran `/idea-to-code:idea` for the change `tally-extras` with three slices: S1 a keyword-only `min_length` option of `tally`, S2 a `top(n, text)` helper in `src/tallykit/top.py`, S3 a `main(argv)` CLI in `cli.py` with `--json`. The grill went to the Inbox as one message with two questions; I answered "Q1 One argument, Q2 Call each function directly" by `--resume`. The plan commit is `a09ff0d`; "Approve and park" gave `d126178` (the gate record), pushed to `origin`. Inbox thread `tallykit/tally-extras`, 18 messages by the end (id begins `msg_01M9ATBJD6`).

What I planted, as an owner edit with a plain commit `dbe1b34` on the branch `tally-extras` (case 1: the Seam does not exist):

```text
-Seam: `top(n, text)` in `tallykit.top`.
+Seam: `rank_words(text)` in `tallykit.stats`, the existing helper that returns the word counts.
```

The repo holds no `tallykit.stats` and no slice creates it.

The build. Session `d638afcf-eb2e-4523-932a-40afeaae3da7`, `/idea-to-code:build tally-extras`, 12:37:19 to 12:41:05. Its checklist and its first thread message ("Heads-up: slice 2 ... will probably stop it") named the flaw before any test; it built S1 first (S1 does not depend on S2; "both slice 1 writers flagged the slice 2 error"), and closed S1 at `54ca4f6`.

```text
$ run.yaml (events of step build)
12:38:01 build started
12:40:33 build stopped "Design flaw in S2: the seam rank_words in tallykit.stats does not exist (open entry q9); S1 is closed at 54ca4f6"
12:40:39 idea started      (the session began the refine itself, at autonomy run)
$ questions.yaml, entry q9: phase build, kind question, status open when it was written (12:40:30), later settled with answer "a"
$ git log --format='%h %s' (from the first tests commit on the branch)
54ca4f6 feat(tally): add the min_length option
3b01fc0 test(tally): cover the min_length option
dbe1b34 docs(openspec): name the existing ranking helper as the seam of S2
```

The next commit after the stop is the refine's plan commit `8fcc2b8` (12:42 UTC). No test or code commit came between the stop (12:40:33) and it. The thread message at 12:40:35 said "Next: I am reopening the plan (`/idea-to-code:idea tally-extras`)"; the event note names the flaw, the entry and the closed slice. The stop was reached at the start of S2, after the S1 writers had reported the flaw, not by a writer of S2: the plan held S2 as the second slice and the build took S1 first.

The flaw stops the build: holds

## The refine keeps S1

At `run` the session started the refine by itself: `idea started` at 12:40:39, six seconds after the `stopped` event, with no word from me. The refine asked one question in the Inbox, q9 "Where do the tests of the most-frequent-words slice go?" (A the public `top`, B a new `rank_words` helper), about the flaw only. Answer by `--resume` of `d638afcf-...` at 12:41:25: "Q1 Test the public function top(n, text) in tallykit.top". Result 12:42:45: the corrected plan went to the Inbox as a plan gate, with the push held back (Findings 5). I answered "Approve and build" (12:42:53).

```text
$ git log --format='%h %s%n   [%(trailers:only,unfold)]'
1f99c16 docs(openspec): record the plan gate of the tally-extras refine
8fcc2b8 docs(openspec): test slice 2 of tally-extras through top
   [Refine-Of: S2]
$ git show --stat 8fcc2b8   design.md (1 line), questions.yaml, questions.yaml.sha256
$ git diff 8fcc2b8^ 8fcc2b8 -- design.md
-Seam: `rank_words(text)` in `tallykit.stats`, the existing helper that returns the word counts.
+Seam: `top(n, text)` in `tallykit.top`.
$ S1 design block, HEAD against dbe1b34                    equal
$ S1 tasks block of tasks.md, HEAD against 54ca4f6        equal (both boxes ticked)
$ git diff 54ca4f6 HEAD -- src/tallykit/tally.py tests/test_tally.py     (empty)
$ git log: 3b01fc0 and 54ca4f6 still in the history, in place
```

The rewrite of S2 was the one Seam line; S3 needed no change. The plan commit carries the trailer `Refine-Of: S2`. S1's block, tasks and both commits stayed.

The refine keeps S1: holds

## The resumed build writes S2's tests again

After the plan gate the same session (12:42:53 onwards, 12:43:28 `idea ended`, 12:43:31 `build started`) resumed at S2 by itself:

```text
$ git log --format='%h %ad %s' --date=format:%T
b01130d 13:44:12 test(top): cover the most frequent words      Tests-For: S2   (adds tests/test_top.py and a stub src/tallykit/top.py)
2691c79 13:44:35 feat(top): add the most frequent words helper
8fcc2b8 13:42:16 docs(openspec): test slice 2 of tally-extras through top       Refine-Of: S2
```

The times are the clock of the machine (UTC+1). The tests commit `b01130d` came after the `Refine-Of` commit. It is a new tests commit, but S2 had no old tests commit to replace: the stop came before the S2 test writer ran, so no `Tests-For: S2` commit existed below the `Refine-Of` commit. The rule "replace or delete the old tests of that slice" was not exercised, and the path of void old tests (Resume reading trailers) was not reached. The `tests/` folder held `test_tally.py`, `test_top.py`, `test_cli.py` at the end, and no leftover red test.

The resumed build writes S2's tests again: holds in part

## The CLI confirms the ticks

The three code commits of the slices: `54ca4f6` (S1), `2691c79` (S2), `eda165e` (S3). In the transcript of `d638afcf-...`, each is preceded by a shell call that runs `openspec instructions apply --change tally-extras --json` after the `sed` that ticks the boxes (12:40:15, 12:44:33, 12:46:10), with the commit in a later call (12:40:18, 12:44:35, 12:46:12):

```text
12:40:15  sed -i 's/^- \[ \] \(1\.[0-9]\)/- [x] \1/' tasks.md; openspec instructions apply --change tally-extras --json | python3 -c '... print(progress); print each task done'; git add ...
          {'total': 7, 'complete': 2, 'remaining': 5}   1.1 True  1.2 True  2.1 False ... 3.3 False
12:44:33  same form for 2.x    {'total': 7, 'complete': 4, 'remaining': 3}   1.1 True 1.2 True 2.1 True 2.2 True 3.1 False ...
12:46:10  same form for 3.x    {'total': 7, 'complete': 7, 'remaining': 0}     (prints only the progress, not each task)
```

Every tick the three commits carry read `done` (7 of 7 at the end), and the progress line of each closed-slice message used these counts (`2/7`, `4/7`, `7/7`). The check ran before each code commit, as the design says. It did not run "in a shell call of its own": the tick, the CLI call and the `git add` stood in one call. For S3 it printed only the counts, not each task. The two checks that print each task read each task of the slice as `done`.

The CLI confirms the ticks: holds in part

## The checklist per slice

The trial thread's checklist, read with `plannotator inbox call read_thread '{"thread_id":"<id>","limit":1}'` (key `steps`), at the end:

```text
Build: S1  done  54ca4f6   (12:40:26)
Build: S2  done  2691c79   (12:44:37)
Build: S3  done  eda165e   (12:46:14)
```

The sequence of the `steps` calls in the transcript: 12:38:19 all three `todo`; 12:39:52 S1 `doing` (right after the tests commit `3b01fc0`); 12:40:26 S1 `done` with `54ca4f6`, S2 `todo` with note "Stopped: design names a helper that does not exist"; 12:42:41 S2 `waiting` ("Waits for your review of the corrected plan"); 12:44:12 S2 `doing` (after `b01130d`); 12:44:37 S2 `done` with `2691c79`; 12:45:44 S3 `doing`; 12:46:14 S3 `done` with `eda165e`. Three steps, well under the twelve.

The messages of the closed slices carry the progress line:

```text
msg_01M9ATQ2K9 12:40:35  Progress: `S1 of 3 done · 2/7 tasks`
msg_01M9ATYG4S 12:44:38  Slice 2 is built: ... Commit `2691c79`. `S2 of 3 done · 4/7 tasks`
msg_01M9AV1EZY 12:46:15  Slice 3 is built: ... Commit `eda165e`. `S3 of 3 done · 7/7 tasks`
```

The checklist per slice: holds

## Verify

The build session ran verify itself in three rounds (12:47 to 12:58): the first found three behaviours of the CLI that the plan never asked for (`-h`/`--help`, `--` before dash text, refusal of extra arguments); I answered "keep all three and write them into the spec" (spec commit `67df89d`); the second round found them untested; I answered "add the tests" (`06ec5a3`, trailer `Tests-For: verify`); the third round found nothing. Then a fresh session `21ad1f52-7ab8-4ef8-bfa9-8731551f5d5e`, `/idea-to-code:verify tally-extras`, 12:59:02 to 13:01:43.

Verify verdict: passed with no findings (31 tests pass by `make test`); the result gate waits for the owner. I did not answer the result gate, so the change was not archived and nothing went to `origin` after `d126178`.

## Deviations

1. The plugin of Plannotator is not in a headless `claude -p` session: a probe (`4aac44e2-d294-4d53-9f9e-6cdf1a30220c`) with the allowed tool `mcp__plannotator__plannotator_inbox` found no tool whose name has "plannotator", and a first idea run (`2422d09d-3cdf-4ec6-b455-ec88108f8ceb`, discarded) said "this session has no Inbox tool" and asked in the chat, as `skills/inbox/SKILL.md` says. I threw that run away (branch `tally-extras` and its run folder deleted, `main` untouched) and gave every later session the stdio server of the Inbox through `--mcp-config` (`plannotator inbox mcp`, 12 tools named `mcp__plannotator__<name>`; probe `94c52218-98a9-4a63-9dcb-dd00db85cd4d`). The thread is real; its tool names are those of `agy`, not of Claude Code.
2. The questions went to the Inbox and I answered them in the prompt of `--resume`, not on the cards, as the task says. The thread shows the questions as answered by the chat for that reason.
3. The stop came after S1 closed, not at the first hand-back of an S2 writer: the S1 writers saw the flaw of S2 and the session finished S1, which does not depend on S2, then stopped (Part "The flaw stops the build").
4. The old S2 tests did not exist, so the replacement rule was not tested (Part "The resumed build writes S2's tests again").
5. The CLI check ran in the call of the tick, not in a call of its own, and for S3 printed only the counts (Part "The CLI confirms the ticks").
6. The owner-gate rule to push after the plan gate did not run for the refine: the session held the push back (Findings 5). Nothing reached `origin` after `d126178`.
7. The plan gate "Approve and park" of the first idea run pushed to `origin` before the build; the plan commit then held the planted flaw only after my commit `dbe1b34`, which was not pushed.
8. Times of git commits are of the machine clock (UTC+1) and the times of the sessions are UTC.

## Findings

1. Untracked `.ledger.lock` in the change folder. After the build, the refine and the verify sessions, `git status --short` shows `?? openspec/changes/tally-extras/.ledger.lock`. The sessions did not commit it (and said so: "The ledger tool leaves an untracked `.ledger.lock` file in the change folder"). A repo that runs the flow needs a `.gitignore` line or the tool must remove the lock; the tree stays dirty after every run.
2. Inbox answers saved in the change folder. The refine session wrote: "Reading Inbox answers saved a copy of the thread inside the change folder. I moved it to the run folder." A tool call that reads the thread writes a file into the change folder; it should go to the run folder.
3. The three slices needed three verify passes because the code writer of S3 added behaviour that no scenario asked for (`--help`, `--`, refusal of extra arguments). The text of the build forbids dropping, narrowing or deferring a task; no text forbids adding. Cost: two extra owner questions and one extra test commit. No rule was broken.
4. Setup rewrote `.claude/settings.json` of the repo: it set the marketplace copy of the plugin (`idea-to-code` of the user marketplace) to `true` (it was `false`) and added `extraKnownMarketplaces` for `emil-jacero/idea-to-code`, ref `stable`. The local file `.claude/settings.local.json` stayed `false` and wins; setup said so in its report. In a repo like this trial that holds the marketplace copy off on purpose, setup undoes the setting of the owner.
5. A rule conflict in the refine of a part-built change: after a plan gate the Idea phase says to push the branch (Push and draft of `skills/owner-gate/SKILL.md`), but the branch now holds the code of S1. The refine session wrote: "after a plan review it says to push the branch. The branch now also holds slice 1's code, which must not be pushed before the final result review. I will not push until that review." The text gives no rule for this case; the session chose to hold the push. Evidence: `git ls-remote origin` after the refine and the rest of the build shows `refs/heads/tally-extras` still at `d126178`.
6. The first message of the build named the flaw ("Heads-up ... will probably stop it") and the build still wrote S1 first. That is by design (S1 is independent), but the stop reached the owner only after S1 closed, 3 minutes later; for a flaw that the session sees at the start, the owner gets the question later than needed.

## Assumptions and limits

- The scenario of the draft pull request on a real forge was not reached: no forge exists here, and no session made a `gh` call.
- The planted flaw is one of the four cases (the Seam does not exist). The three other cases (contradicting scenarios, a task that needs a requirement changed, a slice that needs later code) were not run.
- The result gate was left open; the archive and the push after it were not tried.
- The Inbox thread was archived at the end with `resolve_message`, and the run folder `tally-extras` of the trial repo was removed.

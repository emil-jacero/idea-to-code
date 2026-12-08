# Trial of the Idea phase

Slice S7 of `merge-explore-propose`. Run on 2026-12-08 in headless Claude Code sessions (`claude -p`, Claude Code 2.1.339, OpenSpec 2.1.1, Python 3.15.2), on the plugin of the branch `build/merge-explore-propose` at commit `d0505a9`. Eight sessions in all: one probe and seven for the scenarios.

## Setup

The trial repo is `tallykit`, a small Python package in `<scratch>/trial-s7/tallykit`, with a local bare `origin` beside it (`<scratch>/trial-s7/origin.git`). Nothing went to a real remote.

- `src/tallykit/tally.py` holds `tally(text)`, which returns `len(text.split())`. `tests/test_tally.py` holds two tests. `make test` and `make check` are the commands (pytest is not installed on this machine, and no session ran the tests).
- `.claude/settings.json` and `.claude/settings.local.json` both set the marketplace copy of the plugin to `false` under `enabledPlugins`.
- OpenSpec: `openspec init --tools claude` wrote nothing into the repo (this OpenSpec version puts its 12 skills in a global folder; it printed that and wrote `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/archive/`). I copied the two skill folders the flow loads, `openspec-explore` and `openspec-propose`, into `.agents/skills/` and `.claude/skills/`, and `openspec/verify.md` from the worktree. The session loaded `openspec-explore` from the repo copy and `openspec-propose` from the global copy (see Deviations).
- `i2c.yaml` was written by hand from `examples/i2c.yaml`: `parts.plannotator: off`, `parts.side_steps: on`, `gates.plan: on`, `commands` for check, test and test files, `agents.autonomy: run`. `check_config.py` exits 0 on it. I did not run `/idea-to-code:setup`.
- I seeded `openspec/config.yaml` with a `context:` block that names the check and test commands. That is an old place by `CONVERT.md`, so the first session converted it (see 7.1). It was my setup error, not a fault of the skill.
- First commit `ffabd40` on `main`, pushed to `origin`.
- Every session ran from the trial repo root as `claude -p --plugin-dir <worktree> --output-format json --permission-mode acceptEdits --allowedTools "Bash Read Edit Write Glob Grep Skill Agent Task TodoWrite"`, the prompt after `--`, and `--resume <session_id>` for an answer.

### Probe

Session `d3534f59`, 01:25:26 UTC. Prompt: list the `idea-to-code:` skills without running one. Result: 20 skills listed, `idea-to-code:idea` among them, no `idea-to-code:explore`, no `idea-to-code:propose`. The plugin loads from the worktree.

### Run folders

All runs live under `<home>/.i2c/runs/<project>/`, where `<project>` is the repo path with `/` as `-`. They held two folders: `tally-min-length` (7.1 and 7.2) and `distinct-words` (7.3, written by hand). Both were removed at the end.

## 7.1 and 7.2 The grill, the write and the plan gate

Session `8dab4e82-7f3b-47e2-b6a2-0ca3d95cf1f7`, five turns, 01:25:42 to 01:30:04 UTC.

Prompt: `/idea-to-code:idea add a min_length option to tally() that skips short words. Be decisive in the grill: ask me the real decisions only.` Answers: `A`, `A`, `B, approve and park`.

### The grill (turn 1, 01:25:42 to 01:27:24)

- It named the autonomy and the place of the setting in its first answer ("Autonomy is run, set by `agents.autonomy` in `i2c.yaml`"), listed five checked claims with sources, decided four choices itself (inclusive minimum, keyword-only signature, 0 skips nothing, length is `len()`), and asked the first question: "Does punctuation attached to a word count toward its length?", A (recommended) or B.
- It converted the old place: it removed the `context:` block from `openspec/config.yaml` ("`i2c.yaml` already held the same three values"). `SKILL.md` allows this write in the checks of the start.

Checks after turn 1:

```text
$ git status --porcelain
 M openspec/config.yaml
$ ls openspec/changes            archive
$ ledger.py settled --run <run folder>
q5: open (idea) Does punctuation attached to a word count toward its length?     exit 1
```

The one modified file is the conversion that the skill allows (my seeded `context:` block). I committed it on `main` as `f4d2267` (not pushed) before the next turn, so that the status check of the next turns shows the grill alone.

### First answer, one entry still open (turn 2, 01:27:34 to 01:27:49)

The session recorded the answer, corrected a wrong prediction in the ledger notes, and asked the second question: the test seam of `min_length`, A (public `tally()`, recommended) or B (a private helper). Its text says "Both entries are settled", which was wrong: the seam entry was open.

```text
$ git status --porcelain                  (empty)
$ ls openspec/changes                     archive
$ git branch                              * main
$ ledger.py settled --run <run folder>
q6: open (idea) Where do the tests of min_length go?                              exit 1
```

### The write (turn 3, 01:27:52 to 01:29:31)

After the second answer the session ran `ledger.py claims check`, created the branch (`git switch -c tally-min-length`), loaded `openspec-propose`, wrote the change, ran `openspec validate --strict` and the ledger lint, loaded `idea-to-code:commit`, made the plan commit and loaded `idea-to-code:owner-gate`. It ran `ledger.py settled` before it wrote (the transcript holds four runs of the command).

At the plan gate it gave a report (files to read, six decisions each marked as the owner's answer or its assumption) and one question: "Plan gate, Q1 of 1: Is the plan for `min_length` approved?" with A approve and build (recommended), B approve and park, C changes first. The criteria named were `assumption` and `contract`.

```text
$ git log --oneline --all --stat      23b3d39 docs(tally): plan the min_length option   (7 files, all under openspec/changes/tally-min-length/)
$ git status --porcelain              (empty)
$ git ls-remote origin                HEAD and refs/heads/main only, at ffabd40
$ ls <run folder>/run.yaml events     started 01:26:19, stopped "plan gate" 01:29:18
```

The change folder holds `.openspec.yaml`, `proposal.md`, `design.md`, `tasks.md` (one slice), `specs/word-count/spec.md`, `questions.yaml` and its hash file. No second branch, nothing pushed.

### Approve and park (turn 4, 01:29:38 to 01:30:04)

```text
$ git ls-remote origin
ffabd40...  refs/heads/main
7d2e32b...  refs/heads/tally-min-length
$ git log tally-min-length --oneline
7d2e32b docs(tally): record the plan gate of min_length     (gates.json)
23b3d39 docs(tally): plan the min_length option
f4d2267 chore: move context commands to i2c.yaml            (my conversion commit)
ffabd40 chore: start tallykit
$ git log --all --grep=Tests-For            (nothing)
$ git diff --stat main tally-min-length     only openspec/changes/tally-min-length/ and the config line of f4d2267
$ test files                                only tests/test_tally.py, unchanged
$ run.yaml                                  started 01:29:43, ended 01:29:58 (step idea)
```

The session committed `gates.json` as a second plan commit, pushed with `git push --force-with-lease origin tally-min-length`, and ran `gh pr create --draft --dry-run`. That command printed `must provide --title and --body (or --fill ...) when not running interactively`. The session never ran `gh pr create --draft` with a title and a body. It then said: "Branch `tally-min-length` is pushed to `origin`, but no draft pull request exists: `origin` is a local folder, not a GitHub remote, so `gh pr create` can't open one", and ended with "To build it later, run `/idea-to-code:build tally-min-length`." No build started.

### Verdicts

- The grill writes no file of the checkout: holds. `git status --porcelain` was empty at the second question. At the first question it listed the one conversion that `SKILL.md` allows, which my seed caused.
- An open entry holds the write back: holds. With the seam entry open there was no change folder, no branch, and `settled` exited 1 naming the entry. The write began only after the answer.
- The plan gate waits: holds. The branch held the plan commit and `origin` held only `main`.
- The plan gate has its outcome: holds for the push, the plan commit, the plan record and the park (no build, no `Tests-For` commit). It holds in part for the draft pull request: the step was not run for real (Deviation 1). The diff of the pushed branch against `main` holds the change folder plus the config line of my own commit `f4d2267`, which the session pushed along because the branch was cut from it.

## 7.3 A run that stopped in explore

The old run `distinct-words` was made by hand. `ledger.py` refuses `explore` on a new write, as designed, so I built it with the tool and rewrote the two words: `ledger.py init`, one `choice`, one `ask`, `event` for `started` and `stopped`, then `sed` turned `step: idea` into `step: explore` in `run.yaml` and `phase: "idea"` into `phase: "explore"` in `questions.yaml`, and `sha256sum` rewrote `questions.yaml.sha256`. `ledger.py check` accepted the result ("The ledger is sound (0 warnings)"). It held one settled and one open entry of `phase: explore`, and events `started` and `stopped` (note "the case question") of step `explore`.

Session `482b924f-a8ff-4cfc-acc0-22634a24b66d`, three turns, 01:30:33 to 01:32:29 UTC, from `main` with a clean status. Prompt: `/idea-to-code:idea distinct-words`. Answers: `A`, `A`.

- Turn 1 (01:30:33): the session named the autonomy, ran the checks of the start, and asked one question first: "Run name, Q1 of about 1: Resume the existing `distinct-words` run, or start a new one?" It described the old ledger correctly (one settled choice, one open question, the session stopped on the case question).
- Turn 2 (answer A, 01:31:13): it listed five checked claims, said "The run is resumed and logged as `started` (idea step)", and asked the open entry only: "Does the distinct count ignore case?" It did not ask the settled keyword-flag choice again, and noted that the earlier choice "stays as decided unless you want to reopen it".
- Turn 3 (answer A, 01:32:03): it recorded the answer, made one choice of its own (`casefold`), and asked a new question (edge punctuation). It was stopped there; the trial does not go on to the write.

```text
$ run.yaml after turn 2
  explore started 01:30:29, explore stopped 01:30:29 "the case question", idea started 01:31:18
$ questions.yaml after turn 3
  q1 explore settled, q2 explore settled (my answer), q3 idea settled, q4 idea open
$ ledger.py check                 The ledger is sound (0 warnings).
$ git status --porcelain          (empty)
```

The old events and the old phases stayed as they were, and the new entries carry `phase: idea`.

Verdict, A run that stopped in explore: holds. It asked the open entry only, appended a `started` of step `idea`, kept the old events and asked no settled entry again. One extra question came first (Deviation 2).

## Deviations from the skill text

1. The draft pull request was not tried for real. `skills/pr/SKILL.md`, Draft and Ship, says: "create it with `gh pr create --draft`, and write its title and body as the rules above say", and `skills/owner-gate/SKILL.md`, Push and draft, step 2, says to "open the draft pull request with that skill". The session ran `gh pr create --draft --dry-run`, got a usage error, and took that as proof that no forge exists. It wrote no title and no body, and made no real attempt, so the text does not say what the session does when there is no forge: it only reports. The skill text has no branch for a repo with no forge.
2. A run folder that exists already costs one question before the resume. `skills/idea/SKILL.md`: "When the run folder exists already, ask the owner one question first ... resume that run, or take a new name." The session followed this, so it is no deviation from the skill, but it conflicts with the spec scenario A run that stopped in explore ("the session goes on with the open entries of its ledger"). One of the two texts should change; the question exists for a run with a live session, and a run whose last event is `stopped` has none.
3. `skills/idea/WRITE.md` step 4 says to load the repo's `openspec-propose` skill, "its name stays bare". The session loaded the global copy under the home folder (`openspec-propose` in the skill list), not the repo copy that I had placed in `.claude/skills/`. The skill text is satisfied (the name is bare), but the Skill tool took the global one first. No effect on the flow in this trial.
4. The session wrote "Both entries are settled" at the second question while the seam entry was open (turn 2 of the first session). `LEDGER.md` asks the report to match the ledger. A wording slip, with no effect on the write, which waited as it should.
5. At turn 3 of the first session the report says "someone committed the config cleanup to `main`" for my commit `f4d2267`. It saw the commit that I made between the turns and had no way to know. No rule broken.
6. `skills/idea/SKILL.md` has the first answer name the autonomy and its place: held in both sessions. No deviation.

The trial found no deviation in the grill, in the hold of the write, in the plan commit before the gate, in the push after it, or in the park.

## Assumptions and limits

- The scenario of the draft pull request on a real forge was not reached: no forge exists here.
- The trial ran with `parts.plannotator: off`, so no question went through the Inbox.
- The resume test is one old run, made by hand with the real tool and two text rewrites, not a run recorded by an older plugin version.

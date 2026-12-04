# Design

## Context

See `proposal.md` for the motivation. The facts that shape the approach:

- Explore and propose write three kinds of file today: the ledger under `openspec/explore/<name>/` (untracked, shown by `git status`), side-step files under a `mktemp -d` folder outside the repo, and glossary or decision-record files in the checkout (uncommitted).
- Only the conversation holds the path of a side-step folder and the facts that explore looked up. `skills/explore/SKILL.md` says so in its last step, and `skills/propose/SKILL.md` reads "in this conversation" in four places.
- `skills/research/SKILL.md` lets the research agent take "the next free two-digit number" of the change's `evidence/`. Two agents that start together read the same number.
- A folder that holds a `.gitignore` file with the one line `*` ignores itself. Checked on a scratch repo: `git status --porcelain` prints nothing for it, and `git clean -fd` and `git stash -u` leave its files in place.
- `git worktree list --porcelain` names the main checkout on its first `worktree` line, also when it runs in a linked worktree.
- The plugin has no test runner. Its checks are `maintainer/check_tree.py` (fixed phrases, retired strings, names, links) and `maintainer/check_page.py` (the page against `WORKFLOW.md`), and a trial run by hand. `workflow.html` holds 4,535 of at most 4,900 words.
- The reference for skill text is the skill `writing-for-agents`. The plugin does not ship it (`skills/CREDITS.md`).

## Goals / Non-Goals

**Goals:**

- Every working file of a run has one home that no other run writes.
- A run can stop after any step command before the build and go on in a new session, from files alone.
- Two side steps of one run never write the same folder.

**Non-Goals:**

- No step command lists or removes runs. The files of this change are enough for a later command to do both.

## Decisions

### One home for the run-folder rules: `skills/grilling/RUN.md`

The four step commands, `research`, `prototype` and `domain-modeling` all use the run folder. Its rules stand in one new reference file, `skills/grilling/RUN.md`, beside `LEDGER.md`. Each user points at it by name and states only its own branch: when it reads the file, and what it writes. The file holds the command that finds the folder, the layout, the form of `run.yaml`, the events, and the question for a run in work.

Alternatives: a new skill `idea-to-code:run-folder` (one more description in every session's context, for text that no person asks for by name); the text repeated in each step command (four copies of one meaning).

### The layout

```text
.i2c/
  .gitignore            the one line `*`
  runs/<name>/
    run.yaml
    questions.yaml      until propose moves it
    evidence/<nn>-<name>/   until propose moves it
    captures/           until propose writes them
    scratch/<name>/
  research/<name>/
```

The root is the main checkout. One shell call finds the run folder and makes `.i2c/.gitignore` when it is missing:

```sh
M=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
[ -f "$M/.i2c/.gitignore" ] || { mkdir -p "$M/.i2c" && printf '*\n' > "$M/.i2c/.gitignore"; }
echo "Run folder: $M/.i2c/runs/<name>"
```

Alternatives: `openspec/explore/<name>/` as today (untracked and visible, so each build asks about it as an unrelated change, and `git clean -fd` removes it); a line in the repo's own `.gitignore` (each repo then needs a set-up step, and a lone clone of a repo that lacks the line shows the folder).

### The name of the run folder

Explore derives `<name>` from the idea as its first act, before the lookup, because `run.yaml` gets its first event there. Propose renames the folder to the change name when the two differ. After propose, the run folder and the change folder carry one name, so the build and verify find the run folder from the change name with no lookup table.

### `run.yaml` is fixed facts and appended events

```yaml
name: "upload-retries"
created: 2026-12-02T10:00:00Z
events:
  - at: 2026-12-02T10:00:00Z
    step: explore        # explore | propose | build | verify
    event: started       # started | ended | stopped
    note: null           # for stopped: what the run waits for
```

The last event is the state. A step command appends and never rewrites. `stopped` is the flow's own word for an end before the last step: a gate that waits, a blocked build, a question that the owner has not answered when the session ends. After each write the file is parsed, as the ledger is.

The state is not a field that a command sets and clears, because a session that dies would leave it set for ever. With events, a dead session leaves a `started` with nothing after it. That is the same picture as a second session at work, and both get the same question to the owner.

Alternatives: derive the state from git and the change folder alone (it cannot say what a run waits for, and it says nothing before the change folder exists); a lock file per run (it needs a rule for a stale lock, which is the same question to the owner with one more file).

### Claims in the ledger, not in a second file

The ledger header gets a list beside `idea` and `idea_history`:

```yaml
claims:
  - claim: "The retry count is a constant in the upload job"
    mark: true                    # true | false | open
    source: "upload/job.py:42"    # a file and a line, or the folder of a side step
    read_at: "3f2a9c1"            # the commit of the checkout at the read
```

An entry gets one more field, `evidence`, the folder of the side step that settled it, relative to the folder that holds the ledger (`evidence/01-retry-backoff`), else `null`. The path is relative so that it holds after propose moves the ledger and the evidence together.

Propose and a resumed explore check each claim with a file source: `git diff --quiet <read_at> -- <file>`, which compares the commit with the working tree. A file that differs, or a `read_at` that the repo does not hold, means a new lookup. That command exits 0 for a file that git does not track, whatever the file holds. So the check first runs `git ls-files --error-unmatch -- <file>`, and a claim whose source file git does not track is looked up again at every check. One file keeps one parse check and one move.

Alternative: a `facts.md` beside the ledger (free text has no form that a re-check can read, and a second file can fall out of step).

### A changed mark stops propose

When a new lookup gives another mark, the decisions that rested on the claim may no longer hold, and no field says which entries those are. Propose writes nothing, names the claim, and names `/idea-to-code:explore <name>`, which resumes the run. Explore then asks what the changed fact opens.

### The session names every side-step folder

The session creates the folder with `mkdir` (no `-p` on the last part, so a name that exists fails), writes the `evidence` field of the entry, and gives the full path to the side step in its brief. The side step never picks a number or a name. One writer per `evidence/` folder removes the race.

Kept or temporary is the session's choice before the start: a side step that the grill or propose starts to settle an entry or a claim is kept, and anything else is temporary. A temporary folder that is cited later moves into `evidence/` under the next free number.

A prototype that serves no run keeps today's temporary folder outside any repo. It is throwaway, and no run folder exists to hold it.

### Which side steps run in the background

A research run and a runnable check need no owner, so each may be a background sub-agent, and several may run at once. A logic demo and a UI prototype exist to be driven by the owner, and a UI prototype binds a port, so they run in the foreground, one at a time. The entry of a running side step stays `open`, and the grill asks only questions that the frontier allows without it.

The UI prototype's detached worktree moves from "inside the scratch folder" to a `mktemp -d` folder outside the repo, because its folder is now inside the checkout, and a worktree inside a checkout is a known cause of a checkout failure (`skills/slice-build/CHECKS.md`). Its patch, screenshots and note go to the folder that the session named.

### Captures are files with a target line

A capture in `captures/` is one Markdown file. Its first line is `Target: <path of the repo file>`, or `Target: ADR folder` for a decision record, and the rest is the text in the form of that file. Propose writes each one into its target and deletes the capture file. A decision record takes its number at that write, so two explores cannot take one number while they wait. The files that propose writes are uncommitted files written for the change, and the build asks about them as it does today.

A capture waits only while propose can still write it: in explore, and in propose until propose has written the captures. In propose after that step, in build and in verify, and outside a run, `domain-modeling` keeps its rule "write at once", because no later step reads `captures/`.

### No rule for a ledger at the old path

No skill reads `openspec/explore/` after this change, and the tree check retires the string in `skills/`. The plugin is new, and a run that is open at the update is moved with one `mv` line that `README.md` gives. A rule in two step commands for a path that soon holds nothing would stay in every later read of those commands.

### Skill text is written against `writing-for-agents`

Each task that edits a file under `skills/` loads the `writing-for-agents` skill first. Where the session does not list it, the build asks the owner for it and does not write the text without it. The points that the tasks check: each step ends on a completion criterion that can be checked, one meaning has one home, text that only some runs need sits behind a pointer that names those runs, and a new rule replaces the text that it makes false and is not added beside it.

## Risks / Trade-offs

- [A session in a linked worktree writes to a folder outside its own tree] → `RUN.md` gives the one command that finds the folder, and every pointer names that command.
- [Text grows in step commands that are already long] → the rules stand in `RUN.md`. Each step command gets one pointer and its own event lines.
- [`workflow.html` has 365 words left] → each slice replaces page text where it can, and runs `check_page.py`.
- [A model forgets the `ended` event] → the next step command then asks the owner one question. The cost is one question, never a wrong write.
- [A tool of a repo walks into `.i2c/`] → the folder starts with a dot, which most build, test and lint tools skip. The trial runs the checks of the trial repo with a run folder in place.
- [A claim with no file source is never checked again] → its source is a side-step folder, which holds the command that settles it once more.

## Migration Plan

Merge, then release a new `version` in both manifests. A run that is open at the update: `mkdir -p .i2c/runs/<name> && mv openspec/explore/<name>/questions.yaml .i2c/runs/<name>/`, and then any step command makes `run.yaml` and `.i2c/.gitignore`.

## Slices

### S1: The run folder and its state
Delivers: scenarios Explore starts a run, Propose starts a run with no explore, Session in a linked worktree, First run in a repo, The change gets another name than the idea, Explore ends, Propose waits at the plan gate, The file parses after each write, A second session starts on the same run, A session ended without an event, Verify has passed (text only; S5 runs them)
Seam: the text of `skills/grilling/RUN.md` and of the four step commands, checked by `maintainer/check_tree.py` (check 10 and the fixed phrases)
Depends on: none
Done when: `RUN.md` holds the command, the layout, the form of `run.yaml` and the question for a run in work; each step command points at it and names its events; a scratch copy of the tree with the pointer removed from one step command fails the tree check

### S2: The ledger in the run folder
Delivers: scenarios The first question of explore, Propose moves the ledger, No skill names the old path, A claim checked in the code, Propose in a new session, Several runs wait for propose, The source did not change, The source changed and the claim holds, The mark changed, The owner resumes, The owner takes a new name (text only; S5 runs them)
Seam: the text of `skills/grilling/LEDGER.md`, `skills/explore/SKILL.md` and `skills/propose/SKILL.md`, checked by `maintainer/check_tree.py`; `examples/questions.yaml` parses
Depends on: S1
Done when: no file under `skills/` holds `openspec/explore/` or binds propose to the session of the explore; the tree check fails on a scratch copy that holds the old path; `examples/questions.yaml` shows `claims` and `evidence` and parses

### S3: Side steps
Delivers: scenarios A claim settled by a side step, The path holds after the move, An assumption shows up in propose, A finding overturns a settled entry, Two research runs at once, The report of a side step, A side step of explore, A side step before propose has moved the ledger, A side step after propose has moved the ledger, Background reading in explore, A temporary note is cited later, Research with no run, Evidence of explore reaches the change, The grill goes on during research, Two UI prototypes, A UI prototype ends (text only; S5 runs them)
Seam: the text of `skills/research/SKILL.md`, `skills/prototype/` and the side-step lines of `skills/grilling/SKILL.md`, `skills/explore/SKILL.md` and `skills/propose/SKILL.md`, checked by `maintainer/check_tree.py`
Depends on: S2
Done when: no file under `skills/` sends a side step of a run to a `mktemp` folder or lets a side step pick its number; the fourth fast-path check of propose no longer stops on an open assumption; the tree check passes

### S4: Captures wait in the run folder
Delivers: scenarios A term is captured in explore, Propose writes the captures, Explore ends with no change, A term is captured in build or verify, A term is captured outside a run (text only; S5 runs the first three)
Seam: the text of `skills/domain-modeling/SKILL.md` (After a write) and of `skills/propose/SKILL.md`, checked by `maintainer/check_tree.py`
Depends on: S1
Done when: in explore, and in propose until propose has written the captures, `domain-modeling` writes a capture file with its `Target:` line, propose has a step that writes each capture, and `slice-build` still asks about the files that propose wrote

### S5: Trial of two runs side by side
Delivers: the scenarios of S1 to S4, run by hand
Seam: a trial repo, run by hand
Depends on: S1, S2, S3, S4
Done when: two explores run in two sessions of one trial repo, one with two background research runs and a runnable check; one session ends, and propose for its run starts in a new session; the findings stand in `evidence/trial.md` of this change folder

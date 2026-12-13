## Context

See `proposal.md` for why. The facts this design rests on were read on 2026-12-13, with `main` at 84e30c5:

- No body of the nine open pull requests named its run or its thread. The branch carries the change name. The spec names a thread `<project>/<run>`, but only one of the six open threads of the project had that form. One thread, "Ledger/Capture system", held six pull requests. See `evidence/01-pr-thread-survey/README.md`.
- The Inbox can list the pull requests of a thread on its row. A bare `#N` in a message adds nothing to that list, and only the person or an agent that wrote in a thread can change it. See `evidence/03-backfill/README.md`.
- GitHub draws a quote that starts with `[!NOTE]` as a note box with an icon. See `evidence/02-github-note-box/README.md`.
- The squash commit of a pull request takes its title and the messages of its commits, never its body. So the box never reaches the default branch, and a run name in the title would reach the changelog.
- `run.yaml` records no thread today (`skills/grilling/RUN.md`), so a later session cannot name the thread of its run.
- Session names with a space already work: `claude --name` takes a display name, and live sessions carry names like "PR Rewrite". See `evidence/04-session-names/README.md`.
- The eight open pull requests of runs got the box by hand during this run (`evidence/03-backfill/README.md`). This change makes the box a rule for every new pull request.

## Goals / Non-Goals

**Goals:**

- One name from the thread to the branch: the thread carries the run name, a short title, and the run folder, the change and the branch carry its kebab form.
- Every pull request of a run names its thread first, in a box that stands out on GitHub.
- Every thread lists the pull requests of its run.
- A later session (build, verify, Ship) can write the box from `run.yaml` alone.

**Non-Goals:**

- No change to commit messages, PR titles or the changelog.
- No step that writes several changes from one run. A run cut into several changes records its part, nothing more.
- No rename of threads that exist, and no conversion of old `run.yaml` files. A run with no `thread` record gets the box with its run name.
- No change to the planned context system (#56 to #61). Its conversion can take the `thread` record.

## Decisions

See `decisions.md`.

## Risks / Trade-offs

- [The build runs before #64, which changes how text slices build] → Each slice has tests of its command, so no slice needs a word test; the skill texts are read by verify. #64 and the other open PRs resolve their conflicts with this change.
- [The `name` command cannot see the names of open Inbox threads] → The Inbox refuses a taken name with `thread_name_taken` when the thread is created. The session then asks the name question again.
- [A session that rewrites a body at Ship may drop the box] → The pr skill takes the box from `ledger.py block` at the draft and at Ship, and the Done when check of the body looks for it.
- [Run names of 3 words can say less about a change than today's change names] → The box and the change folder carry the detail. The owner chose short names.
- [Rollback] → Every part is a skill text or a new command. Reverting the squash commit restores the old forms, and a `run.yaml` with the new blocks still parses for the old tool.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The name check | the command line of `skills/ledger/ledger.py name`, run on a scratch git repo with branches, change folders and a scratch home folder of run folders | the kebab form, each limit, an empty form, each place that holds a name, and that an archived change does not count | whether the Idea phase asks the name question and suggests three names | git, real, in a temporary folder |
| The run record | the command lines of `ledger.py thread` and `ledger.py part`, run on a scratch run folder, and the `run.yaml` they leave | each block, its place before `events`, the events kept byte for byte, a second call, each refusal | whether a session records its thread when it creates it | the file system, real, in a temporary folder |
| The PR box | the command line of `ledger.py block`, run on a scratch run folder | each line of the box: thread, run, part, `after` and the refusal without `--after-pr` | where the pr skill puts the box, and how GitHub draws it (settled once by the evidence of the note box) | none |
| The worker name | the command line of `skills/chief-of-staff/start_worker.py --print`, as `maintainer/test_start_worker.py` runs it today | a short title taken, a name over the limit refused with exit 2, and the start line that holds the name | how well the chief of staff picks a name | `ledger.py`, real; `claude` is not started |
| The skill texts | Not proven by a test | none | The owner chose no word tests for the skill texts: verify reads the name question, the thread name, the box at the draft and at Ship, the thread's list of pull requests and the change name against the specs | none |

## Interface sheet

Settled at Program design.

### The name check

- Command: `python3 skills/ledger/ledger.py name --title "<title>" [--new] [--root <repo>]`.
- Input: the title as the owner or the session writes it. `--root` names the checkout, the current folder by default.
- Result: on exit 0, one line with the kebab form, such as `pr-rewrite`.
- Errors: exit 1 with one line that names the limit (`more than 3 words`, `more than 24 characters`, `gives no name`) or, with `--new`, the place that holds the name (`branch pr-rewrite`, `change folder openspec/changes/pr-rewrite`, `run folder <home>/.i2c/runs/<project>/pr-rewrite`). Exit 2 for a wrong call.
- Order: the Idea phase calls it with `--new` before it creates the run folder and the thread. The start script calls it without `--new`.
- Hidden: the ASCII fold, the word split and the lookup of branches, change folders and run folders.

### The run record

- Commands: `ledger.py thread --run <run folder> --name "<thread name>" [--id <thread id>]` and `ledger.py part --run <run folder> --number <n> --of <total> [--after <change>]`.
- Result: exit 0 and one line that names the block and the file. `run.yaml` holds `thread: {name, id}` and `part: {number, of, after}` before `events`; `id` and `after` are `null` when not given.
- Errors: exit 1 and nothing written for an empty name, a number below 1 or above the total, a total below 2, or a number above 1 with no `--after`. Exit 2 when the folder holds no `run.yaml`.
- Order: `thread` after the first event of the run, when the session creates or joins the thread, and again when it learns the id. `part` once per change of a cut run, in the run folder of that change.
- Hidden: the lock on the run folder and the check that every other key and every event stay as they were.

### The PR box

- Command: `ledger.py block --run <run folder> [--after-pr <number>]`.
- Result: two lines on exit 0. The first is `> [!NOTE]`. The second is `> **Thread:** <thread name>`, or `> **Run:** <name>` when `run.yaml` holds no thread, followed by ` · **Part:** <n> of <total>` for a part, and `, after #<number>` for a part after the first.
- Errors: exit 1 and nothing printed for a part after the first with no `--after-pr`, and for a run with no thread and no name. Exit 2 when the folder holds no `run.yaml`.
- Order: the pr skill runs it before it writes a body, at the draft and at Ship. For a part, the session first finds the pull request of the change before it with `gh pr list --head <after>`.
- Hidden: how the record is read.

### The worker name

- Command: `python3 skills/chief-of-staff/start_worker.py [--print] --name "<run name>" ...`, with its other options as today.
- Errors: exit 2, with the line of `ledger.py name`, when the name check refuses the name. Every other exit code stays as today.
- Hidden: the call of `ledger.py name` beside it, in `../ledger/`.

### The skill texts

- `skills/idea/SKILL.md`, Start the run: the name from the owner's words, or one question in the chat with three names that pass `name --new`; then the thread with that name and `ledger.py thread`.
- `skills/inbox/SKILL.md`, The thread: the thread carries the run name with no project part, keeps the owner's name when it passes the check, is never renamed at the write stage, and lists the pull requests of the run from the first message after the draft opens (`pulls`).
- `skills/pr/SKILL.md`: the body starts with the output of `ledger.py block`; the box is not counted against the word cap; Ship keeps it first; the Done when check looks for it.
- `skills/idea/WRITE.md` and `skills/grilling/RUN.md`: the change takes the run name; the rename at the write stage applies only to a part of a cut run, which records its part with `ledger.py part`; `run.yaml` holds `thread` and `part`; the thread of a run of the workspace carries the run name.
- `skills/ledger/SKILL.md`: the four new commands.
- `skills/chief-of-staff/SKILL.md` and `skills/worker/SKILL.md`: the name of a worker is a run name; the start line of the chief of staff shows `--name "<run name>"`.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How a run gets its name: optional in the input, three suggestions in the chat, at most 3 words and 24 characters, the kebab form for the folder and the branch. In `docs/reference/idea.md`.
- The box at the top of a pull request of a run, with the thread and the part. In `docs/reference/ship.md`.
- The commands `name`, `thread`, `part` and `block` of the ledger tool. In `docs/reference/README.md`, where it lists the commands of the tool.

### Changed

- The name of a thread: search for `<project>/<run>`, `<workspace>/<name>` and `named after the run`.
- The name of a run folder: search for `short name of the idea`.
- The rename of the run folder at the write stage: search for `renames the run folder`.
- The name of a worker session: search for `<project>/<run or session>` and `feat-example`.

### Retired

- `<project>/<run>` as the form of a thread name.
- `<workspace>/<name>` as the form of the thread of a run of the workspace.
- `<project>/<run or session>` as the form of the name of a worker session.

### Removed

none

## Slices

### S1: A run takes a short name and records its thread

Delivers: ledger-tool "The tool checks a name and gives its kebab form", "A new name is checked against the names taken", "The run records its thread and its part" (the thread); idea-phase "The owner may give the name of a run", "The name of a change is checked when the run takes it"; plannotator-inbox "One name for a run's thread, folder and card"; run-folder "Each run has one run folder", "A run of the workspace has its run folder".
Seam: The name check; The run record; The skill texts
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_idea_skill.py, maintainer/test_inbox_skill.py, maintainer/test_workspace_routing.py
Depends on: none
Done when: on a scratch repo, `ledger.py name --title "PR Rewrite" --new` prints `pr-rewrite`, refuses a title of four words and a title held by a branch, and `ledger.py thread` writes the thread into `run.yaml` with its events unchanged.
Evidence: evidence/01-pr-thread-survey/README.md, how threads, runs and branches are named today; evidence/04-session-names/README.md, names with a space in sessions (outside tool)

### S2: The box at the top of a pull request and the thread's list

Delivers: pull-request "A pull request of a run names its thread at the top", "The box keeps its place at Ship and is not counted"; ledger-tool "The tool prints the box of a pull request" (thread and run); plannotator-inbox "The thread lists the pull requests of its run".
Seam: The PR box; The skill texts
May affect: maintainer/test_inbox_skill.py, maintainer/test_repo_block.py, maintainer/test_idea_skill.py
Depends on: S1
Done when: `ledger.py block` prints the note box with the thread for a run that holds a thread record and with the run name for a run that holds none.
Evidence: evidence/02-github-note-box/README.md, how GitHub draws the note box (outside tool); evidence/03-backfill/README.md, that a bare mention adds no pull request to a thread (outside tool)

### S3: The change takes the run name, and a part names its place

Delivers: idea-phase "The change takes the run name"; run-folder "The run folder carries the name of the change"; ledger-tool "The run records its thread and its part" (the part), "The tool prints the box of a pull request" (the part); pull-request "A pull request of a part names its place".
Seam: The run record; The PR box; The skill texts
May affect: maintainer/test_ledger.py, maintainer/test_idea_skill.py, maintainer/test_ledger_skill.py
Depends on: S2
Done when: `ledger.py part --number 4 --of 6 --after context-artifacts` writes the part into `run.yaml`, refuses a part out of range, and `ledger.py block --after-pr 58` then prints `Part: 4 of 6, after #58`.
Evidence: evidence/01-pr-thread-survey/README.md, the six parts of one run and their bases

### S4: A worker takes a short name

Delivers: chief-of-staff "The name of a worker session has one form", "A worker session is started by the start script", "A worker opens its thread first".
Seam: The worker name; The skill texts
May affect: maintainer/test_start_worker.py, maintainer/test_chief_of_staff_skill.py, maintainer/test_worker_skill.py
Depends on: S1
Done when: `start_worker.py --print --name "Feat example"` prints the start line and exits 0, and `--name "Upload retries with backoff"` exits 2 with the limit of 3 words.
Evidence: evidence/04-session-names/README.md, names with a space in sessions (outside tool)

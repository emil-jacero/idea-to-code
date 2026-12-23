# The run folder

A **run** is one piece of work on its way through the four step commands: idea, build, verify and ship. Its **run folder** holds the working files of the run that no commit carries, and `log.jsonl`, the log of the run: its questions, decisions, claims and events, which the skill `idea-to-code:context` writes and reads. No other run writes into it. Read this file when a step command names the run folder, or when a side step of a run needs its folder.

## The name

`<name>` is the kebab form of the run name, a short title of at most 3 words and 24 characters, that `context-print name --title "<title>"` prints. The Idea phase takes the run name as its first act and checks it with `context-print name --title "<title>" --new`. With the Inbox switch on, the Idea phase creates the thread with that name before it makes the run folder. The change takes the run name, so build and verify find the run folder under it. Only a part of a cut run takes a name of its own, and the write stage then gives its run folder that name (The rename at the write stage).

## Find the run folder

From any folder of the checkout, run these four lines in one shell call, with the `<name>` of the run. The third line brings a run folder of the old place over, when the run has one there and none in the new place (A run from before the update):

```sh
G=$(git rev-parse --path-format=absolute --git-common-dir); W=$(git config --file "$G/config" core.worktree); if [ -n "$W" ]; then M=$(cd "$G" && cd "$W" && pwd); else case "$G" in */.git) M=${G%/.git} ;; *) M=$(git rev-parse --show-toplevel) ;; esac; fi
P=$(printf '%s' "$M" | tr / -); N="$HOME/.i2c/runs/$P/<name>"; O="$M/.i2c/runs/<name>"
if [ ! -e "$N" ] && [ -d "$O" ]; then mkdir -p "${N%/*}" && if [ -w "$M/.i2c/runs" ] && mv "$O" "$N" 2>/dev/null; then V=moved; else mkdir -p "$N" && cp -R "$O/." "$N/" && V=copied; fi && echo "Old run folder $V: $O -> $N"; fi
echo "Run folder: $N"
```

`M` is the root of the primary checkout of the repo, also in a submodule and in a repo made with `--separate-git-dir`, so every session of the repo, in any linked worktree, finds the same run folder. When the config of the git folder that all worktrees share sets `core.worktree`, as git does for a submodule, `M` is the folder that key names, a path relative to that git folder: the root of the submodule's checkout, also in a linked worktree of the submodule. Otherwise, when that git folder is a `.git` folder, `M` is the folder that holds it. When that git folder stands elsewhere, as in a repo made with `--separate-git-dir`, `M` is the top of the checkout that git gives.

`P` is the project part: the full path of `M` with each `/` turned into `-`. Two checkouts at different paths give two projects, also when their folders have one name. The run folder `N` stands under the home folder of the person, outside every checkout and every linked worktree, so the lines write nothing in the repo.

Use the full path of the `Run folder:` line as `--run` of every command of the context skill. When that folder holds no `log.jsonl`, create the folder with `mkdir -p`, then run `context-print resume` and `context-record add event --kind started --step <step>` for this step command: the event is the first record of the log, and a new run has no run in work to check. Done when the `Run folder:` line is printed and the folder holds `log.jsonl`.

## A run from before the update

An earlier version of the plugin kept the run folder at `.i2c/runs/<name>/` under the root of the primary checkout. The third line brings such a folder over when the new place holds no folder of that name:

- When the session can write the `.i2c/runs` folder of the primary checkout and the move works, the line moves the folder to the new place.
- When it cannot, or when the move fails, the line copies the folder and leaves the old one.
- Either way it prints the old and the new path on one `Old run folder` line. Tell the owner both paths in your next message, sent with `context-send say` while the run has a thread.
- When both places hold the run, the line changes nothing, and the run folder in the new place is used. The old folder stays as it is. The owner removes it by hand.

A step command then finds the run folder of the name it picks, and that brings an old run over.

The lines do not touch `.i2c/.gitignore` of an earlier version. The owner removes the old `.i2c/` by hand when no run is left in it.

## List the runs

To list the runs that hold a log, in the new place and in the old place, run the first line of Find the run folder and this line in one shell call. It prints each run name once; a run that stands in both places is listed once:

```sh
P=$(printf '%s' "$M" | tr / -); for D in "$HOME/.i2c/runs/$P" "$M/.i2c/runs"; do for F in "$D"/*/log.jsonl; do [ -f "$F" ] && basename "${F%/*}"; done; done | sort -u
```

A run waits for the write stage when its `Last event:` line, from `context-print resume`, names the step `idea` and a kind other than `ended`. With one such run and no name in the input, the write stage takes it. With several, it asks the owner one question that lists them. The question goes in the chat, because no run is picked yet and so no thread exists, and it comes before any write, so it gets no `question` record.

## A run with an old ledger

A run at work from before the log holds an old ledger and an old run file. Run `context-convert` once for it, as the `idea-to-code:context` skill says, and go on from the log. The step command that resumes it writes a new `started` event, and the converted events stay as the converter wrote them.

## A run of the workspace

A run of the workspace (`WORKSPACE.md`) has a run folder like any run, and it needs no git. The project of a run of the workspace is the path of the workspace folder, also when that folder is a plain folder with no git: `M` is the folder that the session started in. Run this one line in place of the four lines of Find the run folder, with the `<name>` of the run:

```sh
M=$(pwd -P); P=$(printf '%s' "$M" | tr / -); N="$HOME/.i2c/runs/$P/<name>"; mkdir -p "$N"; echo "Run folder: $N"
```

The run folder of a run of the workspace holds `log.jsonl`, and the rest of this file holds for it (A run in work, the layout, The events). The run writes no change folder, so its write stage runs no `check --change`, writes no `decisions.md` and renames no run folder: the log stays in its run folder.

### The thread of a run of the workspace

The thread of a run of the workspace carries the run name, a short title with no workspace part, as the thread of any run does, and the run folder takes its kebab form.

## The layout

```text
<home>/.i2c/
  runs/<project>/<name>/
    log.jsonl           the log of the run, never moved
    evidence/<nn>-<name>/   until the write stage moves it
    captures/           until the write stage writes them
    inbox/<thread id>.jsonl   the raw lines of a linked thread, from `context-inbox`
    compactions/        one file per compaction, from the hook after a compaction
    scratch/<name>/
  research/<project>/<name>/
```

`<home>` is the home folder of the person, and `<project>` is `P` of Find the run folder. The folder stands outside every repo, so no repo needs a `.gitignore` line for it.

This file holds the rules of the events, and of `evidence/` and `scratch/` (The folder of a side step). The context skill holds the rules of the log, and each other item has its rules in the file of the step or the skill that writes it. The hook after a compaction writes `compactions/`, and nothing removes its files.

## The events

The state of a run is its `event` records. Each is written with `context-record add event`, never by hand, and none changes or goes: the newest event whose kind is `started`, `ended` or `stopped` is the state of the run, and `context-print resume` prints it as `Last event:`.

- `--kind started --step <step>`: the step command starts, after the check of A run in work. `<step>` is `idea`, `build`, `verify` or `ship`.
- `--kind ended --step <step>`: the last step of the step command is done.
- `--kind stopped --step <step> --note "<text>"`: the step command ends before its last step. The note says what the run waits for: a gate that waits for the owner, a blocked build, a question that the owner has not answered, the step that the owner named next.
- `--kind autonomy --value step|run`: the value of the run, as `AUTONOMY.md` says.
- `--kind thread --thread <thread id> --name "<thread name>"`: the Inbox thread of the run, written at the first send, as the `idea-to-code:inbox` skill says. A run from before the log holds none.
- `--kind rename --name <change>` and `--kind part --number <n> --of <total> [--after <change before it>]`: The rename at the write stage.

Pass `--session "$CLAUDE_CODE_SESSION_ID"` to `started` and `stopped`, so that a hook finds the events of a session. Each run of a step command writes one `started`, and when it ends one `ended` or one `stopped`. A step command that goes on in the same session after its `stopped` (the owner answers a gate there) writes a new `started` first. Done when `context-record add event` exits 0.

## A run in work

Before any other write of the step command, run `context-print resume` and read its `Last event:` line. When it is `ended` or `stopped`, write a `started` event and go on. When it is `started`, another session can be at work on the run, or a session ended with no event. Only the owner knows which. Put one question to the owner, in the form of The question in [SKILL.md](SKILL.md): go on, or stop. Give the time and the step of that event in the background, and recommend stop.

- Stop: write nothing, and end the step command.
- Go on: write a new `started` event, and run the steps.

The question comes before any write, so it gets no `question` record.

## The folder of a side step

A **side step** is a research run or a prototype that a step command starts to settle a fact. The session that runs the step command names the folder of each side step; the side step never picks a number or a name. Before the side step starts:

1. Pick kept or temporary. A side step that settles a question, a decision or a claim of the log is kept. Every other side step is temporary, for example background reading that the owner asked for.
2. Create the folder with `mkdir`, with no `-p` on its last part, so that a name that exists fails. `<name>` is a short name of the side step in kebab-case.
   - Kept: `evidence/<nn>-<name>/` in the run folder until the write stage has moved the evidence, in the change folder after that. `<nn>` is the next free two-digit number of that `evidence/` folder, `01` in an empty one. When `mkdir` fails, take the next number.
   - Temporary: `scratch/<name>/` in the run folder.
3. For a kept folder, write its path, relative to the folder that holds `evidence/` (`evidence/03-retry-backoff`), into the `evidence` of the question (an item of `context-send ask`) or the `--evidence` of the decision that the side step settles, or into the `source` of the claim.
4. Give the side step the full path of the folder in its brief.

Done when the folder exists and the brief names its full path.

The side step writes its files only into that folder. It writes no record of the log and commits nothing. When it reports, the session writes the finding into the log. Several side steps of one run can be at work at once, each in its own folder.

When a later record cites a folder under `scratch/`, move that folder into `evidence/` under the next free number, as step 2 says for a kept folder, and write the new path into a later `claim` that names the old one, or into the `evidence` (`--evidence` of a command) of the record that cites it. A folder under `scratch/` that nothing cites stays in the run folder: the write stage moves only `evidence/`.

## The rename at the write stage

The change takes the kebab form of the run name, and the run folder keeps its name. Only a part of a cut run takes a name of its own: the write stage renames the run folder to the change name for it, after the change name is fixed and before its next write to the run:

1. `mv "<run folder>" "<parent of the run folder>/<change>"` (the parent is `${N%/*}` of Find the run folder). The log goes with the folder, and no file moves out of it.
2. With the new path as `--run`, write `context-record add event --kind rename --name <change>`.
3. With the same path, write the part: `context-record add event --kind part --number <n> --of <total> [--after <change before it>]`.

The earlier events stay as they are. When a folder of the change name exists already, rename nothing, and put it to the owner as one question in the form of The question, with `context-send ask`. Done when the run folder is named `<change>` in the same parent, no folder of the first name is left, and the log holds the `rename` event. The thread and the Board card keep the run name, as the `idea-to-code:inbox` skill says.

## The run folder stays

The run folder stays after the last step of the flow, also after verify has passed: it is the record of the run. Only the owner removes a run folder, by hand.

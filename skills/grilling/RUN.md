# The run folder

A **run** is one piece of work on its way through the four step commands: explore, propose, build and verify. Its **run folder** holds the working files of the run that no commit carries, and `run.yaml`, the state of the run. No other run writes into it. Read this file when a step command names the run folder, or when a side step of a run needs its folder.

## The name

`<name>` is the short name of the idea in kebab-case. Explore takes it as its first act; propose on the fast path takes a short name of the work. Build and verify use the change name, because propose gives the run folder the name of the change (The rename at propose).

## Find the run folder

From any folder of the checkout, run these three lines in one shell call, with the `<name>` of the run:

```sh
G=$(git rev-parse --path-format=absolute --git-common-dir); W=$(git config --file "$G/config" core.worktree); if [ -n "$W" ]; then M=$(cd "$G" && cd "$W" && pwd); else case "$G" in */.git) M=${G%/.git} ;; *) M=$(git rev-parse --show-toplevel) ;; esac; fi
[ -f "$M/.i2c/.gitignore" ] || { mkdir -p "$M/.i2c" && printf '*\n' > "$M/.i2c/.gitignore"; }
echo "Run folder: $M/.i2c/runs/<name>"
```

`M` is the root of the checkout of the repo, also in a submodule and in a repo made with `--separate-git-dir`. In a linked worktree, `M` is the root of the primary checkout, so every session of the repo, in any worktree, finds the same run folder. When the config of the git folder that all worktrees share sets `core.worktree`, as git does for a submodule, `M` is the folder that key names, a path relative to that git folder: the root of the submodule's checkout, also in a linked worktree of the submodule. Otherwise, when that git folder is a `.git` folder, `M` is the folder that holds it. When that git folder stands elsewhere, as in a repo made with `--separate-git-dir`, `M` is the top of the checkout that git gives. So the run folder never lands inside a git folder. The second line writes `.i2c/.gitignore` with the one line `*` when it is missing: the folder then ignores itself, `git status` lists nothing under it, and the repo needs no line of its own.

Use the full path of the `Run folder:` line for every read and write of the run. When that folder holds no `run.yaml` (it does not exist, or holds only a ledger that the owner moved there by hand), create it with `mkdir -p`, then run `ledger.py event` with `--event started` for this step command: it writes `run.yaml` with `name`, `created` and that event, and a new run has no run in work to check. Done when the `Run folder:` line is printed and the folder holds `run.yaml`.

## The layout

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

This file holds the rules of `run.yaml`, and of `evidence/` and `scratch/` (The folder of a side step). Each other entry has its rules in the file of the step or the skill that writes it.

## run.yaml

```yaml
name: "upload-retries"
created: 2026-12-02T10:00:00Z
events:
  - at: 2026-12-02T10:00:00Z
    step: explore        # explore | propose | build | verify
    event: started       # started | ended | stopped
    note: null           # for stopped: what the run waits for
```

`created` is a fixed fact, and `name` changes only at The rename at propose. `events` is the last key. The `ledger.py event` command of the `idea-to-code:ledger` skill is the only writer of `run.yaml`: it appends one event at the end, takes the time from its clock, and parses the file after the write. No one edits the file by hand, and no event is changed or deleted. The last event is the state of the run.

- `started`: the step command starts, after the check of A run in work.
- `ended`: the last step of the step command is done.
- `stopped`: the step command ends before its last step. `note` says what the run waits for: a gate that waits for the owner, a blocked build, a question that the owner has not answered, the step that the owner named next.

Each run of a step command runs `event` for one `started`, and when it ends, for one `ended` or one `stopped`. `stopped` needs `--note`. A step command that goes on in the same session after its `stopped` (the owner answers a gate there) runs `event` for a new `started` first. Done when `event` exits 0.

## A run in work

Before any other write of the step command, read the last event of `run.yaml`. When it is `ended` or `stopped`, run `event` for `started` and go on. When it is `started`, another session can be at work on the run, or a session ended with no event. Only the owner knows which. Put one question to the owner, in the form of The question in [SKILL.md](SKILL.md): go on, or stop. Give the time and the step of that event in the background, and recommend stop.

- Stop: write nothing, and end the step command.
- Go on: run `event` for a new `started`, and run the steps.

The question comes before any write, so it gets no ledger entry.

## The folder of a side step

A **side step** is a research run or a prototype that a step command starts to settle a fact. The session that runs the step command names the folder of each side step; the side step never picks a number or a name. Before the side step starts:

1. Pick kept or temporary. A side step that settles an entry of the ledger or a claim is kept. Every other side step is temporary, for example background reading that the owner asked for.
2. Create the folder with `mkdir`, with no `-p` on its last part, so that a name that exists fails. `<name>` is a short name of the side step in kebab-case.
   - Kept: `evidence/<nn>-<name>/` in the folder that holds the ledger: the run folder until propose has moved the ledger, the change folder after that. `<nn>` is the next free two-digit number of that `evidence/` folder, `01` in an empty one. When `mkdir` fails, take the next number.
   - Temporary: `scratch/<name>/` in the run folder.
3. For a kept folder, write its path, relative to the folder that holds the ledger (`evidence/03-retry-backoff`), into the `--evidence` of the entry that the side step settles, or into the `--source` of the claim.
4. Give the side step the full path of the folder in its brief.

Done when the folder exists and the brief names its full path.

The side step writes its files only into that folder. It writes no ledger entry and commits nothing. When it reports, the session writes the finding into the ledger. Several side steps of one run can be at work at once, each in its own folder.

When a later entry or claim cites a folder under `scratch/`, move that folder into `evidence/` under the next free number, as step 2 says for a kept folder, and write the new path into the claim with `claim update`, or into the `--evidence` of the entry that cites it. A folder under `scratch/` that nothing cites stays in the run folder: propose moves only `evidence/`.

## The rename at propose

Propose renames the run folder to the change name when the two differ, after the change name is fixed and before its next write to the run: `mv "$M/.i2c/runs/<name>" "$M/.i2c/runs/<change>"`, and run `ledger.py rename --run <run folder> --name <change>` (the `rename` command sets `name` in `run.yaml`). The events stay as they are. When a folder of the change name exists already, rename nothing, and put it to the owner as one question in the form of The question. Done when the run folder is `.i2c/runs/<change>/`, and no folder of the old name is left.

## The run folder stays

The run folder stays after the last step of the flow, also after verify has passed: it is the record of the run. Only the owner removes a run folder, by hand.

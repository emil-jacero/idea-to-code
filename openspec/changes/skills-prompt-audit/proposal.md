# Proposal

## Why

Five skill files are over the size that Anthropic's documentation advises for the body of a `SKILL.md`: under 5k tokens. A session reads the whole file each time the skill loads, also the parts that its run never uses. Each of the five holds a clear part that many runs do not need:

- The owner-gate skill holds the rules of both gates in one file.
- The idea command holds the rules of a refine, which only one of its five kinds of input uses.
- The slice-build skill holds the start and the end of a build, which the fix round of verify and of Ship never runs.
- The setup skill holds the path of a workspace, which only a folder that is a workspace takes.
- The ship command holds what follows a merge test that is not clean and checks that are not green, which a run whose tools answer clean and green never reads.

Nothing shows a writer today that a `SKILL.md` has grown large until its body passes 24,000 bytes: the Antigravity harness loads only the first 24,000 bytes of a body, and the tree check fails on a longer one. Up to that limit the files grow unseen. The body of `slice-build` stands 75 bytes under it, that of `setup` about 1,000 bytes under it and that of `ship` about 1,700 bytes under it.

## What Changes

- The owner-gate skill gets one reference file for each gate. `SKILL.md` keeps what every load of the skill needs. A session at the plan gate reads `PLAN-GATE.md`, and a session at the result gate reads `RESULT-GATE.md`.
- The idea command gets a reference file `REFINE.md` for the rules of a refine. A run that is no refine reads none of them.
- Each sentence of another skill and each link of a reference document that names a moved section names its new file.
- The slice-build skill gets `BEFORE-FIRST-SLICE.md` and `AFTER-LAST-SLICE.md`, for the start and the end of a build.
- The setup skill gets `WORKSPACE.md`, for the path of a workspace.
- The ship command gets `FAILURES.md`, for each answer of a tool other than a clean merge test and green or absent checks, and for a stop after the archive commit.
- The tree check takes `REFINE.md` as a file of the folder of the idea command, and `FAILURES.md` as a file of the folder of the ship command.
- The tree check prints one line for each `SKILL.md` whose body holds more than 20,000 characters. The line fails nothing: it changes no exit code and no count.

No rule of a skill changes. The text moves, and its pointers follow it.

Out of scope:

- The ledger skill. The context system removed it.
- The check of how sessions read the reference file of the `context` skill. The owner asked for it after the release of the context system, as work of its own.
- The design-question step and the paragraph on the track of the idea command. Each is a part that some runs do not need, and each is too small to be worth a file of its own.
- A new limit that fails. The size line informs and blocks nothing, and the limit of 24,000 bytes stays as it is.
- A key of `i2c.yaml` for the figure. The tree check is a tool of this repo only.

## User stories

- As a maintainer of the kit, I want the check command to print each `SKILL.md` over the size figure, so that I see a skill grow before every run pays for it.
- As an owner who runs the flow, I want a session at one gate to read the rules of that gate only, so that a run spends fewer tokens on text that it never uses.
- As an owner who runs verify and Ship, I want a fix round to read no rule of the start or the end of a build, so that it spends no tokens on them.

## Capabilities

### New Capabilities

- `skill-files`: how the text of a skill is divided between its `SKILL.md` and its reference files, so that a session reads a part that only some runs need only in those runs.

### Modified Capabilities

- `context-skills`: two requirements that say which file holds a rule now name the new files: the plan gate reads the decisions print in `PLAN-GATE.md`, and the build checks the claims in `BEFORE-FIRST-SLICE.md`.
- `tree-check`: the tree check prints the size of each large `SKILL.md` and fails nothing for it, takes `REFINE.md` as a file of the folder of the idea command, and takes `FAILURES.md` as a file of the folder of the ship command, which until now held `SKILL.md` and no other file.

## Impact

- `skills/owner-gate/`: `SKILL.md` shrinks, and `PLAN-GATE.md` and `RESULT-GATE.md` are new.
- `skills/idea/`: `SKILL.md` loses its section on a refine, and `REFINE.md` is new.
- `skills/slice-build/`: `SKILL.md` loses Before the first slice and After the last slice, and `BEFORE-FIRST-SLICE.md` and `AFTER-LAST-SLICE.md` are new.
- `skills/setup/`: `SKILL.md` loses The path of a workspace, and `WORKSPACE.md` is new.
- `skills/ship/`: `SKILL.md` loses the roads of a failed answer of a tool and After the archive commit, and `FAILURES.md` is new.
- Pointers in `skills/idea/WRITE.md`, `skills/grilling/AUTONOMY.md`, `skills/build/SKILL.md`, `skills/ship/SKILL.md` and in the moved skills themselves.
- `maintainer/check_tree.py`, with a new test file and new test classes.
- `docs/reference/idea.md`, `docs/reference/ship.md`, `docs/reference/build.md`, `docs/reference/setup.md` where it describes a workspace, `docs/reference/optional-parts.md` and `maintainer/README.md`.
- No key of `i2c.yaml` changes, and no file that setup writes into a repo changes, so the version of the config stays.
- The plan names each part by its section and by the condition under which a run needs it, so that it holds through a rewrite of the text before the build.

# Proposal

## Why

Six skill files are at or over the size that Anthropic's documentation advises for the body of a `SKILL.md`: under 5k tokens. A session reads the whole file each time the skill loads, also the parts that its run never uses. Two of the six hold a clear part that many runs do not need: the owner-gate skill holds the rules of both gates in one file, and the idea command holds the rules of a refine, which only one of its five kinds of input uses.

Nothing shows a writer today that a `SKILL.md` has grown large until its body passes 24,000 bytes: the Antigravity harness loads only the first 24,000 bytes of a body, and the tree check fails on a longer one. Up to that limit the files grow unseen, and the bodies of `slice-build` and of `ledger` stand within 20 bytes of it.

## What Changes

- The owner-gate skill gets one reference file for each gate. `SKILL.md` keeps what every load of the skill needs. A session at the plan gate reads `PLAN-GATE.md`, and a session at the result gate reads `RESULT-GATE.md`.
- The idea command gets a reference file `REFINE.md` for the rules of a refine. A run that is no refine reads none of them.
- Each sentence of another skill and each link of a reference document that names a moved section names its new file.
- The tree check takes `REFINE.md` as a file of the folder of the idea command.
- The tree check prints one line for each `SKILL.md` whose body holds more than 20,000 characters. The line fails nothing: it changes no exit code and no count.

No rule of a gate and no rule of a refine changes. The text moves, and its pointers follow it.

Out of scope:

- The four other large skill files: `slice-build`, `setup`, `ship` and `ledger`. By the cost of a load, the first three hold almost nothing that a run can do without. Another work, the context system, removes the ledger skill. `slice-build` has no room left under the limit of 24,000 bytes, so the refine before the build measures it again and takes it into the plan; this plan does not yet say which parts of it move.
- The check of how sessions read the reference file of the `context` skill. The owner asked for it after the release of the context system, as work of its own.
- The design-question step and the paragraph on the track of the idea command. Each is a part that some runs do not need, and each is too small to be worth a file of its own.
- A new limit that fails. The size line informs and blocks nothing, and the limit of 24,000 bytes stays as it is.
- A key of `i2c.yaml` for the figure. The tree check is a tool of this repo only.

## User stories

- As a maintainer of the kit, I want the check command to print each `SKILL.md` over the size figure, so that I see a skill grow before every run pays for it.
- As an owner who runs the flow, I want a session at one gate to read the rules of that gate only, so that a run spends fewer tokens on text that it never uses.

## Capabilities

### New Capabilities

- `skill-files`: how the text of a skill is divided between its `SKILL.md` and its reference files, so that a session reads a part that only some runs need only in those runs.

### Modified Capabilities

- `tree-check`: the tree check prints the size of each large `SKILL.md` and fails nothing for it, and it takes `REFINE.md` as a file of the folder of the idea command.

## Impact

- `skills/owner-gate/`: `SKILL.md` shrinks, and `PLAN-GATE.md` and `RESULT-GATE.md` are new.
- `skills/idea/`: `SKILL.md` loses its section on a refine, and `REFINE.md` is new.
- Pointers in `skills/idea/WRITE.md`, `skills/grilling/AUTONOMY.md`, `skills/ship/SKILL.md`, `skills/slice-build/CHECKS.md` and in the two skills themselves.
- `maintainer/check_tree.py`, with a new test file and a new test class.
- `docs/reference/idea.md`, `docs/reference/ship.md`, `docs/reference/optional-parts.md` and `maintainer/README.md`.
- No key of `i2c.yaml` changes, and no file that setup writes into a repo changes, so the version of the config stays.
- Two other works rewrite the same skill files before this change is built: the run Skills audit fixes, and the context system. The build of this change starts after both have landed. The plan names each part by its section and by the condition under which a run needs it, so that it holds through those rewrites.

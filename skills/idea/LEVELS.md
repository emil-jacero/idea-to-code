# The levels of the design

The design of a change is settled in four levels, from the most abstract to the most concrete: Product design, Architecture design, Program design, and Slices and tests. They are the stages 3 to 6 of the Idea phase that `SKILL.md` names. Each level builds on the settled levels above it. `SKILL.md` runs the grill through these levels in step 4.

| Level | Scope of its entries | What it settles |
| --- | --- | --- |
| Product design | `product` | What the change does for its user, and what it leaves out |
| Architecture design | `architecture` | The parts, their boundaries and the technology that the change rests on |
| Program design | `program-design` | The files, types, signatures and call paths inside a part |
| Slices and tests | `slices` | The seams where the tests go, and the slices of the build |

## The order

- Ask the open decisions of a level only when no decision of a level above it is open. Among the questions that the frontier of the grill allows, the level that stands highest in the table goes first.
- A level with no decision that needs the owner makes no stop. Settle its own choices yourself with `ledger.py choice`, and go on to the next level with no question and no request for approval. The session stops for the owner at an open decision and at the plan gate, and nowhere else between two levels.
- Ask a point of Program design (the file or package that holds a part, a type and its fields, a function signature, the call path) only when it has two real options and no written rule settles it: the guide of the repo, a decision record, the glossary or a spec. Otherwise decide it yourself, and run `choice`.
- In Slices and tests, ask the seams. A seam is the public interface where tests go. Read the `SEAM.md` of the `idea-to-code:grilling` skill, and ask each seam as it says: it has the scope `slices`.

## The entries of a level

- Each entry names the entry whose answer opened it: run `ledger.py ask` and `ledger.py choice` with `--opened-by <id>` of that entry. An entry that no answer opened names `idea`, with `--opened-by idea`.
- Each entry takes the scope of its level, the level that it is asked at: `--scope product`, `--scope architecture`, `--scope program-design` or `--scope slices`.

## Side work

A prototype, a research run, a record of a term or of a decision, and a diagnosis of a bug are side work. Side work is a branch from the level that needs it, and it is no stage. Run it as the `idea-to-code:grilling` skill says, and go on at that level with the finding.

- A research run or a runnable check gets its own folder before it starts, as The folder of a side step in the `RUN.md` of the `idea-to-code:grilling` skill says.
- While the research runs in the background, its entry keeps the status `open`, and you ask the other open points of the level meanwhile.
- When the finding is back, it settles the point at its level: write the finding into the entry of the point, in the level where the point was opened, and go on.
- A logic demo or a UI prototype pauses the grill until its finding is back.
- When `parts.side_steps` is `off` in `i2c.yaml`, run no side work: put each open assumption to the owner as one question at its level.

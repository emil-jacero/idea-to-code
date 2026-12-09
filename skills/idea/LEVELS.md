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
- In Slices and tests, read the `CUT.md` of the `idea-to-code:grilling` skill, cut the change into slices as it says, and record the cut as one entry of the scope `slices`, with `--opened-by` the entry whose answer opened it. Then ask each seam, with the cut as its parent: run `ledger.py ask` with `--opened-by` the id of the entry of the cut. A seam is the public interface where tests go. Read the `SEAM.md` of the same skill, and ask each seam as it says: it has the scope `slices`.

## The entries of a level

- Each entry names the entry whose answer opened it: run `ledger.py ask` and `ledger.py choice` with `--opened-by <id>` of that entry. An entry that no answer opened names `idea`, with `--opened-by idea`.
- Each entry takes the scope of its level, the level that it is asked at: `--scope product`, `--scope architecture`, `--scope program-design` or `--scope slices`.

## A wrong decision of a level above

- A level that finds a decision of a level above it wrong replaces that decision at its own level, never at the level where the flaw showed: run `ledger.py replace` on the settled entry, and ask the owner only when the replaced decision was an owner decision.
- The replacing entry takes the scope of the replaced decision, so a wrong decision of Architecture design that Program design finds gets a replacing entry with `--scope architecture`.
- The replacing entry takes the parent of the replaced entry, and `--opened-by` changes it only when another entry opened the new decision.
- The grill goes on at the level of the replaced decision: settle that level again, and ask no question of a level above it.

## The second look

- Each decision that the replaced one opened gets a second look: when the replacement is settled with another answer, the tool marks each settled entry that the replaced decision opened, through each earlier replacement of it, with `second_look`, and `ledger.py settled` lists it as waiting.
- The second look comes before another choice or question of the lower level: run `ledger.py settled`, and give each marked entry its look first.
- Keep a marked choice with `ledger.py keep --id <id> --why "<one sentence>"`, or replace it with `ledger.py replace`: keep it when it still stands on the new answer, and replace it when it does not.
- A kept choice asks the owner nothing.
- A marked choice by a rule or a delegated one is kept in the same way: with `keep`, or replaced.
- A marked answer of the owner is asked again as a question that replaces it: run `ledger.py replace` with the same options and the earlier answer as the recommendation.
- The session never keeps an answer of the owner by itself, and `keep` refuses it.
- The write stage starts only when the owner has answered each marked answer of the owner.
- When the owner gives the same answer again, the replacement marks nothing and no entry waits for a second look.
- Keep or replace each marked choice before the write stage starts.

## The doubts

- At the end of Program design, run `ledger.py doubt --id <id> --text "<one sentence>"` on the choices of your own that you are least sure of: at least one and at most five.
- Each doubt is one sentence on what could make the choice wrong.
- A replacing entry that the agent settles is a choice of the agent, and it can take a doubt.
- With no choice of the agent, because every decision was the owner's, the session marks nothing and writes no doubt.

## Side work

A prototype, a research run, a record of a term or of a decision, and a diagnosis of a bug are side work. Side work is a branch from the level that needs it, and it is no stage. Run it as the `idea-to-code:grilling` skill says, and go on at that level with the finding.

- A research run or a runnable check gets its own folder before it starts, as The folder of a side step in the `RUN.md` of the `idea-to-code:grilling` skill says.
- While the research runs in the background, its entry keeps the status `open`, and you ask the other open points of the level meanwhile.
- When the finding is back, it settles the point at its level: write the finding into the entry of the point, in the level where the point was opened, and go on.
- A logic demo or a UI prototype pauses the grill until its finding is back.
- When `parts.side_steps` is `off` in `i2c.yaml`, run no side work: put each open assumption to the owner as one question at its level.

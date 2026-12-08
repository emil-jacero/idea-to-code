# Proposal

## Why

The Idea phase settles a fact with a research run or a prototype only when the design rests on it and only running code or a wider search can settle it. A session reacts to what it notices, and it does not notice what it does not know: a plan can rest on a guess that nobody looked up.

What the two side steps of this run found:

- The evidence that a plan rests on does not reach the writers of the build by itself. Of 219 sub-agents whose change held evidence, 34 read a file of it. Where the brief named a file, 28 of 32 writers read it; where it named nothing, 3 of 167 sub-agents did (`evidence/01-evidence-reads-by-subagents/`).
- Writers that read evidence copy from it: 5 of 15 test writers took a test value or a fixture from it, and 8 of 18 code writers took code or values. Two written rules say not to.
- More context helps a sub-agent that lacks a fact its work depends on. Volume beyond such facts adds cost and often lowers quality, and files that an agent wrote and nobody checked scored below no files in the two nearest studies (`evidence/02-context-volume-and-agent-quality/`).

So the rule is widened in two halves that depend on each other: more unknowns are settled before the plan, and what settled them reaches the writers in a checked and bounded form.

## What Changes

- The Idea phase lists its unknowns. Its first answer holds an `Unknowns:` list beside the `Checked claims:` list: each written assumption, and each topic on which the session cannot state a claim with a source. Each line is written into the ledger as an open claim, worded as a guess, before its lookup. A decided small change writes the list too.
- Each unknown is settled: by reading where that gives a source, else by a research run, and by an experiment where one can run and the answer is not clear. The write stage does the same for an unknown that it meets.
- The research on one unknown stops when the session can state the claim with a source. When sources conflict, one more pass follows; then the claim stays open and the owner is asked.
- One new file, `skills/grilling/UNKNOWNS.md`, holds this rule. The Idea skill, its write stage and the grilling skill point at it.
- A slice of a design gets a fifth field, `Evidence:`, that names each evidence file the slice rests on, with what it settles, or `none`. The design rule and the tasks rule of the OpenSpec config of this repo and of the example config say so.
- Before the write stage names a research note in an `Evidence:` field, a fresh sub-agent of the size `large` checks the note against its sources and writes its result into `CHECK.md` beside the note. A claim that it does not confirm is open again.
- The brief of the code writer names the evidence of its slice, and says that the code writer takes facts and exact values from it, and no code.
- The brief of the test writer names only the evidence on outside tools, for stand-ins and fixtures. Every expected value of the product still comes from the spec.
- The code review, the docs writer and the sub-agent that runs verify get no evidence.
- The glossary gets the word Unknown.

Out of scope:

- The ledger tool. An unknown is a claim with the mark `open`, which the tool writes today.
- The code review. It stays without the context that wrote the code.
- A check of the files of a prototype or of a runnable check. They hold the command and its output.
- A budget of tool calls for a research run.

## User stories

- As an owner, I want to see what a session did not know before it asked me its first question, so that I can tell a plan that rests on facts from one that rests on guesses.
- As an owner, I want the research on one topic to end at a state that I can check, so that the Idea phase does not run without end.
- As an owner, I want to see at the plan gate which notes each slice rests on, so that I know what the writers will read.
- As a code writer, I want the file that holds a fact my edit depends on named in my brief, so that I do not invent that fact.
- As a test writer, I want what a check showed of an outside tool, so that my stand-ins have the shape of the real answer.
- As an owner, I want a research note checked against its sources before a writer reads it, so that a wrong line does not reach every writer.

## Capabilities

### New Capabilities

- `unknowns`: the list of unknowns that the Idea phase writes, how each line is settled, when the research on a line stops, and the one file that holds the rule.
- `evidence-for-writers`: the field of a slice that names its evidence, the check of a research note before a writer reads it, and which sub-agent of the build gets which evidence and what it may take from it.

### Modified Capabilities

- `side-steps`: the Idea phase runs a side step for each unknown that reading does not settle, in place of only a fact that only running code or a wider search can settle.
- `question-ledger`: the ledger holds each line of the list of unknowns as an open claim, worded as a guess, before its lookup.
- `sub-agent-models`: the table gives the check of a research note the size `large`.

## Impact

- Skill texts: `skills/idea/SKILL.md`, `skills/idea/WRITE.md`, `skills/grilling/SKILL.md`, `skills/grilling/LEDGER.md`, `skills/grilling/MODELS.md`, `skills/research/SKILL.md`, `skills/slice-build/SKILL.md` and `skills/slice-build/BRIEFS.md`. One new file: `skills/grilling/UNKNOWNS.md`.
- Config: the design rule and the tasks rule in `openspec/config.yaml` and in `examples/openspec-config.yaml`. A repo that is set up keeps its own copy of the old rule until its owner updates it; the build reads a slice with four fields as a slice with no evidence.
- Docs: `docs/reference/idea.md`, `docs/reference/build.md`, `workflow.html` and `GLOSSARY.md`. The reference documents are 39 words under their cap, so each docs task replaces words.
- Tests: new text tests under `maintainer/`, and the phrases of `maintainer/check_tree.py` that a changed sentence carries.
- Cost: more research runs in the Idea phase, and one sub-agent of the size `large` for each research note that a slice names.
- No change to `skills/ledger/`, to the code review, to the gates or to `i2c.yaml`.

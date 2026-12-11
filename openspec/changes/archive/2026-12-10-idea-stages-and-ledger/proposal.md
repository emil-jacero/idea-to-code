# Proposal

## Why

The Idea phase settles a design in one grill and one write stage, and nothing in its files says which level a decision belongs to: the last change held 29 settled design decisions in its ledger and showed 17 in its design file, with product, architecture and program design mixed in one list. When a decision is replaced, the ledger does not know which other decisions rested on it: the field for the parent of an entry exists, and 1 of 37 entries of the last change filled it. The reference documents list eight stages of the Idea phase that no skill text follows.

The owner reviewed the four phases and decided how the Idea phase should run. This change builds the first half of that decision: the stages and the ledger. The second half (the test strategy, Program design and the lists for docs) is a later change, and it rests on this one.

## What Changes

- The Idea phase runs in eight stages: Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate. The four middle stages are the levels of a design, worked through from the most abstract to the most concrete. The phase stops for the owner only where a decision is open, and once at the plan gate.
- Side work (a prototype, research, a record, a diagnosis) is a branch from any level. It is no stage.
- **BREAKING** The ledger tool refuses a new entry with no parent. A question, a choice and a replacing entry each name the entry whose answer opened them, or the word `idea` for an entry that the idea itself opened. A ledger from before stays valid.
- When a decision is replaced by another answer, the tool marks each decision that the replaced one opened. A marked decision waits for a second look: the agent keeps or replaces its own choice with one sentence why, and an answer of the owner goes back to the owner as a question, with the earlier answer as the recommended choice. The write stage waits until no decision is marked.
- **BREAKING** A choice of the agent with more than one option holds a reason for each option that was not picked. The agent marks the choices it is least sure of with a doubt.
- The ledger tool prints `decisions.md` into the change folder: the least-confident choices first, then one section for each level with a table and each decision with its answer, its why and what was not chosen. `design.md` keeps one line that names the file. The tool prints the file again at each write of the ledger.
- The stage Slices and tests cuts by a written rule: the first slice is the tracer bullet, the one scenario that crosses every layer on real code, and each later slice adds one capability.
- **BREAKING** The slice block of a plan gets a fifth field, `May affect`: the existing tests that the slice may break. A repo gets the field through the rule of its own `openspec/config.yaml`, and the example config of the kit holds the new rule. A repo with the older rule keeps four fields until its owner copies the new rule.
- The name of a change is checked against the changes and the branches that exist at Intake, before any write. Today the question comes in the write stage, after the branch is made.
- The plan gate shows the least-confident choices first.
- The briefs of the test writer and the code writer name `decisions.md`, because OpenSpec hands a writer only the proposal, the specs, the design and the tasks.
- The reference document of the Idea phase, the overview, the stage map and the table of the tree check take the eight stages.
- The reference documents lose their word limit: the tree check counts no words of them. The owner decided this in the build, when the documents with their examples did not fit under the limit of 19,166 words.

Out of scope, and planned for the second change of the Idea phase: critical marks, the seam map, the topics of Program design, the interface sheet, the libraries and the library check, an answer that becomes a rule, and the four lists for docs. Out of scope too: the test list that the build makes from the `May affect` field, which belongs to the change of the Build phase, and a conversion of the slice rule in older repos, which the owner decided against.

## User stories

- As an owner, I want the design worked through level by level, so that each decision builds on a settled level above it.
- As an owner, I want one file that shows every decision under its level, so that I can check a whole level at a glance.
- As an owner, I want the agent's least-confident choices shown first at the plan gate, so that my attention goes where the agent is least sure.
- As an owner, I want an answer of mine to come back to me when the decision above it is replaced, so that the agent never carries it over alone.
- As an owner, I want the first slice of a plan to cross every layer, so that a wrong design is found by the first code commit.
- As an agent that runs the grill, I want the tool to refuse an entry with no parent, so that the tree of the decisions is complete when one of them is replaced.
- As a writer of a build, I want the decisions file named in my brief, so that I see the decisions of Architecture design and Program design.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ledger-tool`: a parent on every new entry, the mark for a second look after a replacement, the reasons and the doubt of a choice, the scope of the slices, the printed decisions file, and the lint of that file.
- `question-ledger`: the decisions of a change stand in the printed file and no longer in the design file; a marked answer of the owner goes back to the owner.
- `idea-phase`: the eight stages, side work as a branch, the name check at Intake, the rule of the cut, the `May affect` field, the least-confident marks and the plan gate that shows them first.
- `slice-build`: the briefs of the writers name the decisions file, the brief of the test writer hands on the `May affect` field, and the entry of a design flaw names its parent.
- `workflow-docs`: the stage names of the Idea document, the conditional stages, the dashed boxes of the stage map, the open note on the test strategy in its new stage, and the reference documents with no word limit.

## Impact

- `skills/ledger/ledger.py` and its tests; `skills/ledger/SKILL.md`, `skills/grilling/LEDGER.md` and `examples/questions.yaml`.
- `skills/idea/SKILL.md`, `skills/idea/WRITE.md`, a new `skills/idea/LEVELS.md`, a new `skills/grilling/CUT.md`, `skills/grilling/SEAM.md`.
- `skills/owner-gate/SKILL.md`, `skills/slice-build/SKILL.md`, `skills/slice-build/BRIEFS.md` and `skills/slice-build/FAILURES.md`.
- `openspec/config.yaml` of this repo and `examples/openspec-config.yaml`.
- `docs/reference/idea.md`, `docs/reference/README.md`, the links to the renamed stage sections in four other files, `diagrams/idea-stages.svg`, and `maintainer/check_tree.py` with its tests.
- A session that follows an older text of a skill gets exit 1 from `ask` and `choice`. A run under way writes its next entry with a parent; its earlier entries stay as they are.
- The planned change `runbook-road` edits the ledger tool, two files of the grilling skill and the tree check too. The one that merges second is rebased on the other.

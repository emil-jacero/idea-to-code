# Proposal

## Why

Verify reads the whole diff on every pass with one agent, and runs one fix round. In 19 past builds it found 191 findings: 103 on the first pass, 30 on the second, 25 on the third and 25 on all the passes after, and 90 of the 191 were stale sentences in docs. A pass that reads everything again finds new things to say about old code. A code writer that corrects docs in the fix round writes new stale sentences. Debt that a reader sees outside the change is lost when the run ends.

## What Changes

- Verify runs in two kinds of check. The mechanical checks run in full on every pass, in one fresh sub-agent. The reading checks get one fresh reader each, side by side. The stage Repo checks becomes Mechanical checks, and the stage Review becomes Reading checks.
- The first pass reads the whole diff. A later pass reads the whole diff again only when the last full pass found at least `repo.verify.full_pass_at` findings of the change (default 3). Otherwise its readers read only the commits since the last pass.
- Verify runs up to three fix rounds by itself. After the third, each open finding goes to the owner as a question, and the owner's answer starts the next round. A docs finding goes to a fresh docs writer that works from the lists of the plan.
- Each finding is a record in `findings.yaml` in the change folder, written by a new tool, `findings.py`. A record says why it is a finding, where it is, at which commit, and which commit brought it in. The report of a pass is printed from the records.
- A new smell reader judges the change against Fowler's whole list of smells, the test smells and the CWE Top 25. A smell is a lead. A security weakness is a finding that the fix round fixes. The code review keeps its standards brief, and runs the smell brief beside it.
- Every lead, and every item that a reader finds outside the change, goes into a debt log outside the repo: `<home>/.i2c/debt/<project>/debt.yaml`, written by a new tool, `debt.py`. Closing an entry moves it to `debt.archive.yaml` beside the log. An entry has one of four types: security, code, test or docs.
- A decisions reader holds the code to the owner's answers, and to each choice of the agent that the code departs from with no entry in the ledger. A changed decision of Product design or Architecture design opens the result gate, under the new criterion `changed-decision`.
- Two docs checks run by machine on every pass: a retired name of the plan that still stands in a living doc, and a link to a doc that the plan removes.
- Three new optional commands of `i2c.yaml`: `repo.commands.coverage` and `repo.commands.planted_bugs` run once per change, on the first pass, and one reader judges their output as leads; `repo.commands.doc_examples` runs the examples of the docs on every pass. The runner adds the base commit as the last word of the first two.
- `i2c.yaml` goes to version 7, after version 6 of the tracking item change. Setup asks for the three commands in a fresh repo and in a repo that it migrates from version 6.
- A new file of written standards, `CODING_STANDARDS.md`, holds the owner's rule that a record that names a file and a line also names the commit at which it was written.

Out of scope:

- The debt skill that tidies, sorts and picks up debt. It is its own change after the Ship change (emil-jacero/idea-to-code#66).
- A threshold of coverage, or of planted bugs that no test noticed. Both tools give leads only.
- The final review of the owner in Ship, which the Ship change moves there.

## User stories

- As the owner, I want a pass after a fix round to read only what the fix changed, so that verify stops finding new things to say about old code.
- As the owner, I want verify to fix by itself for up to three rounds and then ask me, so that a loop that does not converge stops at me.
- As the owner, I want each finding to say why it is one and where, at which commit, so that I can judge it without a second reading.
- As the owner, I want every lead and every bit of debt that a reader sees to land in one log outside the repo, so that nothing is lost when a run ends.
- As the owner, I want a docs finding corrected by a docs writer with the lists of the plan, so that a fix round writes no new stale sentence.
- As the owner, I want verify to tell me when the build changed a decision of Product design or Architecture design, so that I see it before the merge.
- As a maintainer of a repo that uses the kit, I want to name my coverage and planted-bug tools in `i2c.yaml`, so that verify points me at the changed lines that no test checks.

## Capabilities

### New Capabilities

- `verify-passes`: the stages of verify, the mechanical checks and the readers, full and scoped passes with the count rule, and the leads of the first pass.
- `finding-records`: the record of each finding and each pass of verify in the change folder, and the report printed from it.
- `debt-log`: the log of debt of a project outside the repo, its archive, its types and its entries from verify.
- `smell-check`: the smell reader of verify and of the code review, its lists, and what a smell and a security weakness do.
- `fix-rounds`: up to three fix rounds, the owner after the third, the docs writer, and a finding that the owner keeps.

### Modified Capabilities

- `run-autonomy`: verify keeps a clean context through its sub-agents on every pass, and the session runs up to three fix rounds.
- `docs-pass`: verify checks the docs with a docs reader and two checks by machine.
- `project-config`: four new optional keys of verify, and the test command runs on every pass.
- `command-runner`: the runner runs the three new commands, adds the base to two of them, and takes the stages of verify.
- `config-migration`: the step to version 7.
- `setup-command`: setup asks for the three commands of verify, and writes version 7.
- `sub-agent-models`: the sizes of the readers and of the mechanical sub-agent.
- `evidence-for-writers`: no reader of verify gets an evidence file.
- `workflow-docs`: the stage names of verify.
- `test-rules`: verify also reports each added test with no `Fails when:` line.

## Impact

- Skills: `skills/verify/SKILL.md`, `skills/slice-build/FIX-ROUND.md`, the new `skills/slice-build/READERS.md`, `skills/code-review/SKILL.md`, `skills/owner-gate/SKILL.md`, `skills/grilling/MODELS.md`, `skills/setup/SKILL.md` and `skills/setup/MIGRATE.md`.
- Tools: the new `skills/slice-build/findings.py` and `skills/slice-build/debt.py`; `skills/slice-build/runner.py`, `skills/setup/check_config.py` and `skills/setup/migrate_config.py`.
- Docs: `docs/reference/verify.md`, `docs/reference/README.md`, `docs/reference/setup.md`, `workflow.html`, `GLOSSARY.md`, `diagrams/verify-stages.svg`, `diagrams/fix-round.svg`, `examples/i2c.yaml`, and the new `CODING_STANDARDS.md`.
- Verify rules: the template `examples/verify.md` and this repo's `openspec/verify.md` lose the check of the code review and the check for unasked work, which verify runs with readers of its own.
- A new folder outside every repo: `<home>/.i2c/debt/<project>/`.
- No new library.

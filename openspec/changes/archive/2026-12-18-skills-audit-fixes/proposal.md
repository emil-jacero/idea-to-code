# Proposal

## Why

A prompt audit of `skills/` on 2026-12-17 found text that makes a current model act against the intent of the flow: a hard word cap that can cut findings from a review, two rules that read against each other, a lookup that misses a configured glossary, an owner kind with no definition, and sub-agents with no size. The owner answered each finding, asked for a set of sizes with one size for each type of task, and asked that the length of a commit title stops a run no more.

## What Changes

- **The review briefs.** Both briefs of the code review lose the sentence "Under 400 words."
- **The question rule.** The grilling skill states "one question per message" for the chat, and names the round of the inbox skill for the Inbox.
- **The glossary lookup.** Seven skill files read the glossary from `repo.glossary` first, and fall back to the old lookup. The config reference lists them as readers of the key.
- **The definition of scope.** The grilling skill defines the owner kind scope as a need to drop, narrow or defer a task or a specified behaviour, in the words that a writer of a build already has.
- **The sizes of the sub-agents.** The table of sizes gets one row for each of five types of task: Gather facts, Run and compare, Write to a plan, Design, and Judge. The three sizes and the keys `global.models.*` stay.
  - Each sub-agent of design-it-twice runs at `medium`. Today it has no size.
  - The mechanical sub-agent of verify moves from `medium` to `small`.
  - Each reader of verify stays at `large`: a more capable model judges the work of the model that wrote it.
  - The reader that tidies the debt log is listed in the table, at `large` as today.
- **The commit title.** Its length becomes a guideline. The commit skill orders no count, and the code review of verify reports no title for its length, so the fix round asks the owner nothing about it.
- **Eight small edits:**
  - the booster line of the diagnosis skill is removed;
  - the story of a trial inside a rule of the build checks is removed, and the refusal text stays;
  - two notes on a size move out of the briefs of the docs writer and the merge writer;
  - the pr skill counts the prose words of a body with a command;
  - a reference to a file of another skill names the skill, not a path from the plugin root;
  - the commit skill groups unclear changes itself and says so, and asks only on files that the owner staged;
  - the section on saving fixtures moves from the library-check skill to the maintainer guide;
  - the general testing knowledge in the codebase-design skill and in two files of the tdd skill is trimmed.

Out of scope:

- How a message to the owner is written. The work "Improve reporting" owns it, and this change adds only the scope sentence of the question rule.
- A config key for each type of task. No key of `i2c.yaml` changes, and the config version stays 7.
- A split of the skills that are over the size that the audit names. Another piece of work plans it.
- A measurement of a smaller size for a reader of verify. The owner keeps the readers at `large`.

## User stories

- As an owner, I want verify to stop asking me about the length of a commit title, so that a fix round stops only on what I can decide.
- As an owner, I want one size for each type of task, so that the flow spends a large model only where it judges or designs.
- As an owner of a repo whose glossary stands at another path, I want every writer and reader to find it, so that new code uses my terms.
- As a session in a grill, I want a definition of scope, so that I stop for the owner on the same test as a writer of a build.

## Capabilities

### New Capabilities

- `commit`: how the commit skill treats the length of a title and the grouping of changes into commits.

### Modified Capabilities

- `sub-agent-models`: the table sorts the roles by type of task; design-it-twice gets a size; the mechanical sub-agent of verify moves to `small`; the debt reader is listed.
- `smell-check`: a brief of the code review sets no word limit.
- `plannotator-inbox`: the rule of one question per message holds in the chat only.
- `project-config`: each skill that reads the glossary reads `repo.glossary` first.
- `run-autonomy`: the owner kind scope has a definition.
- `verify-passes`: the code review of verify reports no commit title for its length.
- `pull-request`: the prose words of a body are counted with a command.

## Impact

- Skill text under `skills/`: `code-review`, `commit`, `grilling` (`SKILL.md`, `MODELS.md`), `inbox`, `domain-modeling`, `idea` (`SKILL.md`, `LEVELS.md`), `ledger`, `owner-gate`, `worker`, `pr`, `tdd` (`SKILL.md`, `tests.md`, `mocking.md`), `codebase-design` (`SKILL.md`, `DESIGN-IT-TWICE.md`), `diagnosing-bugs`, `library-check`, `verify`, `slice-build` (`SKILL.md`, `BRIEFS.md`, `READERS.md`, `CHECKS.md`) and `setup` (`CONFIG.md`).
- `examples/i2c.yaml`: the example value of `repo.rules.commit.subject` names no length. No key changes.
- `maintainer/README.md`: gains the section on saving fixtures of the library check.
- `skills/CREDITS.md` and the reference docs under `docs/reference/`: the docs writer corrects what the change makes false.
- No code, no test and no library changes. Every slice is a slice of text only.
- Open draft pull requests of other runs change some of the same skill files (the context system and the guided review). The one that merges later resolves the conflicts.

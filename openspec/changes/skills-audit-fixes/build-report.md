# Build report: skills-audit-fixes

Base: main

## Slices and commits

Every slice is a slice of text only: one code writer, no tests commit, and one commit with a `Text-Only` trailer.

- S1 The sizes of the sub-agents: `fa8ab77` feat(skills): sort the sub-agent sizes by type of task. Tasks 1.1 to 1.3. This commit also carries the ledger edit of the claim check before the first slice.
- S2 The review briefs and the commit title: `50eae2a` feat(skills): drop the review word cap and the title length rule. Tasks 2.1 to 2.4.
- S3 The question rule, the glossary lookup and the definition of scope: `78566fa` feat(skills): scope the question rule, read repo.glossary, define scope. Tasks 3.1 to 3.4.
- S4 The small edits: `8a3aa5c` feat(skills): apply the eight small edits of the prompt audit. Tasks 4.1 to 4.8.

All 19 tasks are done.

## Assumptions

- S1: the sentence on the size of design-it-twice stands as a paragraph of its own, after the sentence that starts the sub-agents. Question: where does the sentence go?
- S1: the sentence on the exception and the sentence on why Judge is `large` stand in one paragraph below the table. Question: where do the two sentences go?
- S2: the six test files that cite `examples/i2c.yaml` are the ones to run for the changed example. Question: which test files read the example?
- S2: exit 0 with no output of `check_config.py` is an acceptance, before and after the edit. Question: does the config check accept the example?
- S3: the body of `skills/slice-build/SKILL.md` went 33 bytes over the limit of 24,000 bytes that the tree check holds for the Antigravity harness. The writer cut the words "in `i2c.yaml`" from three mentions of a command key in one sentence. The sentence before it already names the file. Question: how does the file get under the limit with no decision beyond the slice?
- S4: the body of `skills/ledger/SKILL.md` went 35 bytes over the same limit. The writer cut filler words in five places of that file: "of the file", "that" (twice), "the file" to "it", "no note" to "none", and "that was". No rule, command, option or file name changed. Question: how does the file get under the limit?
- S4: where a sentence already named a file in the long form, only the path in brackets was removed (`skills/domain-modeling/SKILL.md`). Question: what replaces a path that the sentence repeats?
- S4: the paths under `.agents/skills/` and one URL are no files of another skill of the plugin, so they stay. Question: which hits of the search are references of the task?
- S4: the section "Designing for testability" of the codebase-design skill is removed whole, with no sentence in its place. Question: does a sentence replace the section?
- S4: the moved fixture section has a heading of the second level in `maintainer/README.md`, because that file has no section above it. Question: which heading level does the moved section take?
- Docs: the sentence on the five types of task stands in `docs/reference/README.md`, beside the line on the sub-agent sizes. Question: which doc describes the sizes?
- Docs: the rows of `skills/CREDITS.md` that never described a removed sentence (the word limit of the code review, the commit skill, the library check) need no edit. Question: which rows does the change make false?

No writer reported a departure from a choice of `decisions.md`.

## Bugs, fix slices and leads

none

## Disputed tests

none: no slice has tests

## Guard tests

none

## Base failures and checkout failures

none

## Failed checks

none: the check command passed at each commit, and the test command passed at each of its three runs

## Stops

none: the build ran in one session with no stop

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules. The file holds no `repo.rules.commit`, so the defaults of the commit skill hold.

## Check command

Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit (10 checks, 0 failed)

## Docs commit

`176b2b2` docs(reference): bring the docs in line with the skills audit fixes

- `docs/reference/verify.md`: the mechanical sub-agent runs at `small`, in two places; the Past commit route says that the length of a title is a guideline and no finding.
- `docs/reference/README.md`: the line on the sub-agent sizes names the five types of task and the one exception.
- `docs/reference/ship.md`: the pr skill counts the prose words with a command.
- `skills/CREDITS.md`: the rows of codebase-design, code-review, diagnosing-bugs, pr and tdd.
- `maintainer/README.md`: the moved fixture section names its script.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |

No slice has a test list: every slice is a slice of text only.

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 158.2 |
| Whole suite and docs | 143.4 |
| Whole suite and docs | 151.8 |

The whole suite ran three times: before the first slice, after the last slice and after the docs commit. Each run: 50 test files passed, 0 failed, 0 errored.

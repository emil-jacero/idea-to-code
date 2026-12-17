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

## Fix round

Round 1 of the verify run, after pass 1 (full, nine findings, three leads).

### Findings

- F3, unasked: the cut of the words "in `i2c.yaml`" in `skills/slice-build/SKILL.md`, made for the size limit. Route: owner. Outcome: answered. The owner keeps the cut.
- F4, unasked: the five cuts of words in `skills/ledger/SKILL.md`, made for the size limit. Route: owner. Outcome: answered. The owner keeps the cuts.
- F5, openspec: the row Judge of the table of sizes did not name its exception. Route: fix. Outcome: fixed in `07ea42a`.
- F6, openspec: the pr skill named the count only over the `Word cap:` and did not forbid a count by reading. Route: fix. Outcome: fixed in `07ea42a`.
- F7, decisions: the description line of the grilling skill stated the question rule with no scope. Route: owner, then fix. Outcome: fixed in `07ea42a`.
- F9, docs: `profiles/TEMPLATE.md` named the old glossary lookup. Route: docs. Outcome: fixed in `fab068c`.
- F10, docs: the code-review row of `skills/CREDITS.md`. Route: docs. Outcome: fixed in `fab068c`.
- F11, docs: the grilling row of `skills/CREDITS.md`. Route: docs. Outcome: fixed in `fab068c`.
- F12, docs: the codebase-design row of `skills/CREDITS.md`. Route: docs. Outcome: fixed in `fab068c`.

### Questions put to the owner

- Do the word cuts for the size limit stay? Answer: Keep the cuts. The design names both cuts under The size limit of a skill file, and the tasks 3.6 and 4.10 hold them. They stand in the design and the tasks and not in a spec, because a cut of words is no behaviour of the plugin.
- Does the description line of the grilling skill get the chat scope too? Answer: Scope the line. The ledger holds the answer in place of the earlier choice on the wording of the rule, and the design and task 3.5 name the two sentences.

### A correction of the plan by the session

The spec of the sizes says that the row Judge names the exception, and the design put the exception in a sentence below the table. The session changed the design to follow the spec, with task 1.4, and asked no question for it. The design also says now that the report of the pr skill names the counted number at every count, as the spec of the pull request says, with task 4.9.

### Commits

- `07ea42a` fix(skills): close the findings of verify pass 1. It carries the edits of the design and the tasks, the ledger and `decisions.md`. Its trailer is `Text-Only: verify`.
- `fab068c` docs(reference): correct the docs that verify pass 1 found stale.

### Writers

- Code writer: no departure, no bug fixed, no bug left. One assumption: the sentence of the pr skill on the count points at the section Sections for the command (question: how does the sentence name the place of the command). The session sent one sentence back for a clearer wording before the commit.
- Docs writer: beyond the four findings it added what the credits file missed after a check of every row against the diff: the commit skill, the library-check skill, the domain-modeling skill, the pr skill and `MODELS.md`. It corrected one sentence of `docs/reference/ship.md` that the fix commit left incomplete. Assumptions: a local file such as `MODELS.md` gets an entry as the other new local files do (question: do these belong in the credits); a change of a link alone gets no entry (question: which changes are a difference worth a record).

### Leads

- F1: the glossary lookup is restated in eight skill files. Debt entry D183.
- F2: the size of a role stands in `MODELS.md` and in three more files. Debt entry D184.
- F8: the domain-modeling skill summed up the grilling form with no scope. The fix of F7 added the words "in the chat" there. Debt entry D185.

### Checks

The whole suite passed after the fix commit and after the docs commit (50 test files each time), and the check command passed at both commits.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit (10 checks, 0 failed)

## Fix round

Round 2 of the verify run, after pass 2 (full, two findings, two leads, one item outside the change).

### Findings

- F15, code_review: a Past commit finding. The fix commit `07ea42a` of round 1 ends with the trailer `Text-Only: verify`, which the commit skill gives only to the one commit of a slice of text. The session put it there by mistake. Route: past-commit. Outcome: answered. The owner keeps the commit as it is.
- F16, docs: the note of `docs/reference/ship.md` tied the count by a command to a body over the word number. Route: docs. Outcome: fixed in `e1f7a79`.

### Questions put to the owner

- Does the fix commit keep its wrong trailer? Answer: Keep it as it is.

### Commits

- `e1f7a79` docs(reference): say that every pull request body is counted. No fix commit: no finding took the route Fix.

### Writers

- Docs writer: it corrected the one sentence and compared each other sentence on the word count of a body with the pr skill. One line of its report named the wrong file for a sentence of `skills/CREDITS.md`; the session searched the page and the reference docs itself and found no other stale sentence.

### Leads and items outside the change

- F13: the word-count rule stands twice in the pr skill. Debt entry D186.
- F17: the reference doc lists scope as a kind of owner decision and does not give its definition. Debt entry D188.
- F14, outside the change: the short description of the grilling skill for other harnesses, `skills/grilling/agents/openai.yaml`, says "one lettered question at a time" with no scope. Debt entry D187. The owner was told.

### Checks

The whole suite passed after the docs commit (50 test files), and the check command passed.

### Answers

- Answer: past | 07ea42abc07be52e7e1156969e533e20b4db59dd | keep | the trailer Text-Only: verify on a commit that closes no slice of text | 2026-12-17T20:18Z

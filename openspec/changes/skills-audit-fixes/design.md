# Design

## Context

See `proposal.md` for the why. Every edit of this change is text: skills, one example config value, the maintainer guide, the credits file and the reference docs. No script changes.

Three facts shape the approach:

- The suite holds no test that searches the prose of a Markdown file (the requirement "The suite holds no word test" of the capability `plugin-release`). So no slice has a tests commit, and each slice is a slice of text only.
- The tree check (`repo.commands.check`) proves that each link under `skills/` resolves. It is the one machine check that these edits can fail.
- A brief is the whole prompt of a sub-agent. A sub-agent cannot follow a link and cannot act on its own size, so a note for the session does not belong inside a brief.

The line numbers below are those of the commit that the working branch starts from. A writer finds each place by its words, not by its number.

## Goals / Non-Goals

**Goals:**

- Each edit states one rule in one place, and the other places point to it or repeat only what a sub-agent needs in its own prompt.
- No key of `i2c.yaml` changes, and the config version stays 7.

**Non-Goals:**

- No rewording of a skill beyond the places that this design names.
- No change to how a message to the owner is written, beyond the scope sentence of the question rule and the two sentences that sum that rule up (the description line of the grilling skill and one sentence of the domain-modeling skill).
- No new script, test or library.

## Decisions

The decisions of this change stand in `decisions.md`.

## The wording of each part

### The sizes of the sub-agents

`skills/grilling/MODELS.md` gets this table in place of the table of today. The sentences around it stay, and the sentence on the writers of a fix round stays.

| Type of task | What the sub-agent does | Size | Default model | Roles |
|---|---|---|---|---|
| Gather facts | Reads files or the web and lists what it found. It judges nothing. | `small` | Haiku | a lookup, a research run |
| Run and compare | Runs commands and compares their output with what is expected. It judges no code. | `small` | Haiku | the mechanical sub-agent of verify |
| Write to a plan | Writes what a plan or a brief describes: code, docs, a guide, a check or a draft. | `medium` | Sonnet | the code writer, the docs writer, the merge writer, the writer of the result-gate guide, a runnable check, each sub-agent of design-it-twice |
| Design | Decides what correct looks like before the code exists. | `large` | Opus | the test writer |
| Judge | Reads finished work and decides whether it is right. | `large` | Opus | the code review, each reader of verify, the check of a research note, the reader that tidies the debt log. Exception: the reader of a library check runs at `medium`, because it judges facts about a library and not the work of a writer. |

The cell Roles of the row Judge names the exception, as the requirement on the table says: the reader of a library check runs at `medium`, because it judges facts about a library and not the work of a writer. Below the table, one sentence gives the reason of the row Judge: a more capable model judges the work of the model that wrote it. The exception stands in the table only, so no sentence below the table repeats it. (Changed in the fix round of verify: the first form of this design put the exception in a sentence below the table, against the requirement.)

The other files:

- `skills/verify/SKILL.md` and `skills/slice-build/READERS.md`: the sentence "The mechanical sub-agent runs at the size `medium` and each reader at the size `large`" names `small` in place of `medium`.
- `skills/codebase-design/DESIGN-IT-TWICE.md`, step 2: after the sentence that starts three or more sub-agents, one sentence says that each runs at the size `medium`, with the link to `MODELS.md` in the form that the research skill uses: "[MODELS.md](../grilling/MODELS.md) holds the model of that size, and you name no model."
- No other skill that names a size changes its size.

### The review briefs and the commit title

- `skills/code-review/SKILL.md`: remove the sentence "Under 400 words." from the standards brief and from the smell brief.
- The same file, point (b) of the standards brief: after "as a Past commit finding", add the sentence "The length of a title is a guideline of the commit skill and never a finding: report no commit for it, in any repo."
- `skills/commit/SKILL.md`, step 4: replace the order to count the characters with "Aim at a title of 72 characters or fewer. It is a guideline: order no count, and never stop, ask or refuse a commit for the length of a title."
- The same file, the `Subject:` default: "(default: the description must be lowercase, imperative mood, no period at the end)". The sentence on the first line under 72 characters goes away.
- `examples/i2c.yaml`: the example value of `repo.rules.commit.subject` becomes "Lowercase, imperative, no period." The file `maintainer/fixtures/check_config/before_the_version_example/i2c.yaml` is a record of an older example and stays as it is.
- `skills/slice-build/FIX-ROUND.md` stays as it is: the Past commit route still serves every other commit rule.

### The question rule, the glossary lookup and the definition of scope

- `skills/grilling/SKILL.md`, the sentence that starts "One question per message, never a batch": it becomes "In the chat, one question per message, never a batch, apart from the gap questions above and the two cards of one level. With Plannotator on, the questions of a round that can be asked now go in one Inbox message, as The question block of the `idea-to-code:inbox` skill says." The rest of the paragraph stays.
- The glossary lookup, in seven places: `skills/tdd/SKILL.md`, `skills/diagnosing-bugs/SKILL.md`, `skills/codebase-design/SKILL.md`, `skills/codebase-design/DESIGN-IT-TWICE.md`, `skills/pr/SKILL.md`, `skills/code-review/SKILL.md` and `skills/slice-build/SKILL.md`. In each, the words in brackets "(`GLOSSARY.md`, or the glossary file the repo guide names)" become "(the file of `repo.glossary` in `i2c.yaml`, else `GLOSSARY.md` or the glossary file the repo guide names)".
- `skills/setup/CONFIG.md`, the row `repo.glossary`: the cell Read by lists also `idea-to-code:tdd`, `idea-to-code:diagnosing-bugs`, `idea-to-code:codebase-design`, `idea-to-code:pr`, `idea-to-code:code-review` and `idea-to-code:slice-build`.
- `skills/grilling/SKILL.md`, the sentence "A decision is the owner's: scope, a public contract, a breaking change, a security trade-off, a new dependency.": it is followed by "A choice of scope is a need to drop, narrow or defer a task or a specified behaviour of the work; a choice that drops, narrows or defers none is no choice of scope." The other places that list the five kinds stay as they are, and the briefs of the writers keep their own sentence.
- `skills/grilling/SKILL.md`, the description line: "Grill the owner, one lettered question per message." becomes "Grill the owner, one lettered question per message in the chat." The rest of the line stays. The owner asked for it in the fix round of verify.
- `skills/domain-modeling/SKILL.md`, the sentence that puts every question in the form of the grilling skill: "one lettered question per message" becomes "one lettered question per message in the chat". The rest of the sentence stays.
- `skills/slice-build/SKILL.md`, a cut for the size limit of a skill file (below): in the sentence that names the commands of the build, the words "in `i2c.yaml`" go away after `repo.commands.test`, after `repo.commands.check` and after `repo.commands.test_files`. The sentence before it names the file.

### The size limit of a skill file

The check command refuses a `SKILL.md` whose body is over 24,000 bytes, a limit of the Antigravity harness. Two edits of this design push a file over it: the glossary lookup in `skills/slice-build/SKILL.md` (by 33 bytes) and the two references in `skills/ledger/SKILL.md` (by 35 bytes). Each file comes back under the limit by a cut of words that changes no rule, no command, no option and no file name. The owner kept both cuts in the fix round of verify. The cut of the slice-build skill stands in the list above, and the cuts of the ledger skill in The small edits.

### The small edits

- **The booster line.** `skills/diagnosing-bugs/SKILL.md`: remove "**Be aggressive. Be creative. Refuse to give up.**". The sentence "Spend disproportionate effort here." stays.
- **The story of the trial.** `skills/slice-build/CHECKS.md`: the words in brackets that tell of a nested trial go away, and the sentence reads: "Claude Code's permission check may ask the owner before it runs the block, or refuse it with "Contains brace with quote character (expansion obfuscation)"." A writer keeps the rest of the paragraph.
- **The size notes in two briefs.** `skills/slice-build/BRIEFS.md`: remove "The size and the model are the ones that [SKILL.md](SKILL.md) names for the docs pass." from the brief of the docs writer and "The size is `medium`, as that of the code writer." from the brief of the merge writer. The size sentence at the top of the file, which the session reads, names all four writers: "The test writer runs at the size `large`, and the code writer, the docs writer and the merge writer at the size `medium`".
- **The word count of a body.** `skills/pr/SKILL.md`: the sentence "count the prose words" names the command, on the file that holds the body: `sed -e '/^```/,/^```/d' -e '/^>/d' <body file> | wc -w`. It cuts the fenced code blocks and the lines of the note box, and counts the rest. The skill says that the session takes the count from this command and never counts by reading, and that its report names the number that the command printed, at every count and not only over the `Word cap:`.
- **References to a file of another skill.** Fourteen references in ten files name a file as `skills/<skill>/<file>`. Each becomes "the `<file>` of the `idea-to-code:<skill>` skill", and where the sentence already names the file in that form, the path in brackets goes away. The places: `skills/inbox/SKILL.md` (`skills/idea/LEVELS.md`), `skills/domain-modeling/SKILL.md` (`skills/idea/LEVELS.md`), `skills/idea/LEVELS.md` (`skills/ledger/SKILL.md`), `skills/idea/SKILL.md` (`skills/tracking/ITEM.md`), `skills/ledger/SKILL.md` (`skills/idea/LEVELS.md` and `skills/grilling/LEDGER.md`), `skills/pr/SKILL.md` (`skills/tracking/ITEM.md`), `skills/owner-gate/SKILL.md` (`skills/ledger/SKILL.md`), `skills/grilling/WORKSPACE.md` (`skills/inbox/SKILL.md`), `skills/worker/SKILL.md` (`skills/grilling/AUTONOMY.md`) and four cells of `skills/setup/CONFIG.md` (`skills/grilling/WORKSPACE.md`). A reference to the `SKILL.md` of a skill names the skill alone: "the `idea-to-code:ledger` skill".
- **The cuts of the ledger skill for the size limit.** `skills/ledger/SKILL.md`, in the bullet on `decisions`, five cuts of words: "the form of the file" becomes "the form", "says that no choice" becomes "says no choice", "start the file" becomes "start it", "says that the owner gave no note" becomes "says the owner gave none", and "each box that was not picked" becomes "each box not picked".
- **The grouping of changes.** `skills/commit/SKILL.md`, step 3: "If the grouping is unclear, ask the owner one question ..., or group related changes as best you can." becomes "If the grouping of your own changes is unclear, group the related changes yourself and say in your report how you grouped them." The sentences on files that the owner staged stay.
- **The fixture section.** The section "Save new answers for the fixtures" moves word for word from `skills/library-check/SKILL.md` to `maintainer/README.md`, as a section "Save new answers for the fixtures of the library check". The skill keeps no pointer to it.
- **The testing knowledge.**
  - `skills/codebase-design/SKILL.md`: the section "Designing for testability" goes away.
  - `skills/tdd/tests.md`: every fenced code block goes away. The rule sentences, the lists "Characteristics" and "Red flags", the sentence on the external test package of Go, the marks of a private name in Python and Go, and the sentence on table-driven tests stay. Where a rule was shown only by its example, one sentence states it: a test verifies through the interface and never reads the store behind it; an expected value is a known literal and is never computed the way the code computes it.
  - `skills/tdd/mocking.md`: every fenced code block goes away. The two lists of what to mock and what not to mock, the four numbered rules under "Designing for Mockability" with their bullet lists, and the rule of "Don't Mock Your Own Code" stay, each as a sentence.
  - The docs pass corrects the rows of `skills/CREDITS.md` that describe the cut text, as the section Docs says.

## Risks / Trade-offs

- [A test writer writes weaker tests without the code examples] → The rules and the lists of marks stay, and the test writer runs at `large`. The cut is the least certain choice of the change: nothing measured a test writer with and without the examples. It is one commit, so it can be reverted alone.
- [The mechanical sub-agent misreads a result at `small`] → Its brief orders exact commands and a record for each check, and the readers stay at `large`. A project can set `global.models.small` to another model.
- [A repo that wants a hard limit on the title loses the report of verify] → The review reports no title length in any repo. Such a repo keeps its limit in a hook of its own.
- [Other open pull requests change the same skill files] → The edits are small and local. The branch merges the default branch in the fix round when a conflict shows.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
|---|---|---|---|---|
| The sizes of the sub-agents | Not proven by a test | Nothing by a test; the tree check proves that each link of the changed files resolves | Whether a session starts each sub-agent at its size: the part is text of skills, and the suite holds no test that searches the prose of a Markdown file | none |
| The review briefs | Not proven by a test | Nothing by a test | Whether a reader lists every place of a large diff: the part is text of a brief, and the suite holds no word test | none |
| The commit title guideline | Not proven by a test | Nothing by a test | Whether verify stays silent on a long title: the part is text of two skills, and the suite holds no word test | none |
| The question rule | Not proven by a test | Nothing by a test | Whether a grill sends one Inbox message for a round: the part is one sentence of a skill, and the suite holds no word test | none |
| The glossary lookup | Not proven by a test | Nothing by a test | Whether each reader opens the file of the key: the part is text of seven skill files, and the suite holds no word test | none |
| The definition of scope | Not proven by a test | Nothing by a test | Whether a session stops only for a choice that drops, narrows or defers: the part is one sentence of a skill, and the suite holds no word test | none |
| The small edits | Not proven by a test | Nothing by a test; the tree check proves that each link of the changed files resolves | Whether each reworded sentence is followed: the part is text, and the suite holds no word test | none |

## Interface sheet

Settled at Program design.

No row of the seam map is an interface: the change adds and changes no command, no option, no file format and no config key. The section holds no block.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- A reader must learn that the table of sizes sorts the roles by five types of task, each with one size, and that the reader of a library check is the one exception. The doc that says it: the reference doc that describes the sizes of the sub-agents (search `docs/reference/` for `MODELS.md` and for "size").
- A reader must learn that the length of a commit title is a guideline that verify does not report. The doc that says it: `docs/reference/verify.md`, where it describes a Past commit finding.

### Changed

- The mechanical sub-agent of verify runs at `small`. Search for "mechanical sub-agent" together with "medium" (`docs/reference/verify.md` names it twice).
- Design-it-twice starts its sub-agents at `medium`. Search for "design-it-twice".
- A Past commit finding no longer covers the length of a title. Search for "Past commit" and "commit-message rule".
- The glossary is read from `repo.glossary` first. Search for "glossary file" and for "GLOSSARY.md" next to "repo guide".
- The grilling skill defines scope. Search for "five kinds" and for "choice of scope".
- The commit skill groups unclear changes itself. Search for "grouping".
- The pr skill counts the prose words with a command. Search for "prose words".
- `skills/CREDITS.md`: the rows of the tdd, codebase-design, diagnosing-bugs, code-review, commit and library-check skills, where they describe a sentence that this change removes or moves. Search for "400 words", "fixtures", "testability" and "aggressive".

### Retired

- "Under 400 words" as a rule of a review brief.
- "under 72 characters" as a rule of a commit title.

### Removed

none

## Slices

### S1: The sizes of the sub-agents
Delivers: A row for each type; The one exception; A project changes the model of a size; The sub-agents of design-it-twice; The reader that tidies the debt log; The sub-agents of a pass of verify
Seam: The sizes of the sub-agents
May affect: none
Depends on: none
Done when: `skills/grilling/MODELS.md` holds the five rows of types with the one exception, design-it-twice names the size `medium`, and no file under `skills/` names `medium` for the mechanical sub-agent of verify.
Evidence: none

### S2: The review briefs and the commit title
Delivers: A review of a large diff; A long title; A title with no scope; A title of 80 characters; The example config
Seam: The review briefs; The commit title guideline
May affect: none
Depends on: none
Done when: no file under `skills/` holds "Under 400 words" or "72 characters" as a rule, the standards brief says that the length of a title is never a finding, and the test command passes with the changed `examples/i2c.yaml`.
Evidence: none

### S3: The question rule, the glossary lookup and the definition of scope
Delivers: A grill in the chat; A grill in the Inbox; A glossary at another path; A repo with no key; A choice that narrows a behaviour; A choice that narrows nothing
Seam: The question rule; The glossary lookup; The definition of scope
May affect: none
Depends on: none
Done when: the grilling skill names the chat in its question rule and in its description line and defines scope, the domain-modeling skill names the chat where it sums the rule up, each of the seven skill files names `repo.glossary` before `GLOSSARY.md`, and the row `repo.glossary` of the config reference lists the six more skills.
Evidence: none

### S4: The small edits
Delivers: A count before the pull request is created; Unclear grouping of the session's own changes; Files that the owner staged
Seam: The small edits
May affect: none
Depends on: S2; S3
Done when: each of the eight edits and the cuts of the ledger skill stand as The small edits above words them, the pr skill has its report name the counted number at every count, no file under `skills/` names a file of another skill as `skills/<skill>/<file>`, and the check command passes.
Evidence: none

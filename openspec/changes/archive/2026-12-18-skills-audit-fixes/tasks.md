# Tasks

Each slice is a slice of text only. The wording of each edit stands in `design.md`, under The wording of each part.

## 1. The sizes of the sub-agents

- [x] 1.1 Replace the table of `skills/grilling/MODELS.md` with the table of five types of task, and add the sentence on the exception and the sentence on why Judge is `large`; verify that the table holds five rows and that each role of the old table stands in one row or in the exception.
- [x] 1.2 Name the size `small` for the mechanical sub-agent in `skills/verify/SKILL.md` and `skills/slice-build/READERS.md`; verify with a search of `skills/` for "mechanical sub-agent" that no hit names `medium`.
- [x] 1.3 Name the size `medium` for the sub-agents of design-it-twice in `skills/codebase-design/DESIGN-IT-TWICE.md`, with the link to `MODELS.md`; verify that the check command passes, which proves the link.
- [x] 1.4 Name the exception in the cell Roles of the row Judge in `skills/grilling/MODELS.md`, and take it out of the sentence below the table; verify that the row names the reader of a library check at `medium` with its reason, and that no sentence below the table repeats it.

## 2. The review briefs and the commit title

- [x] 2.1 Remove "Under 400 words." from both briefs of `skills/code-review/SKILL.md`; verify that a search of `skills/` for "400 words" has no hit.
- [x] 2.2 Add the sentence on the length of a title to point (b) of the standards brief in `skills/code-review/SKILL.md`; verify that the brief still orders a Past commit finding for every other commit rule.
- [x] 2.3 Reword the count order and the `Subject:` default in `skills/commit/SKILL.md` into the guideline; verify that a search of the file for "wc -m" and for "under 72" has no hit.
- [x] 2.4 Change the example value of `repo.rules.commit.subject` in `examples/i2c.yaml`; verify that the test command passes and that `python3 skills/setup/check_config.py` accepts a copy of the example as before.

## 3. The question rule, the glossary lookup and the definition of scope

- [x] 3.1 Reword the question rule in `skills/grilling/SKILL.md`; verify that the sentence names the chat and the `idea-to-code:inbox` skill, and keeps both batches that it named before.
- [x] 3.2 Reword the glossary lookup in the seven skill files; verify with a search of `skills/` for "glossary file the repo guide names" that each hit outside `skills/domain-modeling/`, `skills/setup/` and `skills/CREDITS.md` names `repo.glossary` first.
- [x] 3.3 Add the six skills to the cell Read by of the row `repo.glossary` in `skills/setup/CONFIG.md`; verify that the cell lists eight skills.
- [x] 3.4 Add the definition of scope to `skills/grilling/SKILL.md`; verify that the words equal the scope hand-back of the code-writer brief in `skills/slice-build/BRIEFS.md`: a need to drop, narrow or defer a task or a specified behaviour.
- [x] 3.5 Add the words "in the chat" to the description line of `skills/grilling/SKILL.md` and to the sentence of `skills/domain-modeling/SKILL.md` that sums up the form; verify with a search of `skills/` for "one lettered question per message" that each hit outside `skills/CREDITS.md` goes on with "in the chat".
- [x] 3.6 Cut the words "in `i2c.yaml`" from the three mentions of a command key in `skills/slice-build/SKILL.md`, so that its body stays under the size limit; verify that the check command passes.

## 4. The small edits

- [x] 4.1 Remove the booster line from `skills/diagnosing-bugs/SKILL.md`; verify that a search of `skills/` for "Be aggressive" has no hit.
- [x] 4.2 Remove the story of the trial from `skills/slice-build/CHECKS.md` and keep the refusal text; verify that a search for "nested trial" has no hit and that the refusal text stands.
- [x] 4.3 Remove the two size notes from the briefs of the docs writer and the merge writer in `skills/slice-build/BRIEFS.md`, and name all four writers in the size sentence at the top of the file; verify that neither brief names a size or a link to `SKILL.md` for its size.
- [x] 4.4 Name the count command in `skills/pr/SKILL.md`; verify by running the command on a body file with a note box, a code block and 20 words of prose, and read the count 20.
- [x] 4.5 Reword the fourteen references to a file of another skill; verify with a search of `skills/` for "`skills/" that no hit outside `skills/CREDITS.md` names a Markdown file of another skill, and that the check command passes.
- [x] 4.6 Reword the grouping sentence in `skills/commit/SKILL.md`; verify that the step asks the owner only on files that the owner staged.
- [x] 4.7 Move the section on saving fixtures from `skills/library-check/SKILL.md` to `maintainer/README.md`; verify that the skill holds no "fixtures" heading, that the maintainer guide holds the four steps word for word, and that the test command passes.
- [x] 4.8 Trim `skills/codebase-design/SKILL.md`, `skills/tdd/tests.md` and `skills/tdd/mocking.md` as the design words it; verify that the two tdd files hold no fenced code block, that each rule sentence and each list of the design stands, and that the check command passes.
- [x] 4.9 Say in `skills/pr/SKILL.md` that the session never counts by reading and that its report names the number that the command printed, at every count; verify that the Done when line of the skill and the sentence on a count over the `Word cap:` agree with it.
- [x] 4.10 Cut the five places of words in the bullet on `decisions` of `skills/ledger/SKILL.md`, so that its body stays under the size limit; verify that the check command passes.

# Build report: idea-stages-and-ledger

Base: main

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each code commit, before the commit of the skill text pass and before the docs commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: Every new entry names its parent | `731b8b0` test(ledger): cover the parent of every new entry | `8adf1d6` feat(ledger)!: refuse a new entry that names no parent |
| S2: A second look after a replacement | `7a8b1d4` test(ledger): cover the second look after a replacement | `52397a4` feat(ledger): mark the decisions below a replaced decision |
| S3: A choice with its reasons and its doubt | `3d855b4` test(ledger): cover the reasons and the doubt of a choice | `c851447` feat(ledger)!: need a reason for each option not picked |
| S4: The printed decisions file | `a334b36` test(ledger): cover the printed decisions file | `9493398` feat(ledger): print the decisions file from the ledger |
| S5: The decisions file follows the ledger | `0b4cdbd` test(ledger): cover the decisions file after each write | `6829dc6` feat(ledger): print the decisions file again at each write |
| S6: The eight stages of the Idea phase | `213139f` test(idea): cover the eight stages of the idea phase | `0363d2d` feat(idea): run the idea phase in eight stages |
| S7: The second look, the doubts and the refine | `614382a` test(idea): cover the second look, the doubts and the refine | `b429a7a` feat(idea): look again at what rests on a replaced decision |
| S8: The cut and the tests that a slice may affect | `de738b3` test(idea): cover the cut and the tests a slice may affect | `80723ba` feat(idea): cut a change with a tracer bullet as slice 1 |
| S9: The write stage, the plan gate and the briefs | `3ea6133` test(idea): cover the decisions file at the write and the gate | `f40b9e5` feat(idea): put the decisions file into the plan and its gate |
| S10: The reference documents and the stage map | `835b101` test(docs): cover the eight stages in the reference documents | `a7e4cb9` docs(reference): describe the idea phase in eight stages |
| S11: The reference documents have no word limit | `f2f5f03` test(docs): cover the reference documents with no word limit | `49f0f9e` feat(workflow-docs): take the word limit off the reference documents |

S11 was not in the plan that the owner approved. It came in the build, from an answer of the owner (see Answers of the owner in the build), and its tests commit carries the change of the plan.

The skill text pass (below) has the commit `eaa4714` refactor(ledger): word the ledger skill text by the writing rules.

Docs commit: `46ba48b` docs(reference): put the examples of the idea phase back.

The whole test command ran before each code commit: 1,277 tests at S1 and 1,455 at S11, each run with no failure and 8 tests skipped (the site build tests, which need a package that is not installed).

## Assumptions of the writers

Each line gives the assumption, then the question that it answered.

### S1

- Test writer: a missing `--opened-by` exits 1 and the output names the option (how is it refused?). An unknown parent id exits 1, names the id and leaves the ledger and its hash the same (how is it refused?). The word `idea` is stored as plain text in `opened_by` (how is the root stored?). A ledger from before holds no `opened_by` when the key is absent or null (what does "hold none" mean?). The test helpers pass `idea` by default (how do the existing tests get a parent?). Each `choice` line and each `ask` line without `--replaces` of the example lines carries a parent (which example lines need one?).
- Code writer: `replace` needs no `--opened-by` and takes the parent of the old entry. `ask --replaces` with an unknown id fails first on `--replaces`. A missing parent is refused inside the lock, before any write. A replaced entry with no parent gives the new entry none, and `check` accepts it.

### S2

- Test writer: `second_look` holds the id of the replacing entry, and no mark is an absent key or null. Another answer is another letter, or `other` with other words; the why is not compared. `keep` with no `--why` exits 1. A refused `keep`, `replace` or `answer` leaves the ledger and its hash the same. The refusal of `keep` on an answer of the owner holds the words owner and again. `settled` prints one line per entry. A delegated answer can be kept. The children of an entry that `ask --replaces` replaced are marked when the new entry is settled with another answer.
- Code writer: `kept` holds `after`, `why` and `at`. A keep removes the key `second_look`. The same answer compares the choice, and the words only for `other`. A mark never marks the replacing entry itself. An entry that holds `kept` and is marked again loses the old `kept`. The refusal for an answer of the owner looks at the answer of the replaced entry. `keep` refuses in the order: no `--why`, no mark, owner. `check` gets no new failure for a `second_look` that names no entry.

### S3

- Test writer: `cons` holds exactly the `--con` texts under their letters, none for the pick. The refusal names the missing letter as a word of its own. `doubt` refuses an open entry and a delegated answer too. A text of only spaces is empty. `doubt` works on a choice of the agent that `replace` wrote. Only a new choice is tested for `doubt: null`.
- Code writer, round 1: a `--con` for the picked option is refused. `cons` is null on a choice of one option. `doubt` stores the text without the spaces around it. An old entry gets no `doubt` key on a read.
- Code writer, round 2: in `examples/questions.yaml`, the seam entry takes the scope `slices`, one new choice of the agent shows `cons` and a doubt, and one shows `doubt: null`. Beyond its task it added `type: decision` to every entry and a why to the three answers of the owner, so that the example passes `check` apart from the missing hash file.

### S4

- Test writer: `decisions --run <folder>` writes `decisions.md` and exits 0; a refusal exits 1 and writes no file. A section is a line equal to its heading. The first five lines hold the words ledger and print. A decision stands under a `###` title with its question, and the picked option on a quoted line. The line `**Why:**` holds the why of the owner or the reason of the agent. `**Not chosen:**` is followed by one item per option, with its con on the same line. The table header is `| Decision | Decided | By |`. An empty level holds one line with the words no decision. The scenario of a question asked again is built in the phase idea.
- Code writer: only a printed entry with an answer of the agent needs a doubt. An option text of several lines is put on one line, and `|` is escaped in a table cell. The section of the decisions changed in the build lists the latest step of a chain. `decisions` refuses an archived change folder, as the other writing commands do.

### S5

- Test writer: at a write that leaves no doubt, the section of the least-confident choices holds the words no choice and doubt. `check` exits 0 right after each write, as the proof of the print. A hand-edited file makes `check` exit 1 and name `decisions.md`. A lint hit reads `decisions.md:<line>`. The test of "each command that writes the ledger" covers `ask`, `answer`, `choice`, `doubt` and `replace`.
- Code writer: each command that writes the ledger prints the file again (`init`, `claim add`, `claim update`, `ask`, `place`, `pull`, `choice`, `doubt`, `answer`, `replace`, `drop`, `keep`, `idea`); `event`, `rename` and `autonomy` write no ledger. A refused write leaves `decisions.md` untouched. `check` compares the file as exact text.

### S6

- Test writer: the eight stages stand in order in one sentence, list or table, with the long names of the levels. "Before the run folder is made" means before `ledger.py init`. The rules of the levels, the parents and the scopes live in `LEVELS.md`. A name question in `WRITE.md` is a sentence with ask or question beside same name, name exists, name taken or new name.
- Code writer: the steps 1 to 5 of `skills/idea/SKILL.md` keep their numbers, because other files and tests name them, and the opening maps them to the eight stages. A refine takes the name of the change and asks nothing on it. The ledger, bug and track rules stay in `SKILL.md`.

### S7

- Test writer: the replacement at its own level, the second look and the doubts go into `LEVELS.md`; the refine goes into the section A written change of `SKILL.md`; the rule that a marked entry holds the write back goes into `WRITE.md`; the parent of the entry of a design flaw goes into `FAILURES.md`. "Asks no product question" is read as no question of a level above. "At most five" stands in one sentence with "at least one".
- Code writer: each rule stands in one sentence. The lines on the parent and the scope of a replacing entry go beyond the tests and follow the tool.

### S8

- Test writer: the rule of the Slices section is found by YAML, with each field as a code span with its colon. The words five fields are not asked; the words four fields must be gone. The three kinds of change with no tracer bullet may stand in one sentence or in a lead line with its list. The code-writer brief gets no `May affect`.
- Code writer, round 1: the rule says exactly five fields. The done-when of `CUT.md` stands at its end. A slice that only adds tests reuses the `Tests only:` convention.
- Code writer, round 2: "you have recorded the cut" answers the finding of the session (see Failed checks and repeat rounds).

### S9

- Test writer: the rule of the least-confident choices may stand anywhere in Apply a gate of the owner-gate skill. "Before it says what the change does" is checked against the phrase what the change does. The path of `decisions.md` stands in the bullet of the paths of `contextFiles` or right beside it. The wording in `skills/slice-build/SKILL.md` may be one short sentence for each rule, because that file stands at its size limit.
- Code writer: `decisions` takes the change folder as `--run`. On exit 1 the way out is `doubt` on the least sure choice, then `decisions` again. The docs-writer brief gets no path of `decisions.md`. The rule of the summary holds at the plan gate only. Three sentences of `skills/slice-build/SKILL.md` were shortened to stay under the limit of 24,000 bytes of the plugin validator; the body holds 23,988 bytes.

### S10

- Test writer: the scenario of the conditional stages is tested on the real repo, with one test on a copy for a stage of Idea marked `Only when`. The open note of the stage Slices and tests may hold the words test strategy anywhere in its block. The link fixes are covered by the link checks of the tree check.
- Code writer, round 1: the stop "a change of the same name exists" moved from the old write stage to Intake. The loop of the stage map runs from Write to Product design, because a changed claim mark sends the session back to the grill. To stay under the word cap it cut both example notes of `docs/reference/idea.md`; the owner had them put back (see Answers of the owner in the build).
- Code writer, round 2: the label of the loop stands on two lines.

### S11

- Test writer: the planted words go into `other-roads.md`, before its last alert (which document gets the words?). "Names no word count" means that the output holds no number of the count and no phrase of the form "N words" (what is a word count in the output?). Words are counted by a split on white space, as the old check counted them.
- Code writer: the loop over the documents stays in check f, because it still runs the other rules of the documents. The sentence of `maintainer/README.md` ends at the rule of the alerts.

## Bugs, fix slices and leads

No writer reported a bug, and the build added no fix slice. S11 is a slice from an answer of the owner, not a fix of a bug.

Leads, for a later change or the refine:

- The plan names an update of `maintainer/test_ledger_skill.py`, a test file, inside the code tasks 1.3, 2.3, 3.3 and 4.3. A code writer may change no test file, so the test writer of each of these slices made that part in its tests commit.
- The body of `skills/slice-build/SKILL.md` stands 12 bytes under the limit of 24,000 bytes that `agy plugin validate --strict` holds for a skill. The next change that adds a sentence there must move text out of the file.
- Points that the specs leave open, each named by a test writer: whether `doubt: null` stands on every entry or only on a choice; what `choice` does with a `--con` for a letter that is no option; the list of the commands behind "each command that writes the ledger"; what a refused write does with `decisions.md`; the words of the fixed lines of `decisions.md`; "A name that changes later SHALL be checked in the same way", which stands in a requirement and in no scenario; "the refine reads the level from that parent", which stands in the design and in no scenario.
- The text tests of S6 to S9 check that a rule sentence stands in a skill. They cannot show that a session follows it.
- A question asked again with `ask --replaces` in the build leaves the old entry settled, so the section of the decisions changed in the build shows the old decision. The scenario "not the decision that it replaces" then holds for the decision blocks only.

Leads on the flow itself:

- The size limit of a skill covers the body of a `SKILL.md` only (24,000 bytes, held by the plugin validator). The other files of a skill have no limit. The owner wrote that skills keep a limit; whether the other files get one is open, and the session offered it as a later change.
- `ledger.py pull` saves the read of the Inbox thread into the folder that `--run` names. After the write stage that is the change folder, so the saved thread landed inside the repo. The session moved the file to the run folder, and no commit holds it.
- `examples/questions.yaml` passes `check` and reads as a ledger from before: its question entries hold no background and no pros and cons, which `ask` needs today.
- OpenSpec refuses a MODIFIED requirement that drops a scenario. A scenario that goes takes a removed requirement and an added one under a new name.

## Disputed tests

None.

## Guard tests

- S1: "A replace with a parent of its own"; "A ledger from before still passes the check" (two tests); "A parent that no entry holds"; the requirement text "also when that entry holds none" (two tests).
- S2: "The owner answers again"; "The owner delegates the answer".
- S3: "A choice of one option by a rule"; "An unknown scope".
- S5: "A ledger with no decisions file"; the condition "when a `decisions.md` stands beside the ledger" of the requirement; the Done when test that `check` exits 0 right after `decisions` has printed the file.
- S8: "The cut, then the seams", the part one question for each distinct seam; "A slice without the field", the part that the brief keeps Delivers, Seam and Done when.
- S9: "An answer in the build changes the file", the part that the file holds the section of the decisions changed in the build.
- S11: the three scenarios on the links of the reference documents, each by its existing test; the Done when part "the tree check passes on the repo".
- S6, S7, S8 and S10 rest on existing tests for the Done when part "the tree check passes on the repo", and S10 on the existing test of the word cap.

## Failed checks and repeat rounds

No red check and no test lock failed. The test command and the check command failed once, in the docs pass. Three slices took a second code writer, and the docs pass took a second docs writer:

- S3, round 1: the report of the code writer gave no place for one part of task 3.3, the example ledger `examples/questions.yaml`. No box was ticked, and one fresh code writer made that part.
- S8, round 1: the session read the new text and found one sentence against a decision of the design. The done-when of `skills/grilling/CUT.md` said that the owner agrees the cut, which makes the cut a stop for the owner in every run; the design says "A stop only where a decision is open". One fresh code writer corrected the sentence. No check had failed.
- S10, round 1: the session drew the new stage map as a picture and found the label of the loop cut off at the left edge. One fresh code writer put the label on two lines. No check had failed.
- Docs pass, round 1: with both examples back, the reference documents held 19,434 words, and the tree check failed at 19,166. The check command failed on check f, and the test command on 23 tests, each on the word count. The docs writer had trimmed three sentences that repeated others and stopped there, as its brief said. The design names the limit as a question to the owner, so the session asked. The answer is S11. The session set the changes of the docs writer aside as a patch while S11 was built, and put them back after its code commit.
- Docs pass, round 2: the brief of the first docs writer did not name `maintainer/README.md` and `workflow.html` as docs, and the first writer did not read `docs/design/` and `docs/decisions.md`. The brief was a miss of the session: `maintainer/README.md` still named two old stages. A second docs writer read these files and corrected that one. No check had failed on it.

## Stops

One. The build waited for the owner at the docs pass, on the word limit of the reference documents (see Answers of the owner in the build). One session built every slice.

## Answers of the owner in the build

- The owner wrote during S8: "I just remembered I want you to make sure to use the skill writing-for-agents when writing the skills." The records of the sub-agents showed that the code writers of S6 to S8 had loaded the skill, because their start message ordered it, and that the code writers of S1 to S5 had not: their start message only pointed at the opening lines of `tasks.md`, which hold the rule. That was a miss of the session. The writers of S9 and S10 got the order, and the skill text pass below covers S1 to S5.
- The session asked what to do about the two example notes that S10 cut from `docs/reference/idea.md` (248 words). The owner chose: "Put them back, and cut as many words elsewhere in the reference documents", with the note "The word count is not a hard limit you should follow for documentation". The session had given the code writer of S10 a target of 19,100 words, and that target caused the cut: a miss of the session. The docs pass put both notes back.
- The session asked what happens to the word limit, with three options: keep the limit and cut content, raise it to 20,000 words, or take it out of the tree check and the spec. The owner chose: "Take the word limit out of the tree check and the spec", with the note "There should not be a word limit on reference documentation but there should still be for skills". The session wrote the answer into the spec, the design, the tasks and the proposal, and built it as S11. No limit of a skill changed.

The third answer changed the spec, the design and the tasks. The ledger holds it as one entry of the phase build, which replaces the choice of the plan that the word limit stays. The first two answers changed no file of the plan.

## The skill text pass

After S10, one fresh writer with the `writing-for-agents` skill loaded read what the commits of S1 to S5 added or changed in `skills/ledger/SKILL.md` and `skills/grilling/LEDGER.md`: about 40 sentences. It corrected four and moved one, and changed no rule and no test:

- The `decisions` point of `skills/ledger/SKILL.md` held a copy of the form of the file. It now points at the section The decisions file of `skills/grilling/LEDGER.md`, the one place that holds the form. Its double negative "refuses for no missing doubt" became "never refuses for a missing doubt".
- The point on the scopes moved to stand before `ask`, and names the commands that take `--scope`.
- In the `replace` point, "may be none" became "may be `null`".
- In the form of `skills/grilling/LEDGER.md`, the comment of `opened_by` says "or the word idea".

Left as it is: the second look and the rule on an answer of the owner stand in both files, for two kinds of reader. The whole test command and the check command passed after the pass.

## The docs pass

Two docs writers worked one after the other, and the build made one docs commit.

The first docs writer:

- put both example notes back into `docs/reference/idea.md`, in the form of today. The example of an idea and its questions names its stages (Facts, Product design, Slices and tests). The example of a written change shows a slice block of five fields and names the files `questions.yaml` and `decisions.md`;
- corrected The Slices section of the same document, which S10 left with "four fields": it says five fields now, with `May affect`;
- added one point to The ledger of `docs/reference/README.md`: the parent of an entry, the reason for each option not picked, the second look, the doubt, and `decisions.md`;
- trimmed three sentences of the stage steps to come nearer to the old word limit. With the limit gone, the session put these three sentences back from the committed text, so the docs commit holds no trim.

The second docs writer corrected two sentences of `maintainer/README.md` that S10 made false: the stages that run only when (Side work is no stage any more), and the stage that holds the open note on the test strategy (Slices and tests).

Read and found correct: the root `README.md`, `GLOSSARY.md`, the other reference documents, `profiles/TEMPLATE.md`, `examples/openspec-config.yaml`, `docs/design/capture-system.md`, `docs/decisions.md`, `workflow.html` and the text of `diagrams/idea-stages.svg`. Left as history: `docs/research/`, `maintainer/designs/` apart from the links that S10 corrected, and `openspec/`.

No docs writer found a skill sentence that the change made false. Neither read every skill file line by line: the second one searched the skills for the old stage names, the old scopes and the word limit.

The reference documents hold 19,491 words. After the docs pass the whole test command ran 1,455 tests with no failure and 8 skipped, and the check command passed.

## Fix round

The round after the first verify pass. Base: main.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| The item of the scope `program-design` in `skills/grilling/LEDGER.md` still names the seam, which the change gives the scope `slices` | Test first | Fixed in `1a134c6`: the item names the file, the type, the signature and the call path, and the seam stands under `slices` only. No other sentence of the change put a seam under `program-design` |
| The block S11 of `design.md` held `May affect` after `Depends on`; the rule of the repo puts it after `Seam` | Fix | Corrected by the session in the tests commit of the round. The block is a plan edit that the session wrote in the build, so no code writer changed it |
| A replacement that keeps the letter of the picked option and changes its text marked nothing | Test first | Fixed in `1a134c6`: the tool compares the letter of the pick and the text of the picked option, so another text is another answer |
| A decision replaced twice left the entries below its first entry with no mark | Owner, then Test first | The owner chose to close the gap in this change. Fixed in `1a134c6`: the mark reaches each settled entry whose parent is the replaced entry or an entry that it replaced, back through every earlier replacement. The text that tells which entries get a mark says so now: `skills/grilling/LEDGER.md`, `skills/ledger/SKILL.md`, `skills/idea/LEVELS.md`, `docs/reference/README.md` and `docs/reference/idea.md` |
| `choice` refuses a `--con` for the picked option, which no requirement asked for | Owner | The owner kept the refusal. The spec holds it now, with the scenario "A reason against the picked option" and a guard test |
| `choice` refuses two `--con` for one option, which no requirement asked for | Owner | The owner kept the refusal. The spec holds it now, with the scenario "Two reasons against one option" and a guard test |
| `decisions` refuses an archived change folder, which no requirement asked for | Owner | The owner kept the refusal. The spec holds it now, as the requirement "The decisions command refuses an archived change" with its scenario and a guard test |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

Four, in one message, each answered with the recommended option:

- "A decision is replaced twice. Do the decisions below the first entry still get a second look?" Answer: "Close the gap in this change: the mark also reaches what an earlier entry of the same chain opened". The ledger holds the answer as one entry of the phase verify, which replaces the choice of the plan on the mark.
- "Does `choice` refuse a reason against the option that it picked?" Answer: "Keep the refusal, and write it into the spec".
- "Does `choice` refuse two reasons against the same option?" Answer: "Keep the refusal, and write it into the spec".
- "Does `decisions` refuse to print into an archived change?" Answer: "Keep the refusal, and write it into the spec".

### Commits of the round

- `7b1c505` test(ledger): cover the marks of a chain and the kept refusals (Tests-For: verify). It carries the edits of the spec and the design from the four answers, the corrected block S11 and the ledger.
- `1a134c6` fix(ledger): mark a second look across a chain of replacements

### Tests of the round

Eight new tests, none of an existing test changed. Red before the fix: the text test of the scopes, two tests of the same letter with another option text, and two tests of a decision replaced twice. Guards: the three refusals that the owner kept.

After the fix the whole test command ran 1,463 tests with no failure and 8 skipped, and the check command passed. The test files stand as the tests commit of the round left them.

### Assumptions of the writers

- Test writer: the case of the same letter follows the repro of verify (what setup?). After the first replacement with the same answer the test asserts that nothing is marked (does the first step need a check?). The archived ledger is a checked ledger copied into an archive folder under the temporary folder (how is it built?). The text test fails on the word seam in the item of `program-design` (how strict is it?). "The output names the letter" is checked as the existing tests check it, which is weak for the letter `a` (how is it checked?).
- Code writer: the answer of the replacing entry is compared with the answer of the entry that it replaces directly, and the marks go to what any earlier entry of the chain opened (which entry is compared?). The text of an option is compared with its white space collapsed, as the text of `other` was compared (how are the words compared?). An entry with no option text compares as empty.

### Leads

From the first verify pass, none of them changed by this round unless it says so:

- `skills/slice-build/FAILURES.md` and `docs/reference/other-roads.md` describe a fix slice block with four fields, and the rule of this repo asks for five.
- Possible duplicated code in `skills/ledger/ledger.py`: the set of the entry ids is built in two functions, and `replaced_entry` repeats the lookup of `find_entry`.
- The commit `a7e4cb9` has the type `docs` and also changes `maintainer/check_tree.py`.
- `openspec/verify.md` is still the template of the kit with its comments, and its section of the rules of the repo is empty.
- Open points of the spec that the test writer of this round named: the same words under another letter, and which id the mark holds after several replacements that each give another answer.
- Two leads of the first pass are corrected by this round: the point on the ledger in `docs/reference/README.md` says now that only another answer marks, and the two sentences of the Context of `design.md` that S11 made stale are corrected.

## Fix round

The round after the second verify pass. Base: main.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| Task 11.1 of `tasks.md` said why a test fails, against the rule on tasks in `openspec/config.yaml` | Owner, then Fix | The owner chose to correct the sentence. Corrected by the session in the tests commit of the round: the task ends with "Verify that the new test runs". The sentence is a plan edit that the session wrote in the build, so no code writer changed it |
| A new mark deleted the record of an earlier keep, which no requirement asked for | Owner, then Test first | The owner chose to keep every record. Fixed in `53c62fb`: `kept` is a list with one record for each keep, the oldest first; a new mark leaves the list as it is, and a later `keep` adds its record. The printed decisions file shows the reason of the newest keep. The spec holds it as the new requirement "Every keep of an entry stays on record" with two scenarios, and as the scenario "A decision kept twice shows its newest reason". The text says so now: `skills/ledger/SKILL.md` and `skills/grilling/LEDGER.md` |
| `doubt` takes a question that the agent answered itself, and the spec named only an entry of `choice` or of `replace` | Owner | The owner widened the spec: every settled entry that the agent answered is a choice of the agent, whichever command wrote it. The spec holds it now, with the scenarios "A doubt on a question that the agent answered" and "A question that the agent answered is on the list" and two guard tests. The tool did not change. One stale sentence, the item of `doubt` in `skills/ledger/SKILL.md`, is corrected in `53c62fb` |
| A lead of the pass, which the owner took into the round: the step of the write stage named `ask` and `choice` with no `--opened-by`, so a session that followed only that step met a refusal | Owner, then Test first | Fixed in `53c62fb`: the step of `skills/idea/WRITE.md` names `--opened-by` beside both commands, with the rule of `skills/idea/LEVELS.md`. The spec holds it as the scenario "An entry of the write stage names its parent". No other step of a skill named one of the two commands without the option |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

Five, in two messages, each answered with the recommended option:

- "A task of the plan says why a test fails. Do I correct the sentence?" Answer: "Correct the sentence".
- "A decision that was kept is marked again. What happens to the record of the first keep?" Answer: "Keep every record: the entry holds a list of its keeps".
- "Which decisions can hold a doubt?" Answer: "Every decision that the agent settled can hold a doubt: widen the spec". The ledger holds the answer as one entry of the phase verify, which replaces the choice of the plan on which entries count as a choice of the agent.
- "How does the next verify pass run?" Answer: "A scoped pass: every script check in full, and the reading checks only on the commits since the second pass". The second pass ended at the commit `ff66677`.
- "A step of the write stage names two ledger commands without the option that they need now. Do I fix it in the second fix round?" Answer: "Fix it in the second fix round".

### Commits of the round

- `6239654` test(ledger): cover the list of keeps, the doubt and the write step (Tests-For: verify). It carries the edits of the spec, the design and the tasks from the answers, and the ledger.
- `53c62fb` fix(ledger): keep every keep on record, name the parent at the write

### Tests of the round

Thirteen new tests and two changed ones. Changed: the test of the scenario "A marked choice is kept" and the test that runs the example lines of the ledger skill on a marked choice; both expected `kept` as one mapping, against the changed scenario. Red before the fix: both changed tests, four tests of the list of keeps, four text tests of the record of a keep, the text test of the item of `doubt`, and two text tests of the step of the write stage. The test of a decision kept twice was red only on its check that the ledger holds two records, because the print of the newest reason held already. Guards: "A doubt on a question that the agent answered" and "A question that the agent answered is on the list".

After the fix the whole test command ran 1476 tests with no failure and 8 skipped, and the check command passed. The test files stand as the tests commit of the round left them.

### Assumptions of the session and the writers

- Session: the printed decisions file shows the reason of the newest keep only, and the ledger holds every record (which reason does the file show after several keeps?). The owner was told in the thread of the run, before the tests were written.
- Test writer: a record of `kept` is a mapping, and the tests read its values and never its keys (how is a record shaped?). A new mark leaves the whole list equal to what it was (how exact is "as it is"?). The step of the write stage is the one numbered step that names both `ledger.py ask` and `ledger.py choice` (how is the step found?). Each fact of the text tests is looked for in one sentence with a loose pattern (how strict are the text tests?).
- Code writer: `keep` starts the list when the entry holds no `kept` or a value that is no list (what does the first keep find?). The printed file reads only a list, and no conversion of the form with one mapping exists, because the field is new in this change and no ledger holds that form (does the tool read the old form?). The step of the write stage points at `LEVELS.md` and tells the rule in one clause, because the step is read on its own (how much of the rule does the step repeat?).

### Leads

From the second verify pass, none of them changed by this round:

- The plan of this change against its own new rules: the blocks S1 to S10 of `design.md` hold four fields, `design.md` keeps its decisions under titles, the change folder holds no `decisions.md`, and `decisions` on a copy of the ledger exits 1 because no choice of the agent holds a doubt. All of it was written before the rules existed.
- Possible duplicated code in `skills/ledger/ledger.py`: the set of the entry ids is built in two functions, `replaced_entry` repeats the lookup of `find_entry`, and two functions work out the text of the picked option.
- A print of the decisions file that fails leaves the ledger written, because the print runs after the write of the ledger and its hash. `check` then reports the gap.
- `skills/slice-build/FAILURES.md` describes a fix slice block with four fields, and the rule of this repo asks for five.
- The commit `a7e4cb9` has the type `docs` and also changes `maintainer/check_tree.py`.
- `openspec/verify.md` is still the template of the kit with its comments, and its section of the rules of the repo is empty.
- The body of `skills/slice-build/SKILL.md` stands 12 bytes under the limit of 24,000 bytes of the plugin validator.

New in this round:

- Open points of the spec that the test writer named: nothing fixes the order of two keeps that hold the same time, and the spec does not say what `check` does with a `kept` that is one mapping.
- `pull` saves the read of a thread into the folder that `--run` names, which is the change folder after the write stage. The session moved the file to the run folder each time.

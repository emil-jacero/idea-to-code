# Build report: idea-seams-and-program-design

Base: main

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

The config holds no commit rules of its own, so the defaults of the commit skill hold.

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each code commit and before the docs commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A critical mark, from the text to the decisions file | `c945a2c` test(ledger): cover a critical mark from the text to the decisions file | `2e31861` feat(ledger): mark the critical behaviours of a change |
| S2: The seam map at Architecture design | `d54daed` test(idea): cover the seam map at Architecture design | `3c6944f` feat(idea): settle the seams at Architecture design as a seam map |
| S3: The four topics of Program design and the interface sheet | `10fc868` test(idea): cover the topics of Program design and the interface sheet | `1868559` feat(idea): work through four topics at Program design |
| S4: The script of the library check | `863b631` test(library-check): cover the script of the library check | `e0baf4f` feat(library-check): fetch the public facts of a library |
| S5: The library check as side work, and the libraries of a plan | `3e91eb2` test(library-check): cover the library check as side work | `0b53ca7` feat(idea): check a new library as side work and name it in the plan |
| S6: An answer becomes a rule | `3d65e23` test(grilling): cover an answer that becomes a rule of the repo | `1079e21` feat(grilling): keep an answer of the owner as a rule of the repo |
| S7: A slice names rows of the seam map, and the write stage writes the four sections | `dffa95b` test(idea): cover the rows of a slice and the four sections of a plan | `055eafe` feat(idea): write the four sections and check them in the lint |
| S8: The checks before the plan gate, what the plan gate shows, and the briefs of the writers | `ba6071a` test(idea): cover the checks of the sheet, the marks and the briefs | `dcf5819` feat(idea): check the sheet and show the marks at the plan gate |
| S9: The reference documents and the tree check | `1f83d28` test(docs): cover the words of each stage and the open note | `477e72d` docs(reference): describe the seam map and check the stage words |

Each slice has one tests commit and one code commit. The build added no slice.

Docs commit: `32fe71d` docs(reference): bring the other documents in line with the seam map.

Before the first slice, `claims check` listed two claims of the ledger. The session looked both up again, and each kept its mark. So `claim update` ran for both, and the tests commit of S1 carries the ledger and its hash file.

At the start, the test command ran 1,476 tests with no failure and 8 skipped, and the check command passed. After the last slice, the test command ran 1,780 tests with no failure and 8 skipped. The 8 skipped tests are those of `maintainer/test_build_site.py`, which need a package that this machine does not hold.

## How the session ran the build

One session built every slice. For each slice it started these sub-agents, each with a fresh context:

- one for the lookup of the files, the tests and the fixed phrases that the slice touches, at the size small;
- the test writer, at the size large;
- one for the red check, at the size large. It ran the new tests before any code and judged each one;
- the code writer, at the size medium;
- one that reviewed the diff of the slice before the code commit, at the size large. This review is no step of the slice-build skill: the session added it. A fresh code writer corrected each point of the review, and a new review followed, at most three times for one slice.

The session ran the new tests itself after each red check, ran the test lock and the whole test command before each code commit, and made every commit.

The briefs changed one rule of the skill. The tasks of this plan say "Update each test of the `May affect` files that reads a changed line" inside a code task. A code writer may change no test file. So the test writer of each slice made that part, in its tests commit.

## Assumptions of the writers

Each line gives the assumption, then the question that it answered.

### S1

- Test writer: The output names `--criterion` and the bad word, as argparse `choices` print them (how does a test tell the refusal of an unknown criterion from a missing command?). The `at` of a mark is the clock of the tool, which `LEDGER_NOW` sets (what is the `at` of a mark?). A second mark names the behaviour, an empty why holds the word `why`, and a why of blanks counts as empty (how does a refusal name its cause?). `check` names a broken mark by its behaviour, and a mark with an empty behaviour gets a `fail:` line with `critical` and `behaviour` (how does `check` name a broken mark?). The criterion cell holds the stored value, `Marked by` holds `agent`, and the header is `Behaviour | Criterion | Why | Marked by` (what does the table of `### Critical behaviours` hold?). The block is the last `###` block of `## Product design`, it stands once, and it prints even for a ledger with no decisions (where does the block stand?). With no mark the block holds the one line `No behaviour of this change is marked as critical.` (what does the block hold with no mark?). A mark has the keys `behaviour, criterion, why, by, at, dropped_by, dropped_why, dropped_at`, the last three `null` (in which order do the keys of a mark stand?). A write other than `critical add` adds no list `critical` to an older ledger (does a write add `critical` to a ledger from before?). `LEVELS.md` needs one sentence for each criterion with its scenario words, plus sentences for `critical add`, Product design and "no question to the owner" (what do the text tests in `LEVELS.md` expect?). Task 1.4 means `skills/ledger/SKILL.md` names `critical add` and the block, the form in `LEDGER.md` puts `critical` after `claims`, and the example ledger holds a list `critical` (how much does task 1.4 ask of the text?).
- Code writer, round 1: A mark stands when its `dropped_at` is empty (what counts as a mark that stands?). `critical add` refuses an empty `--behaviour` with exit 1 and writes nothing (does it refuse an empty behaviour?). The behaviour is stored with its white space made single (how is the behaviour stored?). A `---` line separates the new block from the decision blocks when Product design holds decisions (how are the block and the decisions separated?). `lint` does not change, because its checks belong to a later slice (does `lint` change?).

### S2

- Test writer: The old tests on the cut-then-seams order, on the cut as the parent of a seam, and on "one question per distinct seam" are deleted, and the two tests of the cut with scope `slices` stay (which existing tests fall?). The rule "no seam question after the cut" stands in `## The seam map` of `LEVELS.md`, and a slice takes its seam from the map anywhere in that file (where does "No seam question after the cut" stand?). The Done when scan covers every `*.md` under `skills/`, so the code writer must also rewrite one sentence of `skills/grilling/CUT.md` in this slice (what does the Done when line cover?). The `Slices and tests` row of the table of levels may name a seam only together with "seam map" (does the table of levels count?). Some sentence of `SKILL.md`, `LEVELS.md` or `SEAM.md` must say that a seam the owner gave goes to the ledger as an entry (does "the seam that the owner gave" need its own sentence?). The existing tests of "The grill ends at step" stay as guards, and two red tests were added for the changed text (is that scenario covered by the existing tests?). The two question-ledger scenarios whose rule does not change get no new test, and the change from "asked at" to "settled at" is not tested (why do two scenarios get no new test?). The print under `## Architecture design` is proven by an existing command-line test in `maintainer/test_ledger.py`, because the tool does not change (where is that print proven?). The step of `WRITE.md` on open seams is out of scope here and belongs to S7 (is step 6 of `WRITE.md` in scope?).
- Code writer, round 1: The scopes line of `skills/ledger/SKILL.md` was stale and is corrected (a seam was still listed in `slices`). The step of `WRITE.md` on a seam that is still open is left for S7 (is it in this slice?). `docs/reference/idea.md` and `docs/reference/other-roads.md` still describe the old seam asking and are left for the docs slice (do the docs change here?).

### S3

- Test writer: The title of `SECTIONS.md` is fixed by no source, so the test asks only for a first line that starts with `# ` (what is the exact title of `SECTIONS.md`?). The rules of the topics stand in `## The topics of Program design` of `LEVELS.md`, and the form of the interface sheet stands in `## Interface sheet` of `SECTIONS.md` (where does each rule of the topics stand?). The example of a command-line block goes in `## Interface sheet` of `SECTIONS.md` as a rule for a block whose seam is a command line (where does the example of the command line go?). A sentence of `LEVELS.md` that names a replacing entry together with a doubt must also hold a word such as every, each, any or whichever (how does a test check that the text does not name only a replacing entry?). A key named by its dotted name is a name in code font that starts with `parts`, `gates`, `commands`, `rules` or `agents` and a dot; the file names `i2c.yaml` and `gates.json` are not keys (what counts as a dotted key name?). A choice by a rule appears as "choice by that rule" (or a close form) or as `--by rule` (how does a choice by a rule appear in the text?). The Done when test needs its own copy of the tree, where `SECTIONS.md` must give no FAIL line, and the existing guard covers the repo itself (does the Done when line need its own copy of the tree?).
- Code writer, round 1: `LEVELS.md` does not point at `KEEP.md` yet, because that file belongs to a later slice (should `LEVELS.md` point at `KEEP.md` now?). The old line on the Program design point asked only with two real options stays as it was, because it does not contradict the new section (what happens to the old line 16?).

### S4

- Test writer: Saved answers have a fixed form of `url`, `request`, `status` and `body`: deps.dev, OSV, PyPI, npm and Go proxy addresses as the fixtures fix them, `request` null for a GET, `status` an integer, `body` the response text (in what form are `url`, `request` and `body` saved?). A wrapper makes every socket fail and logs each try, and one test runs the plain command (how does a test show "no call to a service"?). A first run writes `answers/`, and a second run on it with the same `--today` must write the same sheet with the same saved `url` and `request` (what is "the sheet of that check" for a check from saved answers?). For PyPI the not-found line holds `PyPI`, and for exit 3 `unknown_services` holds `osv`, `pypi` or `deps.dev` and the sheet names `OSV` or `deps.dev` (how are services named on the sheet?). The not-found line is the first non-empty line after the title, starts with `NOT FOUND: ` and holds ` does not know ` (where does the not-found line stand?). For cargo the `Registry` fact starts with `not read` (which value says the facts of the registry were not read?). The sheet holds the word `latest` and `version_taken` is `true` (how does the sheet say the latest version was taken?). When deps.dev does not know the module, `Licence`, `Scorecard`, `Stars` and `Forks` each read exactly `unknown`, with no flag and no `NOT FOUND` (which facts read `unknown` for a module that deps.dev does not know yet?). For a saved answer at another address, `Scorecard`, `Stars`, `Forks` and `All dependencies` read `unknown`, and the test changes all four deps.dev addresses (which facts read `unknown` there?). A flag line reads `- FLAG <fact>: <value>`, with `Concise Guide` for `Last release` and `Maintainers`, and a source in parentheses for known vulnerabilities (what does a flag line look like?). `Direct dependencies` and `Maintainers` start with the number (how do those values start?). The 12-month line is fixed by the last release of rsa on 2025-04-16, flagged on 2026-05-16 and not on 2026-04-01, and every other case uses a check day close to its release (where does the 12-month line fall?). `flags` in `facts.json` may be a list or a map, and must be falsy with no bad fact (is `flags` a list or a map?). A wrong call asserts nothing about stderr (what may the script write to stderr?).
- Code writer, round 1: The script does not call the Go list address, because no fact of the sheet needs it (does the script call `registry-list.json`?). When deps.dev names no source repository, the script takes it from the registry and calls deps.dev for that project (how does it take the repository then?). When deps.dev does not know the package and is not the decider, its project, dependency and version calls are skipped and each of its facts reads `unknown` (are those calls skipped?). After a not found of the deciding service the check stops, the sheet holds the title, the `NOT FOUND` line, the opening and a line for a silent service, `facts` is `{}` and `flags` is `[]` (are the other services called?). deps.dev wins for the licence, then the registry, and `none declared` is flagged only when deps.dev answered and the registry, where read, also answered (which licence wins?). `Maintainers` and `Install scripts` read `not read: ...` outside npm (what reads for them outside npm?). An OSV answer that is not a 200, a 404 included, counts as no answer and gives exit 3 (what does an OSV error count as?). The title for an unknown version is `# Library sheet: <system> <name> unknown` (what is the title for an unknown version?). The count phrase says fifteen while `SKILLS` holds seventeen folders, because the phrase counts the table rows and the tests fix it (why does the phrase say fifteen?). The text "four skills under Local skills" in `skills/CREDITS.md` was already wrong, and with the new bullet it is six in both places (what number goes there?).

The review of S4 overturned the first assumption of its code writer: the script calls the list address of the Go proxy now (see What the review of each diff found).

### S5

- Test writer: The size of the reader stands in `skills/grilling/MODELS.md` (the row) and in `## The reader` of `skills/library-check/SKILL.md`, which links `MODELS.md` and names no model (where must the reader's size stand?). `## The reader` of the library-check skill says the reader starts for a new library only and a changed version gets the script only (which text says that?). The order of preference, the question with sheet, alternative and own code, and the never-proposed unknown name stand anywhere in `skills/idea/LEVELS.md`, except that the folder of the check and its place before the question are read in `## Side work` (where do those rules stand?). The order is checked as one sentence or one list holding "prefer", the language, what the repo has, a new library and own code, in that order (how is the order checked?). "Not checked" is a fixed phrase, and "check did not run" is accepted for the side-steps question (is "the words that it was not checked" fixed?). A library line holds package system, name, version, new and sheet in one sentence or one list (what does a library line hold?). The Done when example line is the single line of a code block that holds `library_check.py` and `--answers`, the fixture folder is `<system>-<name>-<version>`, the placeholders become temp folders, the network is refused, and `sheet.md` must be written (how does the Done when test run the example line?). The three scenarios on writers, research run and result-gate guide already hold in `MODELS.md`, so their tests are guards (why are they guards?).
- Code writer, round 1: The topic-libraries text goes in a `###` subsection inside `## The topics of Program design` (where does it go?). The library line marks the repo status with `new` or `known` (what is the marker?). The older Side work bullet that names the dotted key of side steps is left as it was (what happens to it?).

### S6

- Test writer: KEEP.md must use the phrases that the spec and task 6.4 give, each matched inside one sentence of its section (which words must KEEP.md use?). The sentence "no file of the checkout during the grill" stands in `## The capture` of KEEP.md, and the test does not run `git status` (where does it stand?). The rule goes in step 8 of `WRITE.md` for the heading of its topic and the plan commit, and step 10 is accepted for the plan-commit sentence when it names the rule or the written standards (where in `WRITE.md` does the rule go?). The pointer in `LEVELS.md` `## Keep an answer` names `KEEP.md` and `idea-to-code:grilling` (does the pointer name the skill?). The ledger texts show `rule` on a line that names `--leads-to` or `leads_to` (how do they show the value?). The refusal of a wrong value must list `rule` in its `choose from (...)` part (must `rule` show in the refusal?).
- Code writer, round 1: No fixed phrase of `maintainer/check_tree.py` needed a change (does the tree check need a change?). KEEP.md says the capture goes in `captures/` in the form of the domain-modeling skill (where does the capture go?).

### S7

- Test writer: A hit names the slice by its block heading (`S2`) and the bad name from the `Seam:` line, on one line (how does a hit name the slice?). A row name is the first cell of a table row under `## Seam map`, trimmed, and names on a `Seam:` line are split on `;` (what is a row name?). A hit for a section names it with its `## ` prefix, and for a section out of order either of the two swapped sections is accepted (how does a hit name a section?). The seam check is not bound to the list `critical`, so a ledger with no such list and a seam map is checked (is the seam check bound to the list `critical`?). Each positive lint scenario first runs a control with one point changed that must exit 1, so it stays red until the lint exists (how can a passing scenario be red before the code?). The "not checked" scenarios are guards, with a break check made by making `cmd_lint` always print a hit (are they guards?). The Done when lint test finds the change folder by glob, skips when it is gone, and its control swaps the `Seam:` line of the S7 block (how does the Done when lint test find the folder?). The guard on `CUT.md` under "A slice names a row" was dropped in round 2 (is there a `CUT.md` guard?). Text rules are one sentence or one passage holding every key pattern, the four sections are `##` headings in the order Seam map, Interface sheet, Libraries, Docs, then `## A small change`, and a level counts as named when a sentence or row holds the name, the level and `first line` or `Settled at` (how are text rules checked?). The config test reads the `Seam:` field from `` `Seam:` `` to `` `May affect:` `` and needs `row` and `seam map`, and one design rule names the four sections in order (how does the config test read the field?).
- Code writer, round 1: A hit reads `design.md:<line> S2: the name <name> is no row of the seam map`, and a section hit reads `design.md: the section ## Libraries is missing` (how does a hit name the slice or the section?). Seam names are read only from `Seam:` lines at line start inside `###` blocks under `## Slices`, and the header row of the seam table is its first table row (where are seam names read?). The new design rule in the configs points at `skills/idea/SECTIONS.md` of the plugin for the form (what does the rule point at?).

### S8

- Test writer: The time of a drop is the clock of the call, as for `critical add` (where does the time of a drop come from?). A drop changes only `dropped_by`, `dropped_why` and `dropped_at` (what does a drop change?). `--by` takes `agent` or `owner`, and another value is a wrong call with exit 2 and nothing written (what does `--by` take?). A why of blanks is empty, exit 1 (what does `critical drop` do with it?). The lint reads a requirement as the text after `### Requirement:` in a `spec.md` under `specs/` of the change folder, and a word in a body is no requirement (how does the lint read a requirement?). The two checks of the interface sheet stand in step 9 of `WRITE.md`, the step that runs `openspec validate`, and the steps keep their numbers (where do they stand?). The owner-gate text goes in `## Apply a gate`, and the tests read names, not headings (where does it go?). "The brief names no seam map" is tested as a sentence of `BRIEFS.md` saying what a brief holds for such a design, plus a guard that the slice block input keeps `Seam`, and no test fixes the docs writer's brief (how is it tested?). A wrong `--by` is refused by argparse naming `agent` and `owner`, not as an unknown option (what does that refusal say?). Three light tests check that `skills/ledger/SKILL.md` and `skills/grilling/LEDGER.md` name `critical drop`, `--by owner` and the lint of a mark, although no scenario asks (does task 8.4 need a test?).
- Code writer, round 1: The time of a drop comes from the clock of the call, as `at` of add (where does it come from?). A name in a spec is the text after `### Requirement:` with white space collapsed, compared exactly (how is a name read?). The `--by` of `critical drop` defaults to `agent` (what is the default?). The new gate paragraph follows the paragraph that names the least-confident section in Apply a gate, because the file has no such heading (where does the gate text go?).

### S9

- Test writer: Each "passes" scenario also runs a control copy with no words that must fail, so the test is red before the code (how can a "passes" scenario be red before the code?). "The check passes" on a copy means no FAIL line in `docs/reference/idea.md`, because the minimal fixture breaks anchors that other documents point at (what does "passes" mean on a copy?). "Names the stage" means a FAIL line placed in `docs/reference/idea.md` that holds the stage name (what does "names the stage" need?). The text of a stage runs from its `## Stage <n>: <name>` heading to the next `## ` heading, subsections included (what is the text of a stage?). The words are read from raw text, so a document that writes them only in a code span fails (are words in a code span counted?). `critical behaviours` in the plural holds `critical behaviour` by substring (does the plural count?). The line-break test and the Product design and Slices and tests fault test go past the seven named scenarios, because the requirement text and the interface sheet ask for them (why those extra tests?). The Open note words are matched in any case (how are they matched?).
- Code writer, round 1: A word in a code span counts for the stage words, with fenced lines skipped (do code spans count?). A stage with a second note counts the notes that hold the words and wants exactly one, as before (what happens with a second note?). The Slices and tests frame says `Stops for the owner | None.`, because the stage asks no seam question (what does the frame say?). New text names no key of the config file by its dotted name (does the text name config keys?).

## Bugs, fix slices and leads

No writer reported a bug under Bugs fixed or Bugs left, and the build added no fix slice.

### What the review of each diff found

The review that the session added read the diff of each slice before its code commit. A fresh code writer corrected every point below before the commit, and no test file changed for it.

- S1: `check` names a mark with no behaviour by its place in the list. `skills/idea/LEVELS.md` holds one sentence for each criterion. `skills/ledger/SKILL.md` and the help of `critical add` name the refusal of an empty behaviour.
- S2: a seam that the owner gave is recorded as the owner's answer, not as a choice of the agent. `skills/CREDITS.md` described `SEAM.md` by its old role. One rule stood in three files and now has one home. One line break was lost and put back.
- S3: the text ordered `ledger.py choice --by rule` with no `--rule <file>`, which the ledger refuses. The list of the files of the written standards left out the list of written standards of the config file. One rule stood twice in `LEVELS.md`. Two sentences named sections that later slices write. One rule that nothing asked for was removed. The row Program design of the table of the levels contradicted the new section.
- S4: `--out` that names a file crashed with exit 1, and now exits 2. A truncated answer of a service crashed, and now counts as no answer, exit 3. The script never called the list address of the Go proxy, so the saved answers held no `registry-list.json`; it calls it now. A missing latest version beside a named version gave exit 3, and is now not found, exit 1. An error status of the list call counts as no answer.
- S5: the three new sections of `skills/library-check/SKILL.md` stood between a section and its own two parts. `LEVELS.md` said that the check runs for a new library only; it also runs for a changed version. `SECTIONS.md` left out a library that the owner names and that no sheet covers. Two sentences repeated a rule of the skill.
- S6: step 10 of `skills/idea/WRITE.md` listed the files of the captures without the file of written standards. `skills/idea/SKILL.md` listed the captures of the run folder without the capture of a kept rule.
- S7: `SECTIONS.md` said that a change that adds a library "is not small, whatever its size", against the spec. One rule that nothing asked for was removed, and the reason that the spec asks for was added. Step 9 of `WRITE.md` described the lint without its two new hits. The two configs lacked the sentence on a small change that adds a library.
- S8: the two new paragraphs of `skills/slice-build/BRIEFS.md` named the seam map also in a brief for a design with none. Step 9 of `WRITE.md` sent a hit on a mark to `design.md`; such a hit is corrected in the ledger or in the spec. `skills/ledger/SKILL.md` held two stale sentences on a mark that stands. The help of `lint` left out the check of the marks. `skills/owner-gate/SKILL.md` did not say where "not proven by a test" is read from. `skills/grilling/LEDGER.md` wrote `[--by owner]` for `[--by agent|owner]`.
- S9: a line break between two words inside a quoted note left the quote mark between them, so the new check failed falsely. The text of a stage ran on past a heading that is no stage heading, so words of a later section counted. The check stripped one quote mark only, in two places, so a note in a nested quote was not found.

### Leads

For a later change or the refine:

- `critical add` refuses an empty `--behaviour` with exit 1. No requirement asks for it: it is an assumption of the code writer of S1, and the skill text and the help name it.
- `skills/tdd/SKILL.md` still says "pre-agreed seams" and "the agreed seam". The term has no definition in the skills any more, since S2 took it out of `skills/idea/SKILL.md`. The sentences stay true for work outside a change, where the owner answers one question for each seam.
- An older bullet of the section Side work of `skills/idea/LEVELS.md` names the key of the side steps by its dotted name. The new text of this change names no key that way. The bullet is text from before, and no task names it.
- The body of `skills/slice-build/SKILL.md` stands 6 bytes under the limit of 24,000 bytes that `agy plugin validate --strict` holds for a skill. The next change that adds a sentence there must move text out of the file.
- The Done when test of S7, `TestTheLintPassesOnThisChange` in `maintainer/test_ledger.py`, runs `lint` on the folder of this change. It finds the folder by a search under `openspec/changes/`, the archive included, and skips when the folder is gone. Its control swaps the `Seam:` line of the block of S7 in a copy of `design.md`. So a test of the suite rests on a plan folder that the archive keeps: an edit of that line in the archived design breaks the test.
- The fixtures of the library check, under `maintainer/fixtures/library-check/`, are real answers of public services. The test writer took out the names, the mail addresses and the web addresses of people. It kept the repository addresses of four public projects, which hold account names. The session told the owner in the message of S4 and asked no question.
- Two tests of S9 go past the seven scenarios that the slice names: words over a line break, and the stages Product design and Slices and tests without their words. They test the text of the requirement and the interface sheet.
- The text tests of S2, S3 and S5 to S8 check that a rule sentence stands in a skill. They cannot show that a session follows it.

## Disputed tests

None.

## Guard tests

- S1: "A ledger from before" (check passes and the file holds no block of marks; a print again is the print of the earlier version) (2); "A ledger exists" (`init` on an older ledger exits 1 and changes nothing).
- S2: "The grill ends at step", the only stops are the plan gate and an open owner decision (1); "A seam has the scope of Architecture design", no seam takes the scope `program-design` (1); "The cut is an entry of the slices", the cut keeps the scope `slices` (2). The last three are renamed tests of older classes that the red check counts as guards.
- S3: "The agent made choices of its own", the doubts hold at least one and at most five, and they fall at the end of Program design (2); "Every decision was the owner's", with no choice of the agent the doubts mark nothing (1).
- S4: none.
- S5: "The writers of a slice", the test writer is large and the code writer medium; "A research run", it is small; "The writer of the result-gate guide", it is medium; "Only the table names a model", the library-check skill names no model; the Done when line, the example line with saved answers exits 0. Also the changed subtest of `maintainer/test_models_table.py` that the library-check skill names no model.
- S6: no new test. The red check names four existing, unchanged tests as guards: "An answer with thoughts, evidence and a document" (1) and "An answer with none of the three options", for answer, choice and replace (3).
- S7: "A design with no seam map is not checked"; "A plan from before is not checked"; "A small change with no design is not checked" (3, each: `lint` keeps exiting 0).
- S8: "A scenario that the interface cannot show", the check step is step 9 and the plan commit is step 10, the steps keep their numbers; "A design with no seam map", the slice block input keeps the `Seam` line (2).
- S9: "A stage Slices and tests without the Open note fails check_tree.py" (existing test, fixture changed); it guards the failure of a stage with no Open note.

## Failed checks and repeat rounds

No test lock failed. The test command and the check command failed in no run of the session.

The red check failed in six slices, each time before the tests commit. A fresh test writer corrected each fault, and a new red check followed:

- S1, round 1: one test fixed a word of the output that no source fixes, and one line of an existing test file changed by mistake. Round 2 passed.
- S3, round 1: one test forbade the file name `i2c.yaml` in a section, while the sources forbid only a key by its dotted name. Round 2 passed.
- S4, round 1: one class of tests passed before the code and was no guard, and one test fixed the error output of a wrong call, which no source fixes. Round 2 passed.
- S6, round 1: the new class stood inside an existing class, so one existing test moved. Round 2: one test read only step 10 of `WRITE.md`, while task 6.4 puts the sentence in step 8. Round 3 passed.
- S7, round 1: two new tests passed before the code and were no guard: the Done when test of the lint on this change folder, and a guard on `skills/grilling/CUT.md`. In round 2 the Done when test got a control that must fail, and the guard was dropped, because three red tests cover its scenario. Round 2 passed.
- S8, round 1: the test of an unknown value of `--by` passed before the code for a wrong reason, and one test fixed the text of the brief of the docs writer, which no spec fixes. Round 2 passed.

S2, S5 and S9 passed the red check in round 1.

Every slice took more than one code writer, because of the review that the session added. The numbers count the code writers after the first one: S1 two, S2 three, S3 three, S4 two, S5 three, S6 two, S7 two, S8 two, S9 three. No check had failed in any of these rounds: each was a point of the review.

## Stops

None. The build did not wait for the owner, and one session built every slice.

## Answers of the owner in the build

The build asked the owner no question. The owner asked for the status twice in the thread of the run, and the session answered there. After the second time, the session also sent a short message at each tests commit.

## The docs pass

One docs writer read the whole diff of the build against the docs, and the build made one docs commit: `32fe71d` docs(reference): bring the other documents in line with the seam map.

The docs writer checked the work of S9 against the lists New, Changed and Retired of the section `## Docs` of the design, point by point, and found each point met. The three retired phrases stand in no doc. It corrected five places in docs that the plan did not name:

- `docs/reference/README.md`, The ledger: two new points, one on the critical marks and one on an answer that became a rule.
- `docs/reference/build.md`, stage 3, step (b): where the design holds a seam map, the test writer builds the tests from the blocks of the interface sheet, and the code writer keeps the names of the sheet.
- `docs/reference/idea.md`: the example under The track question marks the refusal as a critical behaviour, and the agent settles its one sensible seam with no question. Side work names the library check.
- `maintainer/README.md`: check f names the words `test strategy document` of the open note and the words of the four stages.
- `workflow.html`, step 4 of the Idea phase: the step is "The seam map" now, and it shows one seam that the agent settled with no question.

Read and found correct: the root `README.md`, `GLOSSARY.md`, the reference documents `optional-parts.md`, `other-roads.md`, `setup.md`, `ship.md` and `verify.md`, `docs/decisions.md`, `docs/design/capture-system.md`, the text of the pictures under `diagrams/`, `profiles/TEMPLATE.md`, `skills/CREDITS.md`, `examples/openspec-config.yaml` and `examples/questions.yaml`. Left as history: `docs/research/`, `maintainer/designs/`, `CHANGELOG.md` and `openspec/`.

The docs writer changed no file under `skills/`. It searched the skill files for the old words of the seams, of the count of the skills and of the test strategy, and found one place: the two sentences of `skills/tdd/SKILL.md` that the leads name. It judged them still true.

Assumptions of the docs writer, each with its question:

- The example of `docs/reference/idea.md` asks no seam question, because one seam at `POST /files` has one sensible option. The count of three entries stays: two answers and one choice of a seam (does the example still say that the seam is asked?).
- Step 4 of `workflow.html` may drop its question line, because the page keeps its seven steps and their ids (may a step of the page lose its question?).
- The two new points on the ledger belong in `docs/reference/README.md`, the overview of the ledger (where do the marks go in the docs?).

After the docs commit, the whole test command ran 1,780 tests with no failure and 8 skipped, and the check command passed.

## Points that the specs leave open

Each test writer named the points of its scenarios that were too vague to test. They are leads for a later change of the specs.

- S1: how a mark with no behaviour is named, because a mark has no id; what "one sentence for each criterion" means, since a test cannot tell a defining sentence from another; whether one sentence must name all four criteria, as the spec requirement does, while the decided wording names them in four sentences; how the criterion cell writes `lost-data` and `public-contract`.
- S2: how a session shows that each slice takes a seam that Architecture design settled; what "settles that seam no second time" must say in words; the exact line form of "what each option catches and misses"; how the seam that the owner gave is recorded (owner answer, choice by rule, or choice).
- S3: how an error is reported as a point that a written standard settles (the tests check only the general rule); the words "whichever command wrote it" in the requirement; whether a session follows the rules at run time (between one and five doubts, nothing marked when the owner made every decision).
- S4: how the sheet says that the latest version was taken; how the sheet names the service on exit 3; how it names the source of the limit for vulnerability, licence and withdrawn flags; what "known vulnerabilities" reads when there is none; which PyPI facts count as facts of deps.dev; which of the four deps.dev answers changes for "another address"; what counts as the name of a real person in a fixture (repository addresses hold account names); what `Maintainers` reads for PyPI; the size of a fixture file (the brief gives about 100 kB, the spec none); the Go proxy addresses in the fixtures against the text rule on the at sign.
- S5: whether a session really starts the reader, writes `reader.md` with one line per flag, or makes no call (the seam catches a missing rule only); how the session reads the config of a package manager for "a registry of its own"; the overlap of "A library of a private registry" with "A library that the owner names as private".
- S6: how a session tells an answer that fits only this change from one a later change could meet again; how to show at the text seam that a rule is written into the file of written standards and that the config file stays unchanged.
- S7: how the output names the slice (heading, number or line number); which sections the lint lists for one missing section plus a present one; "a row for each part" as a session behaviour that a test cannot count; the exact first line of each section that names its level; the text of `skills/ledger/SKILL.md` for the two new lint checks, which has no scenario.
- S8: how the guide shows `## Critical behaviours` and `## Not proven by a test` (heading or sentence) in the overview or the chat summary; where "Not proven by a test" is read from; whether the lint output of a mark names a file and line; whether a requirement name with extra spaces or another case is compared loosely.
- S9: what "the check passes" means on a copy with a minimal fixture; whether the words count inside a code span or inside the Open note itself; whether a second Open note without the words is allowed.

## Fix round

The round after the first verify pass. Base: main.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each of the five commits that follow the tests commit of the round

The first verify pass gave one finding and eight leads. Everything else passed: the test command with 1,780 tests, the check command, the test lock, the docs check, the code review against the written standards, and the comparison with the plan, with 32 of 32 tasks done and a test for each of the 135 scenarios.

### Findings, routes and outcomes

| Finding or lead of verify | Route | Outcome |
| --- | --- | --- |
| Finding: `critical add` refuses an empty `--behaviour`, which no requirement asked for | Owner | The owner kept the refusal. The spec holds it now: the requirement "An empty or doubled mark is refused" names an empty behaviour, with the scenario "An add with an empty behaviour" and a guard test. The interface sheet of the design lists it under exit 1 |
| Lead: the lint also reads a heading that stands inside a fenced code block of `design.md` | Owner, then Test first | The owner had it fixed. The spec holds the new requirement "The lint reads no line inside a code block of the design" with three scenarios, and the interface sheet holds one sentence on it. Fixed in `3ba893e`: the function `outside_code_blocks` of `skills/ledger/ledger.py` blanks each line of a fenced block before the checks of `design.md` read it, so the line numbers of a hit stay. The point of `lint` in `skills/ledger/SKILL.md` and the help of `lint` say so |
| Lead: the limit of 12 months of the library check stands in two places | Owner, then Fix | The owner had it fixed. Fixed in `f927d20`: the function `months_before` computes the limit day from the constant `OLD_MONTHS`. The limit day is the same as before for every check day, the last day of February included |
| Lead: three sentences that are no longer right | Owner, then Fix | The owner had them fixed. The row `Who acts` of the stage Program design in `docs/reference/idea.md` names a library that is new to the repo, in `92c19f0`. The texts of `maintainer/test_ledger.py` that said "the five" values of `--leads-to` are corrected in the tests commit `9797ab6`: one docstring, two test names and one helper, which checks all six values now |
| Lead: the words "agreed seam" in `skills/tdd/SKILL.md` | Owner, then Fix | The owner had it fixed. Fixed in `f478843`: the skill says "settled seams" and "the settled seam", and one new sentence says what settled means. In a change the plan holds the seam, on the Seam field of the slice block. Outside a change the owner's answer settles it. The rule is as strong as before |
| Lead: repeated code in the scripts | Owner, then Fix | The owner had it fixed. In `f927d20`: the library check script holds what differs between the package systems in one place, the classes `Reading`, `PypiReading`, `NpmReading` and `GoReading` with the table `READINGS`, and the six functions that branched on the package system read from it. The function `go()` shares the helper `note_silent` with `Check.ask`. In `3ba893e`: the commands `critical add` and `critical drop` share the helper `mark_words`. In `dc4670f`: the pattern of the quote marks stands once in `maintainer/check_tree.py`, as the constant `QUOTE_MARKS` |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

Two, in one message:

- "The new command `critical add` refuses an empty name of the behaviour. The plan does not ask for that. Do I keep it?" Answer: "Keep the refusal and write it into the plan", the recommended option.
- "Which leads of verify do I fix in the same fix round?" The session offered five leads and recommended three of them: the lint and the code blocks, the 12 months, and the three sentences. Answer: all five, also "The words "agreed seam" in the tdd skill" and "Repeated code in the two scripts".

No answer replaced a decision that the ledger holds, so the ledger has no new entry. The two edits of the plan are in the spec of the ledger tool and in the interface sheet of the design.

### Commits of the round

- `9797ab6` test(ledger): cover the lint of code blocks and an empty behaviour (Tests-For: verify). It carries the edits of the spec and of the design from the two answers.
- `3ba893e` fix(ledger): read no line of a code block in the lint of a plan
- `f927d20` refactor(library-check): read each package system in one place
- `f478843` refactor(tdd): say settled seam where the text said agreed seam
- `92c19f0` docs(reference): name a new library in the row of who acts
- `dc4670f` refactor(maintainer): hold the pattern of the quote marks once

The fix-round text of the skill names one fix commit. This round has five, one for each concern, because the commit rules ask for one commit for each unrelated change. One code writer wrote all of it, and the whole test command ran once, on the tree that held all five, before the first of them.

### Tests of the round

Four new tests in `maintainer/test_ledger.py`. Red before the fix: the three tests of the class `TestTheLintReadsNoLineInsideACodeBlock`, one for each scenario of the new requirement. Guard: `test_guard_an_add_with_an_empty_behaviour_exits_1_and_changes_nothing`, for the refusal that the owner kept, with a break check. Changed with no change of an assertion: the test `test_each_value_of_leads_to_but_rule_is_written` and the test `test_a_value_of_leads_to_outside_its_values_exits_2_names_it_and_changes_nothing`, both renamed. Changed with one more value: the helper `assert_lists_the_values`, which also checks `rule` now.

The red check passed in round 1. It named two more names of the test file that still said "five", and a second short run of a test writer corrected them before the tests commit.

After the fix the whole test command ran 1,784 tests with no failure and 8 skipped, and the check command passed. The test files stand as the tests commit of the round left them.

### What the review of the diff found

The session let a fresh sub-agent review the diff of the round before the commits, as in the build. Round 1 gave two points, and a fresh code writer corrected both. Round 2 gave none.

- The new help of `lint` said that the lint reads no line inside a fenced code block. That is true for the checks of `design.md` only: the scan for ledger ids still reads every line. The help says "the checks of design.md" now, as the skill text does.
- Two reads of the library check script still branched on the package system outside the new place: the repository of a Go version, and which package systems have a licence in their registry. Both read from the new place now, with the same output.

### Assumptions of the writers

- Test writer: the guard shows that the ledger is not changed with a snapshot of the run folder, as the tests beside it do, and it asserts that the output names `--behaviour` (how does the test show "not changed"?). The test of a seam map inside a code block uses a ledger from before, so that the exit code rests on the `Seam:` lines alone (which ledger does that test use?). Two tests use a fence of backticks with an info string, and one a fence of tildes; no test indents a fence (which fence marks do the tests use?). The fenced `## Libraries` stands in the section `## Interface sheet`, where the lint of before found it in order (where does the fenced heading stand?).
- Code writer: a fence that is not closed runs to the end of the file (what does an unclosed fence do?). A closing fence need not be as long as the opening one, and it may carry an info string (what closes a fence?). A line of a fenced block is blanked and not removed, so that the line numbers of the lint stay (how do the line numbers stay?). What differs between the package systems stands in one small class for each system, with the defaults in a base class (what form has the one place?). The function `go()` still calls the caller directly for the list of versions, because that answer is plain text and `Check.ask` judges an answer as JSON (why does `go()` not use `Check.ask`?).

### Leads

Open after this round:

- The scan of `lint` for ledger ids still reads the lines of a fenced code block of `design.md`. The new requirement covers the four reads of the design: the sections, the slice blocks, the `Seam:` lines and the rows of the seam map.
- The spec leaves two points of a fence open: what an unclosed fence does, and whether a closing fence must be as long as the opening one. The code writer chose, and no scenario covers either.
- The tests of the library check script run on saved answers for four package systems: PyPI, npm, Go and cargo. They compare the sheet, the facts file, the saved answers and the exit codes. Maven, NuGet and RubyGems have no saved case: the tests cannot show that the rewrite left them the same. They use the base class, as cargo does.
- The two test files of the library check script hold 67 tests. The session wrote 137 in a message to the owner and in the brief of the code writer: a miss of the session, corrected in the chat. The code writer ran the two files after its edit only, and they passed. The whole test command had passed on the script of before, at the docs commit.
- The commit `477e72d` of S9 has the type `docs` and also changes `maintainer/check_tree.py`.
- The fixtures of the library check keep the repository addresses of four public projects, which hold account names. The session did not offer this lead for the round: the owner knows of it from the message of S4.
- The leads of the build that this round did not touch stand in the section Leads above: the bullet of Side work that names a key by its dotted name, the size of the body of `skills/slice-build/SKILL.md`, the Done when test of S7 that rests on the plan folder, the two tests of S9 beyond their scenarios, and the text tests that cannot show that a session follows a rule.

Closed by this round, from the section Leads above: the refusal of an empty behaviour is in the spec, and `skills/tdd/SKILL.md` no longer says "agreed seam".

## Fix round

The second round. The owner's answer at the result gate started it. Base: main.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each of the two commits of the round

The second verify pass gave no finding, so verify had passed, and it listed six new leads. At the result gate the owner approved the result. Beside the review, the owner picked one group of the open leads to be fixed before the change ships: two sentences that this change wrote.

### Findings, routes and outcomes

| Lead of the second verify pass | Route | Outcome |
| --- | --- | --- |
| `docs/reference/README.md` says that the lint "refuses" a mark that names no requirement. The lint lists such a mark and exits 1 | Owner, then Fix | The owner had it fixed. Fixed in `00c2c65`: the point Critical marks of the overview of the ledger says that the lint lists such a mark. That is the word of the requirement, of the point of `lint` in `skills/ledger/SKILL.md` and of `docs/reference/idea.md` |
| The sentence of `skills/tdd/SKILL.md` on a settled seam names only the Seam field of the slice block, and leaves out the `Seam:` line of a small change in `tasks.md` | Owner, then Fix | The owner had it fixed. Fixed in `4190158`: the sentence names both places where a plan holds a seam, the Seam field of the slice block in `design.md` and, in a small change, the `Seam:` line under the heading of its task section in `tasks.md`, which is its slice block. The rule is as strong as before |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

One, beside the guided review of the result: "Which of the open leads do I fix before Ship?" The session offered three groups and recommended the first: "Two sentences that this change wrote", "The lint also skips code blocks when it looks for ledger ids" and "Three more smells in the library check script". Answer: "Two sentences that this change wrote". The verdict on the review was an approval.

The answer replaced no decision that the ledger holds, so the ledger has no new entry. The round changed no file of the plan apart from this report.

### Commits of the round

- `00c2c65` docs(reference): say that the lint lists a mark with no requirement
- `4190158` refactor(tdd): name the seam line of a small change as settled

The round has no tests commit. No test reads either sentence, and the round changes no code. It has two commits, one for each sentence, because the commit rules ask for one commit for each unrelated change. The whole test command ran once, on the tree that held both, before the first of them.

### Tests of the round

None is new, and none changed: the test files stand as the commit `31a706e` left them. The whole test command ran 1,784 tests with no failure and 8 skipped, and the check command passed.

### What the review of the diff found

A fresh sub-agent reviewed the diff of the round before the commits, as in the build. Round 1 gave one point, and a fresh writer corrected it. Round 2 gave none.

- The first text of the new sentence said "in a small change with no slice block". That is false: in a small change, the task section is the slice block, as the briefs of the slice-build skill say. The fault came from the brief of the session, which said that a small change has no slice block. The first writer followed it, and also reported the first bullet under the sentence as wrong for a small change. With the corrected sentence that bullet is right as it stands, and the lead fell away.

### Assumptions of the writers

None. The writers listed no choice that the brief left open.

### Leads

Open after this round:

- The two groups that the owner did not pick. The scan of `lint` for ledger ids still reads the lines of a fenced code block of `design.md`. And the library check script holds three smells that the second verify pass named: two methods of `Check` only hand a call on, three places still choose by package system beside the table `READINGS`, and `NpmReading.withdrawn` calls `install_scripts` for the record of the version, which only a comment says.
- The rewrite of the library check script in `f927d20` adds 154 lines and removes 75 under the type `refactor`, and no saved case covers Maven, NuGet and RubyGems.
- The leads of the first fix round and of the build that no round touched stand in the sections above.

Closed by this round: the two sentences.

## The merge of the default branch

After the archive, the default branch moved: it got the change `config-form`, which gives the config file `i2c.yaml` a version and kind blocks and renames its keys, and then release 0.9.0. The pull request of this change then conflicted with it. The owner asked for an analysis and a plan first, and chose a merge commit over a rebase.

- `249e9af` chore: merge main into the seam map change

The merge brings the default branch at `db0f30a` into the working branch. Both sides changed 27 files. Git merged 23 of them by itself. Four conflicted, and a fresh writer resolved them by one rule: the text of the default branch stays word for word, and what this change added comes on top.

| File | What the default branch did | What this change keeps on top |
| --- | --- | --- |
| `GLOSSARY.md` | the terms Migration and Version | the term Seam map |
| `skills/CREDITS.md` | new wording on the Inbox and the owner gate, and the keys of the new form | the bullet of the library check skill, the sentence on `SEAM.md`, and the counts fifteen and six |
| `skills/idea/LEVELS.md` | the key of the side steps in the new form | the line on the side work of the library check |
| `skills/idea/WRITE.md` | the keys of the ADR folder and of the slice check script in the new form | steps 8, 9 and 10 of this change |

This change named a config key in two places only, both in lines that conflicted. Both hold the new form now.

A fresh reviewer read the merge commit against both sides. It found no sentence that the result lost, doubled or changed in the four files, and no sentence of this change, in any file, that names a key, a block or a switch of the old form in backticks or in plain words. Its other points are in the fix round below.

## Fix round

The third round. The owner's answer to the plan for the merge started it, after the result gate and after the archive. Base: main, read as `origin/main`, because the local branch is behind the remote.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit of the round that is no tests commit

On a trial merge, made before the release commit joined the default branch, the check command passed with 19 checks, and the whole test command ran 2,047 tests with one failure. The release commit changes no test. The round mends that failure, and three rows that the review of the merge found.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| The test of the record of the version fails on the merged tree: `examples/openspec-config.yaml` differs from its hash in the record of version 1, and the change owes version 2. Slice S7 changed three rules of that file and added one, and setup copies the file into a repo. The rule that such a change raises the version came with the default branch, after this change was planned | Owner, then Test first | The owner chose version 2. The session wrote it into the specs, a test writer wrote the tests (`bae77c1`), and a code writer wrote the code (`9724486`) |
| `skills/setup/CONFIG.md`: the row of the switch of the side steps does not name the library check skill, which reads it since this change | Fix | Fixed in `560cb2d` |
| `skills/setup/CONFIG.md`: the row of the list of written standards names only the code review. Since this change, the idea command and the grilling skill read that list too | Fix | Fixed in `560cb2d` |
| `skills/CREDITS.md`: the row of the grilling skill names each new file of that skill and not `KEEP.md`, which this change added | Fix | Fixed in `560cb2d` |
| Three tests of this change check that its new text names no config key by its dotted name, and they match only keys of the old form: `test_the_section_names_no_key_by_its_dotted_name` in `maintainer/test_idea_skill.py`, and the pattern `DOTTED_KEY` in `maintainer/test_keep_answer.py` and in `maintainer/test_library_check_skill.py` | Lead | Not changed. The reason is under Leads |

No finding was about a past commit, and the round has no test-lock finding.

### Questions to the owner

Two, in one message with the analysis and the plan.

- "How does this change pay what it owes to the config version?" The session offered three ways and recommended the second: "Add version 2, as the rule says", "Fold it into version 1, which no release holds yet" and "Take the edit of the example config out of this change". Answer: "Add version 2, as the rule says", with the note "Just made a new release". The recommendation rested on version 1 being unreleased. Release 0.9.0 came out before the answer, so it no longer held.
- "Do I rebase the branch, as you asked, or merge `main` into it?" The session recommended the merge commit. Answer: "Merge commit".

The answers replaced no decision that the ledger holds, so the ledger has no new entry.

### The spec edits of the round

The change is archived, so its delta specs were merged already. The round added two delta specs to the archived folder and merged them into the main specs. The tests commit carries both.

- `specs/config-migration/spec.md`: six requirements changed and one is new.
  - Changed: "A migration program takes a config file to the current version" (a file from before the version ends at `version: 2`), "The program reports each move" (on a file of version 1 each comment stays at its place, and the program prints no comment), "The first step moves each key to its home" (the step gives the file a version, which each later step raises), "A migration guide holds one section per version" (two new scenarios on the section of version 2), "The version stands in four places that agree" (the scenario "The guide is behind" in general words) and "Each step of the program has a test on an old file" (a new scenario on the step to version 2).
  - New: "The second step changes only the line of the version", with four scenarios.
- `specs/setup-command/spec.md`: "Setup writes the current version" (a fresh repo gets `version: 2`).

Each changed requirement keeps the name of every scenario that it had. `openspec validate --specs` passes on all 20 main specs.

### Commits of the round

- `bae77c1` test(setup): cover version 2 of the config file (tests commit, `Tests-For: verify`)
- `9724486` feat(setup): raise the config file to version 2
- `560cb2d` docs(skills): name the new readers of two keys and the keep file

The round has two commits beside the tests commit, because the three rows have nothing to do with the version, and the commit rules ask for one commit for each unrelated change. The whole test command ran once, on the tree that held both, before the first of them.

### What version 2 is

- Version 2 changes no key of `i2c.yaml`. The check script accepts the same keys, and the record of version 2 holds the keys of the record of version 1.
- The check script holds the current version 2. A file of version 1 still works: the script exits 0 on it and prints its line of news.
- The migration program has a second step. On a file of version 1 it changes the number of the version and keeps each other byte: each comment, each line end and the layout. It prints no line on a comment. A file from before the version goes through both steps, is written anew as before, and ends at `version: 2`.
- The migration guide has a section `## Version 2` with the six parts. It names the four changed rules of the example OpenSpec config, and the session shows each to the owner before it changes one.
- The example config file, the setup skill and the conversion of the old places write `version: 2` as the first line of a new file.
- The setup skill and the guide now say which sections a file reads: the section of each version above its own, so a file of version 1 reads the section of version 2 only.

### Tests of the round

The tests commit changes five test files and adds none: `maintainer/test_setup_version.py`, `maintainer/test_migrate_config.py`, `maintainer/test_migrate_guide.py`, `maintainer/test_check_config.py` and `maintainer/test_setup_choices.py`.

- 15 tests are new: 7 on the second step of the program, 6 on the section of version 2 of the guide, 1 on the check script with a file of version 1, and 1 on the setup texts.
- The test of the record that failed on the merged tree stays as it was written. It was the first red test of the round.
- 93 tests were red at the tests commit, each because the tree was still at version 1. 78 of them are tests of the default branch that the round corrected or that went red through a raised fixture.
- 9 tests are guards, each with a break check in the report of the test writer: five in `maintainer/test_setup_version.py` (the guide behind, the guide ahead, an example file of another version, an example file one below, and the keys of the record of version 1), three in `maintainer/test_check_config.py` (the first version, and two on a file that is ahead) and one in `maintainer/test_migrate_config.py` (a file that is ahead).
- New fixtures: the record `maintainer/fixtures/setup-version/2/`, and two old example files of version 1 under `maintainer/fixtures/migrate_config/`, one of them with comments above the version, on the line of a key and between two blocks. The record of version 1 is unchanged.
- Changed fixtures: the first line of each of the 32 files under `maintainer/fixtures/check_config/` that held `version: 1` now holds `version: 2`, so that each is a current file.

The whole test command ran 2,064 tests with no failure and 8 skipped, and the check command passed with 19 checks.

### What the red check and the reviews found

Fresh sub-agents ran the red check on the tests and reviewed the code before its commit, as in the build.

- Red check, round 1: one fault. A new test compared the record of version 2 with the record of version 1, two fixtures that the round itself wrote, so no code could make it fail. A fresh test writer removed it. A guard through the check script took its place: the keys that the script accepts are the keys of the record of version 1. Round 2 passed.
- Code review, round 1: two sentences of the section "Read its output" of the guide were false. One said that the last line is the only line for a file of version 1, and a value given with `--set` adds a note. The other said that a trial run prints the same lines, and a trial run prints its own last line. Both corrected.
- Code review, round 2: one comment of the program said that no step ran on a file of version 1. The step to version 2 runs on it and uses no given value. Corrected. Round 3 found nothing.
- The reviewer ran the program on files of version 1 in eleven forms, among them line ends of two bytes, a lone carriage return, no line end after the last line, a byte order mark, a quoted key, a comment on the line of the version and the version as the last key. Each run changed only the number, and the result passed the check script.
- The session read the diff after the reviews and found one sentence that they had missed. The setup skill said to read the guide "from the version of the file", so a file of version 1 would read the section of version 1 again. A fresh writer corrected it in the setup skill and in the first paragraph of the guide, and wrapped two long lines. A review of that round found nothing.
- Both reviews listed one sentence of `maintainer/README.md` as a lead, because the diff did not touch that file: it said that the test of the program runs it on a file from before the version, and left out the file of version 1. The session had it corrected, because the brief of the round named that file.

### Assumptions

Choices of the session, which the owner's answer did not fix:

- A file of version 1 still works, and the oldest version that works stays 1. Version 2 changes no key, so nothing in such a file is wrong.
- The step to version 2 keeps each byte of a file of version 1 apart from the number. The owner's answer named a step "that changes only the version line". The program was built to write a file anew from its values, which loses comments, so the round gave the step a path of its own.
- The output of the program gets no new kind of line. On a file of version 1 it prints the line that says the file is migrated, and a note for a value given with `--set` that the file does not need.
- The guide names no release number for version 2, because no release holds it yet.
- The record of version 1 stays in the kit, unchanged: release 0.9.0 holds that version.

Choices of the writers:

- The test writer raised all 32 fixtures of the check script to version 2, and not only those whose tests would break, so that each fixture is a current file. The scenario "The first version" is tested on a copy of version 1 in a temp folder.
- A file that is ahead is `version: 3` in the test of the program, and the current version plus one in the tests of the check script.
- The test of the four changed rules asks the section of version 2 for six words that the brief gave. Two of the rules share the words `seam map`, so the test cannot tell those two apart. The review read the section and found each of the four rules named.
- The code writer chose the path by one test: a file with no version is written anew, and a file with a version keeps its text. A later step that changes a key needs an edit of its own to the text of the file.
- The program reads the file with its line ends as they are and writes them back unchanged. The step to version 1 still reads each line end as one newline, as before.

### Leads

Open after this round:

- The three guards on dotted key names match only keys of the old form. The session did not turn them to the new form. The rule behind them stands in the design of this change with its reason: the change `config-form` was in its build, so this change named no key. That change is merged, the default branch names keys by their dotted names, and the tree check refuses a key of the old form in the whole kit. To turn the guards would make a rule that nobody decided. The owner may remove the three guards or keep them.
- The step to version 2 finds the path of a file by its version alone. A later version that moves a key of a file of version 1 needs a way to change the text of such a file and keep its comments. The kit has none yet.
- The leads of the two earlier rounds and of the build that no round touched stand in the sections above.

Closed by this round: the failing test of the record of the version, and the three rows.

## Fix round

The fourth round. The fourth verify pass started it, with one finding. Base: main, read as `origin/main`, because the local branch is behind the remote.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the commit of this report. The other commit of the round is a tests commit.

The fourth verify pass read the commits after the merge, the four files that the merge resolved by hand, and the two delta specs of the third round, and it ran the checks of the repo on the whole tree. The change is archived, so the pass could not run the comparison of OpenSpec on an active change, and it left out the seven delta specs that the earlier passes compared. The test command (2,064 tests), the check command (19 checks), the test lock, the docs check, the code review and the comparison of the two delta specs gave no finding. The check for unasked work gave one.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| On a file of version 1, the migration program prints `note: --set <key> is not needed by this file: ignored` for a value given with `--set` that the file does not need. No requirement asks for that note. The program of the default branch prints the same note for a file from before the version, and no requirement asks for it there either. The cause in this change: the brief of the session asked the code writer of the third round for the note, and the session did not write it into the spec | Owner | The owner keeps the note. The session wrote it into the spec, for both kinds of file, and the finding is closed. Two guard tests cover it (`a77d040`) |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

One: "Do I keep the note on a value that the file does not need, for a file of version 1?" The session offered two ways and recommended the first: "Keep the note and write it into the spec" and "Remove the note for a file of version 1". Answer: "Keep the note and write it into the spec".

The answer replaced no decision that the ledger holds, so the ledger has no new entry.

### The spec edit of the round

The requirement "The program writes the whole file or nothing" of `specs/config-migration/spec.md` got one sentence and one scenario. The sentence: a value given with `--set` that the file does not need gets one line of the output that starts with `note:` and names its key, and it is not written into the file. The scenario, "A value that the file does not need", holds for a file from before the version and for a file of version 1. The requirement keeps its three other scenarios. The delta spec in the archived folder and the main spec hold the edit, and the tests commit carries both. `openspec validate --specs` passes on all 20 main specs.

### Commits of the round

- `a77d040` test(setup): cover the note on a value that is not needed (tests commit, `Tests-For: verify`)

The round has no code commit: the behaviour stood in the code, and the round changes no production file.

### Tests of the round

Two new tests in `maintainer/test_migrate_config.py`, both guards, at the command line of the program:

- `test_a_value_that_a_file_from_before_the_version_does_not_need_gets_a_note`: on a file whose migration needs no value, the output holds one line that starts with `note:` and names the key, and the new file does not hold the value.
- `test_a_value_that_a_file_of_version_1_does_not_need_gets_a_note`: on a file of version 1, the output holds that line, and the new file differs from the old one only in the line of the version.

The test writer ran the break check for both, and the file was restored. A fresh sub-agent ran the red check and broke the code again on a copy of the tree, in three ways: the note of the first path, the note of the second path, and a write of the given value. Each break made its test fail on an assertion of the scenario. The module of the program runs 101 tests, and all pass.

### Assumptions of the writers

- The tests read "one line" of the scenario as exactly one line that starts with `note:` and names the key. They pin no other word of the line.
- The test on a file from before the version uses the fixture whose every part is off, because its migration needs no value.

### Leads

New leads of the fourth verify pass, none with a written rule behind it:

- `migrate()` in `skills/setup/migrate_config.py` chooses the path of a file by `version == 0` in three places. This is the lead of the third round on the path of a file, seen from the code.
- `StepToTwo.__init__` takes four arguments that it does not use, because the program calls each step in the same way.
- The helper `news_lines()` stands in two test files, `maintainer/test_migrate_config.py` and `maintainer/test_check_config.py`.
- The title of the merge commit has no scope. The commit rules allow that for a change that spans the whole repo.
- Not from this change: `docs/reference/verify.md` line 117, a line of the default branch, reads "a fixed smell baseline only It is callable by hand", where a full stop or a word is missing.

The leads of the earlier rounds and of the build that no round touched stand in the sections above.

Closed by this round: the note on a value that the file does not need.

## The fifth verify pass

The fifth verify pass ran on the tree of the fourth round, at `3b02b10`, with the limits of the fourth pass. It gave no finding, so verify has passed.

- The test command ran 2,066 tests with no failure and 8 skipped, and the check command passed with 19 checks.
- The test lock listed no commit, and the docs check and the code review gave nothing.
- A requirement asks for each behaviour of the commits after the merge, the note on a value that the file does not need included.
- Each of the 27 scenarios of the two delta specs of the third and fourth rounds has a test, and each requirement stands in its main spec word for word.

The pass listed two new leads.

- `openspec validate --specs` passed and printed one warning: the requirement "The first step moves each key to its home" of the migration spec was 559 characters long, past the 500 that the tool allows without a warning. The edit of the third round had made it longer. The session shortened the sentence that it had added, in the delta spec and in the main spec (`b5d2c65` docs(openspec): shorten one requirement of the migration spec). After that commit the requirement said that the program writes the version as the first line, and no longer that the step gives the file a version which each later step raises. No scenario changed, and the validation passed with no warning. The commit holds the two spec files and nothing else, no test reads the text of a main spec, and the check command passed before it. This commit came after the fifth pass.
- Open: the guard `test_the_check_script_accepts_the_keys_of_the_record_of_version_1` in `maintainer/test_setup_version.py` compares the keys that the check script accepts with the record of version 1, with no bound on the version. A later version that adds a key makes it fail, and the author of that version must retire it.

The other leads of the pass stand in the sections of the third and fourth rounds.

### The check of the commits after the pass

A fresh sub-agent then read the two commits that came after the fifth pass: `b5d2c65` and the commit of this section. It ran the check command, the test lock, the validation of the specs and three test modules (133 tests), and each passed. It gave one finding and two leads.

- The finding: this section gave the count of the scenarios as 26, as the report of the fifth pass does. The two delta specs hold 27 scenarios: 26 in the migration spec and 1 in the setup spec. The count above is corrected.
- The first lead: since the third round, the requirement "The first step moves each key to its home" said "The program SHALL write the version as the first line", with no word on the kind of file. On a file of version 1 the program leaves the line of the version at its place, as the requirement of the second step asks. On the default branch, the step to version 1 holds that duty. The session gave the duty back to that step (`837364c` docs(openspec): bind the first line of the version to the first step), in the delta spec and in the main spec. No scenario changed, the validation passes with no warning, and the check command passed before the commit.
- The second lead: the report of the fifth pass, a working file of the session outside the repo, holds the same wrong count. No file of the repo holds it.

A second check of this kind, by another fresh sub-agent, read `837364c` and `600f498`. It gave one finding: this part named one lead where the first check had listed two. The count and the second lead above are the correction. Its other checks passed, and it found the new sentence of the requirement true of the program for both kinds of file. It listed one lead: the requirement says "the version" and names no number. For a file from before the version the program writes the current version, as the scenarios ask.

# Briefs

The briefs you send in a slice build and in its fix round after verify, one per sub-agent: the test writer, the code writer, the drafter of a slice summary (after each code commit of a slice build), in a fix round that holds a Docs finding the docs writer, and in a merge round the merge writer. Send each one as the fresh sub-agent's whole prompt: fill every `<placeholder>`, leave out each input line and paragraph that does not fit the repo or the round (a repeat-round line in a first round, the tests commit in a repo without specs, the glossary or the ADR folder in a repo that has none), and append [Rules for both writers](#rules-for-both-writers) to the brief of each writer, never to the Drafter brief: its report has its own form and hands back no owner decision. Append [Four cases of a design flaw](#four-cases-of-a-design-flaw) too, to the brief of the test writer and of the code writer only. Each input carries a "why" line: with the reason in hand, the writer can handle a case the brief did not foresee.

The test writer runs at the size `large`, and the code writer, the drafter, the docs writer and the merge writer at the size `medium`; [MODELS.md](../grilling/MODELS.md) holds the model of each size, and you name no model.

For a design that holds no seam map, leave out the paragraph on the seam map in the test writer brief and the paragraph on the interface sheet in the code writer brief; the `Seam` line of the slice then stays an interface in words.

## Test writer

You write the tests for `<slice S<n>, or the verify findings below>` of the OpenSpec change `<change>`, before the code that makes them pass is written.

Inputs:

- The project context, the `context` text of the apply instructions: `<context>`. Why: it holds the rules and the setting of the repo that your tests follow.
- The paths of `contextFiles`: `<paths of contextFiles>`, the proposal, delta specs, design and tasks of the change. Why: the spec is the source of every expected value.
- The path of `decisions.md`: `<path of decisions.md>`. Put it in only where the change folder holds the file; the CLI does not return it. Why: it holds each decision of the change with its reason, so your tests keep to what was decided.
- The repo at HEAD, with its root at `<repo root>`. Why: your tests follow its test layout and conventions, and build against the code that exists now; run every command from the root.
- The repo's test command, `<command>`, the runner line of the slice, `python3 <folder of the idea-to-code:slice-build skill>/runner.py run test_scope --change <change> --slice S<n> --base <default branch>` (the whole suite in a repo with no `repo.commands.test_scope`), and its test-file patterns, `<test-file patterns>`. Why: you run the new tests with `runner.py run test_scope --tests <paths of the new tests>` before their tests commit exists, and only a file that matches a pattern counts as a test file, in the tests commit and in the test lock.
- The slice block: `<Delivers, Seam, May affect and Done when of S<n>>`. Put the `May affect` line in only where the slice block holds it; a block with no `May affect` field gives no such line. Why: Delivers bounds what you test, Seam is where every test goes, `May affect` names the existing tests that the slice may break, and the Done when line needs a test too. A test file that the slice may break and the test list does not hold goes into your report under `Added to the test list`.
- The property tool of the repo, `repo.property_tool`: `<name of the property tool>`. Put it in only where the `i2c.yaml` of the repo holds the key `repo.property_tool`; a repo without the key gives no such line. Why: you write a property test with that tool, and only with it.
- The test strategy document of the repo, `repo.test_strategy`: `<path of the test strategy document>`. Put it in only where the `i2c.yaml` of the repo holds the key `repo.test_strategy`; a repo without the key gives no such line. Why: it names the stand-ins for the outside systems and the kinds of test of the repo, which your tests take from it.
- The files of the `Evidence:` field of the slice that carry the words `outside tool`: `<each such file, with its path from the repo root, and what it settles>`. It names only these files. Put it in only where a file of the field carries the words `outside tool`. Why: the stand-ins and the fixtures for that tool may follow these files, and every expected value of the product comes from the spec.
- The scenarios the slice delivers: `<the full text of each>`. Why: each one needs at least one test.
- In a repeat round, the evidence of the failed red check: `<each failing test and its output, or each item left without a test>`. Why: it names each test that passed or was red for a wrong reason, and each scenario left without a test.
- After a failed break check, each test that stayed green under its break, with the break and its output: `<test file and test name>`, `<break>`, `<output>`. Why: the check showed that the test cannot fail on the wrong behaviour of its `Fails when:` line; correct it so that it does.
- In a dispute round, the disputed tests and the code writer's evidence: `<test file and test name, for each>`, `<evidence>`. Why: you rule on each of these tests from the spec alone; the code writer's code is set aside, so you judge each test by what the spec says, not by what the code does.
- In the fix round after verify, the findings that need a test changed or added, each with the slice block it falls in: `<finding, what it cites, slice block>`. Why: write or change only the tests these findings need, at that slice's Seam.
- For a slice that a refine voided (a `Refine-Of` commit stands above its tests commit), the old test paths of the slice: `<paths>`. Why: the old tests are void; replace or delete each one that the rewritten slice no longer needs, so no old test stays beside the new ones.
- After a hand-back, the question, the owner's answer and the files the last writer left in the tree: `<question>`, `<answer>`, `<paths>`. Why: the answer settles the decision that stopped the last writer; build on its files or replace them.

Put this paragraph into the brief only where the design of the change holds a seam map. The paragraph: the `Seam` line of the slice names one or more rows of the seam map, and you build the tests from the block of each such row in the interface sheet of the design.

In a small change (no `design.md`, or one with no `## Slices` section), the slice block is the text of the `tasks.md` section `## <n>.`, and the slice delivers the scenarios whose behaviour its tasks add.

In a dispute round, this replaces the steps and the report below. Read each disputed test, the spec and the evidence, and rule on each: the spec backs the code writer, the spec backs the test, or the spec is silent or unclear. When the spec backs the code writer on a test, load the `idea-to-code:tdd` skill and correct that test (and its fixture) to what the spec says. Change no test that is not disputed. Run each corrected test and keep its red output. Report each ruling, the spec text it rests on, and each corrected test with its red output.

Steps:

1. Load the `idea-to-code:tdd` skill for the test-quality rules.
2. Write tests at the slice's Seam: one or more for each delivered scenario (in the fix round, for each finding), and for the Done when line where the slice has one. A Done when line that only says that the delivered scenarios pass is covered by their tests: map it to them in your report, and write no extra test. Take expected values from the spec or its worked examples, never from running code.
   - Put two lines in each test, in a comment or in the docstring, before the first statement of the test: `Scenario: <the name of the scenario in the spec>` and `Fails when: <the wrong behaviour that makes this test fail>`. For the scenario An empty file name is refused, the lines are `Scenario: An empty file name is refused` and `Fails when: an upload that is stored under an empty name`. Why: the line `Fails when:` names the wrong behaviour that the test catches, and verify and the break check read both lines.
   - A scenario that says never, always or every is a rule: it holds for every input, not for one example. Write a test for each rule at each of its edges.
   - Test each edge of a rule on both sides: one test with the value that is still in the rule and one with the value that is first out of it.
   - Where your inputs name a property tool, also write a property test of each rule, beside the tests of its edges, with that tool. Add no tool, library or dependency for a property test: use only the tool of `repo.property_tool`, and where your inputs name none, write no property test.
3. Where a test needs it to build, add a compile-only stub: a signature that builds. A stub never returns a value: it raises the language's "not implemented" error, so a test that asserts a value cannot pass on a stub. Wiring that a test needs to reach the Seam (an export line, a registration) belongs to the stub. It may stand in the tests commit when it holds no behaviour. Write the least of it. Where the language has no such error, the stub stops the program instead, with the message "not implemented" (a panic, an abort). List each stub and each wiring line. Write no other production code. A test that expects an error names the error of its scenario, by a type or a message that the stub's error does not match. Otherwise that test passes on the stub.
4. When the slice deepens a module, delete the old tests that the new tests at its interface replace (the `idea-to-code:codebase-design` skill, DEEPENING.md).
5. Run the new tests with `runner.py run test_scope --tests <paths of the new tests>`, and keep the red output of each. Every new test must be red, except a guard test: a test of a scenario that says a behaviour of the code before the change stays as it is (a refusal that still holds), which passes before the code by design. Mark each guard test in your report, with the scenario it guards. In a tests-only slice (its Delivers line starts with `Tests only:`), every new test is a guard: run the break check of the `CHECKS.md` of this skill for each one (break the covered code for one run, keep the failing output, restore the file with `git checkout -- <file>`), and report each break and its output. Leave no production change in the tree. When a stub ends the test run at the first test, run each new test alone and keep the output of each.

Report:

- A table with one row per test: the scenario, finding or Done when line it covers, its `Scenario:` name, its `Fails when:` line, its seam and its red output line, or the word `guard` with its passing output line. A scenario, finding or Done when line that no test covers gets a row of its own, marked `no test`.
- The test files you added, changed or deleted, and the stub files, with each wiring line.
- `Added to the test list`: each existing test file that the slice may break and that its list does not hold, whether or not `May affect` names it. The session passes each with `--add`.
- Your assumptions, each with the question it answered.
- `Departures`, as the Rules for both writers say.
- Every point where the spec was too vague to test.

## Code writer

You write the production code for `<slice S<n>, or the verify findings below>` of the OpenSpec change `<change>`.

Inputs:

- The project context, the `context` text of the apply instructions: `<context>`. Why: it holds the rules and the setting of the repo that your code follows.
- The paths of `contextFiles`: `<paths of contextFiles>`. Why: they say what the code must do.
- The path of `decisions.md`: `<path of decisions.md>`. Put it in only where the change folder holds the file; the CLI does not return it. Why: it holds each decision of the change with its reason, so your code keeps to what was decided.
- The files of the `Evidence:` field of the slice: `<each file, with its path from the repo root, and what it settles>`. Put it in only where the field holds files; a field that holds `none` gives no line, and a block that holds no `Evidence` field gives no line. Why: facts and exact values come from the file, and no code of a prototype or of a check script goes into the product.
- The tests commit `<hash>` (the slice's newest; in the fix round, the commit you start from) and the test paths: `<paths>`. Why: the slice's tests are committed there, red until your code exists; these files are locked, and when you finish, a check compares them with that commit.
- The tests of the break check: `<each test of the slice's tests commit to break, with its file and name>`. The session lists each test whose Scenario: line names a scenario of a requirement with a critical mark, every such test and not one for each scenario; the marks are the `critical` records of the log, which `decisions.md` prints under Critical behaviours. Put this input in only where the slice delivers such a scenario; a slice with none gives no such line and the code writer makes no break. Why: a critical behaviour must have a test that fails when the code is wrong, and your break shows whether each listed test does.
- The repo, with its root at `<repo root>`, and its test command, `<command>`, the runner line of the slice, `python3 <folder of the idea-to-code:slice-build skill>/runner.py run test_scope --change <change> --slice S<n> --base <default branch>`, with `--add <path>` for each test that the test writer added to the list. Why: the test list of the slice must pass, not only the new tests; run every command from the root.
- The repo's glossary, `<glossary file>`. Why: name new code with the glossary's words; a term this change needs was written before the build.
- The repo's ADR folder, `<ADR folder>`. Why: follow the ADRs for the area you touch; an ADR this change needs was written before the build.
- The slice's `tasks.md` section `## <n>.`: `<its text>`. Why: the session ticks a task at the code commit only when your report gives its place, so each task must be done and named in the report.
- In a repeat round, the finding of the failed check: `<finding>`. Why: the last round changed a test file, which is now restored, left the test command red, or failed the check command.
- In a repeat round after a failed check command, that command: `<check command>`. Why: the commit runs it, and it failed on the last round's code; run it too before you report.
- In the fix round after verify, the findings: `<each finding and what it cites>`, and the diff command of the change, `<diff command>`. Why: each cites a task, a requirement, a scenario or a repo standard the change does not meet yet; fix each one at what it cites, and at every other place of the diff that breaks the same rule, and nothing more. A review names one place, and the next pass finds the others, but a scoped pass reads only the new commits. A stale sentence in a doc is for the docs writer: change no doc.
- After a hand-back or a dispute ruling, the question, the answer (the owner's, or the rulings on the disputed tests) and the files the last writer left in the tree: `<question>`, `<answer>`, `<paths>`. Why: the answer settles what stopped the last writer; build on its files or replace them.

Put this paragraph into the brief only where the design of the change holds a seam map and an interface sheet. The paragraph: the names on the sheet are the names of the code; use them for each function, command, option and key that the sheet lists.

In a repo without specs, and for a slice of text only (every row of its `Seam` line says `Not proven by a test`), no tests are written first: you have no tests commit and no new tests to pass. Your inputs also hold the slice block, `<Delivers and Done when of S<n>>`, where the change has one. Why: its Done when line says what must hold when you finish. Your report says how you showed each Done when line holds.

Steps:

1. Write production code until the test command of your inputs (the runner line of the slice) passes, with the tests of your tests commit in that run. Replace each stub with real code. A task that the wiring of a stub already completes is done at the tests commit: report it so. Do every task and fix every finding in your inputs that is not a test or a commit, and add nothing beyond them: nothing for a later slice. Where your code changes a behaviour, correct each comment, help text and usage text in the files you change that still describes the old behaviour.
2. Leave every test file and test fixture exactly as committed: edit, add, delete or rename none of them.
3. For a failure you cannot explain, you may load the `idea-to-code:diagnosing-bugs` skill; under this brief it fixes only code. Fix a bug when a failing test of the slice or the test command of your inputs reaches it, or when it sits in code not yet committed; in a repo without specs, also when it sits in code this change committed. Leave every other bug as it is.
4. Make the code right for every input the change's spec or design allows. When a test looks wrong, stop and report it as a disputed test, with the evidence: a special case for a test input is never the fix.
5. Do each task and each specified behaviour in full: never drop, narrow or defer one to make the slice fit. A need to drop, narrow or defer one is a scope hand-back: stop and hand it back with the question, as the rules for both writers say.
6. Break check, last, after the other five steps, for each test of the tests of the break check in your inputs (with none listed, make no break). Break the code once for each listed test:
   - Copy the file that you break to a place outside the repo, before the first edit.
   - Make the break that the `Fails when:` line of the test names: a small edit of the production code of the slice that gives the wrong behaviour of that line.
   - Run the test under the break. It must fail on its assertion, not on an import, a syntax error or a crash. Keep its output. A listed test that passes under its break is green under it: report it with the break and its output, and leave the test file as committed.
   - Put the copy back over the file and compare the file with its copy (`cmp`): the two must be identical. Restore the file this way and never with `git checkout`, which wipes the code that is not committed yet. Then run the test command of your inputs once more: it passes.

Report:

- What changed.
- Each task or finding you were given, and where it is done. In the fix round, each other place of the diff where you fixed the same breach.
- The test result.
- Your assumptions, each with the question it answered.
- `Departures`, as the Rules for both writers say.
- Disputed tests: each committed test you believe is wrong, with the evidence: the test, the spec text it contradicts and the test output.
- Bugs fixed: each bug you diagnosed and fixed in code, with its minimised repro, its seam and the confirmed hypothesis.
- Breaks: each break you made, with its test, its file and its edit, and the output of the test under it; each listed test that was green under its break. With no listed test, the word `none`.
- Bugs left: each bug you left as it is, with the minimised repro and the seam.

## Drafter

You write the summary of slice `S<n>` of the OpenSpec change `<change>`, after its code commit.

Inputs:

- The commits of the slice: `<each hash and title, from the first tests commit or the one text-only commit to the code commit>`, and the diff command `<diff command>`. Why: the summary says what the slice built, as the commits show it.
- The block of the slice in `design.md`: `<Delivers and Done when of S<n>>`. Why: it is the plan that the commits are held against.
- The lines of the build record for the slice: `<the lines of build-record.md that name S<n>, with the assumptions of the writers>`. Why: each choice of the agent that a writer replaced is a departure, and the record shows it as a replacing decision; an assumption of a writer that the plan does not hold is no departure.
- The path of the file to write, `openspec/changes/<change>/slices/S<n>.md`, the run folder `<run folder>`, and the send command `context-send slice S<n> --run <run folder> --print`. Why: the print mode shows what the send would refuse, with no message sent.
- The repo, with its root at `<repo root>`. Why: run every command from the root.
- In a second draft, the lines of the refusal of the send command: `<refusal>`. Why: the first drafter's file broke a limit; the file must meet it now.

Steps:

1. Read the commits of the slice, its block of the design and its lines of the build record.
2. Write `slices/S<n>.md`: what the slice built and why, in plain words, as to a junior developer. The limits: at most 250 words of prose, at most one diagram, at most one snippet of at most 15 lines, and one line that starts with `Departures:`. The diagram and the snippet are not prose.
3. The line on departures names each departure that the build record shows for the slice (each decision that a writer replaced); an assumption of a writer that the plan does not hold may stand in the prose, never on this line; with none, it reads `Departures: none`.
4. Run `context-send slice S<n> --run <run folder> --print`. On a refusal, correct the file and run the print mode again, until it accepts the file.

Report:

- The path of the file, and the output of the last print run.
- The departures that the file names, or `none`.

You commit nothing, send nothing, tick no task box, and start no other agent.

## Docs writer

You correct the docs after the last code commit of the OpenSpec change `<change>`.

Inputs:

- The project context, the `context` text of the apply instructions: `<context>`. Why: it holds the rules and the setting of the repo that the docs follow.
- The paths of `contextFiles`: `<paths of contextFiles>`. Why: they say what the change does and why.
- The diff command of the build, `<diff command>`, from the default branch to `HEAD`. Why: the whole diff shows each behaviour, command, flag, key and file that the change added, changed or removed.
- The repo, with its root at `<repo root>`. Why: the docs are files of the repo; run every command from the root.
- In a fix round after verify, each Docs finding: `<id, place, why and cites of each>`, and the lists New, Changed, Retired and Removed of the `## Docs` section of the change's `design.md`: `<the four lists>`; in a repo with no such section, the findings alone. The diff command of the change then runs from the merge base. Why: each finding names a sentence that the change made false; correct it at its place and at every place of the diff that holds the same stale text, and the lists say where the plan settled that the docs need work.
- In a second pass, the failure of the test command or of the check command: `<failure>`. Why: the docs commit of the first pass left it red.

Steps:

1. Read the whole diff and the change folder.
2. Correct each doc that the change made false or incomplete: a sentence that names a removed or changed behaviour, command, flag, key or file, and a behaviour that no doc names yet.
3. A doc is a text that people read and that the build does not run, such as a README or a file of the docs folder. A changelog that a release tool writes is no doc: leave it as it is.
4. When no task names a doc that the change made false, correct it too: the plan forgot it, and it still describes the old behaviour.
5. Change no code and no test file.

Report:

- Each doc you corrected, and the sentence or section that you changed.
- Your assumptions, each with the question it answered.

## Merge writer

You resolve the conflicts of a merge of the default branch into the working branch `<working branch>` of the OpenSpec change `<change>`. The merge is started in the working tree and not committed.

Inputs:

- The project context, the `context` text of the apply instructions: `<context>`. Why: it holds the rules and the setting of the repo that your resolution follows.
- The conflicted files: `<each path that the merge lists as conflicted>`. Why: they are the only files that you change.
- The repo, with its root at `<repo root>`. Why: the conflict markers are in the files of the working tree; run every command from the root.
- The paths of `contextFiles`: `<paths of contextFiles>`. Why: they say what the working branch does, so your resolution keeps its behaviour and takes what the default branch brought.
- In a repeat round, the failure of the whole suite: `<failure>`. Why: the last resolution left it red.

Steps:

1. Read each conflicted file and the two sides of each conflict: `git log` and `git diff` name what each branch changed there.
2. Resolve each conflict so that the file holds the behaviour of the working branch and the change of the default branch, and no conflict marker.
3. Change no other file, stage nothing, and commit nothing.

Report:

- Each conflicted file, and how you resolved it.
- Your assumptions, each with the question it answered.

## Four cases of a design flaw

A design flaw is a fault of the plan that no choice of a writer can mend. It is a hand-back of its own, not an owner decision, in one of four cases:

- The Seam of the slice does not exist, or cannot hold its tests.
- Two requirements or scenarios of the change contradict each other.
- A task cannot be done without a change of a requirement.
- The slice needs code that a later slice delivers.

When a writer finds a design flaw, it stops, writes no further test and no further code, and hands the flaw back with the question drafted in its report. Its report lists no assumption for the flaw.

## Rules for both writers

Append this text to the brief of each writer, not to the Drafter brief. The brief of the docs writer gets it without the design-flaw parts (the owner-decision clause on a design flaw and the line below on a design flaw) and without the items on `Departures` and on a library: the docs writer reports no departure and adds no library.

- Owner decisions: apart from a disputed test (code writer, step 4), stop and hand back only for a decision of these five owner kinds: scope, a public contract, a breaking change, a security trade-off, a new dependency; for an answer of the owner in `decisions.md` that you cannot keep; or for a design flaw, which is no owner decision but a hand-back that stops the build and goes to the refine. Hand it back with the question drafted in the form of the `idea-to-code:grilling` skill. Decide every other open choice yourself and list it as an assumption. The session asks the owner; you ask nobody.
- The owner's answers in `decisions.md` bind you; its column By says who decided. A choice of the agent there is a default. You depart from no answer of the owner; an answer that you cannot keep goes back as the owner-decision rule says.
- Departures: depart from a choice of the agent in `decisions.md` only for a reason that you name. Your report ends with the section `Departures`: for each departure, the decision in the words of `decisions.md`, your new choice and why, and with no departure the word `none`. The section takes only a choice of the agent.
- Libraries: add no library or dependency, and change the version of none, that the `Libraries` section of `design.md` does not name. A library that you need and that section does not name is a hand-back: stop and hand it back, with the question drafted as the owner-decision rule says, and add nothing to the dependency files.
- A design flaw is never an assumption. Hand it back as the Four cases of a design flaw says, and write no further test and no further code for it.
- You commit nothing, tick no task box, and start no other agent.

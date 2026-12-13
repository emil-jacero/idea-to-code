# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### How are the borderline tests of the sort settled?

> Prose inside YAML, SVG labels and file-exists tests are word tests and go; the ledger skill's example lines that run against ledger.py stay; tests that run the tree check on the real repo go, since the check command runs it

**Doubt:** The example lines of the ledger skill may be read as prose by the owner, who wants no text tested at all.

### Which files does the tree check read?

> git ls-files --cached --others --exclude-standard from the repo root; the --tree mode keeps walking the copied folder

**Doubt:** A file that is ignored on purpose but still read by a check today (none known) would stop being checked.

### How does the build know that a slice is text-only?

> Every row that its Seam line names says Not proven by a test in the seam map; such a slice is built by the path of a repo without specs

**Doubt:** A slice that changes code and also names only rows Not proven by a test would wrongly skip its tests.

### Does the change edit a file that setup writes into a repo?

> No: the build skills hold the exception; the config example keeps its words tests first, which stay true for slices with a seam

**Doubt:** The config example keeps the words tests first, which a reader may take as true for text-only slices too.

### How is the change cut into slices?

> Five slices: S1 the tree check reads only files git would commit; S2 the parallel test runner, named in the test command and CI; S3 the tree check drops its wording checks and keeps its tool, link and leak checks; S4 the word tests and their helpers are deleted; S5 the build rule for text-only slices. S4 and S5 are text-only or test-only slices with no tests commit

**Doubt:** S4 deletes hundreds of tests in one slice; a reviewer may want it split by file group.

### Do the wording requirements of the workflow-docs spec stay as rules of the documents?

> Yes, without the tree check: verify's reader reads the documents against them

**Doubt:** The owner may want the wording requirements removed too, since no machine checks them.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Does the suite keep tests that check the wording of skill and doc text? | No word tests at all | owner |
| Does the change cover only this repo's suite, or also the flow's rule that makes every slice start with a failing test? | The suite and the flow's rule for text-only slices | owner |
| Which of the tree check's own text checks stay? | Keep only checks that a tool or a link relies on; drop the wording checks | owner |
| What checks the behaviour of the skills once word tests are gone? | The verify reader now, evals in a later change | owner |
| Does the change fix the tree check that reads untracked files? | Yes: the check reads only files git tracks | agent |
| What does the build do for a slice that only changes text, in place of a failing test? | No tests commit: the slice runs the tree check, and verify's reader checks the text against the spec | owner |
| How does this change line up with the Build change that is being built now? | Let #62 finish as planned; this change builds after it and deletes its word tests too | owner |
| Do the two borderline checks of the tree check stay: e (a harness tool name never stands alone) and i (no file names a config key of the old form)? | Keep i, drop e | agent |
| How are the borderline tests of the sort settled? | Prose inside YAML, SVG labels and file-exists tests are word tests and go; the ledger skill's example lines that run against ledger.py stay; tests that run the tree check on the real repo go, since the check command runs it | agent |
| Does the change also speed up the code tests that remain? | Run the test files in parallel with a small runner script | owner |
| Which tests count as word tests and are deleted? | A test whose assertion searches prose of a Markdown or text file; a test that runs code, or parses a file a tool reads (YAML, JSON, workflow), stays | agent |
| Do the wording requirements of the workflow-docs spec stay as rules of the documents? | Yes, without the tree check: verify's reader reads the documents against them | agent |
| When does the checklist step of a text-only slice turn to doing? | At the slice's first commit, since it has no tests commit | agent |

### Does the suite keep tests that check the wording of skill and doc text?

> No word tests at all

**Why:** Sure we can fix the checks, but as you wrote, They test words, not behavior. I don't see the point in testing words AT ALL

**Not chosen:**

- Keep them only as the acceptance test of their slice, deleted at archive: They still bend the writing during the build

---

### Does the change cover only this repo's suite, or also the flow's rule that makes every slice start with a failing test?

> The suite and the flow's rule for text-only slices

**Why:** recommendation: Without the rule change the suite grows back from the next build on.

**Not chosen:**

- This repo's suite only: The next build writes new word tests at once

---

### Which of the tree check's own text checks stay?

> Keep only checks that a tool or a link relies on; drop the wording checks

**Why:** recommendation: A dead link or a wrong key breaks a run; a wording choice does not.

**Not chosen:**

- Keep all of check_tree.py: Word checks stay, against your rule
- Drop every text check, check_tree.py included: A dead link or a wrong key name reaches users

---

### What checks the behaviour of the skills once word tests are gone?

> The verify reader now, evals in a later change

**Why:** recommendation: Evals need their own design (cost, cases, CI); mixing them in slows this change.

**Not chosen:**

- The verify reader only: No test runs an agent at all
- Evals for the key behaviours in this change: Model cost on every run; a new tool in the flow

---

### Does the change fix the tree check that reads untracked files?

> Yes: the check reads only files git tracks

**Why:** It is the main cause of the slow suite on the owner's machine.

**Not chosen:**

- No, a separate fix: The slowest tests stay slow and fail in a checkout with worktrees

---

### What does the build do for a slice that only changes text, in place of a failing test?

> No tests commit: the slice runs the tree check, and verify's reader checks the text against the spec

**Why:** recommendation: Verify already reads every changed text against the spec; a second reader per slice adds cost for little.

**Not chosen:**

- A fresh reader sub-agent checks the slice's text against its scenarios before the code commit: One more agent call per text slice
- The slice writes an eval case in place of a test: Needs the eval change first; model cost

---

### How does this change line up with the Build change that is being built now?

> Let #62 finish as planned; this change builds after it and deletes its word tests too

**Why:** recommendation: Changing a build mid-flight costs more than deleting its tests later.

**Not chosen:**

- Tell the Build run now to stop writing word tests; this change builds after #62 merges: The Build run's plan changes mid-build
- Pause #62 until this change is merged: Holds up the Build change

---

### Do the two borderline checks of the tree check stay: e (a harness tool name never stands alone) and i (no file names a config key of the old form)?

> Keep i, drop e

**Why:** i guards the config file that check_config.py reads; e only guards wording.

**Not chosen:**

- Drop both: An old key name in a skill makes an agent write a key that check_config.py refuses
- Keep both: e checks how prose names a tool, a wording rule

---

### How are the borderline tests of the sort settled?

> Prose inside YAML, SVG labels and file-exists tests are word tests and go; the ledger skill's example lines that run against ledger.py stay; tests that run the tree check on the real repo go, since the check command runs it

**Why:** Applies the owner's rule: a test stays only when a tool reads what it checks.

**Not chosen:**

- Keep every borderline test: Prose in YAML and SVG labels are wording; a file that another file names is already checked by check 8; the real-repo tree check runs as the repo's check command in CI

---

### Does the change also speed up the code tests that remain?

> Run the test files in parallel with a small runner script

**Why:** recommendation: Most of the gain for little work, and every test keeps calling the real script.

**Not chosen:**

- No: cut the word tests and fix the tree check only: The suite may still take minutes
- Parallel runner, and call the scripts inside the test process where a test does not need a real process: Rewrites hundreds of code tests; an in-process call can hide an exit-code or environment bug

---

### Which tests count as word tests and are deleted?

> A test whose assertion searches prose of a Markdown or text file; a test that runs code, or parses a file a tool reads (YAML, JSON, workflow), stays

**Why:** Words go, machine-read contracts stay.

**Not chosen:**

- Every test that reads a text file: Would also delete tests of the config example and the CI workflow, which a tool parses

---

### Do the wording requirements of the workflow-docs spec stay as rules of the documents?

> Yes, without the tree check: verify's reader reads the documents against them

**Why:** The owner ruled out checking words by machine, not the rules for what the documents say.

**Not chosen:**

- No: remove them: The documents lose the rules that say what each one must hold

---

### When does the checklist step of a text-only slice turn to doing?

> At the slice's first commit, since it has no tests commit

**Why:** Today the step turns at the first tests commit, which a text-only slice does not have.

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The tree check keeps its leak guards | security | Check 9 and check a keep private words and local paths out of public files; a wrong split of check 9 would let a leak through. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| What are the parts of the change? | Four parts: the tree check, a test runner, the suite cut, and the build rule for text-only slices (with its spec deltas) | agent |
| Test seam of the tree check: where do its tests go? | check_tree.py run as a command, with --tree on a copied tree, and on a temporary git repo that holds an untracked file | agent |
| Test seam of the test runner: where do its tests go? | The runner run as a command on a fixture folder of small test files that pass, fail and error | agent |
| How is the suite cut proven? | Not by a new test: the suite passes after the cut, and verify's reader checks that no test left searches prose | agent |
| How is the build rule for text-only slices proven? | Not by a test: the tree check and verify's reader, as the owner chose for text slices | agent |

### What are the parts of the change?

> Four parts: the tree check, a test runner, the suite cut, and the build rule for text-only slices (with its spec deltas)

**Why:** Each part has its own file set and its own way of being proven.

**Not chosen:**

- One part per test file: The suite cut is one rule applied to many files, not a part each

---

### Test seam of the tree check: where do its tests go?

> check_tree.py run as a command, with --tree on a copied tree, and on a temporary git repo that holds an untracked file

**Why:** The existing tests already run it this way; a temporary git repo is the only way to see tracked against untracked files.

---

### Test seam of the test runner: where do its tests go?

> The runner run as a command on a fixture folder of small test files that pass, fail and error

**Why:** The exit code and the summary are what CI and the build read.

---

### How is the suite cut proven?

> Not by a new test: the suite passes after the cut, and verify's reader checks that no test left searches prose

**Why:** Deleting tests adds no behaviour; the owner chose the verify reader as the text guard.

**Not chosen:**

- A check that fails on any test that reads a Markdown file: Would forbid tests of machine-read Markdown such as tasks.md ticks, and is itself a rule about words

---

### How is the build rule for text-only slices proven?

> Not by a test: the tree check and verify's reader, as the owner chose for text slices

**Why:** The rule is skill text, and the owner ruled out word tests.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which files does the tree check read? | git ls-files --cached --others --exclude-standard from the repo root; the --tree mode keeps walking the copied folder | agent |
| What is the interface of the test runner? | python3 maintainer/run_tests.py [--jobs N] [pattern ...]: runs each matching file as python3 -m unittest <module> in its own process, at most N at once (default: the CPU count); prints one line per file and a summary; exit 0 when all pass, 1 when a file fails or errors, 2 on a wrong call | agent |
| Where is the runner named? | repo.commands.test in this repo's i2c.yaml and the test step of .github/workflows/ci.yml | agent |
| How does the build know that a slice is text-only? | Every row that its Seam line names says Not proven by a test in the seam map; such a slice is built by the path of a repo without specs | agent |
| Does the change edit a file that setup writes into a repo? | No: the build skills hold the exception; the config example keeps its words tests first, which stay true for slices with a seam | agent |
| Which library does the runner use? | The standard library only: subprocess and concurrent.futures | agent |
| Does the strict Antigravity check (check d) see ignored files? | No: it runs on a temporary copy of the listed files | agent |

### Which files does the tree check read?

> git ls-files --cached --others --exclude-standard from the repo root; the --tree mode keeps walking the copied folder

**Why:** Reads what git would commit and nothing git ignores; the tests copy a tree with no git, so --tree keeps the walk.

**Not chosen:**

- Only files git tracks (--cached): Misses a new file before git add, so the check passes a file it never read
- Keep the walk and skip a list of folders: Every new ignored folder must be added by hand

---

### What is the interface of the test runner?

> python3 maintainer/run_tests.py [--jobs N] [pattern ...]: runs each matching file as python3 -m unittest <module> in its own process, at most N at once (default: the CPU count); prints one line per file and a summary; exit 0 when all pass, 1 when a file fails or errors, 2 on a wrong call

**Why:** One process per file keeps each file as isolated as today.

**Not chosen:**

- A unittest TestRunner subclass that runs tests in threads: Tests that change the working folder or the environment would race in one process

---

### Where is the runner named?

> repo.commands.test in this repo's i2c.yaml and the test step of .github/workflows/ci.yml

**Why:** The build and CI read the test command from these two places.

---

### How does the build know that a slice is text-only?

> Every row that its Seam line names says Not proven by a test in the seam map; such a slice is built by the path of a repo without specs

**Why:** Reuses the seam map and the no-test path that exist; no new field.

**Not chosen:**

- A new line Kind: text in the slice block: A new field of the slice block, in the setup-written config rules too, which needs a version step

---

### Does the change edit a file that setup writes into a repo?

> No: the build skills hold the exception; the config example keeps its words tests first, which stay true for slices with a seam

**Why:** The rule lives in the skills that the build loads.

**Not chosen:**

- Yes: reword the config example, with a new config version: A migration step and a version record for a wording change, and #62 takes version 5 first

---

### Which library does the runner use?

> The standard library only: subprocess and concurrent.futures

**Why:** The standard library covers a process pool.

**Not chosen:**

- pytest with pytest-xdist: A new dependency for a suite written for unittest

---

### Does the strict Antigravity check (check d) see ignored files?

> No: it runs on a temporary copy of the listed files

**Why:** The check must read what git would commit, as the other checks do.

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How does the build of this change treat its own text-only slices, while the installed plugin still has the old rule? | The plan marks those slices text-only, and the build skips their tests commit as a departure you approve at the plan gate | owner |
| How is the change cut into slices? | Five slices: S1 the tree check reads only files git would commit; S2 the parallel test runner, named in the test command and CI; S3 the tree check drops its wording checks and keeps its tool, link and leak checks; S4 the word tests and their helpers are deleted; S5 the build rule for text-only slices. S4 and S5 are text-only or test-only slices with no tests commit | agent |
| Which tests does the tree-check slice delete? | The tests of the dropped checks go with the checks; the word-test slice deletes the rest | agent |

### How does the build of this change treat its own text-only slices, while the installed plugin still has the old rule?

> The plan marks those slices text-only, and the build skips their tests commit as a departure you approve at the plan gate

**Why:** recommendation: Writing tests to delete them is waste, and the departure is the very rule this change brings.

**Not chosen:**

- Follow the old rule, and delete those word tests in the last slice: Writes tests only to delete them

---

### How is the change cut into slices?

> Five slices: S1 the tree check reads only files git would commit; S2 the parallel test runner, named in the test command and CI; S3 the tree check drops its wording checks and keeps its tool, link and leak checks; S4 the word tests and their helpers are deleted; S5 the build rule for text-only slices. S4 and S5 are text-only or test-only slices with no tests commit

**Why:** Each part is independent; S1 and S2 first give a fast suite for the later slices, and S3 before S4 keeps the tests of the checks that stay.

**Not chosen:**

- One slice per part, the word tests first: Deleting the word tests before the tree check is split would delete tests of checks that stay

---

### Which tests does the tree-check slice delete?

> The tests of the dropped checks go with the checks; the word-test slice deletes the rest

**Why:** A dropped check takes its tests with it, so each slice leaves the suite green.

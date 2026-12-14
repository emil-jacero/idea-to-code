

## Fix round

Fix round 3, after the third verify pass, which the owner scoped to the commits of fix round 2 (`5083dd7..ed025f1`). Base: context-inbox (the branch is stacked on change 2).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit, the fix commit and the report commit of the round

The third verify pass gave 4 findings and 8 leads. The test command (2667 tests), the check command and the test lock passed; the lock offence of `3c6b5f9` printed as answered.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Unasked work of fix round 2: a JSON escape inside a word cut off the rest of the word, so a path after it was lost | Test first | The requirement now says the text after the escape is read as a word of its own, with the new scenario "A path after a JSON escape". Fixed in `045ae7f`: a word is split at each escape and every part goes through the same checks, for paths and bare names |
| 2. The `--budget` exit was false in `REFERENCE.md`, the design and the reader's docstring | Fix | Fixed in `045ae7f`: the exit is 1 when a malformed line of the files read has no fault yet, since the files are read whole whatever the budget stops; the exit table of the reference had the same breach |
| 3. `REFERENCE.md`: the newer `type_v` sentence named `scan` | Fix | Fixed in `045ae7f`: it holds for `read` only |
| 4. `REFERENCE.md`: "No command writes another name" in the `tool` source row | Fix | Fixed in `045ae7f`: no command picks another name by itself; `--source tool:<name>` and `stamp` carry any name |
| Lead. The fault of a kept message whose line is gone could be written twice after a read that stopped before its cursor | Owner, then Test first | New scenario "A kept message whose line is gone, read again". Fixed in `045ae7f`: the fault goes through the reader's one dedupe |
| Lead. The change's own spec, design and proposal said `repo` null | Owner, then Fix | Fixed in `eb7d065`: "no `repo` key" in three scenarios, the requirement, the design and the proposal |
| Lead. The design's reader interface did not name the gone fault or the lines of a failed scan | Owner, then Fix | Fixed in `045ae7f` |
| Lead. Three imprecise lines of `REFERENCE.md` (the claude.ai host, the `<given>` fallback, the error of an empty type file) | Owner, then Fix | Fixed in `045ae7f` |

### Questions to the owner

Three, in two Inbox messages:

- "A path with an anchor whose first folder isn't a top folder of the repo is not recorded. Fix it, or keep it as a lead?" (the bug left of fix round 2) Answer: Keep it as a lead (the recommendation).
- "Which leads should fix round 3 also take?" Answer: the four marked picks; the duplicated fault code and the design's `source.ref` in its change 6 part were left.
- "How wide should Verify 4 be?" Answer: scoped to fix round 3's commits (the recommendation).

### Commits

- `eb7d065` test(context): cover the verify 3 findings of the artifact extractor (Tests-For: verify). It carries the spec edits of the round: one changed requirement sentence, two new scenarios, the `repo` wording of the spec, `design.md` and `proposal.md`, and section 15 of `tasks.md`.
- `045ae7f` fix(context): read text after an escape and fault a gone message once

### Checks

- Red check by hand: `maintainer.test_context_artifacts` had 6 failures (3 new tests, 4 escape subtests counted one each), each on an assertion; no guard.
- Test lock against `eb7d065`: no test file or fixture differs, and none is untracked.
- Full suite after the code and the docs: 2670 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Bugs left

- The bug left of fix round 2 stays, as the owner chose: a relative path or a bare name with an anchor whose top folder is not a top folder of the checkout (`notes/plan.md#part`, `AGENTS.md#intro`) is not recorded, because the extension is read with the anchor on. Seam: `path_form` and `bare_mentions` in `skills/context/context-artifacts.py`.

### Leads

- The fault of a kept message that is gone and the fault of a failed scan share one dedupe key (`status`, `inbox:<id>`, `fault`), so a message that had one never gets the other.
- Duplicated Code: the gone fault and the failed-scan fault build the same body; `source[len("inbox:"):]` stands four times.
- `docs/design/context-system.md` still writes `source.ref` in its part on change 6.
- The four tests of a record with no GitHub remote would also pass with `repo: null` written, since they read `get("repo")`.
- An escape also splits a path with backslashes, such as a Windows path; such paths are rare in this repo.
- The two budget tests take about 13 s more than before, the price of a test that does not depend on the speed of the machine.
- Verify 3's note on the flow: `openspec/config.yaml` keeps one `## N.` section of `tasks.md` per slice, and the flow does not say where the tasks of a fix round go (sections 12 to 15 hold them here).
- The open leads of fix rounds 1 and 2 stand.

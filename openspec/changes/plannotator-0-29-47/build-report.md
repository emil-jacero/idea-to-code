# Build report: plannotator-0-29-47

Base: main

## Commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A list refused by the inbox call command goes again with no list | `3fe87755` test(context): resend a list that inbox call refuses for its size | `7d010e5c` fix(context): resend a list that inbox call refuses for its size |
| S2: Refused supersedes refs go again with none | `28490c57` test(context): resend a message whose supersedes refs are refused | `f8db9c76` fix(context): resend a message whose supersedes refs are refused |

Docs commit: `e62d4643` docs(context): name the two refusals that context-send sends again.

## Set-up

- The plan gate has its outcome in `gates.json` (reviewed, approve, source autonomy), so the build check applied no gate.
- The working branch `plannotator-0-29-47` held no tests commit: the build starts at S1 (a). The base was fresh (0 commits behind `origin/main`).
- `context-record check --claims` listed no claim.
- Baseline: the test command passed (64 of 64 test files), and the check command passed (11 checks, 0 failed).

## Slices

### S1: A list refused by the inbox call command goes again with no list

- (a) Gate: S1 depends on no slice.
- (b) Test writer: 3 new tests in `maintainer/test_context_send.py` (`InboxCallRefusesListForItsSizeTest`, 2 tests; `InvalidArgumentsNotNamingStepsTest`, 1 test). The first half of the scenario A refusal of another kind was covered by existing tests.
- (c) Red check, by hand, by class: passed. 2 tests fail on an assertion (one call where the scenario wants two); 1 guard test passes.
- (d) Tests commit: `3fe87755` (trailer `Tests-For: S1`).
- (e) Code writer: a helper `_list_refused` in `skills/context/context-send.py` counts `invalid_arguments` whose message names `steps` (as a whole word) as a refusal of the list, beside `validation_error`; the docstrings, `skills/inbox/SKILL.md` and `skills/context/REFERENCE.md` name both codes. No disputed test, no bug, no departure.
- (f) Test lock, by hand: no test file differs from `3fe87755`.
- (g) The test list (the whole suite), first run: 63 passed, 1 failed: `test_context_capture.WidenedBudgetTest` (a time-budget test of code that the slice did not touch; another session ran a suite on the same machine at that time). The test passed alone at once (1 test, 14 s), and the second run of the whole list passed 64 of 64. Tasks 1.1 to 1.3 ticked; the CLI reads each as done (3 of 6). Code commit: `7d010e5c`.
- Too vague to test (test writer): a message that holds the word `steps` elsewhere than as the field. The code matches `steps` as a whole word in the message after the code.

### S2: Refused supersedes refs go again with none

- (a) Gate: S1's three boxes are ticked.
- (b) Test writer: 10 new tests in `maintainer/test_context_send.py` (`OwnerTickedTheWithdrawnCardTest` 4, `TwoRefsNotWithdrawnTest` 1, `MessageRefusedWithAndWithoutTheRefsTest` 2, `RefusalOfTheRefsOfAnotherKindTest` 1, `ListAndRefsBothRefusedTest` 2). The stand-in program `maintainer/fixtures/context/send/plannotator` gains the answer `refuse_supersedes`, checked after `refuse_steps`.
- (c) Red check, by hand, by class: passed. 8 tests fail on an assertion; 2 guard tests pass; the S1 classes still pass with the changed stand-in.
- (d) Tests commit: `28490c57` (trailer `Tests-For: S2`), with the stand-in.
- (e) Code writer: `_send` sends a message again with no `supersedes` on `invalid_supersedes`, after the fallback of the list, at most once for each key; the notes on standard error are written only when a send is taken; the plan gate of `skills/inbox/SKILL.md` and the section of `say` in `skills/context/REFERENCE.md` say so. No disputed test, no bug, no departure.
- (f) Test lock, by hand: no test file and no fixture differs from `28490c57`.
- (g) The test list (the whole suite): 64 passed. Tasks 2.1 to 2.3 ticked; the CLI reads each as done (6 of 6). Code commit: `f8db9c76`.
- Too vague to test (test writer): the order of the two lines on standard error when both fallbacks are taken (the code writes them in the order of the fallbacks); whether a `validation_error` on the second call, which still holds `steps`, may add a third call (the code allows it: each key falls back once).

## Assumptions of the writers

- How does the stand-in give a refusal text? As `<code>: <message>`, in the form of `evidence/01-sandbox/refusals.md`.
- What does an `invalid_arguments` that names no `steps` look like? One that names another field (`subject:`).
- Does the scenario of the size refusal check standard output? No: its THEN names none.
- How is "names `steps`" matched? As a whole word in the first line, after the code.
- What does the line on refs not withdrawn name? Every ref of the message, in one line with a form of "withdraw", since the resend drops them all.
- What counts as "the rest unchanged"? The second call equals the first with no `supersedes`, `steps` included.
- What is "another error" on the second call? A code that is neither `invalid_supersedes` nor a refusal of the list.
- Which note comes first when both fallbacks are taken? The checklist, then the refs.

## Bugs, fix slices and leads

- No bug fixed, no fix slice.
- Lead: `test_context_capture.WidenedBudgetTest` fails under load (it read 27 of 30 messages in its budget while another suite ran on the machine).

## Disputed tests

None.

## Guard tests

- `InvalidArgumentsNotNamingStepsTest.test_invalid_arguments_that_names_no_steps_is_not_sent_again` guards A refusal of another kind.
- `MessageRefusedWithAndWithoutTheRefsTest.test_a_message_refused_twice_says_nothing_of_refs_not_withdrawn` guards The message is refused with and without the refs.
- `RefusalOfTheRefsOfAnotherKindTest.test_a_call_with_supersedes_refused_with_another_code_is_not_sent_again` guards the rule that only `invalid_supersedes` is sent again.

## Base failures and checkout failures

None.

## Failed checks

- S1 (g), first run of the test list: 1 failed test file, `test_context_capture.py`, outside the slice. Retried: the test alone passed, and the second run of the whole list passed.

## Stops

None.

## Docs

`e62d4643` docs(context): name the two refusals that context-send sends again, in `docs/design/context-system.md` and `docs/reference/README.md`.

Project rules: i2c.yaml repo.rules.release (no `repo.rules.commit`), AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed) Last run after the docs commit: test command 64 of 64, check command 11 checks, 0 failed.

## Fix round

### Round 1, after pass 1

| Finding | Check | Route | Outcome |
| --- | --- | --- | --- |
| F1: the list refusal matched the bare word `steps`, not the field `steps:` | decisions | test first | fixed |
| F6: the `say` paragraph named the error of the second call | docs | docs | fixed |
| F7: three docs said a refused second send always fails | docs | docs | fixed |
| F9: a bare at sign in `decisions.md` | code_review | fix | fixed |
| F10: a file-and-line reference with no commit in the evidence | code_review | fix | fixed |
| F11: a second such reference | code_review | fix | fixed |
| F12: the proposal had no user stories | code_review | fix | fixed |

Commits of the round:

- `3568d647` test(context): count only the steps field as a refused list (trailer `Tests-For: verify`). Red check, by hand, by class: the new test fails on its assertion (two calls where one is wanted).
- `4b9b311c` fix(context): count only the steps field as a refused list. Also carries the user stories (F12), the commit beside each reference of the evidence (F10, F11) and `decisions.md` printed again (F9: the decision record that held the bare at sign is replaced by one in plain words, with the same pick and doubt). The test lock held against `3568d647`; the whole suite passed (64 of 64).
- `8adbbc6d` docs(context): say a refused send can take a third call, in `skills/context/REFERENCE.md`, `docs/reference/README.md`, `docs/design/context-system.md` and `skills/inbox/SKILL.md`.

The code writer first left the module docstring of `context-send.py` with the old wording; the session sent it back once, and the same writer corrected it.

No question went to the owner in this round. No disputed test, no bug left.

Leads, not fixed: F2 (D349), F3 (D350), F4 (D351), F5 (D352). Outside the change: F8 (D353).

The session dropped one proposal of the capture hook that repeated the verdict of the plan gate.

Project rules: i2c.yaml repo.rules.release (no `repo.rules.commit`), AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed)

### Round 2, after pass 2

| Finding | Check | Route | Outcome |
| --- | --- | --- | --- |
| F16: a doc still said the build-or-park question is always withdrawn | docs | docs | fixed |
| F18: the cites text of record F9 held a bare at sign twice | code_review | fix | fixed |
| F19: the why text of record F9 held a bare at sign | code_review | fix | fixed |

Commits of the round:

- `fd8fea75` docs(openspec): write the at sign of the findings in words. It rewords records F9, F18 and F19 in `findings.yaml`, and two lines of this report that held the sign in a code span. No code changed, so only the check command ran before it (11 checks, 0 failed).
- `521d5902` docs(reference): keep a ticked build-or-park question at the plan gate, in `docs/reference/idea.md` and `docs/reference/optional-parts.md`. The whole suite ran after it, and it covers both commits of the round. Result: 64 of 64 passed.

No question went to the owner in this round. No test changed.

New leads, not fixed: F14 (D355), F15 (D356), F17 (D357). Outside the change: F13 (D354).

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed)

### Round 3, after pass 3

| Finding | Check | Route | Outcome |
| --- | --- | --- | --- |
| F21: the checklist rule of the inbox skill said a refused second send always fails | docs | docs | fixed |
| F22: the why text of record F9 still held an at sign before a word | code_review | fix | fixed |

Commits of the round:

- `a8a0004c` docs(openspec): drop the last at sign before a word in the findings. The session rewrote the text in `findings.yaml` (it owns that file) and searched the change folder and every doc of the diff for an at sign before a word: none is left. Round 2 had missed this one because the word after the sign made it look glued.
- `cb9f7b0c` docs(inbox): name the third send of a say in the checklist rule, in `skills/inbox/SKILL.md`. The whole suite ran after it, and it covers both commits of the round. Result: 64 of 64 passed.

No question went to the owner in this round. No test changed.

New lead, not fixed: F20 (D358).

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed)

### Round 4, after pass 4, on the owner's answer

| Finding | Check | Route | Outcome |
| --- | --- | --- | --- |
| F24: record F21 cited a line of REFERENCE.md with no commit | code_review | fix | fixed |

F24 was still open after the third round, so it went to the owner as one question. The owner answered "Fix it".

- `d63022db` docs(openspec): name the commit of a cited line in the findings. It adds the commit 3e4cd2bc beside the cited line in `findings.yaml`. Only the session's own record file changed, so only the check command ran before it (11 checks, 0 failed).

New lead, not fixed: F23 (D359). The last passes each found a slip in the text that readers write into `findings.yaml` (F18, F19, F22, F24): a fix round can bring the next finding.

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed)

### Round 5, after pass 5, on the owner's answer

| Finding | Check | Route | Outcome |
| --- | --- | --- | --- |
| F25: lead F23 cited a line of REFERENCE.md with no commit | code_review | fix | fixed |
| F26: lead F23 cited two doc lines with no commit | code_review | fix | fixed |

F25 and F26 went to the owner as one question; the owner answered "Sweep and fix".

- `f927a49a` docs(openspec): name the commit of every cited line in the findings. It sweeps the `cites` and `why` text of every record in `findings.yaml` and names, beside each cited file and line, the commit at which the line was read (the last commit of the record's pass), or, where a record quotes the line of another, the commit of that line. Only the session's own record file changed, so only the check command ran before it (11 checks, 0 failed).

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed)

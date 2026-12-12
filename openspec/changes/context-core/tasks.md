## 1. S1: A want is written and resumed

- [x] 1.1 Add tests in `maintainer/test_context_core.py`, `maintainer/test_context_record.py` and `maintainer/test_context_print.py` for the scenarios: A written record has the whole envelope; The run field holds the folder name; A want is added and its id is printed; The resume print shows the idea.
- [x] 1.2 Add the package `skills/context/context_core/` with the envelope, a first append and read, and the type file `types/want.yaml`.
- [x] 1.3 Add `skills/context/context-record.py` with `add` for a `want`, and `skills/context/context-print.py` with `resume` that prints the idea.

## 2. S2: The append keeps every record

- [x] 2.1 Add tests in `maintainer/test_context_core.py` for the scenarios: Two writers at once keep both records; A torn last line is not joined to the next record; A record is on disk when the append returns; A home path in a body is written as the home placeholder; A home path inside a list or a group is rewritten; A path outside the home folder is kept; An id has the id form; Ids sort by time; The clock is set by the environment; A given time takes the place of the clock.
- [x] 2.2 Add the lock on `log.lock`, the whole-line write with flush and sync, and the newline repair after a torn line.
- [x] 2.3 Add the home-folder rewrite for every string of a record, the id form, the clock from `CONTEXT_NOW`, and the optional `at` of `append` that takes the place of the clock.

## 3. S3: The simple types and the type check

- [x] 3.1 Add tests in `maintainer/test_context_core.py` for the scenarios: An unknown type is refused; A missing required field is refused; A value that is not allowed is refused; A record that fails its check leaves the log unchanged; An about id that names no record is refused; A status that sets a state the record's type does not list; An about id of another run resolves; A note on a part; A part note with a state of a record; A part note that names a record sets no state.
- [x] 3.2 Add tests in `maintainer/test_context_record.py` for the scenarios: An unknown subcommand; No run folder; A refusal leaves the files unchanged; Each simple type is added; A list field takes the option again; A body file gives the body; Options and a body file together are a wrong call; A body file that is not an object; An unknown type is a wrong call; An unknown field is a wrong call; A bad source form; The phase defaults to the step of the newest started event; The source defaults from the session; A record by owner needs a quote; A stopped event needs a note; An about id that names no record; The command refuses a state the type lacks.
- [x] 3.3 Add the type registry that loads the type files with PyYAML, and the type files `like`, `correction`, `claim`, `critical`, `event` and `status`, with the fields, required fields, allowed values, `about` types and states of the design; the `status` file holds the field `part` and the part states `off` and `fault`.
- [x] 3.4 Add the type check to the append, and the options of `add` from the type file, with the defaults of `--phase`, `--by` and `--source`, the body file and the exit codes.

## 4. S4: Questions, answers and decisions

- [x] 4.1 Add tests in `maintainer/test_context_core.py` for the scenarios: The ten type files load; An about id of a type that is not allowed is refused.
- [x] 4.2 Add tests in `maintainer/test_context_record.py` for the scenarios: The links add to about; A question with a group of choices; A choice with no label; A recommended label that is no choice; A pick that is no choice; A text question needs no choices; A decision of the agent is recorded.
- [x] 4.3 Add the type files `question`, `answer` and `decision`, with the group fields and the label checks.
- [x] 4.4 Add the group options to `add`, where each sub-field binds to the group option before it, and the `opened_by` and `replaces` links to `about`.

## 5. S5: Replay

- [x] 5.1 Add tests in `maintainer/test_context_core.py` for the scenarios: A bad line is skipped and reported; A newer type version is read and reported; A new type file needs no change of the core; A record waits until a record of the type it waits for names it; An open question is open until an answer names it; A dropped question is not open; A replaced question is not open; A pick of another label with no why needs a why; A later answer with a why settles the need; A decision waits for a second look; A kept status ends the second look; A later decision ends the second look; A claim that names an earlier claim updates it; A critical mark holds until a status drops it.
- [x] 5.2 Add tests in `maintainer/test_context_record.py` for the scenario: A second open question with the same first line.
- [x] 5.3 Add `read` with its problem list and `replay` with the general rule (any `about` link, the states of each type file, the type a record waits for, a later record of the same type that updates an earlier one) and the rules of How a record changes, with the second look computed from the links and never stored.
- [x] 5.4 Add the refusal of a second open question with the same normalized first line to `add question`.

## 6. S6: The answer command

- [x] 6.1 Add tests in `maintainer/test_context_record.py` for the scenarios: A chat answer settles a question; A letter picks a label; Own words answer a question; A pick of another label with no why; Both or neither of choice and other; A label that is not the question's; A settled question is refused; No such question; A rule answer names its rule; A delegated answer is by the agent.
- [x] 6.2 Add the subcommand `answer` with the checks of its options and the line that says a question needs a why.

## 7. S7: Check of the log

- [ ] 7.1 Add tests in `maintainer/test_context_record.py` for the scenarios: A clean log; A bad line and a torn last line; A record that does not fit its type; A home path in a record; An about id that does not resolve; Settled finds an open question; Settled finds a question that needs a why; Settled finds a second look; Claims finds a changed source; A claim whose source did not change.
- [ ] 7.2 Add the subcommand `check` with no flag, `--settled` (with any record that waits by its type file) and `--claims`, with fixture logs under `maintainer/fixtures/context/` and a scratch git repo for the claims.

## 8. S8: The resume print

- [ ] 8.1 Add tests in `maintainer/test_context_print.py` for the scenarios: A later wording of the idea replaces the earlier; The last event and its note; Open questions with where each was sent; Decisions with their why and the second looks; Linked threads; A resume of an empty run; A resume leaves the log unchanged. Compare with an expected file under `maintainer/fixtures/context/`.
- [ ] 8.2 Add the parts of `resume` that S1 left out: the last event, the open questions with where each was sent, the decisions and the second looks, and the linked threads.

## 9. S9: The autonomy print

- [ ] 9.1 Add tests in `maintainer/test_context_print.py` for the scenarios: The run wins; The workspace file wins over the repo file; The repo file; The default; A file above that is another repo.
- [ ] 9.2 Add the print `autonomy` with the order run, workspace, repo, default.

## 10. S10: The decisions print

- [ ] 10.1 Add tests in `maintainer/test_context_print.py` for the scenarios: A settled question under its scope; A decision of the agent under its scope; Least confident lists the doubts; Critical behaviours; A replaced question is not printed as a decision; Agent decisions with no doubt; The print shows no record id; The print goes to a file; No message text beyond the quotes. Compare with an expected file under `maintainer/fixtures/context/`.
- [ ] 10.2 Add the print `decisions` with today's sections and columns, the refusal for agent decisions with no doubt, and `--out`.

## 11. S11: The cards print and the home path refusal

- [ ] 11.1 Add tests in `maintainer/test_context_print.py` for the scenarios: One block for each open question not yet sent; The block holds the form of the inbox skill; The idempotency key; The chat form; Nothing waits; A text question; A print that would hold a home path.
- [ ] 11.2 Add the print `cards` in the Inbox form and the chat form, with the idempotency key on standard error.
- [ ] 11.3 Add the check for a home path to the output of every print, before it writes.

## 12. S12: Check of a change folder

- [ ] 12.1 Add tests in `maintainer/test_context_record.py` for the scenarios: A record id in a change file; A critical behaviour with no requirement; Sections out of order; A seam name that is no row; A decisions file that differs from its print; A clean change folder; No change folder. Use a fixture change folder under `maintainer/fixtures/context/`.
- [ ] 12.2 Add `check --change` with its five checks, using the decisions print for the comparison.

## 13. S13: The run of a session and the model call

- [ ] 13.1 Add tests in `maintainer/test_context_core.py` for the scenarios: The run of a session; No run for a session; A later event of another session takes the run; The text goes on standard input; No model command.
- [ ] 13.2 Add `run_of_session` and `model` to the core, with a stub model command in the tests.

## 14. S14: A line separator inside a text keeps its record

- [x] 14.1 Add a test in `maintainer/test_context_core.py` for the Done when line of S14, and correct `read` in `skills/context/context_core/__init__.py` to split only at the newline character.

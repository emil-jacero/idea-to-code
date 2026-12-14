## 1. S1: A message becomes a proposal and a card

- [x] 1.1 Write the tests in `maintainer/test_context_capture.py`, `maintainer/test_context_propose.py` and `maintainer/test_context_print_batch.py`, with a scratch run folder, a stub model command in `maintainer/fixtures/context/` and the hook fixtures. They cover the scenarios: Shell characters in a message reach the model on standard input; The five events are registered; The compaction hooks stay registered; A typed prompt goes to the proposer; A proposal with its required fields is accepted; A general message becomes a proposal; A proposal waits when no key is set; A waiting proposal gets one card.
- [x] 1.2 Add the type files `proposal` and `confirm` to `skills/context/context_core/types/`; the `proposal` file names `confirm` as the type it waits for, so the general replay of the core needs no change.
- [x] 1.3 Write `skills/context/context-propose.py` with `message`: fixed argument list, text on standard input, the reply form, one `proposal` record by `model` for each candidate.
- [x] 1.4 Write `skills/context/context-capture.py` with the event `propose`, and register the five events in `.claude-plugin/hooks.json` beside the compaction hooks.
- [x] 1.5 Add `batch` to `skills/context/context-print.py` with one card per waiting proposal.

## 2. S2: The key sets what a proposal does

- [x] 2.1 Write the tests in `maintainer/test_context_propose.py` and `maintainer/test_context_capture.py`. They cover the scenarios: Direct writes the record itself; Off writes nothing; The workspace file wins; Direct leaves an unsure candidate waiting; Propose does nothing when proposals are off. The tests of the check script that the first tests commit of this slice added to `maintainer/test_check_config.py` go out in a correction tests commit: change 6 takes them, with the key in the check script.
- [x] 2.2 Make `context-propose` read the key from the checkout of the current folder and its workspace file (the workspace file first) and write the proposal, the record by `model` or nothing; in `direct` mode keep an `unsure` candidate as a waiting proposal; make `context-capture propose` skip the call when the key is `off`.

## 3. S3: The proposer sorts, and stops cleanly

- [x] 3.1 Write the tests in `maintainer/test_context_propose.py`. They cover the scenarios: The model gets the open questions; An answer to an open question is not proposed; An unsure candidate; No model command; A second call writes no second status; A reply that is not JSON; A model command that fails; No text; No run folder.
- [x] 3.2 Give the model the open questions of the run with the message, and drop a candidate that answers one.
- [x] 3.3 Write the type `unsure`, the one `status` of `part` `proposer` per run when no model command exists, and the exits 1 and 2.

## 4. S4: The transcript net

- [x] 4.1 Write the tests in `maintainer/test_context_propose.py` with a fixture transcript and a sub-agent transcript. They cover the scenarios: No transcript; The union of two passes; The sub-agent transcripts are read; The stretch starts at the phase start; A rule line reaches the model; A recorded choice is dropped; An unrecorded choice becomes a decision proposal.
- [x] 4.2 Add `transcript` to `skills/context/context-propose.py`: the stretch from `--since`, the sub-agent transcripts, `--passes` passes with the union, the rules file.
- [x] 4.3 Drop a candidate whose ask equals the ask of a `decision` or a `question` of the run, with case, emphasis marks, spacing and closing punctuation set aside, and write each other as a `proposal` of type `decision`, by `model`; honour the key as in S2.

## 5. S5: The hook events

- [x] 5.1 Write the tests in `maintainer/test_context_capture.py` with the stdin JSON fixtures of the hooks prototype, the reader fixtures of change 2 and the extractor of change 3. They cover the scenarios: An Inbox reply goes to the proposer with its message id; The prompt event reports what it recorded; A format break shows as one line; A card fault shows as one line; The prompt event runs no gh; The extractor gets the owner's text on standard input; A task notification is skipped; The stop event runs the reader; The stop event stamps the pending mentions; The end event runs the reader; The compact event runs the reader and names the resume print; Each hook entry has its timeout; A hook stops at its budget and writes nothing partial; A failing proposer becomes a fault record; A session with no run writes nothing; Unreadable input exits 0.
- [x] 5.2 Add the events `prompt`, `stop`, `compact` and `end` to `skills/context/context-capture.py`: the filter of harness prompts, the parse of an Inbox wake, the run of the session from the `cwd` of the input, the calls of the reader, of `context-artifacts scan --no-stamp` and of `context-artifacts stamp` (in `stop` and after the proposer in `propose`), the one line of context, and exit 0 on every fault.
- [x] 5.3 Give each event its own budget below its timeout, pass the rest of it to `context-inbox read --budget`, and start no new call past it, so that each record is appended whole or not at all.
- [x] 5.4 Set the `timeout` of each hook entry in `.claude-plugin/hooks.json`: `prompt` 5, `stop` 10, `compact` 10, `end` 2; and check `maintainer/test_compaction_hooks.py` still passes.

## 6. S6: The confirm and the whole batch

- [x] 6.1 Write the tests in `maintainer/test_context_propose.py` and `maintainer/test_context_print_batch.py` with expected card files. They cover the scenarios: A proposal with another type is refused; A waiting proposal fails the settled check; The resume print lists the proposals that wait; A confirm that keeps a proposal is accepted; A confirm of a record that is no proposal is refused; A drafted status is allowed on a confirm; A confirmed proposal gets no card; Only the phase asked for; The choices of a card; Nothing waits; Direct mode leaves no batch; The same key for the same batch; A new proposal changes the key; The chat form; A home path in a quote.
- [x] 6.2 Finish `context-print batch`: the phase filter, the six choices, the idempotency key, the chat form, the empty output, the home-path refusal.
- [x] 6.3 Check the `confirm` type against its rules: it names a proposal, and the status `drafted` is allowed on it.
- [x] 6.4 Add to `context-print resume` the proposals that wait, each with its type and summary.

## 7. S7: The owner's word on a batch card becomes a confirm

- [x] 7.1 Write the tests in `maintainer/test_context_inbox.py` with fixture copies of Plannotator's JSONL that hold answered batch cards (field names only, made-up text). They cover the scenarios: A keep card becomes a confirm; A card that makes a rule; A drop card; A batch card is no fault; A card answered in the owner's own words.
- [x] 7.2 Make `skills/context/context-inbox.py` match an answered card against the batch cards of the proposals of the run, and write a `confirm` by `owner` with the `keep`, `output`, `type` and `why` that the answer gives.

## 8. Fix round 1

- [x] 8.1 Add tests at the command line for the scenarios "Direct writes a decision" (for `message` and for `transcript`), "A source with no kind", "A wrong option of the net", "A quote that is not in the stretch", "The card of an unsure proposal", "A slow gh at the stop event" and "The stamp stops at its budget". Verify that each is red before the fix
- [x] 8.2 Write the `choice` of a direct `decision` as a list of groups; keep a net candidate whose quote is not in the stretch, with the model's words; exit 2 with no traceback for a bad `--source` and for the three wrong options of the net; say on the card of an `unsure` proposal that the owner's words set the type; keep the first line and the six choices of a batch card in one place that `context-print` and `context-inbox` share; count each event's budget from the start of its process; add `--budget` to `context-artifacts stamp` and pass the rest of the `stop` budget to it. Verify with the tests of 8.1 and the whole suite
- [x] 8.3 Correct the docs that verify 1 found false: `skills/context/REFERENCE.md` on the direct `decision` and on the `stop` budget, and `docs/reference/optional-parts.md` on the net and the batch, which no skill runs before change 6; add the new behaviour of 8.2 to `REFERENCE.md`. Verify with the tree check

## 9. Fix round 2

- [ ] 9.1 Add tests at the command line for the scenario "A choice with no quote" (no quote, an empty quote, and a quote that is not a string). Verify that each is red before the fix
- [ ] 9.2 Let one function decide the quote of a net choice: the model's words when it gives some, else the summary, never the stretch. Verify with the tests of 9.1 and the whole suite
- [ ] 9.3 Correct the docs that verify 2 found false or unclear: the `quote` field of `proposal` in `skills/context/REFERENCE.md` and in `docs/design/context-system.md`, the code span of the `unsure` line, the words on a bad `--source`, the three places where `docs/design/context-system.md` lags (`stamp --budget`, the exits 2 of `context-propose`, the stamp's budget), and the words "change 6" in `docs/reference/optional-parts.md`. Verify with the tree check

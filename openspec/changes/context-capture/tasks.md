## 1. S1: A message becomes a proposal and a card

- [ ] 1.1 Write the tests in `maintainer/test_context_capture.py`, `maintainer/test_context_propose.py` and `maintainer/test_context_print_batch.py`, with a scratch run folder, a stub model command in `maintainer/fixtures/context/` and the hook fixtures. They cover the scenarios: Shell characters in a message reach the model on standard input; The five events are registered; The compaction hooks stay registered; A typed prompt goes to the proposer; A proposal with its required fields is accepted; A general message becomes a proposal; A proposal waits when no key is set; A waiting proposal gets one card.
- [ ] 1.2 Add the type files `proposal` and `confirm` to `skills/context/context_core/types/`; the `proposal` file names `confirm` as the type it waits for, so the general replay of the core needs no change.
- [ ] 1.3 Write `skills/context/context-propose.py` with `message`: fixed argument list, text on standard input, the reply form, one `proposal` record by `model` for each candidate.
- [ ] 1.4 Write `skills/context/context-capture.py` with the event `propose`, and register the five events in `.claude-plugin/hooks.json` beside the compaction hooks.
- [ ] 1.5 Add `batch` to `skills/context/context-print.py` with one card per waiting proposal.

## 2. S2: The key sets what a proposal does

- [ ] 2.1 Write the tests in `maintainer/test_check_config.py` and `maintainer/test_context_propose.py` and `maintainer/test_context_capture.py`. They cover the scenarios: Each value passes; The key is absent; Another value; Another key under capture; Capture is no mapping; The key is in the list; The workspace file states the key; A file at the current version holds the key; Direct writes the record itself; Off writes nothing; The workspace file wins; Direct leaves an unsure candidate waiting; Propose does nothing when proposals are off.
- [ ] 2.2 Add `global.capture.proposals` to `skills/setup/check_config.py`: the block `capture`, its one key, the key list and the workspace line. Leave `CURRENT_VERSION` as it is.
- [ ] 2.3 Name the key in `skills/setup/CONFIG.md` and `examples/i2c.yaml`, and in `docs/reference/optional-parts.md` where the workspace file wins.
- [ ] 2.4 Make `context-propose` read the key from the checkout of the current folder and its workspace file (the workspace file first) and write the proposal, the record by `model` or nothing; in `direct` mode keep an `unsure` candidate as a waiting proposal; make `context-capture propose` skip the call when the key is `off`.

## 3. S3: The proposer sorts, and stops cleanly

- [ ] 3.1 Write the tests in `maintainer/test_context_propose.py`. They cover the scenarios: The model gets the open questions; An answer to an open question is not proposed; An unsure candidate; No model command; A second call writes no second status; A reply that is not JSON; A model command that fails; No text; No run folder.
- [ ] 3.2 Give the model the open questions of the run with the message, and drop a candidate that answers one.
- [ ] 3.3 Write the type `unsure`, the one `status` of `part` `proposer` per run when no model command exists, and the exits 1 and 2.

## 4. S4: The transcript net

- [ ] 4.1 Write the tests in `maintainer/test_context_propose.py` with a fixture transcript and a sub-agent transcript. They cover the scenarios: No transcript; The union of two passes; The sub-agent transcripts are read; The stretch starts at the phase start; A rule line reaches the model; A recorded choice is dropped; An unrecorded choice becomes a decision proposal.
- [ ] 4.2 Add `transcript` to `skills/context/context-propose.py`: the stretch from `--since`, the sub-agent transcripts, `--passes` passes with the union, the rules file.
- [ ] 4.3 Drop a candidate whose ask equals the ask of a `decision` or a `question` of the run, with case, emphasis marks, spacing and closing punctuation set aside, and write each other as a `proposal` of type `decision`, by `model`; honour the key as in S2.

## 5. S5: The hook events

- [ ] 5.1 Write the tests in `maintainer/test_context_capture.py` with the stdin JSON fixtures of the hooks prototype, the reader fixtures of change 2 and the extractor of change 3. They cover the scenarios: An Inbox reply goes to the proposer with its message id; The prompt event reports what it recorded; A format break shows as one line; A card fault shows as one line; The prompt event runs no gh; The extractor gets the owner's text on standard input; A task notification is skipped; The stop event runs the reader; The stop event stamps the pending mentions; The end event runs the reader; The compact event runs the reader and names the resume print; Each hook entry has its timeout; A hook stops at its budget and writes nothing partial; A failing proposer becomes a fault record; A session with no run writes nothing; Unreadable input exits 0.
- [ ] 5.2 Add the events `prompt`, `stop`, `compact` and `end` to `skills/context/context-capture.py`: the filter of harness prompts, the parse of an Inbox wake, the run of the session from the `cwd` of the input, the calls of the reader, of `context-artifacts scan --no-stamp` and of `context-artifacts stamp` (in `stop` and after the proposer in `propose`), the one line of context, and exit 0 on every fault.
- [ ] 5.3 Give each event its own budget below its timeout, pass the rest of it to `context-inbox read --budget`, and start no new call past it, so that each record is appended whole or not at all.
- [ ] 5.4 Set the `timeout` of each hook entry in `.claude-plugin/hooks.json`: `prompt` 5, `stop` 10, `compact` 10, `end` 2; and check `maintainer/test_compaction_hooks.py` still passes.

## 6. S6: The confirm and the whole batch

- [ ] 6.1 Write the tests in `maintainer/test_context_propose.py` and `maintainer/test_context_print_batch.py` with expected card files. They cover the scenarios: A proposal with another type is refused; A waiting proposal fails the settled check; The resume print lists the proposals that wait; A confirm that keeps a proposal is accepted; A confirm of a record that is no proposal is refused; A drafted status is allowed on a confirm; A confirmed proposal gets no card; Only the phase asked for; The choices of a card; Nothing waits; Direct mode leaves no batch; The same key for the same batch; A new proposal changes the key; The chat form; A home path in a quote.
- [ ] 6.2 Finish `context-print batch`: the phase filter, the six choices, the idempotency key, the chat form, the empty output, the home-path refusal.
- [ ] 6.3 Check the `confirm` type against its rules: it names a proposal, and the status `drafted` is allowed on it.
- [ ] 6.4 Add to `context-print resume` the proposals that wait, each with its type and summary.

## 7. S7: The owner's word on a batch card becomes a confirm

- [ ] 7.1 Write the tests in `maintainer/test_context_inbox.py` with fixture copies of Plannotator's JSONL that hold answered batch cards (field names only, made-up text). They cover the scenarios: A keep card becomes a confirm; A card that makes a rule; A drop card; A batch card is no fault; A card answered in the owner's own words.
- [ ] 7.2 Make `skills/context/context-inbox.py` match an answered card against the batch cards of the proposals of the run, and write a `confirm` by `owner` with the `keep`, `output`, `type` and `why` that the answer gives.

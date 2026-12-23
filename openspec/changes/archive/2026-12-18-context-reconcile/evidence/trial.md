# Live trial of a whole run on the new commands

Date: 2026-12-18. Two scratch repos (a tiny Python greeter, each with a local bare remote and no GitHub host), with headless Claude Code sessions (`claude -p`) that loaded the plugin folder of this branch with `--plugin-dir`. The installed plugin is not enabled there, so only the branch's skills loaded. The owner's words: convert no live run; the trial runs only in a scratch repo.

- Run A, "Shout flag": a decided idea, taken through Idea, Build, Verify and the start of Ship.
- Run B, "Greet languages": an open idea, to put grill questions through the Inbox.

## Verdicts

A grill round: holds in part (superseded below)
An answer typed in the chat: holds
A resumed session: holds
The write stage prints the decisions: holds
A lead in Verify: holds
The Verify end report: holds
A grill round, after the answers: holds

## A grill round

Run B made the Inbox thread first and recorded it with a `thread` event, wrote each question to the log with `context-record add question` before it sent it (one single-choice question and one multi-choice card, `kind: multi`), sent both in one message with `Recommended:`, `Stakes:` and `Holds up:` lines, and ended with a `stopped` event that names what waits. The owner had not answered when this record was written, so the read of the answers back into the log (`context-inbox read`) is not shown by this trial. The read is proven by the tests of the Inbox reader (S14, S17).

Run A asked no grill question: the idea left no choice open, and the session recorded its ten choices as decisions. A headless session has no Inbox tool unless the Inbox server is passed with `--mcp-config`. With no tool, run A put its one question in the chat, as the inbox skill says for a session with no Inbox tool.

## An answer typed in the chat

The tester typed "A." in run A's resumed session. The log holds an `answer` record by `owner`, source `chat:<session>`, with the choice label and the typed words as `quote`, about the open question.

## A resumed session

Run A was resumed with `claude -p --resume`. The session ran `context-print resume` (five times over the run), went on from the open question to Build, Verify and Ship, and asked no settled question again.

## The write stage prints the decisions

The write stage of run A ran `context-print decisions` and committed `decisions.md` in the change folder with the plan, after `context-record check --settled` passed.

## A lead in Verify

Verify's pass 1 of run A found one possible test smell. The debt log holds it as D1 (`debt.py list --change shout-flag`), and the log holds a `lead` record with `debt: D1`, its file and line and `found_by: smell`.

## The Verify end report

The end report of run A gives the `Verify rules:`, `Base:` and `Pass:` lines, one heading per check with `No finding.`, `## Open from earlier passes`, `## Leads` with the lead and its debt entry, `## Outside the change` and `## Answered`. Two lines at its end repeat one note ("the change shout-flag holds no design"), a small fault of the report's tail.

## The capture hooks

Each hook ran from the branch's `hooks.json`; times from the debug log of Claude Code, against each timeout:

- A typed prompt: `prompt` 80 to 966 ms (timeout 5 s); `propose` ran in the background and wrote a `proposal` record by `model`.
- A stop: `stop` 117 and 345 ms (timeout 10 s).
- A compaction: `compact` and `compaction.py pre`, `post` and `start` each ended with status 0, `start` in 44 ms (timeouts 10 s). The trial started the compaction with `/compact`; a compaction that the harness starts by itself was not reached in a short session.
- A session end: `end` ended with status 0 (timeout 2 s).
- An Inbox wake: not shown. A headless session is not woken by a reply, so no reply arrived during a session.

### Checked in the log

Each hook was checked against its contract (`specs/context-capture/spec.md` and `skills/context/REFERENCE.md`) by reading the log of each run, read-only. Run A holds 73 records and run B 56; every line of both logs parses as a whole record.

- A typed prompt (`prompt`): run A holds 21 `artifact` records `by: tool`, source `hook:prompt/<session>`, author `owner` (14 paths, 2 commits, 1 URL, 4 other); run B holds 3 (other). The contract says the event runs `context-artifacts scan --no-stamp` with that source and that author. It matches, and no record has `state` stamped, because the event runs no `gh`.
- The proposer (`propose`): run A holds one `proposal` record `by: model`, source `hook:propose/<session>`, a claim with its quote. The contract says source `hook:propose/<ref>` and a record by the model that waits for the owner's confirm. It matches. Run B holds none.
- A stop (`stop`) and a session end (`end`): both only run the Inbox reader. The records that the reader writes carry the source `inbox:<message>`: run A holds 12 `artifact` records `by: tool`, 1 `interaction` `by: owner` and 1 `answer` `by: owner` (source `inbox:<message>/<key>`); run B holds 12 `artifact` records `by: tool` (3 of them attachments), 3 `answer` records `by: owner` and 4 `status` records `sent` `by: tool`. That is what the contract says the reader writes. The log cannot tell the reader of a stop from the reader of an end or a manual read, so this check shows that the records are of the contract's form and source, not which event wrote each.
- A compaction (`compact`): the contract says it runs the Inbox reader and prints one line that names `context-print resume`, and writes no record of its own. Run A's log holds no record with another source than the three above, and the run folder holds one saved summary of the compaction (`compactions/`, a manual one). It matches.
- An Inbox wake: not shown. No log record has a prompt that starts with `Plannotator Inbox:`, because a headless session is not woken by a reply.
- A compaction that the harness starts by itself: not shown. The trial reached only the compaction that `/compact` started, and run B had none.

## After the answers

Run A, resumed after the owner approved its final review in the Inbox and answered "Green" to its checks question: it recorded the result gate in `gates.json` (scratch commit 513df81), pushed, archived the change and pushed the archive (218ff06). The log holds the `answer` `Green` `by: owner` with the source `inbox:<message>/<key>`. Ship's checks step reads the checks only through `gh`, so with a remote that is not on GitHub it stops on a question. That is a lead for the debt list.

Run B, resumed with the owner's two Inbox answers, a single pick ("An option on the command") and a multi-choice of four languages (Swedish, Spanish, French, German): its log holds two `answer` records `by: owner` whose source names the Inbox question (`inbox:<message>/<key>`), and the multi-choice answer holds `picks`, a list of the four. A third answer, "Refuse with an error", led the session to write and commit its plan, and its build paused on a question about the scratch repo's tracked cache files.

So the line "A grill round: holds in part" now holds: the answers read back into the log with the owner as author and the Inbox question in the source. The verdict line "A grill round, after the answers: holds" stands under the old ones, and the old line stays as it was.

## Run B to the end

Run B went on from its plan through Build, Verify and Ship, resumed with `claude -p --resume` after each answer of the owner in the Inbox: a question on the tracked cache files of the scratch repo, a question on a help text that the build added (kept, and written into the spec), the approval of its final review, and the word Green on its checks. Verify passed on its fourth pass, after three fix rounds, with seven leads in the debt log of the scratch project. Ship recorded the result gate, pushed the branch, archived the change and pushed the archive commit. Both runs of the trial so ran from Idea to the end of Ship with every question asked and answered in the Inbox. The writer of the final review typed its patch by hand, which differed from the branch in one record (a lead in the debt log).

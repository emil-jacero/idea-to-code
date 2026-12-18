# Prototype: can Haiku sort owner messages and find unrecorded agent decisions?

Side step of the run `ledger-system`. Model: `claude-haiku-5-5` through `claude -p --model haiku --output-format json`, tools off, one fixed prompt, a one-line system prompt. 67 calls in all (1 smoke test, 60 for A, 6 for B). Paths below use `<home>/`. The stretches in `stretches/` were scrubbed of home paths and the Inbox host after the runs.

## Files

- `prompt.txt` (A), `prompt_B.txt` (B): the fixed prompts.
- `labels.jsonl`, `labels_B.json`: my reference labels. `raw/`, `haiku_A_parsed.json`: Haiku outputs. `stretches/`: the transcript text Haiku read.

## Method

**A.** Source: `<home>/.plannotator/inbox/projects/idea-to-code-5a98ae/messages.jsonl`, last revision per record id, 335 owner messages (`author.kind = person`). I removed "Answered N questions" bodies with no `Note:`, `Learn:` or `Why:` text, which left a pool of 199. I drew 60 by length: 20 short (under 250 chars), 25 medium, 15 long (over 1,000). I read each one and labelled it myself, as the reference: general (reaches past the task) or local, and a primary type. Haiku got one message (cut at 3,500 chars) and had to return `{general, records[{type, summary}]}`. One message may give several records.

Scoring: precision and recall of "general". Type accuracy is counted on messages both of us called general: it is right when my primary type is among Haiku's types ("loose"), or when it is the type of Haiku's first record ("first").

**B.** Three stretches of 66 to 75 rendered turns each (text and tool calls; sub-agent hand-backs kept, tool output dropped):
- s1: build slices S1 and S2 of `compaction-hooks` (session `ecb51fb9`).
- s2: verify and fix rounds of `merge-explore-propose` (session `0dcdc0ed`).
- s3: a config migration, PR and merge outside a change (session `4e6850f1`). This is ship-like work, not build. I took it because the sessions with real build work were mostly scripted slices with few visible choices.

I read each stretch and listed the agent's own choices (18 core, 3 weak). Haiku ran twice per stretch (a and b) with the same prompt, which also asked it to flag whether the decision was recorded. Compared with the ledgers: the `questions.yaml` of all three changes holds no entry with `by: agent`; the agent's choices were never written as ledger entries. A few appear elsewhere (build report, PR text, project memory).

## Numbers

**A, 60 messages (30 general, 30 local by my labels):**

| Measure | Result |
|---|---|
| Haiku says general | 31 |
| True positives / false positives / misses / true negatives | 30 / 1 / 0 / 29 |
| Precision | 97% (95% interval about 83-99%) |
| Recall | 100% (lower bound about 89%) |
| Type, loose (my type among Haiku's) | 30 of 30 |
| Type, first record equals my type | 23 of 30 (77%) |
| Type, Haiku gives exactly one type, and it is mine | 6 of 30 (20%) |
| Records per general message | 4.7 on average (142 in all) |
| Time per message | 2.5 s |
| Cost per message | $0.0012, about 4,900 input tokens (mostly the cached system part) and 400 output tokens |

Spot check of 28 random records out of 142: 24 real, 4 marginal (one-off facts or details of one change), none invented.

**B, 6 runs (about 14 to 16 s and $0.004 to $0.006 per stretch of 16k to 39k chars):**

| Stretch | My core decisions | Found, run a | Found, run b | Listed by Haiku (a / b) | Dictated or routine items listed (a / b) |
|---|---|---|---|---|---|
| s1 build | 5 | 5 | 3 | 9 / 11 | 2 / 3 |
| s2 verify | 5 | 3 | 3 | 8 / 10 | 3 / 4 |
| s3 migration | 8 | 7 | 7 | 10 / 9 | 1 / 1 |
| Total | 18 | 15 (83%) | 13 (72%) | 27 / 30 | 6 (22%) / 8 (27%) |

The union of a and b finds 15 of 18. Haiku also listed some plausible minor choices I had not counted.

## Examples

1. **False hit, A.** The owner asked to record every phase as a board card and to start on the Idea phase. Haiku wrote a decision and a want. I called it a local request to do work.
2. **Type blur, A.** A batch of answers to design questions carried a note that the prediction and the why behind an answer matter most. I labelled the message a want. Haiku wrote 8 records, mostly decisions (one per picked option), and typed "the tool runs on python3 with PyYAML" as a fact, though it is a decision of the change. Typing between decision, want and fact is the weak point.
3. **Miss, B.** In s2 the agent ran the full suite in a scratch venv so no test was skipped; in s3 it read "merge it once green" as covering PR 52 only. Neither run found either choice. A run-to-run gap also showed: in s1 run b missed the sample-UUID choice and the optional-switch list that run a found.
4. **False hits and a bad flag, B.** Haiku listed "split the fix round into an Opus test writer and a Sonnet code writer" and "stage the change folder in the first commit" as decisions; both follow rules (model tiers, the build flow). Its `recorded` flag said true for choices that no ledger holds (s1 run b marked eight of eleven true), and "unclear" for others. The flag is not usable.

## Verdicts

**A: holds with limits.**
- Works: telling a message with lasting content from a one-off order or status. 59 of 60 right, and the one error is a debatable request.
- Limits:
  1. The sample is easy. Local messages are mostly short commands, and the general ones carry a `Note:` or a long instruction. There was no `like` in my sample and no message that mixes one lasting sentence into a long task order. The test says nothing about those.
  2. I am one rater, and I called design answers general, as Haiku did. Whether a decision that applies to one change "reaches past the task" is open.
  3. It over-extracts: 4.7 records per message, one per picked option. Most of these are already in `questions.yaml` as an answer with its reason, so recording them again would double the log.
  4. The type is a hint, not a fact: 77% by first record, 20% when exactly one type is expected.
  5. n is 60. Recall has a lower bound of about 89%, so a rate of 1 miss in 10 is not ruled out.

**B: holds with limits (weaker than A).**
- Works: it finds 72 to 83% of the real choices in one pass, about 83% for the union of two runs, from a plain transcript at $0.005 per stretch.
- Limits:
  1. It misses roughly 1 in 5, and which one varies between runs.
  2. 22 to 27% of what it lists is dictated or routine.
  3. It cannot tell whether a decision is recorded. That must be a lookup, not its answer.
  4. It does best when a sub-agent writes an "Assumptions" section, worst on choices visible only in a tool call. Single rater, three stretches.

## What the design must do

For A (message sorting):
- Run Haiku per message as a classifier that proposes records, with the owner's own words attached as the quote. A cost of $0.001 and 2.5 s lets it run on every message, in the background.
- Store proposals as `proposed`, not as final records. The owner confirms them in a batch at the end of a phase, not one by one. The general/local call needs no confirmation of its own; type and granularity do.
- Treat the type as a default the reader may change. Let the schema accept a record with a type "unsure".
- Merge the batch answers with the existing question ledger: when a message is an answer to a ledgered question, record only the note and the why, not the picked option again.
- Test again on a harder set (likes, facts inside task orders, long mixed messages) before relying on it.

For B (agent decisions):
- Do not make the hook the only way. The agent must still write its choices as it makes them; the hook is a second net with about 80% recall.
- Run it at the end of a phase (or before a compaction), not per turn: each run costs 14 s and reads a whole stretch. Run twice and take the union, since one run missed up to 2 of 5.
- Give it the list of dictated rules (model tiers, commit flow), so it skips them.
- Decide "recorded" in code, by matching its candidates against the ledger, never by its own flag.
- Send candidates to the owner or the agent as questions ("record this choice? why?"), not directly into the log. A false candidate is cheap to reject; a missing one is cheap to see only if someone asks.

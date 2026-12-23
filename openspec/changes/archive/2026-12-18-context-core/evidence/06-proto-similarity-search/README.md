# Prototype 06: can a search find the second occurrence of the same thing?

Assumption under test: when the owner gives a rule, preference, correction or decision a second time in different words, possibly in another run or session, a search finds the first one well enough to group the repeats and show them to the owner.

## Verdict: holds with limits

- Plain keyword search (BM25) puts an earlier occurrence in the top 5 for 9 of 17 groups.
- A small model on top lifts precision from about 0.19 to about 0.6, but recall barely moves (best: 10 of 17).
- The methods find different groups. Together they found 14 of 17; three groups were missed by every method.
- Good enough to surface repeats as suggestions that the owner confirms. Not good enough to count repeats or to enforce a rule from a match.

## Corpus and test set

- 750 records: 630 ledger entries (19 `questions.yaml` files, 3 in the run folder and 16 archived) and 120 owner messages from the Inbox log (last revision per id, author kind `person`, answer bundles cut to the owner's free text, boilerplate removed).
- `testset.jsonl`: 17 groups with 2 to 9 occurrences each (61 occurrences) and 34 distractors (top keyword hits outside any group, read one by one). Each group lists record ids, source and the owner's statement. A statement and the ledger entry written from it are one occurrence (copies), removed from the ranking so a copy is never a hit.
- Sources: the memory notes (batch of questions, writing-for-agents, models by role, progress updates, separate branch) and the owner's own words in the ledger (issue to track, Plannotator only, why, research first, wait for another change, generic tool, record everything, small changes, optional switch, tech debt log, rebase on main, merge a PR). "Commit titles only" and "no word limit on reference docs" occur once in the corpus (the second occurrence is the memory note), so they are not groups.
- Labels are mine and incomplete. I read the false positives, added the true matches I had missed (v2), and all numbers use v2. Unread hits still count as wrong, so precision is a floor.

## Method

The query is the owner's statement of the new record. The searched records are full texts.

| Id | Method |
|---|---|
| A1 | BM25 (own code, light stemming) over full text |
| A2 | BM25 over a one-sentence summary per record |
| A3 | BM25 over summaries, query = the new record's own summary |
| B1 | Haiku reads the statement and the top 20 of A1 (300 characters each), picks up to 5 |
| B2 | Haiku reads the top 20 of A1 and A2 merged, shown as summaries |
| C | Haiku reads the statement and all 749 summaries, picks up to 5 |

Haiku wrote the summaries (max 20 words, 32 records per call). Model calls: 24 summaries + 3 x 17 queries = 75 (limit 80). Per group the last occurrence is the query and the others are targets. Recall@5 (group): at least one other occurrence in the 5 results or picks. Occurrence recall: share of the other occurrences found. Precision: share of results or picks that are targets (model: empty answers count as a miss and are left out of precision). No embedding model: none is installed offline and downloads were excluded.

## Numbers (17 queries)

| Method | recall@5 (group) | occurrence recall | precision | cost per query | time |
|---|---|---|---|---|---|
| A1 | 0.53 (9/17) | 0.41 | 0.19 | 0 | ms |
| A2 | 0.53 (9/17) | 0.39 | 0.19 | 0 | ms |
| A3 | 0.41 | 0.35 | 0.13 | 0 | ms |
| B1 | 0.59 (10/17) | 0.36 | 0.63 | $0.0015 (6.2k tokens) | 4 s |
| B2 | 0.41 (7/17) | 0.24 | 0.64 | $0.0012 (5.1k tokens) | 3.5 s |
| C | 0.47 (8/17) | 0.38 | 0.61 | $0.0059 (28k tokens) | 4.6 s |

- All 61 occurrences as queries: A1 0.57, A2 0.51. Whole record text as query: A1 0.47.
- The top 20 of A1 holds a target for 12 of 17 groups, the ceiling for B1; B1 got 10 of them.
- The models answer "none" often (B1 3 of 17, B2 6, C 6).
- Summaries cost $0.091 once (about $0.0001 per record).
- B1, B2 and C differ by 1 to 3 groups, within noise (one group is 6 points).

## Hits (paraphrase)

- "Use the writing-for-agents skill when writing skills" vs "invoke writing-for-agents once more and review the affected skills": BM25 rank 1, the skill name carries it.
- "Merge the PR as a squash with the footer", asked three times: all methods but C.
- "Remove the option to opt out of Plannotator" vs "only enforce Plannotator, remove the other option": found by A1, A2, B1, B2, C.
- "Generic tool" vs "more generalized and expandable": BM25 misses it ("generic" and "generalized" do not share a stem); B2 and C find it.
- "Keep the changes small, improve comes later" vs "split this into two changes": only B1.
- "The why of an answer matters most" vs "I want a requirement to include WHY in my answers": only A3 and C.
- "I want to work in a separate branch" vs a long message that says "worktree on a new branch" in the middle: only C.

## Misses (paraphrase)

- Record everything: "a structured way to save ALL runs of a runbook, with deviations" vs "External Context: information must not be lost between sessions". No shared words, different level. Every method missed.
- Optional switch: "behind a feature flag, it should be optional" vs "it is good to have configuration". Short, no shared words. Every method missed.
- One batch of questions: "Ask all the questions at once" is stored in an entry whose question is about something else; the second occurrence is a decision on test-strategy edits that says "all in one message" inside a long sentence. Every method missed.
- Models by role: the earlier occurrence is a long message about autonomy with the model line in the middle. A1 ranks it second; no model method picked it.
- A summary can drop the word that matters. The summary of the first writing-for-agents message reads "analysis of affected skills' structure and writing quality" and loses the skill name, so B2 and C, which read only summaries, missed a group that BM25 on the full text found.
- Overlap predicts the result. The three groups whose statements share no words (Jaccard on stems at most 0.03) were missed by every method; groups above 0.19 were found by 2 to 4 of A1, B1, B2, C.

## What the design should use

1. Store a statement per record: the owner's words verbatim, apart from the question and the agent's reasons. Queries on the statement beat whole-record queries (0.53 against 0.47), because agent prose around the note dilutes the match.
2. Keep the original words searchable. Run BM25 over the statement and the full text. A model summary is a second field for reading, not the index: it lost the skill name above.
3. Candidate list by keyword (top 20 to 30), then one Haiku call to pick the matches (B1): about $0.0015 and 4 s, precision about 0.6 against 0.19. Present the result as "may repeat entry X", for the owner to confirm.
4. Store at capture a one-sentence summary plus a tag field of key nouns (skill names, tool names, option names). The summary gives the model something short to read; the tags keep the exact words that the summary drops.
5. Expect misses on abstract repeats (record everything, optional switch, one batch of questions). A full scan of all summaries (C) found three groups that the candidate list did not (generic tool, separate branch, why of an answer) at four times the cost. Run it as a sweep at the end of a run, not at each write.
6. Link copies at capture (an Inbox message and the ledger entry made from it), or every repeat finds its own copy first.
7. Do not enforce anything on a match: a second occurrence is shown only about half the time.

## Limits

- 17 groups, one query per group for the model methods, one labeller, one project and one owner. The prompt was written once and not tuned.
- Not tested: an embedding model, a mechanical summary, a larger rerank model.
- 84 percent of the records are ledger entries written by an agent, so many near neighbours are agent prose on the same topic. A log of owner statements alone would be cleaner.

## Files

`testset.jsonl`, `groups.py` (labels), `results.json` (all numbers), `results_B1.json`, `results_B2.json`, `results_C.json` (picks), `summaries.json`, `calls.jsonl` (each model call with cost), and the scripts. Run order: `corpus.py`, `summarize.py`, `build_testset.py`, `evaluate.py`, `evaluate_llm.py B1 B2 C`, `final_eval.py`.

# How recent sessions used Plannotator (read-only, 2026-12-07)

Two sub-agents read the Claude Code transcripts of the sessions that loaded a skill of this
plugin between 2026-11-27 and 2026-12-07, in this repo and in three other repos of the owner.
One read every call of the old Review tool; the other read the Inbox and Board calls of eight
sessions. Counts are by unique tool call. The thinking of the agents is not in the transcripts,
so each cause below comes from the visible text and the tool calls. Session names, paths and
the names of the other repos are left out of this note.

## 1. The old Review at the owner gates

- 13 calls of the old Review tool (`annotate` or `review`, all with `gate: true`) in 8 sessions
  on 2026-12-05 and 2026-12-06. The Inbox was on in all 8 sessions before the call. Some of
  these sessions had made 35 to 51 Inbox calls first, and two were started from an Inbox thread.
- Cause of 9 of the 13: the text of the owner-gate skill, the same in 0.1.0, 0.2.0 and 0.3.0:
  "at the plan gate, `annotate` with the change folder as `target` and `gate: true`; at the
  result gate, `review` with the repo as `target`". The agent loaded or read the skill, then
  loaded the old tool only. No agent weighed the Inbox against the Review in visible text.
- Cause of 3: the owner wrote "Let me review the change before we build" or asked for a new
  review, and the agent took the word "review" as the old tool.
- Cause of 1: the agent opened the page again over the tailnet, because the owner was on
  another device and the first page was a local address.
- Outcome of the 13: 7 approved with no comment, 5 closed by the agent with no feedback, 1
  still open at the end of the transcript. None returned a comment.
- Over all 39 calls of the old Review since 2026-11-27, 3 returned comments.
- One approval was lost: the owner approved, the session never got it, and after more than four
  hours the owner approved in the chat ("i did approve, please send a new rewview", then "I
  approve here. I cannot find it").
- In 5 calls the agent also sent an Inbox message or moved a Board card whose only job was a
  link to the old Review page. One such link was a local address while the owner read the Inbox
  from another device.
- The skill says "the change folder as `target`". 6 of 7 `annotate` calls passed a list of
  files, twice with files outside the change folder.

## 2. The same gates in the Inbox

One session ran both gates in the Inbox on 2026-12-06, after the owner asked.

- Plan gate: one message with the files of the change attached and one question. The owner's
  comments came back in 18 minutes from another device, each tied to a line of an attached file.
  The old Review page that the same session had opened beside it was closed unused.
- Result gate: the session opened the old Review. 61 seconds later the owner wrote "Send me the
  review to the inbox review". A sub-agent then sent a guided review with `review: true` for a
  diff of 477 KB. The owner approved it 12 minutes after it arrived, and the guide named two
  points that verify had missed.
- An earlier session called `get_guide_brief` and then sent a plain message with the diff
  attached: it judged a 150 KB patch too large to pass inline. The brief names no size limit.

## 3. Questions

- Every grill and gate question of the eight sessions went out as `:::question` blocks in
  `send_message`, driven by the owner's global Inbox rules and not by a skill of this plugin.
  No skill names `send_message`, a question block, steps, attachments or the Board.
- The grilling skill says "Write the question as a message in the chat" and "One question per
  message, never a batch". Sessions sent one question per message into the Inbox until the
  owner wrote "Ask all the questions at once, it is more efficient." One explore got 3 of
  about 8 questions answered in 36 minutes this way and then stopped at its context limit.
- Chat questions waited unseen: one setup question sat in the chat for 99 minutes until the
  owner wrote "Ask all the questions in my plannotator inbox instead please".
- Three different block forms across the sessions: pros and cons inside the choice label with
  letters; the `Pros:`, `Cons:`, `Why:` lines of the tool; bare labels with `Stakes:` only. One
  session wrote the whole chat form of the grill above a block that repeated it.
- No send was refused. Soft warnings in 14 results: no `Stakes:` line on a question that stops
  or holds up work (4), a hint to add `Pros:` and `Cons:` (9), a `Recommended:` line that named
  no choice (1).
- The Inbox path of the ledger tool was never used: no call of `ask --via inbox` and none of
  `pull`. Two sessions ran `ask --format inbox`, rewrote the printed block by hand into one
  message, and copied the answers back with `answer`.

## 4. The Board

- Cards were made because the owner asked in the session, three times in one session ("Use
  board to keep track of the stuff and progress"), or because the Inbox added a request for a
  card to a thread that the owner started.
- One session made 8 cards in 18 seconds: one per research run, one named "Owner decisions"
  that changed column at every question round, and later one per planned change.
- `move` was used to change `say`: one card got 7 moves, 6 of them into the column it was in.
- 7 refused card calls, all fixed in the next call: `you` outside `in_review` (4), a `say` over
  280 characters (1), a title on `move` (1), a column on `say` (1).
- Stale at the end: a card still named after explore while the work was in its build; a card
  in `in_progress` with the owner's next act hidden in `say`.
- The best sequence: one card for a build, a `say` after each of 10 slices, then `in_review`
  with what the owner owes and the pull request, then `ship`.
- The owner's Board prompt says a question mid-work leaves the card in `in_progress`. Two
  sessions followed it; two moved the card to `in_review` for every question round.

## 5. Hand-over and progress

- At the end of explore, two sessions attached only the raw ledger file. One attached the
  design and the evidence notes: the best hand-over of the sample.
- A verify stopped with 9 questions and no attached report: the report stood only in the chat.
- Of 88 messages, 36 carried `steps`, 20 attachments, 2 a pull request. Two sessions set no
  steps at all, and two let them go stale after the plan gate.
- A long restatement of the Inbox message in the chat followed several sends (up to about
  3,100 characters).
- The owner typed `/compact` into the Inbox. It reaches the session as plain text.
- An action item that the owner marked done was not done; the agent checked before it went on.

## 6. What the owner said

Each line is the owner's wording, from the chat or the Inbox, 2026-12-05 to 2026-12-07.

- "Use plannotator inbox for interacting with me, with reports on the progress or questions.
  Use plannotator board to track progress. Prefix your cards with some icon that stands out."
- "Ask all the questions in my plannotator inbox instead please"
- "Ask all the questions at once, it is more efficient."
- "Send me the review to the inbox review"
- "Add the PR as a review in my plannotator inbox"
- "Also at the start of all phases, add the items to the plannotator board so that I can keep
  track"
- "It should be tightly integrated with plannotator inbox, review, and board so i can keep
  track and interact with the work that is being done through plannotator."
- "Naming scheme: <project>/<run/session>", after "It is difficult form me to know what thread
  the agent is on".
- "I want it to integrate with plannotator inbox and it's review system"

Before the Inbox came on (2026-11-23 to 2026-12-04) the owner asked for the old Review by name,
and the setup answer `review_tool: plannotator` still maps to it in the skill.

Raw transcripts and the scripts that read them are not kept: they hold private text of other
repos.

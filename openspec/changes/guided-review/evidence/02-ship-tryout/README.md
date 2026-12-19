# Try-out in Plannotator for the Ship change

A throwaway check for the plan of the Ship change (thread "Phases review: Ship"). It writes nothing into the repo. The owner asked for it on 2026-12-10, before the Ship change is planned.

## Hypothesis

Three things, each about how the Plannotator Inbox takes a final review:

1. **The attached diff.** The full diff of one slice can go to the owner as an attached file beside a guided review, and the owner can read it and comment on its lines.
2. **The plan apart.** A guided review can hold a last chapter with only what changed in the change folder since the plan gate, and no plan file stands in another chapter.
3. **A diff for each slice inside the review** (found while preparing, not in the plan). A patch that holds one diff for each slice, each under its own path prefix, lets every slice stand in its own chapter with its own full diff, although Plannotator shows a file in one chapter only.

## Setup

- The case is the change `idea-stages-and-ledger` of the repo `idea-to-code`: eleven slices, one skill text pass, one docs pass and two fix rounds. The commits read: plan gate `d96a5e5`, last commit before the gate record `88aee04`. The parts and their commits are the list `PARTS` in `make_patches.py`.
- Nothing is copied from the repo but the output of `git diff`.
- `make_patches.py` builds `out/review.patch` (one diff per part with `--src-prefix` and `--dst-prefix`, then the change folder since the plan gate), `out/parts.json`, `out/overlap.txt`, and the attached files `out/S2.diff` and `out/S2-diff.md`.
- `brief-writer.md` is the brief of the sub-agent that wrote the texts of the guide, `out/guide.json`. `find_lines.py` gives it line numbers of the patch. `check_guide.py` checks the guide against the patch.
- `send_guide.py` sends the guide with a verdict, and `send_files.py` sends the attached files with the question to the owner.

What the patch shows before anything is sent (`out/overlap.txt`): 20 of the 36 files outside the change folder were changed by more than one part. The slices S1 to S5 have no file that only they changed. The parts summed add 4,117 lines, the net diff 4,040.

## Run

```text
python3 make_patches.py <checkout of idea-to-code with the branch idea-stages-and-ledger> out
python3 check_guide.py
python3 send_guide.py <message id to reply to>
python3 send_files.py <message id of the guide>
```

The two send commands run from a folder of the repo, so that the Inbox finds the project.

## Outcome

Sent on 2026-12-10 to the thread "Phases review: Ship". The owner's read and verdict are still open, so no hypothesis has its last word yet.

What the Inbox answered at the send (`out/sent-guide-1.json`, `out/sent-files-1.json`):

- **Hypothesis 3, the mechanics held.** `submit_guide` took the patch with one diff for each part: 10 chapters, 105 files, 4,691 added and 512 removed lines, with `review: true`. Message `msg_01M9FTWV29BX7QVT88CPNH747K`. No file was refused for its prefix, and the same real file stands in up to nine chapters under nine paths.
- **Hypothesis 1, the mechanics held.** `submit_guide` takes no `attachments`, so an attached diff cannot travel with the guide itself. It went as a reply to the guide, with `send_message`: `S2.diff` was taken as the kind `code` (it opens as code with line comments), `S2-diff.md` as the kind `markdown`. Message `msg_01M9FTX0FXHQTY0PEF7YEVHA6C`, with the question `q-05cbc0ee` on which of the three ways the final review uses.
- **Hypothesis 2 held before this try-out.** The review of the result gate of the same change (`msg_01M9EPSQ5Z5CBXTATKSPXSKYS8` in the thread "Phases review: Idea") had a last chapter with only the change folder since the plan gate, from a patch of two diffs. The owner approved it with no comment. Chapter 10 of this guide is built the same way.

What the writer of the guide reported (a sub-agent, 34 notes, 5 diagrams, about 5 minutes):

- A function that several parts changed (`mark_second_look`) shows in chapter 2 and again in chapter 9, and each slice chapter points forward to chapter 9, so a reader jumps.
- A note must sit in one hunk, so a note cannot cover lines of two hunks.
- The session corrected 8 sentences of the writer against the patch before the send (`session_fixes.py`; the text of the writer is `out/guide-as-written.json`).

What the owner's test comment showed (reply `msg_01M9FVDBR95FY9VEM7HDN4Z5JB`, verdict "asking for changes" with the comment "random comment"):

- **A comment in a slice chapter comes back with the slice.** The reply names the file as `S1/skills/grilling/LEDGER.md`, lines 85-86 on the new side, with the marked text. Lines 85 and 86 of `git show 8adf1d6:skills/grilling/LEDGER.md` are that text, so the numbers are those of the file at the code commit of the slice. At the last commit of the build the same two lines are 89 and 90. The way back is: prefix, part, code commit, then a search for the text at the head, because later parts move lines and may change them.
- **Plannotator has its own skill for a second review.** The feedback carried the Inbox skill `review-recheck`: a review of only what changed since the last one, one chapter for each comment acted on, sent with `review: true` as a reply to the feedback, and one sentence in its place when nothing changed. It fits the owner's decision that a later commit brings a review of the new commits only. Nothing was changed here, so no second review was sent.

The owner's answer to the question `q-05cbc0ee` (reply `msg_01M9FVESPAK8Q3Y4NY15PX4F7A`): **"In the chapter of the slice"**. The final review shows the full diff of each slice in the chapter of that slice, from a patch with one diff for each part. The attached file, in both forms, is dropped. This replaces the owner's answer of 2026-12-09 ("in one chapter, and each slice gets its own full diff as a file").

Hypothesis 1 held: an attached diff can be sent and read, but only as a message of its own, and the owner chose against it.
Hypothesis 2 held: a last chapter shows only what changed in the plan since the plan gate.
Hypothesis 3 held: a patch with one diff for each part, each under its own path prefix, gives every slice its own chapter with its own full diff, and a comment on a line comes back with the prefix.

Not confirmed by anyone: that the split into code, tests and other still works under a path prefix. The owner read the review and named no fault.

The decided form is written into `the-flow-as-decided.md` (section The final review) and `plan-of-the-four-changes.md`, beside this folder.

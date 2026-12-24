# Proposal

## Why

The final review of Ship is one guided review of the whole diff, written by a sub-agent that has no brief for its chapters. In the debt skill change, 2,522 of the 3,082 added lines were tests, so the code that matters sat between long runs of tests. The owner's rule is that a review starts with the important additions and changes, and ends with the less important things, such as docs and tests. On 2026-12-17 the owner shaped the form of the review in seven rounds of mock reviews of the debt skill change, and approved the last round. The rounds also showed that Plannotator draws no table, no numbered list and no Mermaid block in the text of a guide, so the plan gate's review broke in the same way.

## What Changes

- **BREAKING** for the owner's habit, not for a file: the final review of a built change is up to three guided reviews, each with its own patch and its own verdict, sent in this order: code, tests, docs. A review whose patch holds no file is not sent. The gate passes when the newest review of every kind that was sent is approved. A kind that a fix did not change keeps its approval, so the owner approves nothing twice.
- The code review shows the code and skill text of each slice in the order of the build, then what verify changed, then the plan since the gate, then the records. The test review gives each part of the build that changed tests a chapter of its own. The docs review shows the docs pass, then each fix round.
- Every guided review follows one form: the title `<Thread>: <Title>`, an intent of one line, no table, no numbered list and no Mermaid block in a text, and chapters named, never numbered. The overview of the code review holds four sections in 200 to 400 words: where the risk is, what differs from the plan, what is open, and the chapters. The overview opens with the reasons the gate gives for a close look, and in a review after feedback with the owner's comments. The first line of the message beside a review says plainly whether it is the Code, the Tests or the Docs review, and so does the item in the thread that waits for its verdict.
- Every chapter of the code and test reviews draws the same map of the code. The code review colours it new, changed and critical, and the test review colours it proven and no test. Each marked box carries its tag in words, each map has a Legend box, and the chapter text ends with a list that explains the map.
- A review after feedback, and a review of commits made after an approval, are cut into the same three reviews.
- The ship tool gains two commands: `review` cuts a built change into its parts and writes the code, test and docs patches, with nothing that a merge of the default branch brought and with every other change in one of the three, and `guide-check` checks a guide and its message against the patch and the form before the send.
- The owner-gate skill gains a brief for the writer of a guide. One writer per review writes the three guides at once, and the session sends them in their order. Until now the writer of the guide sent it.
- The plan gate's guided review follows the same form. Its chapters are the proposal and the design first, then one chapter per spec folder in the order of the first slice that delivers it, then the decisions, and the tasks and the evidence last.
- Each gate links its documents before the review, because a guided review draws no diagram of a Markdown file. The plan gate links every file of the plan, and the final review links each document that the docs review shows.
- The result record of `gates.json` gains a list `approved`, which holds the kinds whose newest review the owner approved.

Out of scope:

- How messages and reports of a run are written in general. The releases 0.16.0 to 0.18.0 settled that, and this plan follows them.
- A comment on the overview or on a chapter text alone. Plannotator returns a comment on the whole review as a global comment, and that road stays as it is.
- A new key in `i2c.yaml`. The docs review takes its files from the plan's Docs section and from the docs commits of the build.

## User stories

- As the owner, I want the code of a change before its tests and docs, so that I see what matters first and can stop early.
- As the owner, I want the tests in a review of their own, one chapter per part, so that I can read what each part proves.
- As the owner, I want each map to say in words what its colours mean, so that I read the picture without guessing.
- As the owner, I want each review message to say whether it is the Code, the Tests or the Docs review, so that I know what I approve.
- As the owner, I want the plan gate to show the proposal first and the specs by concern, so that I read the plan in the order I decide it.
- As the owner, I want every file of the plan linked beside its review, so that I see its diagrams.

## Capabilities

### New Capabilities

- `guided-review-form`: the form of every guided review that the flow sends, the cut of a built change into its review patches, and the check of a guide before it is sent.

### Modified Capabilities

- `ship-phase`: the final review is up to three guided reviews with one verdict each, the gate passes when the newest review of each kind is approved, and later reviews are cut the same way.
- `idea-phase`: the plan gate's guided review follows the form, with its chapters in a fixed order.
- `plannotator-inbox`: the session sends each review of the result gate, and the item of each review names it.
- `writing-for-owner`: each gate sends its documents before the review.
- `skill-files`: the form of a guided review has a file of its own in the owner-gate skill.

## Impact

- New: `skills/owner-gate/REVIEW.md` (the form and the brief of the writer), `maintainer/test_ship_review.py` and `maintainer/test_ship_guide_check.py`.
- Changed: `skills/slice-build/ship.py` (the commands `review` and `guide-check`), `SKILL.md`, `PLAN-GATE.md` and `RESULT-GATE.md` of `skills/owner-gate/`, `skills/ship/SKILL.md`, `skills/inbox/SKILL.md`, `skills/writing-for-owner/SKILL.md`, and the reference docs `ship.md`, `idea.md`, `optional-parts.md` and `README.md`.
- No key of `i2c.yaml` and no file that setup writes changes, so the version of the config stays as it is.
- A change that is at its final review when this is released has a result record with no list `approved`: a record with an outcome counts as before.

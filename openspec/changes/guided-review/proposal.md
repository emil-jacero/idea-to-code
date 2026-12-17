# Proposal

## Why

The final review of Ship is one guided review of the whole diff, written by a sub-agent that has no brief for its chapters. In the debt skill change, 2,522 of the 3,082 added lines were tests, so the code that matters sat between long runs of tests. The owner's rule is that a review starts with the important additions and changes, and ends with the less important things, such as docs and tests. On 2026-12-17 the owner shaped the form of the review in seven rounds of mock reviews of the debt skill change, and approved the last round. The rounds also showed that Plannotator draws no table, no numbered list and no Mermaid block in the text of a guide, so the plan gate's review broke in the same way.

## What Changes

- **BREAKING** for the owner's habit, not for a file: the final review of a built change is up to three guided reviews, each with its own patch and its own verdict, sent in this order: code, tests, docs. A review whose patch holds no file is not sent. The gate passes only when every review that was sent is approved at the head that the reviews showed.
- The code review shows the code and skill text of each slice in the order of the build, then what verify changed, then the plan since the gate, then the records. The test review gives each part of the build that changed tests a chapter of its own. The docs review shows the docs pass, then each fix round.
- Every guided review follows one form: the title `<Thread>: <Title>`, an intent of one line, no table, no numbered list and no Mermaid block in a text, and chapters named, never numbered. The overview of the code review holds four sections in 200 to 400 words: where the risk is, what differs from the plan, what is open, and the chapters. The first line of the message beside a review says plainly whether it is the Code, the Tests or the Docs review.
- Every chapter of the code and test reviews draws the same map of the code. The code review colours it new, changed and critical, and the test review colours it proven and no test. Each marked box carries its tag in words, each map has a Legend box, and the chapter text ends with a list that explains the map.
- A review after feedback, and a review of commits made after an approval, are cut into the same three reviews.
- The ship tool gains two commands: `review` cuts a built change into its parts and writes the code, test and docs patches, and `guide-check` checks a guide and its message against the patch and the form before the send.
- The owner-gate skill gains a brief for the writer of a guide. One writer per review writes the three guides at once.
- The plan gate's guided review follows the same form. Its chapters are the proposal and the design first, then one chapter per spec folder in the order of the first slice that delivers it, then the decisions, and the tasks and the ledger last.
- The result record of `gates.json` gains a list `approved`, which holds the kinds that the owner approved while the gate still waits for the rest.

Out of scope:

- How messages and reports of a run are written in general. The run Improve reporting rewrites that, and this change is refined against it before it is built.
- A comment on the overview or on a chapter text alone. Plannotator returns a comment on the whole review as a global comment, and that road stays as it is.
- A new key in `i2c.yaml`. The docs review takes its files from the plan's Docs section and from the docs commits of the build.

## User stories

- As the owner, I want the code of a change before its tests and docs, so that I see what matters first and can stop early.
- As the owner, I want the tests in a review of their own, one chapter per part, so that I can read what each part proves.
- As the owner, I want each map to say in words what its colours mean, so that I read the picture without guessing.
- As the owner, I want each review message to say whether it is the Code, the Tests or the Docs review, so that I know what I approve.
- As the owner, I want the plan gate to show the proposal first and the specs by concern, so that I read the plan in the order I decide it.

## Capabilities

### New Capabilities

- `guided-review-form`: the form of every guided review that the flow sends, the cut of a built change into its review patches, and the check of a guide before it is sent.

### Modified Capabilities

- `ship-phase`: the final review is up to three guided reviews with one verdict each, the gate passes when each review sent is approved, and later reviews are cut the same way.
- `idea-phase`: the plan gate's guided review follows the form, with its chapters in a fixed order.

## Impact

- New: `skills/owner-gate/REVIEW.md` (the brief of the writer), `maintainer/test_ship_review.py` and `maintainer/test_ship_guide_check.py`.
- Changed: `skills/slice-build/ship.py` (the commands `review` and `guide-check`), `skills/owner-gate/SKILL.md`, `skills/ship/SKILL.md`, `skills/inbox/SKILL.md`, `docs/reference/ship.md` and `docs/reference/idea.md`.
- No key of `i2c.yaml` and no file that setup writes changes, so the version of the config stays as it is.
- The change parks after its plan gate until the run Improve reporting is implemented, and a fresh Idea pass refines it then.

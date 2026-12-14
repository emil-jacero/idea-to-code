# Phase 4: Ship

The last phase takes a verified change to main. Ship archives the change first, then pushes the
branch, then marks the draft pull request ready for review. Ship opens no pull request: the draft
was opened after the plan gate ([Stage 8: Checks and gate of idea](idea.md#stage-8-checks-and-gate)).
No step command starts Ship: after a passed verify and its result gate
([Stage 6: Result gate and hand-off](verify.md#stage-6-result-gate-and-hand-off)), the session
ships, by itself at `run` ([`AUTONOMY.md`](../../skills/grilling/AUTONOMY.md)), and the `pr` skill
([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)) writes the body. A verified
change goes in. The change squash-merged to main comes out, with its requirements folded into the
main specs and its change folder archived. A run at `run` ends when the draft is marked ready.

Both act: the agent archives, pushes and marks ready; the merge rule says who merges.

> [!IMPORTANT]
> **Stops for the owner when:**
> - the pull request is breaking ([Stage 3: Merge](#stage-3-merge));
> - the merge rule makes the merge wait for the owner;
> - a review finding on the pull request is still open.

The stages follow; the overview lists all phases
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Archive](#stage-1-archive)
2. [Stage 2: Pull request](#stage-2-pull-request)
3. [Stage 3: Merge](#stage-3-merge)

![Ship stages](../../diagrams/ship-stages.svg)

## Stage 1: Archive

| | |
| --- | --- |
| Runs | Always |
| Goes in | The verified change folder on the working branch. |
| Who acts | The agent, with OpenSpec's archive skill. |
| Checks | No script check. |
| Comes out | The change folder in the archive, its delta specs folded into the repo's main specs, in an archive commit on the change's own branch. |
| Stops for the owner | None. |

1. OpenSpec's `openspec-archive-change` skill moves the change folder into the archive and folds
   its delta specs into the repo's main specs.
2. The archive commit rides the change's own pull request, and comes before the push.
3. If the repo has no specs: the archive only moves the change folder
   ([A repo without specs](optional-parts.md#a-repo-without-specs)).

## Stage 2: Pull request

| | |
| --- | --- |
| Runs | Always |
| Goes in | A passed verify, the archive commit, the working branch and its draft pull request. |
| Who acts | The agent. |
| Checks | `pr` checks the word cap, no bare `@`, the breaking footer on a `!` title, and that the body of a run's pull request starts with the box of `ledger.py block` with nothing above it. |
| Comes out | The pushed working branch, the draft marked ready for review, and its link in the owner's hands. |
| Stops for the owner | None; a push of anything not built through the flow needs the owner's ask. |

1. Nothing but the plan commits is pushed while verify has not passed and its result gate has no
   outcome. So a finding still open after the pass that follows the third fix round
   ([The rounds](verify.md#the-rounds)) blocks the push, and the draft stays a draft. For the
   plan gate of a part-built refine, see
   [Push and draft](../../skills/owner-gate/SKILL.md#push-and-draft) of the `idea-to-code:owner-gate`
   skill.
2. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), nothing built is
   pushed before the result gate ends.
3. After a passed verify and the archive, the agent pushes the working branch on its own with a
   lease push (`--force-with-lease`, never `--force` or `-f`, never to main). This holds only for a
   change built through the flow; any other push needs the owner's ask.
4. The agent updates the draft: `pr` updates the body for the built result under the project's
   text rules. The body of a run's pull request starts with a note box that `ledger.py block`
   prints, as at the draft: `> [!NOTE]` and a line `**Thread:** <thread name>`, or `**Run:** <run
   name>` when Plannotator is off. For a run that was cut into several changes the line also
   names the part, as `**Part:** 4 of 6, after #58`. Nothing stands above the box, and its words
   do not count against the word cap. With Plannotator on, the first message after the draft
   opens passes the pull request to the thread, so the thread lists it. The rest of the body says only what the diff and the title cannot, and links the archived
   change folder. The title uses the repo's commit-title form.
5. If the title has `!` (a *breaking pull request*): `pr` ends the body with a fenced
   *breaking-change footer* that states what broke and how consumers migrate
   ([`skills/pr/SKILL.md#squash-footer`](../../skills/pr/SKILL.md#squash-footer)).
6. Optional: With a tracking item
   ([While the changes run](optional-parts.md#while-the-changes-run)), the body has a
   `Part of <item URL>` line as its last line, before a squash footer. With an enhancement store
   ([From draft to delivered](optional-parts.md#from-draft-to-delivered)), the body names the entry
   line that the change delivers.
7. The agent marks the draft ready for review, and gives the owner the link to the pull request.
   Under the default merge rule, the owner merges.

> [!NOTE]
> `pr` states defaults such as its word cap. A key of `repo.rules.pull_request` in `i2c.yaml`, or a
> labeled point in `## Text rules`, replaces its own default, an added rule overrides an unlabeled
> default, and universal flow rules (such as no bare `@name`) always win.

## Stage 3: Merge

| | |
| --- | --- |
| Runs | Always |
| Goes in | The pull request marked ready for review. |
| Who acts | By the merge rule: by default the owner; the agent where `repo.rules.merge` allows it. |
| Checks | An agent merge checks green CI, a passed verify, closed reviews and the text rules. |
| Comes out | The change squash-merged to main. |
| Stops for the owner | A breaking pull request; a pull request that the merge rule makes wait for the owner; an open review finding. |

1. The project's *merge rule* (`repo.rules.merge` in `i2c.yaml`) says who merges. By default, the owner
   merges and the agent merges nothing.
2. If the merge rule allows an agent merge
   ([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)): the agent merges only a pull
   request it opened, after every required check is green, verify has passed, every review finding
   is closed, and the text rules hold. It uses a plain squash merge that respects branch
   protection.
3. If the pull request is breaking: by default, whoever merges it passes the breaking-change footer
   text (without the fence lines) as the squash commit message; `repo.rules.release` may name
   another way.
4. Optional: With release rules
   ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
   the merge rule may let the type in the title decide who merges.

Squash merging ensures that commits with failing tests never reach main.

> [!IMPORTANT]
> **Owner:** A breaking pull request waits for the owner's approval. Another pull request waits
> for the owner when the merge rule says so.

> [!NOTE]
> **Example:** At Ship, `openspec-archive-change` moves the change folder and folds the requirement
> into `openspec/specs/upload/spec.md`. The agent lease-pushes `refuse-empty-file-name`, updates the
> body of the draft `feat(upload): refuse an upload with an empty file name` to link the archive,
> marks it ready for review and hands the link to the owner, who squash-merges it under the default
> merge rule.

## After main

Releases follow the project's release process (`repo.rules.release` in `i2c.yaml`) for tags and
publishing. Where a release tool cuts releases, nobody tags or publishes by hand.

> [!NOTE]
> **Optional:** With release rules
> ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
> the release tool reads the merged titles, and opens a release pull request only for a commit
> whose type cuts a release.

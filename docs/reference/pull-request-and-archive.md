# Phase 5: Pull request and archive

The last phase takes a verified change to main. No step command starts it: after a passed verify
([Stage 6: Result gate and hand-off](verify.md#stage-6-result-gate-and-hand-off)), the agent
pushes and opens the pull request, and the `pr` skill
([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)) writes its body. A verified change goes in. The
change squash-merged to main comes out, with its requirements folded into the main specs and its
change folder archived.

Both act: the agent pushes and opens the pull request; the merge rule says who merges; who starts
the archive is open ([Stage 1: Archive](#stage-1-archive)). The stages below are not in time order: when the archive runs is open.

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

![Pull request and archive stages](../../diagrams/pull-request-and-archive-stages.svg)

## Stage 1: Archive

| | |
| --- | --- |
| Runs | Always |
| Goes in | The verified change folder on the working branch. |
| Who acts | Open: the profile names who starts OpenSpec's archive skill, and when. |
| Checks | No script check. |
| Comes out | The change folder in the archive, its delta specs folded into the repo's main specs, in an archive commit on the change's own branch. |
| Stops for the owner | None. |

1. OpenSpec's `openspec-archive-change` skill moves the change folder into the archive and folds
   its delta specs into the repo's main specs.
2. The archive commit rides the change's own pull request.
3. If the repo has no specs: the archive only moves the change folder
   ([A repo without specs](optional-parts.md#a-repo-without-specs)).

> [!NOTE]
> **Open:** Who starts the archive, and whether it runs before or after the pull request opens, is
> not decided. No step command starts it. Until this is decided, the profile names who starts
> OpenSpec's archive skill, and when.

## Stage 2: Pull request

| | |
| --- | --- |
| Runs | Always |
| Goes in | A passed verify and the working branch. |
| Who acts | The agent. |
| Checks | `pr` checks the word cap, no bare `@`, and the breaking footer on a `!` title. |
| Comes out | The pushed working branch, an open pull request, and its link in the owner's hands. |
| Stops for the owner | None; a push of anything not built through the flow needs the owner's ask. |

1. Nothing is pushed while verify has not passed. So a finding still open after the second verify
   ([The fix round](verify.md#the-fix-round)) blocks the push.
2. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), nothing is pushed
   before the result gate ends.
3. After a passed verify, the agent pushes the working branch on its own with a lease push
   (`--force-with-lease`, never `--force` or `-f`, never to main). This holds only for a change
   built through the flow; any other push needs the owner's ask.
4. The agent opens the pull request. Its title uses the repo's commit-title form.
5. `pr` writes a short body under the project's text rules. The body says only what the diff and
   the title cannot, and links the archived change folder.
6. If the title has `!` (a *breaking pull request*): `pr` ends the body with a fenced
   *breaking-change footer* that states what broke and how consumers migrate
   ([`skills/pr/SKILL.md#squash-footer`](../../skills/pr/SKILL.md#squash-footer)).
7. Optional: With tracker issues
   ([While the changes run](optional-parts.md#while-the-changes-run)), the body ends with a
   `Part of <issue URL>` line. With an enhancement store
   ([From draft to delivered](optional-parts.md#from-draft-to-delivered)), the body names the entry
   line that the change delivers.
8. The agent gives the owner the link to the pull request, and notes that the owner merges under
   the default merge rule.

> [!NOTE]
> `pr` states defaults such as its word cap. A key of `rules.pull_request` in `i2c.yaml`, or a
> labeled point in `## Text rules`, replaces its own default, an added rule overrides an unlabeled
> default, and universal flow rules (such as no bare `@name`) always win.

## Stage 3: Merge

| | |
| --- | --- |
| Runs | Always |
| Goes in | The open pull request. |
| Who acts | By the merge rule: by default the owner; the agent where `rules.merge` allows it. |
| Checks | An agent merge checks green CI, a passed verify, closed reviews and the text rules. |
| Comes out | The change squash-merged to main. |
| Stops for the owner | A breaking pull request; a pull request that the merge rule makes wait for the owner; an open review finding. |

1. The project's *merge rule* (`rules.merge` in `i2c.yaml`) says who merges. By default, the owner
   merges and the agent merges nothing.
2. If the merge rule allows an agent merge
   ([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)): the agent merges only a pull
   request it opened, after every required check is green, verify has passed, every review finding
   is closed, and the text rules hold. It uses a plain squash merge that respects branch
   protection.
3. If the pull request is breaking: by default, whoever merges it passes the breaking-change footer
   text (without the fence lines) as the squash commit message; `rules.release` may name
   another way.
4. Optional: With release rules
   ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
   the merge rule may let the type in the title decide who merges.

Squash merging ensures that commits with failing tests never reach main.

> [!IMPORTANT]
> **Owner:** A breaking pull request waits for the owner's approval. Another pull request waits
> for the owner when the merge rule says so.

> [!NOTE]
> **Example:** The profile runs archive before pushing: `openspec-archive-change` moves the change
> folder and folds the requirement into `openspec/specs/upload/spec.md`. The agent lease-pushes
> `refuse-empty-file-name`, opens `feat(upload): refuse an upload with an empty file name` linking
> the archive, and hands the link to the owner, who squash-merges it under the default merge rule.

## After main

Releases follow the project's release process (`rules.release` in `i2c.yaml`) for tags and
publishing. Where a release tool cuts releases, nobody tags or publishes by hand.

> [!NOTE]
> **Optional:** With release rules
> ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
> the release tool reads the merged titles, and opens a release pull request only for a commit
> whose type cuts a release.

# Phase 4: Ship

The last phase takes a verified change to main. The Ship command, `/idea-to-code:ship <change>`
([`skills/ship/SKILL.md`](../../skills/ship/SKILL.md)), starts it. After a passed verify, the
session names the command: at `step` the owner starts it in a fresh session, and at `run` the
session starts it itself, in the same session, with no word of the owner
([`AUTONOMY.md`](../../skills/grilling/AUTONOMY.md)). Ship runs in four stages, in this order:
final review, push and checks, archive, and ready and merge. The owner sees the result of verify at
the final review first ([Stage 1: Final review](#stage-1-final-review)); the branch is pushed, and
its checks on the host are read, before the change is archived; and the draft pull request is
marked ready only after the archive. Ship opens no pull request: the draft was opened after the plan
gate ([Stage 8: Checks and gate of idea](idea.md#stage-8-checks-and-gate)). The `pr` skill
([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)) writes the body.

Before its first stage, the command makes the three checks of the start of every step command: no old
place in the repo, an `i2c.yaml` at its root, and a check script that exits 0. It selects the change,
starts the run with the `event` `started` of the step `ship`, and names the autonomy of the run. Before
it appends its own `started`, it reads the last `event` of the step `ship` in the log (`context-print resume`) and the `result`
record of `gates.json`. When that event is `stopped` with a note that starts with `final review at `, the
commit after those words is the commit of the note. A final review waits only when the `result` record
holds no outcome, or holds another `commit` than the commit of the note (a missing file or record holds no
outcome). The session then keeps the commit of the note as the waiting commit
([Stage 1: Final review](#stage-1-final-review)). When the record holds an outcome and its `commit` is the
commit of the note, or holds an outcome and no `commit`, the owner has answered that review: no review
waits, and the session takes the item that reads the record.

A verified change goes in. The change squash-merged to main comes out, with its requirements folded
into the main specs and its change folder archived. A run at `run` ends when the draft is marked
ready.

Both act: the agent reviews, pushes, archives and marks ready; the owner reviews the result, and the
merge rule says who merges.

> [!IMPORTANT]
> **Stops for the owner when:**
> - the final review waits for the owner, also for a change that needed no fix round; every stop while it
>   waits keeps the note `final review at <commit>`;
> - a commit that the owner has not seen stands on the branch;
> - the cut of the reviews exits 2, or finds nothing to review for a first review;
> - the writer of a guided review fails the check of its guide twice;
> - a check of the host is still running after four waits;
> - the checks of the archive push are red, or the host reports a conflict after the archive, or they still
>   run after four waits: the change is archived, so verify cannot take it back;
> - the push did not arrive: `ship.py checks` exits 2 with `not pushed`, after the push of the branch or
>   after the push of the archive commit;
> - the head is not the archive commit ([Stage 4: Ready and merge](#stage-4-ready-and-merge));
> - the pull request is breaking ([Stage 4: Ready and merge](#stage-4-ready-and-merge));
> - the merge rule makes the merge wait for the owner;
> - a review finding on the pull request is still open.
>
> Every stop writes the `event` `stopped` to the log with a note: the line of the tool for each exit 2, the answer of the
> owner where a question on the checks was not answered with green, and a word for the road, such as
> `result_gate`, `requirement`, `merge`, `host_check`, `not pushed`, `archive link` or `archive checks red`.
> A stop after the archive commit also names two ways on, because the change folder is archived and a new
> start of Ship cannot take the change up: the owner tells the same session to go on, or marks the pull
> request ready by hand ([After the archive commit](#after-the-archive-commit)).
> The session passes each text that comes from a tool, from git, from the host or from the owner into a command
> (as in such a note, or the `--why` and `--cites` of a finding) in single quotes, with each `'` inside the
> text written as `'\''`, and never in double quotes, because inside double quotes a shell still runs
> backticks and `$(...)`.

The stages follow; the overview lists all phases
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Final review](#stage-1-final-review)
2. [Stage 2: Push and checks](#stage-2-push-and-checks)
3. [Stage 3: Archive](#stage-3-archive)
4. [Stage 4: Ready and merge](#stage-4-ready-and-merge)

![Ship stages](../../diagrams/ship-stages.svg)

Each stage starts with the call `context-send stage "<stage name>" --run <run folder>`, which
writes the `stage` record of the run: Final review, Push and checks, Archive and Ready and merge.
The call at Final review also sends a *stage opener* to the Inbox thread of the run, a diagram of
the four stages with the current one marked, before the session submits the reviews. The other
stages send no opener, and an opener stops nothing
([The command `context-send`](README.md#the-command-context-send), [The stage opener](README.md#the-stage-opener)).

A stage starts only when the stage before it is done. Before the archive, a finding of the final review,
a red check of the host or a conflict with the default branch sends the session back to verify, and the
stage Final review starts again after the next passed verdict. After the archive, a red check of the
archive push or a conflict that the host reports sends nothing back, because the change is archived:
Ship marks nothing ready, appends `stopped` and tells the owner, who goes on by one of the two ways of
[After the archive commit](#after-the-archive-commit).

## Stage 1: Final review

| | |
| --- | --- |
| Runs | Always |
| Goes in | A change that verify passed on the head of the working branch, and the explained file of the last pass. |
| Who acts | The session applies the result gate itself, with the `idea-to-code:owner-gate` skill; with Plannotator on, one fresh sub-agent writes each guided review and the session sends them; the owner reviews. |
| Checks | `ship.py verified`: a pass, no open finding and no code commit after it. `ship.py unseen`: what the owner has not seen since the approved commit, or since the head that a waiting review showed; a restarted Ship with a review that waits (the record of the gate holds no outcome, or the `commit` of an earlier review) asks that first, before it applies the gate. `ship.py guide-check`: the placement and part of the form of each guided review and of its message, before the send. |
| Comes out | `gates.json` with the outcome of the result gate, committed on the working branch. |
| Stops for the owner | A review waits for the owner, also after a restart of Ship with nothing unseen; `ship.py verified` or `ship.py unseen` exits 2 (the session shows the line, appends `stopped` with a note and stops); the cut of the reviews exits 2, or finds nothing to review for a first review; a writer whose guide fails the check twice; each comment of the owner sends the change on one of three roads. |

1. The session asks whether verify passed on the head, with `ship.py verified --change <name>`
   ([The ship tool](#the-ship-tool)). On exit 1 it shows the line of the tool, names
   `/idea-to-code:verify <name>`, appends the event `stopped` with a note that holds the line, and stops:
   no gate is applied and nothing is pushed. On exit 2 (the tool refuses, or git fails) it shows the line,
   appends `stopped` with a note that holds the line, and stops in the same way. When a final review
   waits, each stop of this item appends `stopped` with the note `final review at <waiting commit>` in
   place of the note that holds the line, so that the next start finds the review. When the line says
   that there is no change folder and the change is archived, the session also names the two ways on of
   [After the archive commit](#after-the-archive-commit).
2. The session shows the explained file of the last pass, `findings.py explain --change <name> --pass <n>`
   ([The explained file](verify.md#the-explained-file-of-a-pass)), to the owner word for word: it keeps the
   print as `<run folder>/explained/pass-<n>.md`, and with Plannotator on it attaches it, with the summary
   file `slices/S<n>.md` of each slice of the change beside it, to one message of `context-send say` in the
   thread of the run; with Plannotator off, it shows the file as text in its reply. The result gate starts
   only after that file is shown.
3. When a final review waits (the start of the command kept its commit), the session runs
   `ship.py unseen --base <Base> --since <waiting commit>` from the root of the repo, before any gate and whether
   `gates.json` holds an outcome or not: a review that waits has no answer yet, and its record holds no
   outcome or the `commit` of an earlier review, so each later item would send a second review. The commit is set for the
   start of the session only: once this session has sent a review, or the owner's answer to a review has
   reached it, no review of an earlier session waits, and this item does not apply again. In each answer the
   session skips item 4. On exit 0 nothing is unseen: the session sends no second review, appends `stopped`
   again with the note `final review at <waiting commit>`, so that the next start finds it, says that the review
   waits for the owner and ends its turn. On exit 1 a commit that the reviews did not show stands on the branch: the owner gets the reviews of the
   unseen commits, cut with `ship.py review --since <waiting commit>` ([Later reviews](#later-reviews)). Each new review
   takes the place of the waiting review of its kind and replaces its open to-do, so the thread holds one open to-do
   of the gate for each kind that waits ([Optional parts](optional-parts.md#owner-gates)). A waiting review of a kind
   with no new review stays open. When that cut exits 1 (nothing to review, as after a commit of `gates.json` alone),
   the stage goes on as on exit 0. On exit 2 the session shows the
   line of the tool, appends `stopped` with the note `final review at <waiting commit>`, so that the next start
   finds the review that waits, and stops, and shows no review and pushes nothing.
4. When no final review waits and `gates.json` already holds an outcome of the result gate, the session runs
   `ship.py unseen --base <Base> --change <name>`. On exit 0 nothing is unseen (or the record names no
   commit), and the stage goes on to Push and checks with no second review; when `gates.json` has a change
   that no commit holds yet (the owner approved in an earlier session that ended before item 8), the stage
   goes on to item 8 first. On exit 1 the owner gets the reviews of what is new only, cut with
   `ship.py review --since <start>`, where `<start>` is the head that the newest reviews before showed
   ([Later reviews](#later-reviews)), and nothing is pushed before the owner approves. On exit 2 the session shows the line of the tool, appends `stopped` with a note that holds the
   line, and stops, and shows no review and pushes nothing.
5. When the record holds no outcome and no final review waits, or item 3 or item 4 asks for reviews of the
   unseen commits, the session loads the `idea-to-code:owner-gate` skill and applies the result gate
   ([Owner gates](optional-parts.md#owner-gates)). With Plannotator on, that is up to three guided reviews
   ([The three reviews](#the-three-reviews)). The owner sees the review for every change while the gate is on:
   the criteria of the gate decide what the overview of the code review puts first, and never whether the owner
   looks. Nothing but the plan commits is pushed before the gate ends, and the draft
   pull request stays a draft.
6. While a review waits, the session appends `stopped` with a note `final review at <commit>`, with the full
   hash of the head that the newest reviews showed, before it ends its turn. A session that starts Ship again finds
   that note at its start and, while the record holds no outcome or the `commit` of an earlier review, takes
   item 3. When the owner has answered, the record holds the outcome and the commit of the note, and no review
   waits.
7. Each comment of the owner takes one of three roads
   ([Owner gates](optional-parts.md#owner-gates)), once every review that was sent has its verdict, so that one
   fix round serves them all. The session makes no change to code, a test or a doc by itself:
   - a change to code, a test or a doc is a finding of the check `result_gate`: the session appends `stopped`
     with a note that holds `result_gate`, the fix round runs, then the next pass of verify, and after a
     passed verdict this stage starts again at item 1, with the reviews of the new commits
     ([Later reviews](#later-reviews));
   - a new or a changed requirement is a refine of the built change with `/idea-to-code:idea <name>`, after
     the session appends `stopped` with a note that holds `requirement`; while the plan gate is on, its plan
     gate shows the changed plan at every value of the autonomy, also when none of its criteria holds (at
     `step` its record holds the outcome `reviewed` and the source `owner`, never `passed`), and the build,
     verify and Ship follow it;
   - a requirement that the owner puts off with the word "later" goes to a card on the Board, or to a line
     in the last report of Ship, and the change ships without it.
8. The session commits `gates.json` with the `commit` skill after each write of the result record, also
   while the gate waits, so that a new session reads what the owner answered. Such a commit holds only
   `gates.json`, and neither `ship.py unseen --change` nor `ship.py review` shows it, so it needs no review.
   The stage goes on once the gate has its outcome.

> [!IMPORTANT]
> **Owner:** The final review waits for the owner, who gives each review its own verdict. An approval covers
> the commit that the reviews showed and no more.

### The three reviews

With Plannotator on and an Inbox tool in the session, the final review is up to three guided reviews, each
with its own patch and its own verdict, sent in this order:

- **Code:** the code and skill text of each slice in the order of the build, then each other part that is no
  fix round (the docs pass, a change made by hand in a merge), then what verify changed, then the plan since
  the gate, then the records of the change folder.
- **Tests:** one chapter for each part of the build that added or changed tests, with the scenarios that its
  tests prove.
- **Docs:** the docs pass, then each other part that holds a document, each fix round on its own.

`ship.py review` cuts the patches ([The ship tool](#the-ship-tool)), into the folder `review/<head>` of the run
folder. In a repo with no `repo.commands.test_files`, the session gives the test-file patterns of the repo's
language and test runner with `--test-files`, at every cut. A review whose patch holds no file is not sent, and
the gate does not wait for it. One fresh
sub-agent writes the guide and the message of each review, all at once, and sends nothing: the session sends
them, the first to the thread of the run and each next one as a reply to the one before. Before the docs
review it sends one message that attaches and links each document that this review shows. What the gate has
to state first (the criteria that held, and why) goes in one message before the first review.

A cut that ends with exit 2, and a cut of a first review that ends with nothing to review, stops Ship, with
nothing pushed. A writer whose guide does not pass the check is replaced once, and when the second fails too,
Ship stops with no review sent and nothing pushed. While an earlier review waits, each of these stops keeps
the note of that review in place of the line or the faults, `final review at <commit>` with the head that the
review showed, so that the next start finds it.

The gate passes when the newest review of every kind that was sent is approved. The result record lists the
approved kinds in `approved` ([Owner gates](optional-parts.md#owner-gates)).

With Plannotator off, the session shows one summary in the chat in place of the reviews, in this order: where
the risk is, what differs from the plan, what is open, then the parts of the change.

### The form of a guided review

Every guided review of the flow, at both gates ([Stage 8: Checks and gate of idea](idea.md#stage-8-checks-and-gate)),
follows one form. [`REVIEW.md`](../../skills/owner-gate/REVIEW.md) of the `idea-to-code:owner-gate` skill is
its one home, with the brief of the writer. In short:

- The title is `<Thread>: <Title>` and the intent is one short line. A review of a built change ends its title
  with `, code`, `, tests` or `, documentation`.
- A text holds no table, no numbered list and no fenced block, a Mermaid block included, because Plannotator
  does not draw them there. A diagram goes in the diagram of a chapter.
- A chapter is called by its name, never by a number. A guide holds ten chapters at most, and each file of the
  patch stands in exactly one.
- The overview of a code review holds four sections in 200 to 400 words: where the risk is, what differs from
  the plan, what is open, and the chapters.
- Every chapter of the code and test reviews that holds a part of the build draws the same map of the code.
  The code review marks a box `NEW`, `CHANGED` or `CRITICAL`, and the test review marks it `PROVEN` or
  `NO TEST`. Each marked box carries its mark in words, each map has a Legend box, and the chapter text ends
  with a list that explains the map.
- The first line of the message beside a review names its kind in bold: `Code review`, `Tests review` or
  `Docs review` at the result gate, and words that hold `plan` at the plan gate. The message holds one to-do,
  whose first line names that review, or the plan, and the change.

Before the send, `ship.py guide-check` checks the placement and part of this form. The writer checks the other rules
of the form, and that each text is true
([The check](../../skills/owner-gate/REVIEW.md#the-check) in `REVIEW.md`).

### Later reviews

A review after feedback, and a review of commits made after an approval, are cut into the same three reviews
with `ship.py review --since <start>`, where `<start>` is the head that the newest reviews showed, and each
new review carries a new to-do. An overview that holds a change made for a comment opens with
`## Your comments`. When the owner asks for the whole diff, the cut takes no `--since`.

A kind that was approved keeps its approval when the new cut holds no patch of it, so the owner approves
nothing twice. It also keeps it when its code patch holds only the records of the change folder and another
review is sent; the message before the reviews then names each of these files and what changed in it. A kind
that still owes a verdict and gets no new review is put to the owner as one question: does its last review now
stand approved?

## Stage 2: Push and checks

| | |
| --- | --- |
| Runs | Always |
| Goes in | The change with an approved final review, the working branch and its draft pull request. |
| Who acts | The agent. |
| Checks | `ship.py merge`: the branch merges with the default branch. `pr` counts the prose words of the body with a command, searches it for a bare `@`, and checks the breaking footer on a `!` title and that the body of a run's pull request starts with the box of `context-print block` with nothing above it. The push check of the owner gate. `ship.py checks`: the checks of the host. |
| Comes out | The pushed working branch, whose pull request has green checks or none, or a finding and a way back to verify. |
| Stops for the owner | Checks that still run after four waits; a push that did not arrive (`ship.py checks` exits 2 with `not pushed`: the session appends `stopped` and stops); a host that the tool cannot ask and an owner who does not say the checks are green. |

The roads of an answer of `ship.py merge` and of `ship.py checks` other than `merge: clean`, `checks: green` and `checks: none` are in [`FAILURES.md`](../../skills/ship/FAILURES.md) of the ship command; the items below name them.

1. The session tests the merge with the default branch before any push, with `ship.py merge --base <Base>`.
   The tool writes nothing to the working tree, the index or a branch. On `merge: clean` the stage goes on,
   also when the branch is only behind the default branch, and the session merges nothing. On
   `merge: conflict` nothing is pushed: the session writes one finding of the check `merge` with
   `findings.py add` (with a plain explanation, `--plain`), appends `stopped` with a note that holds `merge`, runs the merge round and the next
   pass of verify ([The rounds](verify.md#the-rounds)), and the stage Final review starts again at item 1, so
   the final review comes before the next push. On exit 2 the session shows the line of the tool, appends
   `stopped` with a note that holds the line, and stops.
2. The agent writes the title and the body of the pull request, before the push, and updates the
   pull request with them (`gh pr edit`). The body comes from the built diff, the build report and the verify
   report, and says only what the diff and the title cannot. It links the OpenSpec change instead of restating it; the
   stage Archive points that link to the archived folder after the archive commit. The title uses the repo's commit-title form.
   The body of a run's pull request starts with a note box that `context-print block` prints, with `--after-pr` for a part of a run above 1, as at the draft:
   `> [!NOTE]` and a line `**Thread:** <thread name>`, or `**Run:** <run name>` when Plannotator is off. For a
   run that was cut into several changes the line also names the part of the run, as `**Part:** 4 of 6, after #58`.
   Nothing stands above the box, and its words are not counted. With Plannotator on, the first message after
   the draft opens passes the pull request to the thread, so the thread lists it.
3. If the title has `!` (a *breaking pull request*): `pr` ends the body with a fenced *breaking-change footer*
   that states what broke and how consumers migrate
   ([`skills/pr/SKILL.md#squash-footer`](../../skills/pr/SKILL.md#squash-footer)).
4. Optional: With a tracking item
   ([While the changes run](optional-parts.md#while-the-changes-run)), the body has a
   `Part of <item URL>` line as its last line, before a squash footer. With an enhancement store
   ([From draft to delivered](optional-parts.md#from-draft-to-delivered)), the body names the entry line that
   the change delivers.
5. The agent runs the push check of the `idea-to-code:owner-gate` skill, then pushes the working branch on
   its own with a lease push (`--force-with-lease`, never `--force` or `-f`, never to main). This holds only for
   a change built through the flow; any other push needs the owner's ask. Nothing but the plan commits is
   pushed while the result gate has no outcome, so a finding still open after the pass that follows the third
   fix round ([The rounds](verify.md#the-rounds)) blocks the push, and the draft stays a draft. For the plan
   gate of a part-built refine, see
   [Push and draft](../../skills/owner-gate/PLAN-GATE.md#push-and-draft) in `PLAN-GATE.md` of the `idea-to-code:owner-gate` skill.
6. The agent asks the host for the checks of the pushed branch, with `ship.py checks`, which waits for them
   itself. While it exits 3 (a check has not finished), the session runs it again, up to four times in all.
   What follows each answer:
   - all checks passed, or the host reports none (`checks: green`, `checks: none`): the stage is done, and on
     `none` the session says that the host reported no check;
   - a check failed (`checks: red`): the session writes one finding of the check `host_check` for each failed
     check, with a plain explanation and no place, archives nothing, appends `stopped` with a note that holds `host_check`, and runs the
     fix round, which is a round of its own, and the next pass of verify; the stage Final review starts again
     at item 1;
   - the host says that the pull request does not merge (`checks: conflict`): the session treats it as a
     `merge: conflict` of item 1, with one finding of the check `merge` and a note that holds `merge`;
   - the checks still run after four waits: the session appends `stopped` with a note that holds the names of
     the checks that still run, tells the owner which checks still run, archives nothing and stops;
   - the tool exits 2 and its line says `not pushed` (the host still shows another head for the pull request
     than the local branch after the wait of the tool, so the push did not arrive): the session shows the line,
     appends `stopped` with a note that holds `not pushed`, asks no question on the checks and stops;
   - the tool exits 2 with any other line (no `gh` program, a repo on another host than GitHub, or `gh` fails): the
     tool cannot ask the host. The session shows the line and asks the owner whether the checks are green. On
     green the stage is done; on any other answer the session appends `stopped` with a note that holds the
     answer, and stops.

> [!IMPORTANT]
> **Owner:** Checks that still run after four waits go to the owner, and so does a host that the tool cannot
> ask. A push that did not arrive (`not pushed`) stops Ship.

> [!NOTE]
> `pr` states defaults such as its word number. The session counts the prose words of every body with a
> command, never by reading, and names the printed number in its report at every count. The word number is an
> indicator, no hard rule: when the count is over it, the session says so in its report and goes on. A key of
> `repo.rules.pull_request` in `i2c.yaml`, or a labeled point in `## Text rules`, replaces its own default, an
> added rule overrides an unlabeled default, and universal flow rules (such as no bare `@name`) always win.

## Stage 3: Archive

| | |
| --- | --- |
| Runs | Always |
| Goes in | A pushed branch whose checks are green or absent, or that the owner said are green. |
| Who acts | The agent, with OpenSpec's archive skill. |
| Checks | `ship.py merge`, once more. `ship.py unseen`, once more. `ship.py checks` for the push of the archive commit. |
| Comes out | The change folder in the archive, its delta specs folded into the repo's main specs, in one archive commit on the change's own branch, pushed. The body of the pull request links the archived folder. The checks of the push are green or none. |
| Stops for the owner | A commit that the owner has not seen; a push of the archive commit that did not arrive (`not pushed`); no archived folder to link, or a failed edit of the body; red checks of the archive push, a conflict that the host reports after the archive, or checks of that push that still run after four waits, which verify cannot take back. |

The roads of an answer of `ship.py merge` and of `ship.py checks` other than `merge: clean`, `checks: green` and `checks: none`, and the paragraph After the archive commit, are in [`FAILURES.md`](../../skills/ship/FAILURES.md) of the ship command. The roads of `ship.py unseen` and of a failed edit of the body link stay in [`SKILL.md`](../../skills/ship/SKILL.md) of the ship command.

1. The session tests the merge again with `ship.py merge --base <Base>`. On `merge: conflict` it archives
   nothing and takes the road of the stage Push and checks for a conflict, which ends at item 1 of the stage
   Final review. On exit 2 it shows the line of the tool, appends `stopped` with a note that holds the line,
   and stops.
2. The session asks again whether anything is unseen, with `ship.py unseen --base <Base> --change <name>`. On
   exit 1 it archives nothing: a commit that the owner has not seen stands on the branch, and the session goes
   back to the stage Final review at item 1, which asks whether verify passed on the head. A commit of code
   stops Ship there and names verify; when the new commits change only files of the change folder, the stage
   goes on to item 4, which shows the owner the reviews of those commits only. It appends no event here: item 1
   appends its own on exit 1, and item 6 appends `stopped` while the review waits. On exit 2 it shows the
   line of the tool, archives nothing, appends `stopped` with a note that holds the line, and stops.
3. OpenSpec's `openspec-archive-change` skill moves the change folder into the archive and folds its delta
   specs into the repo's main specs. The session makes one archive commit with the `commit` skill, which holds
   the archive and nothing else, and keeps its hash. After the archive `ship.py verified` and `ship.py unseen
   --change` find no change folder and answer with exit 2.
4. Optional: If the repo has no specs, the archive only moves the change folder
   ([A repo without specs](optional-parts.md#a-repo-without-specs)).
5. The agent pushes the archive commit with a lease push. It makes no push check of the owner gate for this push:
   the two tests of items 1 and 2 are its check, and the tool cannot read the archived folder. The skills of
   `pr` and of the owner gate name this push as the one exception to the push check of every other push.
6. The agent points the link of the pull request body to the archived folder, before the wait for the checks, so
   that a draft that Ship marks ready links no folder that the branch no longer holds. It finds the folder with
   `ls -d openspec/changes/archive/????-??-??-<name>` (when the listing prints two paths, the change name was
   archived twice, and the agent takes the folder that the archive commit made), reads the body with
   `gh pr view`, writes it to a file outside the repo with that path in place of the link to
   `openspec/changes/<name>/`, keeps the box first and every other line as it is, and runs `gh pr edit --body-file`.
   When the listing prints no path, or `gh pr edit` fails, the session appends `stopped` with a note that holds
   `archive link`, tells the owner, marks nothing ready and stops. The stop names the two ways on of
   [After the archive commit](#after-the-archive-commit).
7. The agent asks the host for the checks of that push, with `ship.py checks`, as in the stage Push and
   checks. The change is archived, so no answer writes a finding or starts a round. On `checks: red` or
   `checks: conflict` the session marks nothing ready, appends `stopped` with a note that holds
   `archive checks red`, and tells the owner, who decides what the failed check means. Checks that still run
   after four waits go to the owner in the same way, with a note that holds the names of the checks that still
   run. On exit 2 with a line that says `not pushed` (the host still shows another head than the archive commit), the session appends
   `stopped` with a note that holds `not pushed`, marks nothing ready and stops; on any other line of exit 2 it
   shows the line and asks the owner whether the checks are green, as in the stage Push and checks; on any
   answer but green it appends `stopped` with a note that holds the answer, and stops. Each of these stops
   tells the owner the two ways on of [After the archive commit](#after-the-archive-commit).

> [!IMPORTANT]
> **Owner:** A red check of the archive push, a conflict that the host reports after the archive, and checks of
> that push that still run after four waits go to the owner, because the change is archived and verify cannot
> take them back. So does an archived folder that the agent cannot find, or a body that it cannot edit.

### After the archive commit

The change folder is archived, so a new start of Ship cannot take the change up. Each stop after the archive
commit tells the owner so, in a message, and names the two ways on:

1. the owner tells the same session to go on: the session appends the event `started` of the step `ship`, as
   [`RUN.md`](../../skills/grilling/RUN.md) says, and takes up the item of the stop again;
2. the owner marks the pull request ready by hand, with `gh pr ready`.

The stops after the archive commit are the link of the body (item 6 of this stage), each stop of the wait for
the checks of the archive push (item 7), and the moved head (item 1 of
[Stage 4: Ready and merge](#stage-4-ready-and-merge)). A stop before the archive commit is different: a new
start of Ship goes on from the wait.

## Stage 4: Ready and merge

| | |
| --- | --- |
| Runs | Always |
| Goes in | The archive commit, pushed, with green checks or none, and the draft pull request. |
| Who acts | By the merge rule: by default the owner; the agent where `repo.rules.merge` allows it. |
| Checks | The head of the branch is the archive commit. An agent merge checks green CI, a passed verify, closed reviews, nothing unseen since the approved commit and the text rules. |
| Comes out | The draft marked ready for review, its link in the owner's hands, and the change squash-merged to main. |
| Stops for the owner | A head that is not the archive commit; a breaking pull request; a pull request that the merge rule makes wait for the owner; an open review finding. |

1. The session checks the head. When it is the archive commit, the stage goes on. When it is another commit,
   nothing is marked ready: the session shows the owner each commit after the archive commit, appends `stopped`
   with a note that names the first of them, and stops. The stop tells the owner the two ways on of
   [After the archive commit](#after-the-archive-commit).
2. The agent marks the draft ready for review with `gh pr ready`, the last act before the merge. Under the
   default merge rule, it gives the owner the link to the pull request, and the owner merges.
3. The project's *merge rule* (`repo.rules.merge` in `i2c.yaml`) says who merges. By default, the owner merges
   and the agent merges nothing, at every value of the autonomy.
4. If the merge rule allows an agent merge
   ([`skills/pr/SKILL.md`](../../skills/pr/SKILL.md)): the agent merges only a pull request it opened, whose head
   is the archive commit that Ship made, with nothing unseen since the approved commit of the final review, after
   every required check is green, verify has passed, every review finding is closed, and the text rules hold. It
   uses a plain squash merge that respects branch protection.
5. If the pull request is breaking: by default, whoever merges it passes the breaking-change footer text (without
   the fence lines) as the squash commit message; `repo.rules.release` may name another way.
6. Optional: With release rules
   ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
   the merge rule may let the type in the title decide who merges.
7. The session appends the `event` `ended` of the step `ship`, and reports with the link of the pull request.

Squash merging ensures that commits with failing tests never reach main.

> [!IMPORTANT]
> **Owner:** A breaking pull request waits for the owner's approval. Another pull request waits
> for the owner when the merge rule says so.

> [!NOTE]
> **Example:** At Ship, the owner approves the final review of `refuse-empty-file-name` at commit `9f2c1d7`.
> `ship.py merge` says `merge: clean, behind 2`; the agent updates the body of the draft
> `feat(upload): refuse an upload with an empty file name` and lease-pushes the branch; `ship.py checks` says
> `checks: green`. `openspec-archive-change` moves the change folder and folds the requirement into
> `openspec/specs/upload/spec.md`, one archive commit is pushed, the body of the draft now links the archived folder,
> and the checks of the push are green. The agent marks the
> draft ready for review and hands the link to the owner, who squash-merges it under the default merge rule.

## The ship tool

The *ship tool*
([`skills/slice-build/ship.py`](../../skills/slice-build/ship.py)) answers the questions of Ship that rest on
git, on the host and on the files of a guided review. It changes no file of the repo, nothing of the index and
no branch. Its only writes are the fetch of `merge`, the files of `review` in the folder `--out`, outside the
repo, and the git objects that its commands add: `unseen` and `merge` store the trial merge that git makes, and
`review` stores those of a merge that no commit holds, and a file and a tree where a part changed a file again
after another part, or a merge of the default branch, had changed it. The change folder is
`openspec/changes/<name>/`, and the tool reads it from the root of the repo, so it runs from any folder of the
repo. It has six commands:

| Command | What it says | Exit codes |
| --- | --- | --- |
| `verified --change <name>` | Whether verify passed on what the working branch holds. | 0 and `verified: pass <n>`: the change holds a pass, no record of the kind `finding` is open, and no commit after the last pass changes a file outside the change folder. 1 and one line that starts with `not verified:`: no pass, open findings (named by their ids), or such a commit (named with the file). |
| `unseen --base <branch> (--change <name> \| --since <commit>) [--patch]` | What the owner has not seen since a commit. With `--change` the commit is the `commit` of the result record in `gates.json`, and that file is left out. What the default branch brought in a merge is never unseen. | 0 and no output: nothing is unseen (also for a record with an outcome and no commit, with one line on standard error that says so). 1 and the path of each file that holds something unseen, or with `--patch` the patch in the form of `git diff`. |
| `checks [--pr <number>] [--wait <seconds>] [--every <seconds>] [--settle <seconds>]` | What the checks of the host say for the head of the pull request. It asks through `gh`, prints one line for each check (`<bucket>  <name>  <link>`, with the bucket `pass`, `fail`, `pending`, `skipping` or `cancel`) and a last line. | 0 and `checks: green` (every check passed or was skipped) or `checks: none` (the host listed no check for the whole settle time, which counts from the first ask at which the host shows the head of the local branch). A wait that is over before the settle time, with no check listed, gives `checks: running` and exit 3. 1 and `checks: red` (a check failed; the tool leaves at the first failure) or `checks: conflict` (the pull request does not merge). 3 and `checks: running` (a check has not finished after the wait; a cancelled check counts as running). |
| `merge --base <branch>` | Whether the working branch merges with the default branch. It asks the remote `origin` first and fetches the branch from it, and tests the merge against what it fetched; where there is no remote `origin`, or the remote does not hold the branch and the repo does, it tests against the branch of the repo. It writes nothing to the working tree, the index or a branch. | 0 and `merge: clean, behind <n>`, with the count of the commits of the default branch that the head does not hold. 1 and `merge: conflict`, then the path of each conflicted file. |
| `review --base <branch> --change <name> --out <folder> [--since <commit>] [--test-files <pattern>]...` | Cuts a built change into its review patches, `code.patch`, `tests.patch` and `docs.patch`, each only when it holds a file, and `parts.json`, the parts of the build in their order (each slice `S<n>`, `docs-pass`, `fix-<n>`, `merge-<n>`). Each file of a part stands under its part as a path prefix. A test file goes to the test patch: it matches `repo.commands.test_files`, or, in a repo whose `i2c.yaml` states no such key, a pattern of `--test-files`, given once for each. A file that the Docs section of `design.md` names, or that only docs commits changed, goes to the docs patch; every other file goes to the code patch, with the change folder but not its `gates.json`. What a merge of the default branch brought stands in none, and what was changed by hand in a merge is a part of its own. With `--since` only what changed after that commit is cut. | 0 and one line `review: <kind> <n> files` for each patch. 1: nothing to review, and no file written. |
| `guide-check --patch <file> --guide <file> --body <file> --kind code\|tests\|docs\|plan --thread <name> [--later]` | Whether a guide places each file of the patch once, with each note inside one hunk, and whether it and the message beside it keep the part of the [form of a guided review](#the-form-of-a-guided-review) that the command reads. `--later`, for a review of what changed since an earlier one, excuses a code overview under 200 words and a missing heading. It needs no repo. | 0 and no output: no fault. 1 and one line `guide: <fault>` for each fault. |

Whether the host lists a check comes from the count of the checks that `gh pr view` gives, never from a message of
`gh`. The wait counts from the start of the call and stays a hard bound. While the host shows another head for the
pull request than the head of the local branch, the tool keeps asking within the wait.

Exit 2 is a refusal or a failure of git or of `gh`, with one line on standard error that starts with `ship:` and
nothing on standard output. For `checks`, it is a head of the pull request that still differs from the head of the
local branch after the wait (the line says `not pushed`), a missing `gh`, or an error of `gh`, which is always exit 2
with one line. For `merge`, it is a remote that cannot be asked, or a fetch that
fails: the tool then gives no answer from what the repo held before the call, and a branch that neither the repo
nor its remote holds is refused. The tool also refuses a change name that is no plain name, a value of `--base` or
`--since` that starts with a dash, a value of `--pr` that is no whole number, for `checks` a value of `--every`
under one second and a value of `--wait`, `--every` or `--settle` that is no whole number of seconds, and a call of `unseen` with no
outcome of the result gate or with neither `--change` nor `--since`. For `review`, it is also a change with no
folder, a branch with no commit of the slice S1, a `--since` that is no ancestor of the head, an `--out` inside
the repo, `--test-files` where `i2c.yaml` states `repo.commands.test_files`, and neither of the two. For `guide-check`, it is a file that cannot be
read and a guide that is no JSON.

## After main

Releases follow the project's release process (`repo.rules.release` in `i2c.yaml`) for tags and
publishing. Where a release tool cuts releases, nobody tags or publishes by hand.

> [!NOTE]
> **Optional:** With release rules
> ([Release rules tied to commit types](optional-parts.md#release-rules-tied-to-commit-types)),
> the release tool reads the merged titles, and opens a release pull request only for a commit
> whose type cuts a release.

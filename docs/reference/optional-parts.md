# Optional parts

Each part below says when a project needs it, where it joins the path, and how the flow reads
without it. Four smaller optional parts sit in Optional callouts at their stages: the side step
and the evidence folder ([The side step](idea.md#the-side-step); the library check of Program
design is side work too, and with side steps off it does not run: [The library
check](idea.md#the-library-check)), the glossary and decision
records ([Glossary and decision records](idea.md#glossary-and-decision-records)), user stories
([The change folder](idea.md#the-change-folder)), and check scripts
([Stage 3: Tests first](build.md#stage-3-tests-first)).

## An enhancement store

**When a project needs it.** When it designs major cross-repo features before any repo change.
Feature size decides, not merely touching several repos or breaking a public contract, so the
design record stays undiluted.

An *enhancement* is a major cross-repo feature designed in the *store* (an OpenSpec store repo) as
one *entry* (an OpenSpec change).

**Where it joins the path.** Questions 1 and 2 of [the track
question](idea.md#the-track-question); the entry line in the proposal ([The change
folder](idea.md#the-change-folder)) and in the pull request body ([Stage 2: Push and
checks](ship.md#stage-2-push-and-checks)); and the store corrections
([Corrections](#corrections)).

**Without it.** The track question drops its first two questions; proposals name no entry line;
tracking items use the project's repo list.

The key `repo.openspec_store` of `i2c.yaml` names the store and is the switch of this part: a
repo with the key has the part, and a repo without it has none.

A person registers the store on each machine (never an agent), and each repo
lists it under `references:` in `openspec/config.yaml` (checked on OpenSpec 2.1.1). If it is
unregistered, the agent reports it and goes on.

### An entry

One entry is one OpenSpec change in the store with an immutable id. A citation names the reason in
words beside the id, never an id alone or a decision number. Entries stay high level: themes in
design, cross-repo observable SHALL/MUST requirements with scenarios in delta specs, remaining
repos in tasks (order advice), and cited dated notes in evidence. Store proposals
leave out user stories by default.

> [!NOTE]
> The *proposer*, who proposes the entry, owns the proposal word for word. An agent
> drafts it only from what the proposer said, and changes it only on the proposer's instruction.

### From draft to delivered

An open entry is a *live entry*. Acceptance refuses an entry with blocking or answered open
questions. A delivering repo change names the *entry line* in its proposal and pull request body
(a non-delivering proposal says so in the same place); a later store pull request ticks the line,
and a delivered entry is archived. Store main specs hold delivered behaviour only, and change only
by delivery, seeds, store corrections or purpose fixes. Each project's profile defines its
commands for creating or updating entries.

> [!NOTE]
> **Open:** Whether the track question's test of what makes work an enhancement needs more than
> feature size is not decided, and nothing on the store's side verifies delivery of a live entry
> line. Until decided, the track question of the Idea phase stands and the profile says how delivery is
> checked.

### Corrections

A *store correction* brings delivered requirements in line with already-shipped behaviour. It
carries no new behaviour and cites only merged changes.

## A tracker issue for several repos

**When a project needs it.** For cross-repo work that is not a major feature (or all cross-repo
work when there is no store). Each repo runs an ordinary change, and one *tracking item* in an
issue-hosting repo ties them together, so that no repo is forgotten. A tracking item is one issue
on the git host that names the repos of one piece of work, in merge order.

**Where it joins the path.** The skill `idea-to-code:tracking`, which the user invokes to list the
open items and pick the next step of one ([The list and the pick](#the-list-and-the-pick)); the
run of the workspace that writes the item ([Writing the item](#writing-the-item)); question 3 of
[the track question](idea.md#the-track-question); `Part of` in the proposal and in the pull request
([Stage 2: Push and checks](ship.md#stage-2-push-and-checks)); the link, the tick and the close in the
last phase ([While the changes run](#while-the-changes-run), [Tick and close](#tick-and-close));
and any [store correction](#corrections).

**Without it.** Each repo change stands alone: no repo list, no `Part of` line, no cross-repo tracking.

![The track question, which the owner answers: its three questions in their order, the optional
part that adds each, the track that each yes leads to, and one change in one repo when all are
no.](../../diagrams/track-question.svg)

*Figure:* The track question with both parts: the questions in their order, and the track that
each yes leads to.

The key `repo.tracker` of `i2c.yaml` is the switch of this part in a repo: it holds the kind,
`issues`, and the place of the issues. A repo without the key has no tracking item. In a workspace
the key is `workspace.tracker`, with the same two keys: the workspace run writes its items into
that place. A repo below a workspace that names a tracker gets that place as the recommended answer
of its own setup question on `repo.tracker`.

### The form of an item

The body of an item has the form below. The ticks and the links are its whole state: the body holds
no state line.

```
<what the work is and why, in one to three sentences>

## Repos, in merge order

- [ ] <repo>: <what changes there>
- [ ] <repo>: <what changes there>

## Not affected

- <repo>: <why the work leaves it alone>
```

- The body opens with one to three sentences on what the work is and why.
- `## Repos, in merge order` has one line for each repo that changes, in merge order. A new item
  writes each line unticked.
- `## Not affected` has one line for each repo that the work leaves alone, with its reason.
- A public tracker never names a private repo; the text rules of pull requests apply.

The agent writes, joins and ticks an item with `gh`, by the rules in
[`skills/tracking/ITEM.md`](../../skills/tracking/ITEM.md). No script and no hook writes one, and an
item is an issue, never a file in a folder.

### The list and the pick

The user invokes `/idea-to-code:tracking`, or asks for the list of open items. No session lists the
items at the start of a session, and no hook and no first act of a worker names the skill. With no
tracker in `i2c.yaml`, the skill says that the folder names no tracker and lists nothing.

The skill lists the open issues of the place of the tracker whose body holds the section
`## Repos, in merge order`. Each item shows its title, its link and its count of ticked lines, such
as `2 of 5 repos merged`. A line whose pull request is merged and that is not ticked is shown as
merged, next to its item. In a repo the list holds only the items with a line of that repo.

The user picks one item. A merged line that is not ticked is offered for a tick first. Then the
skill takes the first line in merge order whose pull request is not merged. When the line names no
change, it starts `/idea-to-code:idea` in the repo of the line, with the line as the idea and its
`Part of` line; when the line names a change with an open draft pull request, it starts
`/idea-to-code:build <change>` in that repo.

### Writing the item

A run of the workspace ([Stage 1: Intake of idea](idea.md#stage-1-intake)) in a workspace with
`workspace.tracker` ends with one tracking item.

> [!IMPORTANT]
> **Owner:** The owner approves the list of repos in merge order. Without that approval, the run
> writes no item.

At the end of the grill, the run presents the list: every repo that changes, in merge order, and
every repo that the work leaves alone, with a reason. On approval, the run writes the item into the
place of the tracker, and each idea line of the run then ends with `Part of <item URL>`. With no
`workspace.tracker`, the run writes no item, and the idea lines go to the owner in the thread of the
run. A repo run never writes a new item: the track question of a repo asks whether the work is part
of an open item.

The run of the workspace makes one Board initiative for the item, named by its title, and the card
of a repo run whose idea names the item names that initiative
([`skills/inbox/SKILL.md`](../../skills/inbox/SKILL.md)).

### While the changes run

A change of a repo that is part of an open item joins it. Its proposal ends the Why section with
`Part of <item URL>` as its last line, and the body of its pull request ends with the same line
(before a squash footer), which closes nothing; a pull request without a change carries the line in
the body only. At the draft, the session reads the body of the item and adds the change name and the
link of the pull request to the line of its repo, so that the line ends
` · change <name> · <pull request link>`. The body that it writes back differs from the body that it
read in that one line.

### Tick and close

The tick and the close come from the owner, not from the session that merges. Tick a line only when
the owner asks for it or says yes to the agent's offer; a merge with no ask ticks nothing, and the
agent asks nothing on its own. The owner may tick a line and close the item by hand.

A line is ticked only when its pull request is `MERGED`. The session reads the body of the item
first and changes the one line. After the last line is ticked, it closes the item. If the work made
a store spec wrong, a [store correction](#corrections) follows as its own work, started after the
last code pull request merges, and it is no line of the item.

## Many repos in one workspace

**When a project needs it.** Several independent repos sit side by side in one workspace and share
the flow, while each repo still works in a lone clone
([What a repo needs before its first change](setup.md#what-a-repo-needs-before-its-first-change)).

**Where it joins the path.** Naming the target repo before the Idea phase
([Stage 1: Intake of idea](idea.md#stage-1-intake)), resolving the repo root in build
([Stage 2: Set-up](build.md#stage-2-set-up)), and optional root routing commands
([The kit](setup.md#the-kit)).

**Without it.** A one-repo project keeps only the repo's files and scripts plus the plugin, with no
workspace block and no root command.

The `i2c.yaml` in the folder that holds the main checkout of each repo may hold the `workspace`
block. That file is a workspace file: it holds `version`, `global` and `workspace`, and no `repo`.
The `workspace` block holds two optional keys. `workspace.openspec_store` is the id of the OpenSpec
store of the workspace, as text. `workspace.tracker` holds the kind, `issues`, and the place of the
issues of the workspace ([A tracker issue for several repos](#a-tracker-issue-for-several-repos)). An
empty block is valid, and a workspace that names no store and no tracker offers none. Each key of `global` that the workspace file
states wins over the same key of the repo file: a key that it leaves out leaves the value of the
repo file. For example, `global.plannotator` and `global.autonomy` of the workspace file win at an
owner gate and for the autonomy of a run, and `global.capture.proposals` of the workspace file sets
what the capture hooks do with a proposal in each repo below it. The `i2c.yaml` of each repo stays complete, so a lone
clone runs the same flow.

A workspace stores no code, no term and no decision. A decision that binds several repos goes to
the OpenSpec store of the workspace, to a tracking item, or nowhere when it needs no record. A
term that several repos use goes to the glossary of each repo that uses it. In a repo below a
workspace that names a store, a repo with no `repo.rules.decision_records.cross_repo_decisions` of
its own names that store, by its id, as the place of a cross-repo decision; the repo's own rule
wins, and the session writes nothing into the store or into the workspace.

Setup sets up a workspace ([Setting up a workspace](setup.md#setting-up-a-workspace)), and a step
command that starts in a workspace names the place of the work first
([The Idea phase in a workspace](idea.md#stage-1-intake), [Build and verify in a
workspace](build.md#stage-2-set-up)).

Nothing that the flow needs may live only at the workspace root, except the plan of work that spans
repos, which lives in the OpenSpec store that the workspace names. A project with many repos may
keep routing commands of its own: such a command picks the repo, and then starts the plugin's step
command there. Where only a person can start a step command, the routing command names it, and the
owner types it. No step command is locked, so a routing command may start the build command too
([Steering the build](setup.md#steering-the-build)). A routing command at the workspace root is a
*root command*. Everything else lives in the repo or is named there
([The kit in every repo](#the-kit-in-every-repo)). When the target repo is unclear, the agent asks one
question; work that spans repos becomes a run of the workspace, or goes to the OpenSpec store
([Sort an idea](../../skills/grilling/WORKSPACE.md)). The agent names the repo before it edits, and
commits from inside it.

### The kit in every repo

Each repo gets the [kit](setup.md#the-kit), its own `i2c.yaml`, and any text hook settings.
Skills and step commands arrive through the `idea-to-code` plugin: each person installs it, and in
Claude Code each repo names it in `.claude/settings.json` (in `agy`, the install is global and a
repo cannot name the plugin). The plugin carries the
[credit and licence duties](setup.md#credit-and-licence-duties). Each repo keeps its own
`i2c.yaml`; a project that wants the files of its repos alike keeps them alike with a task of its
own.

## Release rules tied to commit types

**When a project needs it.** A release tool versions from squash-merged pull request titles.

**Where it joins the path.** [Stage 4: Ready and merge](ship.md#stage-4-ready-and-merge) and
[After main](ship.md#after-main).

**Without it.** One merge rule covers every pull request, and commit types carry no release
meaning; the rules for a breaking pull request still hold.

The title type decides whether a pull request cuts a release (`feat` and `fix` do; `chore` and
`test` do not; `repo.rules.release.releases` in `i2c.yaml` holds the full list). With no
`repo.rules.release.releases` key, the type carries no release meaning: it follows the kind of the
edit. Where `repo.rules.merge` allows it, the agent merges a pull
request that cuts no release as [Stage 4: Ready and merge](ship.md#stage-4-ready-and-merge) says.

> [!IMPORTANT]
> **Owner:** A pull request whose title cuts a release waits for the owner's approval. The owner
> can override this rule (by default, either way for one pull request at a time).

## A repo without specs

**When a project needs it.** A repo whose OpenSpec schema has no specs artifact (for example a
docs, config or content repo): a *repo without specs*.

**Where it joins the path.** The write stage of the Idea phase, build, verify and Ship, detected
automatically (the full rules are in
[`skills/slice-build/NO-SPECS.md`](../../skills/slice-build/NO-SPECS.md)).

**Without it.** Every repo has a specs artifact and spec-first tests, or stays outside the flow.

A slice of text only takes the same path in any repo, also one that has a specs artifact: when
every row that its `Seam` line names says `Not proven by a test` in the seam map, that slice skips
the four parts below, has no tests commit and no `Tests-For` trailer, closes with one commit that
carries the trailer `Text-Only: S<n>` (the test lock at verify accepts it), and the other slices of
the change are built tests first. Its step `Build: S<n>` of Plannotator is `doing` while the
newest `stage` record names the slice, not from a tests commit.

Each slice skips four parts (the test writer, the red check, the tests commit and the test-lock
check) and runs the gate, the code writer and one closing commit:

- **Idea (write stage):** no delta specs; the Done when lines cover any user stories.
- **Build:** one fresh code writer builds from `Delivers` and `Done when` and reports how it
  verified each Done when line; the check command must pass; one commit closes the slice (it
  carries uncommitted change files, never `Tests-For`). By default, bugs in this change's code are
  fixed in that commit, and existing tests stay untouched.
- **Verify:** verify runs the check command as its test command (and asks the owner if none is
  configured), and skips the red check and the test lock; user-story checks read the Done when
  lines; the fix round skips the test-writer parts and writes the owner's spec or behaviour edits
  into `design.md` (routed to Fix).
- **Ship:** the archive only moves the change folder.

![The seven parts of a slice in a repo without specs: the gate, the code writer and one commit
run, and the other four parts are skipped.](../../diagrams/slice-without-specs.svg)

*Figure:* A slice without specs skips four of its seven parts.

`openspec update` restores the sync skill whenever archive or bulk-archive is enabled (OpenSpec
2.1.0); running it in a repo without specs changes nothing.

> [!IMPORTANT]
> **Owner:** By default, a disputed test, or a needed test change, goes straight to the owner,
> because there is no spec to rule by.

> [!NOTE]
> **Open:** A small change in a repo without specs has no Done when line, although this build
> relies on it. Until this is decided, the profile says how the project builds such a change.

## Switches for the topics of Program design

**When a project needs it.** A repo whose written rules already settle a topic of Program design,
or whose owner does not want to answer its points: for example a repo with a fixed layout and fixed
names, or one that leaves its error handling to the agent.

**Where it joins the path.** The stage Program design of the Idea phase
([Stage 5: Program design](idea.md#stage-5-program-design)). The keys `repo.program_design.interfaces`,
`repo.program_design.libraries`, `repo.program_design.errors` and
`repo.program_design.layout_and_names` of `i2c.yaml` each take `on` or `off`.

**Without it.** Each topic is `on`, as it is when its key is absent: the agent asks the owner each
point of a topic that has two real options and no written rule settles it.

A topic that is `off` is decided by the agent alone. It records each point of the topic as a choice
of its own and asks nothing, and the result of the topic still stands in the plan. A decision of the
five kinds of the owner (scope, a public contract, a breaking change, a security trade-off, a new
dependency) still goes to the owner, and a library that is new to the repo still comes to the owner
with its library sheet ([The four topics](idea.md#the-four-topics-of-program-design)).

## Owner gates

**When a project needs it.** The owner wants to review the plan before the build, when criteria show
that a look matters, and the verified result at the final review of Ship.

**Where it joins the path.** Idea (the *plan gate*,
[Stage 8: Checks and gate](idea.md#stage-8-checks-and-gate)), build
([Stage 2: Set-up](build.md#stage-2-set-up)), and Ship (the *result gate*, applied at the *final review*,
[Stage 1: Final review](ship.md#stage-1-final-review), and the push check of
[Stage 2: Push and checks](ship.md#stage-2-push-and-checks)). Verify applies no gate.
The one push that makes no push check is the archive commit of Ship: the merge test and `ship.py unseen --change`, which
Ship runs before the archive, stand in its place ([Stage 3: Archive](ship.md#stage-3-archive)).

**Without it.** No owner gate runs; the owner still decides at every stop on the path.

An *owner gate* is a soft check that `owner-gate`
([`skills/owner-gate/SKILL.md`](../../skills/owner-gate/SKILL.md)) applies and records. The
`repo.gates` keys of `i2c.yaml` turn each gate on or off (`repo.gates.plan`, `repo.gates.result`),
and `global.plannotator` switches Plannotator. The owner can override either gate for a single change.
The skill has one file for each gate. `SKILL.md` holds what every load needs: the criteria of the two
gates, the record, the build check and the push check. A session at the plan gate reads
[`PLAN-GATE.md`](../../skills/owner-gate/PLAN-GATE.md) (the autonomy, the steps of the gate, and the
push and the draft pull request that follow it), and a session at the result gate reads
[`RESULT-GATE.md`](../../skills/owner-gate/RESULT-GATE.md) (the steps of the gate, the roads of a
comment, the review after feedback and the commit of the record). A session or a sub-agent that writes or checks
a guided review reads [`REVIEW.md`](../../skills/owner-gate/REVIEW.md) (the form, the check and the brief of
the writer).

When a gate is on, the agent evaluates its criteria. At the plan gate at `step`, if none holds, the gate passes and
the work goes on; at `run`, a plan gate that is on shows the plan anyway, with the outcome `reviewed` and the
source `autonomy`. The plan gate of a refine that a requirement of the final review started is the exception at
`step`: while the plan gate is on, it shows the changed plan at every value of the autonomy, also when none of
its criteria holds, and at `step` its record holds the outcome `reviewed` and the source `owner`, never `passed`. At the result gate, the owner sees the review for every change while the gate is on: the criteria
decide what the overview of the code review puts first, and never whether the owner looks. When none holds, the outcome is
`reviewed` with the source `always`. The default criteria (the repo guide may add more):

| Owner gate | The owner looks when |
| --- | --- |
| The plan gate | the plan rests on an assumption; or the change touches a public contract or is breaking |
| The result gate | always, while the gate is on; the overview puts first: verify needed a fix round; or the final report names a disputed test, a bug or a stop; or a lead or an Owner finding is still in the report; or the build or verify replaced a decision of Product design or Architecture design |

The result gate also lists each open lead of the change with its entry in the debt log, and asks no question about
a lead; a lead that the owner names and asks to have fixed before the change ships becomes a finding of the check
`result_gate`. It reads `build-report.md` (and asks the owner if it is missing, unless another
criterion already triggers the review), and surfaces every recorded test-lock or past-commit answer. Its report to the owner also lists each replaced choice of Program design, with its old and its new decision, also when no criterion held. With Plannotator on, the owner reviews each gate in the Inbox and the agent waits: the plan gate as one guided
review, the result gate as up to three, one of the code, one of the tests and one of the docs, each with its own
verdict ([The three reviews](ship.md#the-three-reviews)). With it off, the agent shows a summary with one question
in the chat.

> [!IMPORTANT]
> **Owner:** The owner answers with: approve; approve with line comments; or send feedback (new guided
> reviews follow). At the result gate, the owner answers each review, and once every review that was sent has its verdict,
> each comment takes one of three roads. The agent changes no code, test or doc
> by itself: a change to code, a test or a doc is a finding of the check `result_gate`, which runs one more fix
> round and the next pass of verify ([The rounds](verify.md#the-rounds)), and the owner then gets the reviews of the new
> commits; a new or a changed requirement is a refine of the built change with the Idea command, whose plan gate shows the changed plan; a requirement that
> the owner puts off with the word "later" goes to a card on the Board, or to a line in the last report of Ship, and
> the change ships without it. The result gate passes when the newest review of each kind that was sent is approved, and a kind that a fix did not change keeps its approval ([Later reviews](ship.md#later-reviews)). An approval covers the commit that the reviews showed and no more. The agent never
> approves for the owner; while the owner is away, the work waits.

With Plannotator on, each guided review that asks a verdict carries one to-do in its note: the plan gate, the plan
gate of a refine and each review of the result gate. The to-do names the gate in a `Stopped:` line, so the thread
of the run stands under "Stopped on you" in the Inbox while the to-do is open, and the owner sees first what the
run waits for. The to-do is no second question: the agent closes it itself when the verdict arrives, so each review
still costs the owner one act. A Done, a Can't do it or a Skip on the to-do is no verdict, and the gate keeps
waiting: the agent says once in the thread that the verdict is still owed and sends no new to-do. That to-do is
closed then, so at the plan gate the thread no longer stands under "Stopped on you" and holds no open to-do of the
gate. At the result gate the to-do of each other review that waits stays open, and the thread stays under "Stopped
on you" until none is open. A review sent after feedback carries a new to-do, and a review that takes the place of a review that
still waits replaces the to-do of that review, so the thread holds one open to-do of the plan gate, and at the result gate one for each review that waits. At the result gate a new review replaces only the to-do of its own kind. A gate shown in the
chat has no to-do. The form of the to-do is in [`skills/inbox/SKILL.md`](../../skills/inbox/SKILL.md#a-gate-that-waits).

At `run`, the plan gate carries one question beside its review: build now, or park. An unanswered
question counts as build now, and when the verdict arrives with the question still open, the agent withdraws it, unless the owner ticked a choice on it and did not send it: Plannotator then keeps the question as the owner left it, and the agent sends no second message on it. A parked change waits on its pushed branch with its draft pull
request ([Stage 8: Checks and gate](idea.md#stage-8-checks-and-gate)).

The agent records each gate's outcome in `gates.json` inside the change folder (accepted by
OpenSpec validate and archive on OpenSpec 2.1.1, and archived with the change). Build reads it
before the first slice and does not start while an enabled plan gate lacks an outcome. The plan
record is committed before the plan push, and at the result gate the agent commits
`gates.json` alone after each write of the result record, also while the gate waits. With guided reviews, that
record holds the list `approved`: the kinds (`code`, `tests`, `docs`) whose newest review the owner approved. A
kind that gets a new review leaves the list, and the gate gets its outcome when every kind that was sent is on
it and no review waits. The result record also holds the field `commit`, the full hash of the head that
the newest reviews showed, and the outcome `reviewed` with the source `always` for a review that ran with no
criterion. The approval of one commit is what `ship.py unseen` reads: a commit of code after it is shown to the owner
in reviews of its own before the push, and a commit that holds only `gates.json`, or a merge of the default branch,
needs no review ([The ship tool](ship.md#the-ship-tool)). A record with no `commit` still counts as an outcome. The exact JSON fields and allowed values are in
[`skills/owner-gate/SKILL.md#the-record`](../../skills/owner-gate/SKILL.md#the-record).

## A chief of staff

**When a project needs it.** The owner wants work side by side in Claude Code.

**Where it joins the path.** `global.autonomy: chief` starts workers; in `agy`, `chief` acts as `run`. Sizes `small`, `medium`, `large`:
[`MODELS.md`](../../skills/grilling/MODELS.md).

**Without it.** One session works.

## Context capture

**When a project needs it.** The owner wants what they say and decide kept in the run's context
log without writing it down: wants, likes, corrections, choices and the answers they give in the
Inbox. The log and its commands are in [the context system
reference](../../skills/context/REFERENCE.md).

**Where it joins the path.** Four parts, each at its own moment:

- The *capture hooks* run in Claude Code only, by the plugin's hook config
  (`.claude-plugin/hooks.json`), beside the compaction hooks. The prompt hook runs when the owner
  sends a prompt; it copies the Inbox into the log, notes the files, pull requests and links that the
  prompt names, and adds one line to the session when it recorded something. The turn-end hook
  copies the Inbox again and looks up the state of the pull requests that were named. The
  compaction hook copies the Inbox before a compaction and tells the session, after it, to read the
  run again. The session-end hook copies the Inbox once more, within a second and a half. Each hook
  keeps a budget below its time limit, counted from its start, and starts no call past it, also when
  `gh` is slow; a pull request that it did not reach is looked up at the next turn end. A hook never
  blocks a prompt.
- The *proposer* runs in a second hook that does not make the session wait, on each owner prompt.
  It asks a model for the lasting wants, likes, corrections, choices and facts in the owner's message,
  and writes each as a *proposal*: a record that waits for the owner's word. It leaves out what
  answers a question that is open in the run. An Inbox reply counts as a message of the owner, by its
  own words only.
- The *transcript net* runs from skill text at the end of a phase. The model reads the stretch of the
  session since the phase began, with the work of its sub-agents, and lists the choices that the agent
  made and that no record or rule holds. It reads the stretch twice and keeps the union, and each
  choice becomes a proposal.
- The *phase-end batch* is one card for each proposal of the phase. The owner keeps it as it is,
  keeps it and makes it a rule, a check, a decision record or a glossary term, drops it, or answers in
  their own words. The answer is read from the Inbox, or typed in the chat when Plannotator is off.

No skill runs the transcript net or sends the batch yet: the commands exist, and a later release
moves the skills to them.

**Without it.** The log holds only what a skill or a person writes by hand and what the Inbox reader
copies when a skill runs it. No proposal is made and no batch is sent. A proposal waits for the
owner's word by default, so nothing the model finds counts before the owner answers.

The proposer and the net need a model command: `claude` on the path, or the one that the
environment variable `CONTEXT_MODEL` names. Without one they are off, as in `agy`, where no hook
runs; a like or a correction said there is never proposed. A hook writes only into a run whose
newest event names the session, so it does nothing in a project whose skills do not write that
event.

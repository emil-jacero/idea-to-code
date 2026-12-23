# Phase 1: Idea

Idea turns an idea into a written, checked change, and parks it for the build. The owner starts it
with the idea command, `/idea-to-code:idea`
([`skills/idea/SKILL.md`](../../skills/idea/SKILL.md)). An idea, in the owner's own words, goes in.
A change folder comes out, committed on the change's own branch, with the decisions of the run's log
printed in `decisions.md`. The log and the run folder are in the overview: [The log](README.md#the-log) and
[The run folder](README.md#the-run-folder).

The idea command holds five files in `skills/idea/`: [`SKILL.md`](../../skills/idea/SKILL.md), the
steps of the grill; [`LEVELS.md`](../../skills/idea/LEVELS.md), the four levels;
[`SECTIONS.md`](../../skills/idea/SECTIONS.md), the sections of a design;
[`WRITE.md`](../../skills/idea/WRITE.md), the write stage; and
[`REFINE.md`](../../skills/idea/REFINE.md), the rules of a refine.

The phase has two parts and no stop between them. First the *grill* settles every decision through
the four levels of the design, and writes only the run folder. When the grill's stop rule ends the
questions, the *write stage* starts in the same session
([`skills/idea/WRITE.md`](../../skills/idea/WRITE.md)). It plans only and writes no project code.
The owner acts at each question of the grill, and at the plan gate when its criteria hold
([Owner gates](optional-parts.md#owner-gates), on by default).

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)). Product design,
Architecture design, Program design and Slices and tests are the *levels* of the design, from the
most abstract to the most concrete ([`skills/idea/LEVELS.md`](../../skills/idea/LEVELS.md)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Facts](#stage-2-facts)
3. [Stage 3: Product design](#stage-3-product-design)
4. [Stage 4: Architecture design](#stage-4-architecture-design)
5. [Stage 5: Program design](#stage-5-program-design)
6. [Stage 6: Slices and tests](#stage-6-slices-and-tests)
7. [Stage 7: Write](#stage-7-write)
8. [Stage 8: Checks and gate](#stage-8-checks-and-gate)

![Idea stages](../../diagrams/idea-stages.svg)

Each stage starts with the call `context-send stage "<stage name>" --run <run folder>` as the first
act of the stage, also on a refine and on a resume, for the stage that the session goes on with. It
writes the `stage` record of the run, so that the log says where the run stands. At the four levels
of the design (Product design, Architecture design, Program design and Slices and tests) it also
sends a *stage opener* to the Inbox thread of the run: a diagram of the eight stages with the
current one marked and the earlier ones marked as done. Intake, Facts, Write and Checks and gate
send no opener. The opener stops nothing: the session asks the first question of the level with no
wait for an answer to it ([The command `context-send`](README.md#the-command-context-send), [The stage
opener](README.md#the-stage-opener)).

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | An idea, in the owner's own words; or the name of a run to resume, or of a written change to refine. |
| Who acts | The agent. |
| Checks | The fresh-base check; the name check. |
| Comes out | A started run: the run folder, with the `event` of the kind `started` in its log. |
| Stops for the owner | When the run is in work: one question, go on or stop. When the name is taken: one question. When the owner gives no name, or one over the limit, the name question goes to the chat, because no thread exists yet; it comes again in the chat when Plannotator refuses the thread name as taken. |

1. The idea command routes its input: an idea or a topic goes to the facts and the grill, a design
   question to the design-question step ([Stage 2](#stage-2-facts)), a run name resumes the run, a
   change name is a refine, and no input picks the run
   ([The idea command](#the-idea-command)).
2. Optional: With tracking items ([A tracker issue for several
   repos](optional-parts.md#a-tracker-issue-for-several-repos)), the agent lists no open item at
   this step: the user invokes `/idea-to-code:tracking` to list the open items and pick one
   ([The list and the pick](optional-parts.md#the-list-and-the-pick)). With many repos ([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)),
   the session first names the repo it works in. A session that starts in a workspace (a folder
   whose `i2c.yaml` holds the block `workspace`) reads
   [`skills/grilling/WORKSPACE.md`](../../skills/grilling/WORKSPACE.md) first, names the place of
   the work before any git command and any write (so that a workspace that is no git repo works),
   and sorts the idea into one of three places: an enhancement goes to the OpenSpec store that
   `workspace.openspec_store` names; one change in one repo goes to that repo, where the Idea phase
   runs with the repo's own `i2c.yaml` and its own run folder; work of several repos that is no
   enhancement becomes one *run of the workspace*. When the place is unclear, the session asks one
   question that names the candidate repos. A run of the workspace grills only what spans the
   repos (the intent, the repos, their order and what passes between them), writes no change folder
   and no file of a repo, and ends with the repos in merge order and one idea line for each. When the
   workspace names a tracker (`workspace.tracker`), the run shows the owner the list of repos in
   merge order and, after the owner approves it, writes one tracking item into the place of the
   tracker; each idea line then ends with `Part of <item URL>` ([Writing the
   item](optional-parts.md#writing-the-item)). Its
   run folder is `$HOME/.i2c/runs/<project>/<name>/`, where `<project>` is the workspace path with each `/` turned into `-`, with the log, and its
   thread carries the run name, with no workspace part; the folder stands outside the workspace, and the log
   stays in it, because the run writes no change. The repos then run one at a time, in that order.
3. The agent reads the repo guide, the files that it names and the repo's OpenSpec config
   ([The rules of every phase](README.md#the-rules-of-every-phase)).
4. The agent runs the fresh-base check
   ([`CHECKS.md`, Fresh base](../../skills/slice-build/CHECKS.md#fresh-base)).
5. The agent takes the name of the run. A run name is a short title of at most 3 words and 24
   characters, and the owner may give it in the input (`call it PR Rewrite`). When the owner gives
   none, or one over the limit, the agent asks one question in the chat before it creates the
   thread, with three suggested names drawn from the idea; the folder and the branch carry the
   kebab form (`PR Rewrite` becomes `pr-rewrite`), and the thread carries the title with no
   project part. The agent checks the name with `context-print name --new` against the change folders,
   the branches and the run folders. If one holds it and the input did not name that change: it
   asks the owner to refine that change or take a new name. The write stage asks no question on
   the name.
6. The agent starts the run in its run folder ([The run folder](README.md#the-run-folder)). If the
   last event of the run is `started`, it asks the owner one question first: go on, or stop.
7. If the input names a written change: the phase is a refine ([Refine a written
   change](#refine-a-written-change)).

### The idea command

The idea command runs OpenSpec's generated `openspec-propose` skill at the write stage, and its
`openspec-explore` skill only for a design question. It layers the grill, the question form, the
log and the hand-offs on them, outside the generated skills
([OpenSpec](setup.md#openspec) says why).

> [!NOTE]
> OpenSpec's generated explore skill lets the session write change files when the owner confirms
> (checked on OpenSpec 2.1.1). The flow does not use that permission: only the write stage writes
> the change. On the design-question route, the owner's request to capture the talk as a change
> starts the write stage.

`improve-codebase-architecture` is another way in: an
[upstream skill](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture)
that the plugin does not ship. It asks the owner which module to deepen and runs `grilling` on it;
the flow counts that grill as the grill of this phase.

### Refine a written change

`/idea-to-code:idea <change>` on a written change is a *refine*: a new pass of this phase on a
change that waits, parked or not, or on a part-built change after a build stopped on a design flaw.
It keeps each closed slice, rewrites the open ones, and puts the trailer `Refine-Of: S<n>` on its
plan commit; the resumed build treats the tests commits of open slices below it as void. A finding
of verify is no refine: the fix round is its road ([The fix round](verify.md#the-fix-round)), and so is a red
check of the host or a conflict with the default branch at Ship. A new or a changed requirement that the owner adds in a
comment at the final review of Ship ([Stage 1: Final review](ship.md#stage-1-final-review)) is a refine of the built
change: it keeps each closed slice, adds the requirement with its scenario and a slice at the next free number, applies
the plan gate again, which, while the plan gate is on, shows the changed plan at every value of the
autonomy, also when none of its criteria holds (at `step` its record holds the outcome `reviewed` and the
source `owner`, never `passed`), and pushes nothing.
The refine appends `started` to the log of the run folder named after the change, reads that log, and checks each claim again ([The log](README.md#the-log)). It reopens the grill
only for the owner's new input, each open question and each decision that waits for a second look. It
replaces the decision that the flaw names at its own level ([The grill](#the-grill)) and goes on
there. It rewrites the change files, commits them on the change's own branch and applies the plan gate again
([`skills/idea/REFINE.md`](../../skills/idea/REFINE.md)).

## Stage 2: Facts

| | |
| --- | --- |
| Runs | Always |
| Goes in | The idea and the repo: its code, tests, docs and specs. |
| Who acts | The agent. |
| Checks | No script check. Each fact is checked at its source or by running it. |
| Comes out | The claims in the log: each fact that the design rests on. |
| Stops for the owner | When the idea is a design question. |

1. The agent checks facts first, before it asks the first question
   ([Who does what](README.md#who-does-what)).
2. It searches every spec for affected behaviour and workflow rules (requirements with never,
   only, must, always or no).
3. It verifies every claim in an issue or report.
4. It records each fact that the design rests on as a claim in the log, before the
   first question ([The log](README.md#the-log)).
   It also writes an `Unknowns:` list beside the `Checked claims:` list in its first answer: one
   line for each fact that the work rests on and that it cannot state with a source yet, also one
   that a read settled before the answer (the word `none` only when no unknown was found, also for
   a decided small change). The list is not a list of what is still open: each line holds its mark
   and its source. Each unknown is written as a claim with the mark `open`, worded as a guess, the
   moment it is found, before the file, doc or tool that settles it is read (a fact learned by a read with no guess before it is no unknown: its claim holds its mark and source from the start, and the list has no line for it). A read settles it; where reading gives no
   source, a research run or an experiment does, unless `repo.side_steps` is `off`
   ([The side step](#the-side-step)). Sources that conflict get one more pass; after it the claim
   stays `open` and the grill asks the owner. The rule is in
   [`skills/grilling/UNKNOWNS.md`](../../skills/grilling/UNKNOWNS.md).
5. If the idea resumes a run: it checks each claim again. A changed mark opens one question in the
   grill of the session; it stops nothing.
6. If the idea is a design question: the agent loads the repo's `openspec-explore` skill, presents
   the design and stops (below).

> [!IMPORTANT]
> **Owner:** A design question is an idea of the form "how do we make X possible". For one, the
> agent presents the researched design with its recommendation, the open questions and one proposed
> next step, and stops. No change folder, enhancement entry ([An enhancement
> store](optional-parts.md#an-enhancement-store)), branch or pull request comes before the owner
> approves the design.

## Stage 3: Product design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The facts and the claims. |
| Who acts | Both: the agent asks; the owner decides. |
| Checks | No script check. The grill's stop rule ends the questions ([The grill](#the-grill)). |
| Comes out | Records of the scope `product` in the log: what the change does for its user, and what it leaves out; and a mark on each critical behaviour of the change. |
| Stops for the owner | Each question of the grill at this level, and the glossary card of the level when it brought a new term. |

1. The grill asks the owner one question per message, or one Inbox message per round with
   Plannotator on (sent by `context-send ask`), in the question form
   ([How the agent asks a question](README.md#how-the-agent-asks-a-question)).
2. The agent writes each question to the log before it asks, and records the answer and each
   agent choice after it ([The log](README.md#the-log)). Each record names the record that
   opened it and its scope, here `product`.
3. A level with no decision that needs the owner makes no stop.
4. Optional: Where an optional part adds tracks, the agent asks the track question
   ([The track question](#the-track-question)).
5. The agent marks each *critical behaviour* of the change ([Critical behaviours](#critical-behaviours)).
6. The grill stops when no open decision remains ([The grill](#the-grill)).

### Critical behaviours

A *critical behaviour* is a behaviour of the change that must never be wrong. The agent marks a
behaviour as critical by one of four criteria, or by a criterion of the project, and for no other reason:

- Money: the behaviour moves, charges, refunds or computes an amount of money.
- Lost data: a fault in the behaviour destroys or corrupts stored data, or loses a write.
- Security: the behaviour decides who may see or do something, handles a secret, or passes input
  from outside to a command, a query or a file path.
- Public contract: code or people outside the repo rely on the form of the behaviour, such as a
  public API, a command with its options and exit codes, a file format or a config key.

A repo adds criteria of its own in the last section of its test strategy document, `Criteria of a
critical behaviour`. A mark may take such a criterion, and `context-record add critical` accepts it as the
document spells it.

A mark names one requirement of the change, one criterion and one sentence that says why. The
agent writes the mark with `context-record add critical` and asks the owner nothing for it. When no behaviour of
the change meets a criterion, it writes no mark, and `decisions.md` says that no behaviour of the
change is marked as critical. The marks end the section Product design of `decisions.md`.

The owner corrects the marks at the plan gate ([Stage 8: Checks and
gate](#stage-8-checks-and-gate)): the owner may say that a marked behaviour is not critical, or
mark one that the agent missed.

### The grill

The *grill* is the run of questions in this phase. Facts come first
([Who does what](README.md#who-does-what)). Then `grilling`
([`skills/grilling/SKILL.md`](../../skills/grilling/SKILL.md)) asks one decision per question,
skipping any question that cannot change the outcome, through the four levels in order. The open
decisions of a level are asked only when no decision of a level above is open. All five kinds of owner
decision are always asked.

Every decision is recorded as the owner's answer, delegated ("You decide"), or the agent's
choice; an open assumption is never recorded as settled. After two exchanges with nothing settled,
the grill stops and names the blocker: a missing fact (the agent finds it), options nobody likes
(the agent finds new ones), or an unready decision (the agent offers "decide later"). A small
change that is decided gets the same grill with no question. The write stage starts only when
`context-record check --settled` finds nothing open ([The log](README.md#the-log)).

Each record of a level names the record whose answer opened it (the `want` of the idea when none did) and
takes the scope of its level. A level may end with a card, a multi-choice question that offers a
term or a decision record ([Glossary and decision records](#glossary-and-decision-records)); a card
is an open question of its level until the owner answers it.

*A wrong decision of a level above.* A level that finds such a decision wrong replaces it at the
level of that decision, never where the flaw showed, with the scope of the replaced record; it asks
the owner only when the replaced decision was an owner decision. The grill goes on at that level and
asks no question of a level above it.

*The second look.* When a replacement settles with another answer, each decision that the
replaced decision opened waits for a second look, and the log is not settled until each such decision is kept
(a `status` of the state `kept`, with a reason) or replaced. A marked answer of the owner is asked again, as a
question that replaces it, and the session never keeps it.

### The track question

The *track question* puts the work on a *track*. Without an optional part that adds tracks, there
is only one track (one change in one repo), so the agent skips the question.

> [!NOTE]
> **Optional:** An enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)) adds questions 1 and 2 here, and tracking items
> ([A tracker issue for several repos](optional-parts.md#a-tracker-issue-for-several-repos)) add
> question 3. A project asks only the questions of the parts it has, in this order:
>
> 1. Does the work deliver a line of a live entry? Yes: it goes through that entry ([An enhancement
>    store](optional-parts.md#an-enhancement-store)).
> 2. Is it a major feature? Yes: it becomes an enhancement in the store (same part).
> 3. Is the work part of an open tracking item? Yes: the change joins that item, and the owner names
>    it or invokes `/idea-to-code:tracking` to pick one ([A tracker issue for several
>    repos](optional-parts.md#a-tracker-issue-for-several-repos)). The question offers no new item: the
>    run of the workspace writes it.
>
> All no: one change in one repo.

> [!IMPORTANT]
> **Owner:** Where an optional part adds tracks, the owner answers the track question in the
> question form, with the agent's recommended track.

> [!NOTE]
> **Example:** The owner's idea: "An upload with an empty file name should be refused." In Stage 2:
> Facts the agent looks up two facts: the handler stores such a file and answers 201, and existing
> errors name their field. In Stage 3: Product design it asks two questions, one per message: the
> refusal text (A: 400 with `filename must not be empty`) and whether whitespace counts as empty
> (A: yes). It marks the refusal as a critical behaviour, by the criterion public contract. In
> Stage 4: Architecture design it settles the test seam of the refusal (`POST /files`) itself: that
> is the one sensible seam, so it asks nothing and writes one row of the seam map. With no
> optional tracks, the work is one change in `upload-service`, and the three records stand in the
> log.

### Side work

Side work is a branch from the level that needs it, and no stage: a side step, a record of a term or
a decision outside the cards, or a diagnosis of a bug. The grill pauses at that level, runs it, and goes on there with
the finding. With `repo.side_steps` `off`, each open assumption is one question at its level.
`diagnosing-bugs` ([`skills/diagnosing-bugs/SKILL.md`](../../skills/diagnosing-bugs/SKILL.md)) runs
apart from the phase, because it writes loop code ([A bug](other-roads.md#a-bug)). The library
check of Program design is side work too ([The library check](#the-library-check)).

### The side step

> [!NOTE]
> **Optional:** The side step. When reading the repo, the tools and the docs gives an unknown no
> source, the phase runs a *side step* apart from it, never inside it: a throwaway prototype
> ([`skills/prototype/SKILL.md`](../../skills/prototype/SKILL.md)) or primary-source research
> ([`skills/research/SKILL.md`](../../skills/research/SKILL.md)). Research may run in the
> background, several at once; owner-driven logic demos and UI prototypes run in the foreground,
> one at a time. The side step commits nothing and writes no record of its own: the agent records the
> finding in the log, with a replacing record if it overturns a settled one.
>
> Before starting a side step, the agent creates and names its folder so two side steps never
> share one. A kept side step that settles a record or claim lives in the *evidence folder*
> `evidence/<nn>-<name>/` in the run folder, beside the log, until the write stage moves it into the change folder. Other side steps sit in `scratch/<name>/` of the
> run folder. Prototype files never become product code; the design cites the folder. Outside a
> run, research writes to `<home>/.i2c/research/<project>/<name>/` outside the repo.
>
> Before the write stage names a research note in an `Evidence` field, a fresh sub-agent of the
> size `large` checks the note against its sources ([`skills/research/SKILL.md`](../../skills/research/SKILL.md),
> The check of a research note). It writes `CHECK.md` beside the note, with a mark `confirmed` or
> `not confirmed` for each claim of the log that cites the note, and it changes no word of the
> note. A claim that is `not confirmed` is `open` again and gets one more research pass; if that
> does not settle it, the owner is asked, and no field names the note for that claim. The check
> covers research notes only, not a prototype, a runnable check or a library check.

### Glossary and decision records

> [!NOTE]
> **Optional:** Glossary and decision records. A level of the design ends with a *card* where it
> brought a term or a decision to write down. A card is one multi-choice question: each box is one
> term or one decision, and the owner ticks none, one or several. The two cards are the *ADR card*,
> for decision records, and the *glossary card*, for terms. The grill offers a term or a decision
> record on a card only, never as a single question after an answer. The one home of the rules of
> the cards is the section The cards of
> [`skills/idea/LEVELS.md`](../../skills/idea/LEVELS.md).
>
> The ADR card comes once, at the end of Architecture design, after the seam map and its gap check.
> It holds one box for each answer of the owner at that level, and a choice of the agent or a
> delegated answer gets no box. The five tests of a decision record (below) give the
> recommendation: the card recommends each box that passes them, and only those. An answer that
> fails a test keeps its box, unrecommended, and the detail of the box says which test it fails.
> With no answer of the owner at the level, no card is sent. A decision that binds more than one
> repo gets no box; the message names it as an open next step.
>
> The glossary card comes at the end of each of the four levels that brought a new term: a term of
> the project that the level settled or coined, that the glossary of the repo does not hold, and
> that no earlier card of the run listed. Each box has the term as its label and its definition as
> its detail, and the card recommends the terms that fit the rules of the glossary format. A level
> with no new term sends no card, and a repo with no glossary gets none. A question on what a word
> means, such as a clash with the glossary, stays a single question that the agent asks when it
> comes up.
>
> Every card has a last box, `None of these`, that `context-send ask` sends after the boxes (the same block as `context-print cards` prints). A level that ends with both
> cards sends them in one message, and the next level or the write stage waits until each card is
> answered. The agent writes a card as an item of the file of `context-send ask`, with
> `"kind": "multi"`, and that one call writes it to the log and sends it ([The log](README.md#the-log)). In the Inbox the card is a
> `:::question-multi` block. The owner's answer holds the ticked labels, and the owner's note, if
> any, word for word, as `note`; the reader writes both. An answer that the owner types in the chat
> is written with `context-record answer --pick`, once for each ticked box.
>
> For each ticked box, `domain-modeling`
> ([`skills/domain-modeling/SKILL.md`](../../skills/domain-modeling/SKILL.md)) writes a *capture* in
> `captures/` of the run folder (its first line names the target repo file). An unticked box leaves
> no capture. The write stage writes each capture into that file and assigns ADR numbers there, so
> concurrent runs never collide. Terms go into the repo's *glossary* and ship in the same pull
> request as their backing spec or code. In build, in verify and outside a run, the skill still asks
> one *capture question* for a term or a decision, and writes on the owner's yes.
>
> A *decision record* (an ADR; format in
> [`skills/domain-modeling/ADR-FORMAT.md`](../../skills/domain-modeling/ADR-FORMAT.md)) fits an
> owner's answer to an architecture question that changes a named quality attribute, binds the
> system or a core component, meets a significance criterion, and chose among real options. One ADR
> holds one decision; a larger change supersedes it with a new ADR. Repos without an ADR folder use
> the *decision home* named in `repo.rules.decision_records` of `i2c.yaml`; agents never create the
> ADR folder. Cross-repo decisions belong in the store or tracker, not an ADR. The owner may tick a
> box that the card did not recommend: the owner chose to record it. Verify's review of that record
> passes its first question, the five tests ([Stage 3: Reading checks](verify.md#stage-3-reading-checks)).
>
> The plan commit holds the files that the write stage wrote from captures, so a parked change
> keeps them. When the phase ends with no change, captures stay in the run folder.

## Stage 4: Architecture design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The settled decisions of Product design. |
| Who acts | Both: the agent asks; the owner decides. |
| Checks | No script check. |
| Comes out | Records of the scope `architecture`: the parts, their boundaries and the technology that the change rests on; and the seam map, one row for each part. |
| Stops for the owner | Each question of the grill at this level, a row of the seam map with a real alternative included, the ADR card, and the glossary card when the level brought a new term. |

1. The grill asks the open decisions of this level only when no decision of Product design is open.
   Each record names the record that opened it and takes the scope `architecture`.
2. If this level finds a decision of Product design wrong: the agent replaces it at that level
   ([The grill](#the-grill)).
3. A decision that needs no owner is a choice of the agent.
4. When the parts are settled, the agent settles the seam of each part ([The seam
   map](#the-seam-map)).
5. After the seams are settled, the agent runs the gap check ([The seam map](#the-seam-map)).
6. The level ends with the ADR card, and with the glossary card when it brought a new term
   ([Glossary and decision records](#glossary-and-decision-records)).

Where `repo.test_strategy` names a test strategy document, the agent reads it when this stage starts. The seam map takes the kinds of test and the stand-ins of the document where they fit a part, a critical mark may take a criterion of the project from the last section of the document, and the Idea phase proposes an edit of the document when a change brings something that it does not hold. A repo with no test strategy document works as it does without one.

### The seam map

A *seam* is the public interface where the tests of a part of the work go. The *seam map* has one
row for each part of the change. A row names the part and the interface that its tests go
through, says what those tests catch and what they miss, and says what stands in for each outside
system that the tests reach: the real thing, a fake or a contract test. A part that is reached
only through another part has no seam of its own, and its row names the row through which it is
proven. Where the repo has a test strategy document, a row takes its kinds of test and its stand-ins from the document, and a row that differs from the document says why in its record.

Each row is a record of the log with the scope `architecture`. A row with a *real alternative*
is a question to the owner: two or more seams that could each hold the tests of the part, where
each catches what the other misses. Each option says what its tests catch and what they miss
([`skills/grilling/SEAM.md`](../../skills/grilling/SEAM.md)). Every other row has one sensible
option, so the agent chooses it and asks nothing. A seam that the owner gave with the idea is the
owner's answer, and the agent asks no second time.

The *gap check* holds each critical behaviour, and each answer of the owner that says what the
code must hold, against the rows: does a seam catch it? Each behaviour that no row catches is a
gap, and each gap is one record of the log. The agent closes a gap with a new row, with a new
scenario, or with the words that no test proves the behaviour, and gives the reason for those
words. A row of that kind says `Not proven by a test` and the reason. The row also marks a slice of text
only: a slice that changes only text, and whose behaviour no test proves, names only such rows on
its `Seam` line, with no other field and no kind line, and the build builds it with no tests
commit. A slice that changes code names the row that its tests go through.

### The gaps of the test strategy document

After the seams are settled and the critical marks are placed, the agent holds the rows and the
marks against the test strategy document. A *gap* is what the document does not hold and the change
needs: an outside system that its section Outside systems does not name, a kind of test that its
section Kinds of test does not list, or a criterion that its section Criteria of a critical
behaviour does not list. The agent asks the owner one question for each gap, each with the edit that
it proposes (the row or the line that would fill the gap), and puts the questions on all the gaps
of the change in one message. An accepted edit is kept as a capture, and the write stage writes it
into the document, so that the plan commit holds it; the agent edits the document of the checkout at
no point of the grill. A critical mark that takes a criterion from an accepted edit is added after
the write stage has written the capture. A declined edit leaves nothing. A repo with no test
strategy document gets no such question
([`skills/idea/LEVELS.md`](../../skills/idea/LEVELS.md)).

## Stage 5: Program design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The settled decisions of Architecture design. |
| Who acts | Both: the agent decides, and asks only when two real options exist or a library is new to the repo. |
| Checks | No script check. |
| Comes out | Records of the scope `program-design`: the interface sheet, the libraries of the change, the errors, and the files and names inside a part; and a doubt on each of the least sure choices of the agent. |
| Stops for the owner | A point with two real options that no written rule settles, a library that is new to the repo, and the glossary card of the level when it brought a new term. |

1. Program design works through four topics: interfaces, libraries, errors, and layout and names.
   Each topic leaves its result in the plan ([The four topics](#the-four-topics-of-program-design)).
2. The agent asks a point of a topic only when it has two real options and no written rule settles
   it: the repo guide, a decision record, the glossary, a spec or a file of the list of written
   standards. Otherwise the agent decides it and records the choice, by the rule where a rule
   settles it.
3. After an answer of the owner on a point that a later change could meet again, the agent offers to
   keep the answer as a rule of the repo ([Keep an answer](#keep-an-answer)).
4. At the end of the level, the agent writes a *doubt*, one sentence on what could make the choice
   wrong, on each of the choices of its own that it is least sure of: at least one, at most five.
   With no choice of the agent, it writes none.

### The four topics of Program design

- Interfaces: the result is the *interface sheet*. It holds one block for each row of the seam map
  that is an interface. A block holds the exact names that a caller uses (routes, functions,
  commands, options and files), what a caller must know (inputs, results, errors and order), and
  what the part hides. The sheet holds nothing of the inside of a part: the files, types and
  functions that no caller names stay out of it. The agent loads `codebase-design`
  ([`skills/codebase-design/SKILL.md`](../../skills/codebase-design/SKILL.md)) before it settles
  the first block.
- Libraries: the result is the section Libraries of the design. Where no rule of the repo says
  otherwise, the agent prefers what the language gives, then what the repo already has, then the
  best new library that passes the checks, then own code where the need is small. A library that is
  new to the repo is a question to the owner, with its sheet, one alternative, and own code with its
  rough size among the options. The library check runs first ([The library
  check](#the-library-check)).
- Errors: the result is the errors on the interface sheet, in the block of the part that can fail.
- Layout and names: the result is decisions in the log.

The config file switches each topic: `repo.program_design.interfaces`, `.libraries`, `.errors` and
`.layout_and_names`, each `on` or `off`, and `on` when the key is absent. A topic that is `on` runs
as above. When a topic is `off`, the agent decides it alone and records each point as a choice of
its own, asking the owner nothing, and the result of the topic still stands in the plan. A point of
the five kinds of decision of the owner (scope, a public contract, a breaking change, a security
trade-off, a new dependency) still goes to the owner, and a library that is new to the repo still
comes to the owner with its library sheet.

### The library check

The *library check* is side work of Program design
([`skills/library-check/SKILL.md`](../../skills/library-check/SKILL.md)). It runs for each library
that the change adds or whose version it changes, and it runs before the question on the library.
A script, `library_check.py`, fetches the public facts of one library from the open service
deps.dev, from the vulnerability database OSV and, for the systems `pypi`, `npm` and `go`, from the
registry of the system. It writes the *library sheet*, `sheet.md`, and the facts, `facts.json`.
A fact that looks bad gets a `FLAG` line on the sheet, and a flag never fails the script.

What leaves the machine is the system, the name and the version of the library, and the client
name `library-check`: no other text of the repo, of the project or of the person. A check makes at
most eight calls and waits at most 20 seconds for each. With `--answers` the script calls no
service and reads saved answers.

For a library that is new to the repo, a *reader* judges the facts after the script. It looks for a
look-alike name that is more popular than the library, reads how the project handles security
reports, and says for each flag whether it is real, with its source. A changed version of a library
that the repo already has gets the script only.

The check does not run, and the plan says so with the words that the library was not checked, in
three cases: side steps are off, the owner names the library as private, or the config of the
package manager in the repo names a registry of its own ([The side step](#the-side-step)).

### Keep an answer

An answer of the owner can outlive its change. After an answer of the owner on a point of Program
design that a later change could meet again, such as how a command reports a failure, the agent
offers once to keep it: for this change only, or as a rule of the repo. The question shows the
sentence of the rule and the file that it would go into. An answer that fits only this change gets
no offer, and the same answer gets no second offer. A kept rule waits as a capture in the run
folder, and the write stage writes it into the first file of the list of written standards of the
repo, or into `CODING_STANDARDS.md` where that list is empty
([Glossary and decision records](#glossary-and-decision-records)).

## Stage 6: Slices and tests

| | |
| --- | --- |
| Runs | Always |
| Goes in | The settled decisions of the levels above. |
| Who acts | The agent: it cuts the change and takes the seam of each slice from the seam map. |
| Checks | No script check. |
| Comes out | The cut, one record of the scope `slices`; and for each slice the rows of the seam map that its tests go through. |
| Stops for the owner | The glossary card of the level, when it brought a new term, and one question on parts when the cut holds more than eight slices. This stage asks no seam question. |

1. The agent makes the *cut*: slices that each make at least one scenario true and leave the tests
   green ([`skills/grilling/CUT.md`](../../skills/grilling/CUT.md)).
   Slice 1 is the *tracer bullet*: one scenario with the least behaviour that crosses every layer
   that the change touches. A later slice adds one capability and a scenario that no earlier slice
   made true. The cut is one record of the log.
2. Each slice takes its seam from the seam map of Architecture design ([The seam
   map](#the-seam-map)): the slice names the rows that its tests go through. This stage asks the
   owner no seam question. A slice that no row can hold sends the agent back to Architecture
   design, to settle the missing seam there and then write the slice again from the new row.
3. A run that resumes keeps a settled seam record of the scope `slices`, and settles that seam no
   second time.
4. If a slice only adds tests for behaviour that exists: its `Delivers:` line starts with
   `Tests only:`, a *tests-only slice*, which gets a break check in place of the red check.
5. Later, in the build, a fresh test writer loads `tdd`
   ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) and writes tests at the slice's Seam
   ([Stage 3: Tests first of build](build.md#stage-3-tests-first)).

A cut of more than eight slices is one change that is hard to build and to review as a whole. Before
the write stage the agent puts one question to the owner that proposes *parts*, each a change with
its own pull request, and names the slices of each part. The owner picks the parts, or one change
with all its slices; with one change the agent asks no second time. A cut of eight slices or fewer
asks nothing on parts ([`skills/grilling/CUT.md`](../../skills/grilling/CUT.md)).

## Stage 7: Write

| | |
| --- | --- |
| Runs | Always |
| Goes in | The settled log: the decisions, the claims, the critical marks and the seams. |
| Who acts | The agent. |
| Checks | `context-record check --settled`, before the first file is written. |
| Comes out | The change's own branch, and the change folder: proposal, delta specs, design with its four sections and its Slices section, tasks and `decisions.md`; each capture written into its repo file. |
| Stops for the owner | An owner decision is open, or a seam with a real alternative. |

1. The agent runs `context-record check --settled`. On an open question or a second look
   that waits, it writes no file and goes back to the grill, as it does for a changed claim mark.
2. The agent creates or switches to the branch named after the change, unless the repo's apply
   guidance names another form, and never commits on the default branch. The build takes this
   branch as its working branch ([Stage 2: Set-up of build](build.md#stage-2-set-up)).
3. The agent searches every spec for affected behaviour or workflow rules, also in specs that the
   decisions do not name, so that every broken requirement gets a delta. For each requirement that
   the change modifies, it adds one claim with the spec file as its source.
4. The agent states each behaviour as a requirement with WHEN/THEN scenarios and writes the change
   folder following the repo's artifact rules ([OpenSpec](setup.md#openspec)): the proposal, the
   delta specs, `design.md` and `tasks.md` ([The change folder](#the-change-folder)).
5. The agent writes the four sections of `design.md` ([The four sections of a
   design](#the-four-sections-of-a-design)), ends `design.md` with the `## Slices` section ([The
   Slices section](#the-slices-section)), and writes one task section per slice ([The task
   sections](#the-task-sections)). Under `## Decisions`, `design.md` holds one line that names
   `decisions.md`.
6. If an assumption is open: the agent settles it in a side step ([The side step](#the-side-step)).
   If an owner decision or a seam with a real alternative is open: it asks it as one question.
7. The change takes the kebab form of the run name, and so do its folder and its branch, so the
   agent does not rename the run folder. Only a part of a run that was cut into several changes
   takes a name of its own: for it the agent renames the run folder to the change name and records
   the `rename` and the part as `event` records of the log. The log stays in the run folder; the agent moves the kept evidence
   folders into the change folder ([The run folder](README.md#the-run-folder)), and prints
   `decisions.md` from the log there with `context-print decisions`.
8. The agent writes each capture of the run into its repo file
   ([Glossary and decision records](#glossary-and-decision-records)).

> [!IMPORTANT]
> **Stops for the owner when** an owner decision is open (the agent asks it as one question), or a
> seam with a real alternative is still open.

### The change folder

The *change folder* sits at `openspec/changes/<name>/` and holds:

- `proposal.md`: why the change exists and what it changes.
- Delta specs (`specs/<capability>/spec.md`): ADDED, MODIFIED or REMOVED requirements using SHALL
  or MUST with WHEN/THEN scenarios; archive folds them into the repo's *main specs* (delivered
  behaviour only).
- `design.md`: the design, with its four sections and `## Slices` ([The four sections of a
  design](#the-four-sections-of-a-design), [The Slices section](#the-slices-section)).
- `tasks.md`: one task section per slice ([The task sections](#the-task-sections)).
- `decisions.md`: the decisions of the log ([The log](README.md#the-log)), printed by `context-print decisions`, which no one edits. It
  opens with the least-confident choices, then holds a section for each level with its decisions:
  what was decided, why, and what was not chosen. The section Product design ends with the
  critical behaviours.
- `evidence/<nn>-<name>/`: present only when a side step ran ([The side step](#the-side-step)).

> [!NOTE]
> **Optional:** User stories. `proposal.md` holds a `## User stories` list (at most about seven
> lines, `As a <actor>, I want <feature>, so that <benefit>`). Changes with no user-visible
> behaviour write none. Verify then runs the *user-story check* to ensure a
> requirement covers each story.

> [!NOTE]
> **Optional:** With an enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)), the proposal names the entry line that the change
> delivers.

> [!NOTE]
> **Open:** One split is tentative: OpenSpec's generated skills keep writing the change files, and
> the kit skills ([The kit](setup.md#the-kit)) give them input and check them. Until it is
> settled, a project works with that split.

### The four sections of a design

A design that has a Slices section holds four sections before it, in this order: Seam map,
Interface sheet, Libraries and Docs. The write stage writes them in every repo, also where the
rule of the repo does not name them. The first line of each section names the level that settled
it, such as `Settled at Architecture design.`

- Seam map: the table of the seam map, one row for each part, with the columns Part, Its tests go
  through, Catches, Misses and Outside systems ([The seam map](#the-seam-map)).
- Interface sheet: one block for each row that is an interface ([The four topics of Program
  design](#the-four-topics-of-program-design)).
- Libraries: one line for each library that the change adds or whose version it changes, with its
  package system, its name, its version, the word `new` or `known`, and the path of its sheet. A
  library that the plan could not check stands with the words that it was not checked. A change
  with no library holds the word `none`.
- Docs: what the docs of the repo must learn from the change, in four lists: New (what a reader
  must learn, and the doc that will say it), Changed (a behaviour that changes, and the words to
  search the docs for), Retired (a name that must be gone from the docs) and Removed (a doc, or a
  section of one, that has no subject left). A list with no item holds the word `none`.

A small change (one repo, at most two task sections) may have no design and none of the four
sections. Its seam stands on a `Seam:` line under the heading of each task section. A small change
that adds a library or changes a version is written with a design that holds the section
Libraries.

### The Slices section

The `## Slices` section of `design.md` opens with one line that says that the summary of each slice stands in
`slices/S<n>.md` of the change folder after its build, and then holds one *slice block* per slice, headed
`### S<n>: <name>`, with six fields:

- `Delivers`: what the slice delivers, such as the scenarios it makes true.
- `Seam`: the names of the rows of the seam map that the slice's tests go through, word for word,
  with a semicolon between two names.
- `May affect`: the paths of the existing test files that the slice may break, or "none".
- `Depends on`: the slices it needs first, or "none".
- `Done when`: when the slice is done. This *Done when line* needs a test too unless it only
  restates that the delivered scenarios pass.
- `Evidence`: the last line of the block. It names each evidence file that the slice rests on, as a
  path inside the change folder with a few words on what the file settles, or holds `none`. A
  research note is named by the path of its `README.md`, a file on a library or a tool outside
  the repo carries the words `outside tool`, and no file of a library check is named. A plan from
  before the field has no `Evidence` line, and the build reads such a block as a slice with no
  evidence.

### The task sections

A *task section* is one `## N.` section of `tasks.md`. Section N holds every task of slice SN and
nothing else. The slice's code commit ticks its boxes
([Stage 4: Code of build](build.md#stage-4-code)).

> [!NOTE]
> Put any extra line of a task section directly under its `## N.` heading: a line there is safe
> (OpenSpec 1.17.0 and 2.1.0). A plain paragraph line right after a checkbox line is glued onto
> that task (OpenSpec 2.1.0). OpenSpec's validate warns, and with `--strict` fails, when a task id
> does not match its section number or when ids repeat (built-in schema `spec-driven`, OpenSpec
> 1.17.0 and 2.1.0).

> [!NOTE]
> **Example:** Stage 7: Write creates the branch `refuse-empty-file-name` and writes
> `openspec/changes/refuse-empty-file-name/` (no evidence folder) with one slice and its task
> section; the slice check script passes. The change folder also holds
> `decisions.md`. The delta spec, slice block and task section:
>
> ```text
> // specs/upload/spec.md
> ### Requirement: Refuse an empty file name
> The service SHALL refuse an upload whose file name is empty or holds only spaces.
>
> #### Scenario: Empty file name
> - WHEN a client uploads a file with the file name ""
> - THEN the service answers 400 with an error that names `filename`
> - AND it stores no file
>
> // design.md, section ## Seam map
> | Part | Its tests go through | Catches | Misses | Outside systems |
> | --- | --- | --- | --- | --- |
> | The upload API | `POST /files` | The 400 answer, and that no file is stored | Which check refused | None |
>
> // design.md, section ## Slices
> ### S1: Refuse an empty file name
> Delivers: scenario Empty file name
> Seam: The upload API
> May affect: none
> Depends on: none
> Done when: scenario Empty file name passes
> Evidence: none
>
> // tasks.md
> ## 1. Refuse an empty file name
> - [ ] 1.1 Check the file name in the upload handler
> - [ ] 1.2 Answer 400 with an error that names `filename`
> ```

## Stage 8: Checks and gate

| | |
| --- | --- |
| Runs | Always |
| Goes in | The written change folder. |
| Who acts | The agent; the owner at the plan gate when its criteria hold. |
| Checks | OpenSpec's validate; the *slice check* script where it is configured; `context-record check --change`, which finds record ids in the change files, checks that `decisions.md` is the print of the log, and finds marks that name no requirement, names on a `Seam:` line that are no row of the seam map, and sections of the design that are missing or out of order; the two checks of the interface sheet; the plan gate. |
| Comes out | The plan commit, a pushed branch with a draft pull request, and the change, built next or parked. |
| Stops for the owner | Optional: at the plan gate, when its criteria hold. |

1. The agent runs OpenSpec's validate.
2. Optional: The agent runs the configured slice check script (the check scripts callout of
   [Stage 3: Tests first of build](build.md#stage-3-tests-first)).
3. The agent runs `context-record check --change <change folder>`. It lists each record id that stands in a
   change file, and the agent corrects each hit. Change files name no option letter, step number
   or decision number either, and `decisions.md` holds each decision with a plain explanation of
   what it is, why, and what was not chosen. The check also lists each critical mark that names no
   requirement of the change, each name on a `Seam:` line that is no row of the seam map, and each
   of the four sections that is missing, out of order or after `## Slices`.
   Then the agent holds the interface sheet against the scenarios of the change in two checks.
   First, each scenario of a part can be checked through the block of that part: where one cannot,
   the agent adds what is missing to the block, or corrects the scenario when it is about the inside
   of the part. Second, each error and each result on the sheet has a scenario: where one has none,
   the agent adds a scenario to the spec delta.
4. The agent commits the change folder on the change's own branch. This *plan commit* holds the
   change folder, `decisions.md` included, and the files that the write stage wrote from captures.
5. Optional: With owner gates ([Owner gates](optional-parts.md#owner-gates)), the plan gate
   reviews the diff of the plan commits, and may stop for the owner. Its overview and its summary
   open with the section `Least confident` of `decisions.md`. Right after it they show each
   critical behaviour with its criterion, then each behaviour that the plan records as not proven
   by a test. After feedback, the overview of the new review still opens in this way, and the section
   `Your comments`, with each comment and the change made for it, follows these sections, before what the
   change does. The owner corrects the marks there: a behaviour that the owner says is not critical
   loses its mark, and a behaviour that the owner marks gets one. A change that the owner asks for
   there is a further commit.

   With Plannotator on, this is one guided review in the
   [form of every guided review](ship.md#the-form-of-a-guided-review). Its chapters stand in a fixed order: the
   proposal and the design; then one chapter for each spec folder, in the order of the first slice that delivers
   it, with each requirement named with its slice; then the decisions; then the tasks and the evidence. With
   more than seven spec folders, neighbouring folders share a chapter. Before the review, the session sends one
   message that attaches and links every file of the plan and says which criteria held, because a guided
   review draws no diagram of a Markdown file. The message asks nothing. The guide passes `ship.py guide-check`
   before the send, and a review after feedback shows the whole diff of the plan commits again
   ([`PLAN-GATE.md`](../../skills/owner-gate/PLAN-GATE.md)).
6. When the plan gate has its outcome, at every outcome and every autonomy, the session pushes the
   branch and opens a *draft pull request* that holds only the change folder and the files
   written from captures
   ([Push and draft](../../skills/owner-gate/PLAN-GATE.md#push-and-draft) in `skills/owner-gate/PLAN-GATE.md`). The push is the exception
   to the rule that nothing is pushed before the result gate has its outcome. For the plan gate of a
   part-built refine, see [Push and draft](../../skills/owner-gate/PLAN-GATE.md#push-and-draft) in
   `PLAN-GATE.md` of the `idea-to-code:owner-gate` skill.
7. At `run`, the gate carries one question beside its review: build now, or park. An unanswered
   question counts as build now, and the agent withdraws it when the verdict arrives, unless the owner ticked a choice on it and did not send it: Plannotator then keeps the question as the owner left it, and the agent sends no second message on it. A *parked change* stays on its pushed branch with its draft pull
   request, starts no build, and waits for any session to pick it up
   ([`AUTONOMY.md`](../../skills/grilling/AUTONOMY.md)). At `step`, the phase ends by naming
   `/idea-to-code:build <change>` and starts nothing.
8. The agent appends the `event` of the kind `ended` to the log, reports the change and names the next phase, build.

> [!NOTE]
> The slice check has no by-hand form, and OpenSpec's validate never reads `design.md` (OpenSpec
> 1.17.0 and 2.1.0). Without check scripts, no Slices form check runs in this phase.

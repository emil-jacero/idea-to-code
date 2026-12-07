# Phase 1: Explore

Explore turns an idea into decisions before any change is written. The owner starts it with the
explore command, `/idea-to-code:explore` ([`skills/explore/SKILL.md`](../../skills/explore/SKILL.md)).
An idea, in the owner's own words, goes in. Decisions in the question ledger and the work on a
track come out, plus the run folder, which holds captures of new terms or decision records and
side-step evidence. The ledger and the run folder are rules of every phase, in the overview:
[The ledger](README.md#the-ledger) and [The run folder](README.md#the-run-folder).

Explore is read-only: it never writes code or a change folder. It writes only the
question ledger and the run folder with its `run.yaml`.

The stages follow, and the overview lists the stages of every phase
([The phases and their stages](README.md#the-phases-and-their-stages)).

1. [Stage 1: Intake](#stage-1-intake)
2. [Stage 2: Facts](#stage-2-facts)
3. [Stage 3: Decisions](#stage-3-decisions)
4. [Stage 4: Test design](#stage-4-test-design)
5. [Stage 5: Side work](#stage-5-side-work)
6. [Stage 6: Record and hand-off](#stage-6-record-and-hand-off)

![Explore stages](../../diagrams/explore-stages.svg)

## Stage 1: Intake

| | |
| --- | --- |
| Runs | Always |
| Goes in | An idea, in the owner's own words. |
| Who acts | The agent. |
| Checks | The fresh-base check. |
| Comes out | A started run: the run folder, with the event `started` in its `run.yaml`. |
| Stops for the owner | When the run is in work: one question, go on or stop. |

1. The explore command starts explore with the grill added
   ([The explore command](#the-explore-command)).
2. Optional: With tracker issues ([A tracker issue for several
   repos](optional-parts.md#a-tracker-issue-for-several-repos)), explore first lists the open ones.
   With many repos ([Many repos in one workspace](optional-parts.md#many-repos-in-one-workspace)),
   the session first names the repo it works in.
3. The agent reads the repo guide, the files that it names and the repo's OpenSpec config
   ([The rules of every phase](README.md#the-rules-of-every-phase)).
4. The agent runs the fresh-base check
   ([`CHECKS.md`, Fresh base](../../skills/slice-build/CHECKS.md#fresh-base)).
5. The agent starts the run in its run folder ([The run folder](README.md#the-run-folder)). If the
   last event of the run is `started`, it asks the owner one question first: go on, or stop.

### The explore command

The explore command runs OpenSpec's generated `openspec-explore` skill and layers on the grill,
the question form, the question ledger, and hand-offs to side steps and record files. It does so
outside the generated skill ([OpenSpec](setup.md#openspec) says why).

> [!NOTE]
> OpenSpec's generated explore skill lets explore write change files when the owner confirms
> (checked on OpenSpec 2.1.1). The flow does not use that permission.

`improve-codebase-architecture` is another way into the path. It is an
[upstream skill](https://github.com/mattpocock/skills/tree/abeeaf95660ba9e8b7c753eb38f441ca707a8823/skills/engineering/improve-codebase-architecture)
that the plugin does not ship; a reader who wants it installs it from upstream. It scans the code
for modules to deepen, writes a candidate report outside the repo, asks the owner which candidate
to explore, and runs `grilling` on it (offering glossary updates or a decision record for lasting
rejections). The flow counts that grill as the explore grill, and the next phase is propose.

## Stage 2: Facts

| | |
| --- | --- |
| Runs | Always |
| Goes in | The idea and the repo: its code, tests, docs and specs. |
| Who acts | The agent. |
| Checks | No script check. Each fact is checked at its source or by running it. |
| Comes out | The claims in the question ledger: each fact that the design rests on. |
| Stops for the owner | When the idea is a design question. |

1. The agent checks facts first, before it asks the first question
   ([Who does what](README.md#who-does-what)).
2. It searches every spec for affected behaviour and workflow rules (requirements with never,
   only, must, always or no).
3. It verifies every claim in an issue or report.
4. It records each fact that the design rests on as a claim in the question ledger, before the
   first question ([The ledger](README.md#the-ledger)).
5. If explore resumes a run: it re-checks a claim when its source file changed since the commit
   it was read at, or every time when git does not track the file.
6. If the idea is a design question: the agent presents the design and stops (below).

> [!IMPORTANT]
> **Owner:** A design question is an idea of the form "how do we make X possible". For one, the
> agent presents the researched design with its recommendation, the open questions and one proposed
> next step, and stops. No change folder, enhancement entry ([An enhancement
> store](optional-parts.md#an-enhancement-store)), branch or pull request comes before the owner
> approves the design.

## Stage 3: Decisions

| | |
| --- | --- |
| Runs | Always |
| Goes in | The facts and the claims. |
| Who acts | Both: the agent asks; the owner decides. |
| Checks | No script check. The grill's stop rule ends the questions ([The grill](#the-grill)). |
| Comes out | Decisions in the question ledger. |
| Stops for the owner | Each question of the grill. |

1. The grill asks the owner one question per message, or one Inbox message per round with Plannotator on, in the question form
   ([How the agent asks a question](README.md#how-the-agent-asks-a-question)), until no open
   decision remains ([The grill](#the-grill)).
2. The agent writes each question to the ledger before it asks, and records the answer after it
   ([The ledger](README.md#the-ledger)). It records each agent choice there too.
3. The grill stops when no open decision remains, or names the blocker when nothing settles
   ([The grill](#the-grill)).

> [!IMPORTANT]
> **Stops for the owner when** the grill asks a question.

### The grill

The *grill* is the run of questions in explore. Facts come first
([Who does what](README.md#who-does-what)). Then `grilling`
([`skills/grilling/SKILL.md`](../../skills/grilling/SKILL.md)) asks one decision per question,
skipping any question that cannot change the outcome:

- **Order and scopes:** among questions whose prerequisites are answered, it asks first the one
  that opens the most other questions, ordered across three *scopes*: product, then architecture,
  then program design.
- **Program design:** asked only when two real options exist and no written rule (repo guide,
  decision record, glossary or spec) settles it; otherwise the agent decides and logs the choice.
  All five kinds of owner decision are still always asked.
- **Seams:** after decisions fix what is built, it asks the *seams*
  ([Stage 4: Test design](#stage-4-test-design)).
- **Answers and contradictions:** every decision is recorded as the owner's answer, delegated
  ("You decide"), or the agent's assumption; an open assumption is never recorded as settled.
  Contradictions are raised for the owner to resolve. A stated requirement is recorded directly.

The grill stops when no open decision remains. After two exchanges with nothing settled, it stops
and names the blocker: a missing fact (the agent finds it), options nobody likes (the agent finds
new ones), or an unready decision (the agent offers "decide later").

## Stage 4: Test design

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions that fix what is built. |
| Who acts | Both: the agent proposes the seams; the owner decides. |
| Checks | No script check. |
| Comes out | One agreed seam per distinct seam, in the question ledger. |
| Stops for the owner | The grill asks which seam the tests go at: one question per distinct seam. |

1. After decisions fix what is built, the grill asks the *seams* (the public interface where a
   slice's tests go), one question per distinct seam, stating what each option catches and misses
   ([`skills/grilling/SEAM.md`](../../skills/grilling/SEAM.md)).
2. The agent records each agreed seam in the question ledger. The owner agrees every seam
   before the change is written.
3. Later, propose states each behaviour as a requirement with WHEN/THEN scenarios, and gives each
   slice its `Seam` and its `Done when` line
   ([Stage 2: Test design of propose](propose.md#stage-2-test-design)).
4. Later, in the build, a fresh test writer loads `tdd`
   ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) and writes tests at the slice's Seam for
   every delivered scenario and Done when line
   ([Stage 3: Tests first of build](build.md#stage-3-tests-first)).

> [!IMPORTANT]
> **Stops for the owner when** the grill asks which seam the tests go at: one question per
> distinct seam.

> [!NOTE]
> **Open:** The flow has no test strategy yet. Explore and propose settle where the tests go (the
> seam) and what they show (the scenarios and the Done when line); how to test sits in the `tdd`
> skill, which the test writer loads in the build. Until a test strategy is decided, the flow
> works with these steps.

## Stage 5: Side work

| | |
| --- | --- |
| Runs | Only when an open assumption needs a side step, the grill settles a new term or an architectural decision, or a reported bug needs a diagnosis loop |
| Goes in | An open assumption, a settled term or decision, or a reported bug. |
| Who acts | The agent; the owner drives logic demos and UI prototypes and answers the capture question. |
| Checks | No script check. |
| Comes out | The folder of each side step, its finding in the ledger, and captures in `captures/` of the run folder. |
| Stops for the owner | The capture question. |

1. If only running code or a wider search can settle an open assumption: the agent runs a side
   step apart from explore, a throwaway prototype or primary-source research
   ([The side step](#the-side-step)).
2. Before it starts a side step, the agent creates and names its folder.
3. The agent records the finding of the side step in the ledger. The side step writes no ledger
   entry itself.
4. If the grill settles a new term or an architectural decision: `domain-modeling` asks the
   capture question, and on the owner's yes writes a capture
   ([Glossary and decision records](#glossary-and-decision-records)).
5. If a reported bug needs a diagnosis loop: `diagnosing-bugs`
   ([`skills/diagnosing-bugs/SKILL.md`](../../skills/diagnosing-bugs/SKILL.md)) runs apart from
   explore, because it writes loop code ([A bug](other-roads.md#a-bug)).

### The side step

> [!NOTE]
> **Optional:** The side step. When only running code or a wider search can settle an open
> assumption, explore or propose runs a *side step* apart from the phase, never inside it: a
> throwaway prototype ([`skills/prototype/SKILL.md`](../../skills/prototype/SKILL.md)) or
> primary-source research ([`skills/research/SKILL.md`](../../skills/research/SKILL.md)).
> Research runs and runnable checks may run in the background, several at once (keeping the
> ledger entry open while the grill continues). Owner-driven logic demos and UI prototypes run in
> the foreground, one at a time (UI prototypes use a worktree in a temporary folder outside the
> repo). The side step commits nothing and writes no ledger entry: the agent records the finding
> (appending a replacement entry if a propose finding overturns a settled one).
>
> Before starting a side step, the agent creates and names its folder so two side steps never
> share one. A kept side step settling an entry or claim lives in the *evidence folder*
> `evidence/<nn>-<name>/` beside the ledger (in the run folder until propose moves the ledger, and
> in the change folder after that). Other side steps sit in `scratch/<name>/` of the run folder
> and move to `evidence/` if cited later. Propose moves each evidence folder into the change under
> its own name, archived with the change. Prototype files never become product code; the design
> cites the folder. Without a kept side step, the change has no evidence folder. Outside a run,
> research writes to `<home>/.i2c/research/<project>/<name>/` outside the repo, and prototypes use
> a temporary folder outside any repo.

### Glossary and decision records

> [!NOTE]
> **Optional:** Glossary and decision records. When the grill settles a new term or an
> architectural decision, `domain-modeling`
> ([`skills/domain-modeling/SKILL.md`](../../skills/domain-modeling/SKILL.md)) asks the *capture
> question* and, on the owner's yes, writes a *capture* in `captures/` of the run folder (its
> first line names the target repo file). Propose writes each capture into that file and assigns
> ADR numbers there so concurrent runs never collide, making them readable by later sub-agents. A
> capture waits only while propose can still write it (in explore, and in propose until captures
> are written); after that, in build, in verify, and outside a run, the skill writes the repo file
> immediately. Terms go into the repo's *glossary* and ship in the same pull request as their
> backing spec or code (dropped if the backing is dropped).
>
> A *decision record* (an ADR, as https://adr.github.io/ and Nygard define it; format in
> [`skills/domain-modeling/ADR-FORMAT.md`](../../skills/domain-modeling/ADR-FORMAT.md)) is offered
> only for an owner's answer to an architecture question that changes a named quality attribute,
> binds the system or a core component, meets a significance criterion, and chose among real
> options. One ADR holds one decision; once on main, larger changes supersede it with a new ADR.
> Verify reviews every added or changed ADR. Repos without an ADR folder use the *decision home*
> named in `rules.decision_records` of `i2c.yaml` (or let `domain-modeling` create a reference
> file and record it as `rules.decision_records.decision_home`); agents never create the ADR
> folder. Cross-repo decisions belong in the store or tracker, not an ADR
> ([An enhancement store](optional-parts.md#an-enhancement-store) and
> [A tracker issue for several repos](optional-parts.md#a-tracker-issue-for-several-repos)).
>
> The file that propose writes stays uncommitted until the build's first commit carries it on the
> owner's yes ([Stage 2: Set-up of build](build.md#stage-2-set-up)). When explore ends with no
> change, captures stay in the run folder and the record of explore lists them.

## Stage 6: Record and hand-off

| | |
| --- | --- |
| Runs | Always |
| Goes in | The decisions, the seams and the claims in the question ledger. |
| Who acts | The agent; the owner answers the track question where an optional part adds tracks. |
| Checks | No script check. |
| Comes out | The work on a track, the record of explore, and the next command. |
| Stops for the owner | The track question, only where an optional part adds tracks. |

1. Optional: Where an optional part adds tracks, the agent asks the track question
   ([The track question](#the-track-question)). Without one, the work is one change in one repo,
   and the agent asks nothing.
2. The agent writes the record of explore from the ledger. When explore ends with no change, the
   record lists the captures, which stay in the run folder.
   The record names no ledger id; it names each decision by its plain title.
3. The agent appends `ended` to `run.yaml` and names the next phase, propose
   ([`propose.md`](propose.md)). Propose reads the decisions from the ledger, so it runs in the
   explore session or a new one.

### The track question

The *track question* ends explore and puts the work on a *track*. Without an optional part that
adds tracks, there is only one track (one change in one repo), so the agent skips the question and
proceeds to propose.

> [!NOTE]
> **Optional:** An enhancement store ([An enhancement
> store](optional-parts.md#an-enhancement-store)) adds questions 1 and 2 here, and tracker issues
> ([A tracker issue for several repos](optional-parts.md#a-tracker-issue-for-several-repos)) add
> question 3. A project asks only the questions of the parts it has, in this order:
>
> 1. Does the work deliver a line of a live entry? Yes: it goes through that entry ([An enhancement
>    store](optional-parts.md#an-enhancement-store)).
> 2. Is it a major feature? Yes: it becomes an enhancement in the store (same part).
> 3. Does it touch several repos? Yes: one tracker issue ties one change per repo ([A tracker issue
>    for several repos](optional-parts.md#a-tracker-issue-for-several-repos)).
>
> All no: one change in one repo.

> [!IMPORTANT]
> **Owner:** Where an optional part adds tracks, the owner answers the track question in the
> question form, with the agent's recommended track.

> [!NOTE]
> **Example:** The owner's idea: "An upload with an empty file name should be refused, so the
> uploader sees the mistake at once." The agent looks up two facts: the handler stores such a file
> and answers 201, and existing errors name their field. It asks three questions, one per message:
> (1) refusal text (owner picks A: 400 with `filename must not be empty`), (2) whether whitespace
> counts as empty (owner picks A: yes), and (3) test seam (owner picks A: `POST /files`, catching
> both the 400 and the absence of a stored file). With no optional tracks, the work is one change
> in `upload-service`, and explore writes the three entries into the question ledger.

# The capture system

**Status:** design in discussion with the owner, started 2026-12-06. Nothing is built.

This file draws the ideal system, with no limit of cost or effort. It is not a plan. A later
change takes one part of it and builds that part.

Each point is marked: **owner** (the owner's decision), **agent** (the agent's proposal, open to
change) or **open** (not decided).

The research behind it is in
[Code review with coding agents](../research/code-review-with-coding-agents.md).

## Why

Most of what the industry proposes for work with coding agents answers two problems:

- **An agent forgets.** What the owner said in one session is gone in the next.
- **An agent does not know what the owner wants.** It fills each gap with a guess.

So the things an owner says must be captured and turned into something that the next agent reads.

The research adds a third problem:

- **An agent breaks rules that it knows.** One vendor wrote its intent down as specs and reports
  the result in one line: "The intent was written down. Nothing checked it."

So each captured thing also needs an answer to one question: what checks it?

**The goal** (owner): a system of tools, hooks and skill text that captures every decision, want
and like, in every phase of the flow, and turns it into something that binds the next agent.

## The system in one picture

```text
 inputs                 capture                 the log               outputs
 ----------------       ------------------      ----------------      ------------------
 decision               in loop:                one record per        spec requirement
 want            --->   in the session,   --->  input, kept     --->  decision record
 like                   in every phase          for ever              rule
 correction                                                           check
 fact                   out of loop:            search finds          glossary term
                        after every review      similar records       (personal like)
                                                                             |
        ^                                                                    v
        |                                                      delivery: the right rule
        |                                                      at the right moment
        |                                                                    |
        +---------- a broken rule is a new correction <---- enforcement -----+
```

## Inputs

Five types (owner).

| Input | What it is | Example | Where it comes up |
| --- | --- | --- | --- |
| **Decision** | A choice between options, with reasons | "The parts talk by events, not by direct calls" | A question in explore or propose |
| **Want** | What this change must do | "An upload is tried three times" | The idea, the grill |
| **Like** | Taste about how the work is done | "No numbered ids in a document" | Anywhere, mostly unasked |
| **Correction** | The owner or a reviewer rejects what an agent made | A review comment, a fix round, a rejected gate | Build, verify, every review |
| **Fact** | How a tool or the code behaves in practice | "The validator rejects a delta that drops a scenario name" | A lookup, a prototype, a failure |

A decision is easy to capture, because somebody asked a question. A like and a correction come
unasked, so skill text alone will miss them. They need a hook.

### One record per input

Every input becomes one record in the log (agent).

| Field | Holds |
| --- | --- |
| `type` | decision, want, like, correction or fact |
| `words` | What was said, in the speaker's own words |
| `by` | The owner, a reviewer, an agent |
| `source` | The phase, the run, and the review or message it came from |
| `about` | What it reacts to: the files, the part of the system, the agent's output that was rejected |
| `status` | recorded, grouped, became an output, set aside |
| `output` | The output it became, if any |

The log is append only. It keeps the records that became nothing, because the second
occurrence of a thing is found only if the first one was kept.

## In loop and out of loop

Capture happens in two places (owner).

- **In loop:** inside a session, while the agent works in its loop.
- **Out of loop:** outside a session, after a review of the work.

### In loop: in the session

It runs in every phase (owner).

| Phase | What comes up | How it is captured |
| --- | --- | --- |
| Explore | Answers to the grill, terms, checked facts | The question ledger, as today |
| Propose | Answers, comments at the plan gate | The ledger, the gate record |
| Build | The owner's words between slices, a stop for trouble, the reason of a fix round | New: a record per message |
| Verify | Findings, the owner's comments at the result gate, an accepted risk | New: a record per finding and per comment |
| Pull request and archive | The owner's last changes | New: a record per change asked for |

- **Asked inputs** are captured by skill text: the skill writes the record before it shows the
  question, as the ledger does today.
- **Unasked inputs** are captured by a hook on every message of the owner (agent). A small model
  reads the message and answers one question: does it hold a decision, a like or a correction
  that reaches past this one task? On yes, the hook writes the record.
- **Before a compaction and at the end of a session,** a hook writes what is not yet in the log.
- **At the end of each phase,** the session sorts its new records and puts the ones that matter
  to the owner, one question per record: should this become a decision record, a rule or a
  check? The tests for a decision record stay as they are (owner).

### Out of loop: after a review

It reads every kind of review that the flow runs, not only a pull request (owner).

| Review | What it yields |
| --- | --- |
| Pull request comments, by people and by tools | Corrections, likes |
| A review in the annotation tool: a plan, a diff, a document | Corrections, likes, decisions |
| The owner gates: the plan and the result | Corrections, decisions |
| The code review of verify | Corrections, broken rules |
| The findings of verify | Corrections, facts |
| A revert or a bug that is traced back to a change (agent) | Corrections, facts |

When a review ends, out-of-loop capture reads each comment and sorts it:

- **Local:** it holds for this line only ("a typo here"). It is fixed and not recorded.
- **General:** it would hold for the next change too ("we never log a token"). It becomes a
  record.

Then it searches the log for similar records, and puts each group to the owner.

## Grouping

One input often stands alone. A rule usually shows itself only as a repeat. Grouping needs a tool,
because an agent cannot remember what another session recorded (owner).

- **The store:** the one log, across all runs of a repo. In the ideal system it also spans the
  owner's other repos.
- **The search tool:** given a text and a scope, it returns the similar records: by meaning, by
  words, and by the files they are about.
- **The hook:** when a new record is written, a hook runs the search and adds the hits to the
  session as context: "this was said twice before", with the two records. The agent can then act
  on it in the same session.
- **The thresholds** (agent):
  - one occurrence is recorded and not asked about;
  - two similar occurrences are put to the owner as a candidate;
  - the owner's own "always" or "never" is a candidate at once.

The existing design of the improve step lets the agent judge by itself whether two entries are
the same, with no similarity tool. This design replaces that point. See
[The question ledger and the improve step](../../maintainer/designs/question-ledger.md).

## Outputs

Five types (owner), sorted by what enforces them.

| Output | Says | Enforced by | Deterministic |
| --- | --- | --- | --- |
| **Spec requirement** | What the system does | Tests | Yes |
| **Decision record** | Why, with the options that were rejected | A reader, or the check that it names | No, or yes |
| **Rule** | Do this, or never do that, within a scope | A model that reads the work | No |
| **Check** | The same, as a program: a lint rule, a pattern search, a hook, a test | The machine | Yes |
| **Glossary term** | What a word means | A reader | No |

No output is called a policy (owner).

### Which input becomes which output

The usual path (agent). The owner decides each case.

| Input | Becomes |
| --- | --- |
| Want | A spec requirement with its scenario |
| Decision, architectural by the existing tests | A decision record |
| Decision, other | The design of the change, or a rule when it holds past the change |
| Like | A rule, or a personal like |
| Correction | A rule or a check, or a spec requirement when it is about behaviour |
| Fact | A rule that carries the fact as its reason |

### Rules and checks

A rule and a check are two types, split by one line: a program can decide it, or it cannot
(owner).

- A check is the stronger form, and the system works toward it.
- When a rule is written, an agent tries to write its check. When that fails, the rule stays a
  rule, and the record says why.
- A rule that was broken twice gets a new attempt.
- Some rules never become a check. That is accepted.

### Decision records

A decision record is kept as it is. No separate rule is drawn from it, so that one text has one
home (owner).

For that to work, the record itself must be readable as a rule (agent, open). It gets a short
header that a tool can read without the two pages below it:

- **scope:** the parts and the paths that the decision binds;
- **rule:** the decision as one or more plain lines, "do" or "never";
- **verified by:** a check, or a reader. The template already has a `Confirmation` section for
  this. Nothing reads that section today.

Delivery and review read the header. A person reads the rest.

### The shape of a rule

Taken from the invariant record of the research (agent).

| Field | Holds |
| --- | --- |
| `rule` | The plain line |
| `scope` | Paths, parts of the system, phases, roles |
| `verified by` | The check, or "a reader" |
| `provenance` | The log records it came from |
| `owner` | The person who answers for it |
| `predicted` | What the rule should change, written before it is used |
| `counts` | Times delivered, times broken, last time it applied |
| `status` | active, retired, replaced by |

`predicted` comes from the improvement record of the question ledger design: a rule counts as
working only when its prediction held.

### Personal likes

A like can belong to the person and not to the repo: it holds in every repo of that person. The
design names this output and does not draw it (owner). Open: where it lives, how it reaches a
session, and what happens when it contradicts a rule of a repo.

## Delivery: the right rule at the right moment

A rule that sits in a file helps only when the agent reads it at the moment it applies (owner:
wanted, advanced).

- **By path:** before an agent edits a file, a hook adds the rules whose scope holds that path.
- **By role:** a test writer, a code writer and a reviewer each start with the rules for their
  role.
- **By phase:** a phase starts with its rules. Explore reads the decision records and the terms,
  so that a settled question is not asked again.
- **Only what applies:** an agent never gets the whole set. This keeps the cost of a large rule
  set low.

## Enforcement and the way back

- **Checks** run where they stop the fault: as a hook that blocks the edit, and again in the
  pipeline.
- **Rules** are read at review. The reviewer gets the rules that match the diff and reports each
  one: followed, broken or not applicable, with the evidence.
- **A broken rule is a new correction.** It goes into the log with a link to the rule, and it
  raises the rule's count. This closes the circle: a rule that is broken again is the next one to
  become a check.
- **An accepted break** is recorded with the owner's reason. It is a decision, not a failure.

## Keeping the rule set healthy

A growing rule set goes stale and starts to contradict itself. One skill has this as its only
job (owner).

It reads every rule, check and decision record, and looks for:

1. two rules that contradict each other (owner);
2. two rules that say the same (agent);
3. a rule whose scope names paths that are gone (agent);
4. a rule that was never delivered or never applied (agent);
5. a rule with no owner, or whose prediction missed (agent).

It also runs on one new rule before that rule is accepted, with the search tool: the new rule is
compared with the rules near it. A rule is retired, never deleted.

## What exists today

| Part | State |
| --- | --- |
| The question ledger, in explore and propose | Built |
| Captures of terms and decision records, written by propose | Built |
| The tests for what a decision record is | Built |
| Rules of a repo in its guide, read by the code review | Built, prose only |
| The improve step: group, propose a rule, record a prediction | Designed, not built |
| Capture in build, verify and reviews | Not designed before this file |
| The log, the search tool, the hooks, delivery, the audit skill | Not designed before this file |

The improve step runs only on the owner's command. In this design the hooks record and search by
themselves, and only the owner turns a record into an output. Whether that replaces the command
is open.

## What this design rests on, and nobody has shown

- That a small model sorts an owner's message well enough: few misses, few false records.
- That a similarity search finds the second occurrence of a thing that was worded differently.
- That a rule delivered at the moment of an edit changes what the agent does, more than a rule
  in a file that it read at the start.
- That the harness lets a hook add context at each of the moments named above.

Each of these is a prototype before it is a change.

## Open questions

1. Where the log lives, and whether it is committed.
2. The header of a decision record: does the owner accept it?
3. Where rules live: in the repo guide, one file per rule, or one store.
4. How often in-loop capture may ask the owner, so that capture does not slow the work.
5. Whether the improve command stays, or in-loop and out-of-loop capture replace it.

Later: personal likes, the log across repos, and the first part to build.

## Decisions so far

| # | Decision | By |
| --- | --- | --- |
| 1 | The inputs are decision, want, like, correction and fact. | owner |
| 2 | Capture happens in two places: in loop (inside a session) and out of loop (after a review). | owner |
| 3 | In-loop capture runs in every phase and asks at the end of a phase whether a decision becomes a decision record, by the existing tests. | owner |
| 4 | Out-of-loop capture reads every kind of review that the flow runs. | owner |
| 5 | Grouping needs a tool or a hook that finds similar occurrences and adds them as context. | owner |
| 6 | The outputs are spec requirement, decision record, rule, check and glossary term. | owner |
| 7 | A rule is not deterministic and a check is. The system works toward checks. | owner |
| 8 | A decision record is kept as it is, with no separate rule. | owner |
| 9 | No output is called a policy. | owner |
| 10 | Personal likes are named in the design and not drawn yet. | owner |
| 11 | One skill audits the rule set, with contradictions as its first job. | owner |
| 12 | The design has no limit of cost or effort. A later change takes one part. | owner |
| 13 | A decision record gets a header that a tool can read: scope, rule, verified by. | agent, open |
| 14 | One record per input, in one append-only log. | agent |
| 15 | A hook on the owner's messages captures the unasked inputs. | agent |
| 16 | A broken rule is recorded as a correction and raises the rule's count. | agent |

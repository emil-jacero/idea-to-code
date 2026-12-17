# ADR Format

ADRs live in the repo's ADR folder, the folder of `repo.adr_folder` in `i2c.yaml`. They use three-digit sequential numbering: `001-slug.md`, `002-slug.md`, and so on. An added rule of that section on the numbering or on the template replaces the default of this file.

An ADR records one architectural decision. The tests that decide whether a decision gets an ADR are in [SKILL.md](./SKILL.md), Put ADRs to the owner sparingly. This file holds what those tests refer to: the template, the kinds of architectural decision, what is never an ADR, the rules for a change to an ADR, and the review that verify runs.

## Template

Use `TEMPLATE.md` in the ADR folder. Where the folder has no template, follow the form of its newest ADR. Where the folder has neither, use the template below, a short form of MADR 4.0.0 with a Y-statement as its summary.

Whatever the form, every ADR states these, because the review checks them: the quality attribute that the decision changes, the parts of the system that it binds, two or more options, the reasons for the chosen option, and its bad consequences as well as its good ones. Keep an ADR to one or two pages: the value is in recording *that* a decision was made and *why*. The detail of how to build it belongs in the change's design.

```markdown
# ADR-NNN: {Title: the problem and the chosen option, in a short phrase}

Status: {Proposed | Accepted | Deprecated | Superseded by ADR-NNN}
Date: {YYYY-MM-DD, the day of the last change}

In the context of {the component or the use case}, facing {the quality concern}, we decided for {the chosen option} and neglected {the other options}, to achieve {the qualities gained}, accepting {the downside}.

## Context and Problem Statement

{The problem, in two or three sentences, as a question where that helps. Name the parts of the system that the decision binds, and the state today. Write in value-neutral language: present the situation, not the conclusion.}

## Decision Drivers

* {A quality attribute or a constraint that decides between the options, such as "a run survives a restart of the server". The most important driver comes first. At least one driver is a quality attribute.}

## Considered Options

* {Option 1}
* {Option 2}

{Two or more options, each of which can solve the problem at the same level. No option that nobody would choose.}

## Decision Outcome

Chosen option: "{option}", because {how it meets the drivers better than the other options}.

### Consequences

* Good, because {a quality gained, or a thing that becomes easier}
* Bad, because {a quality given up, or a thing that becomes harder}

### Confirmation

{How a review or a test shows that the code follows the decision.}
```

## Numbering

Scan the ADR folder for the highest existing number and add one, in three digits.

## What is architectural

An architectural decision affects one of these five, after Nygard: the structure of the system, its non-functional characteristics (its quality attributes), its dependencies, its interfaces, or its construction techniques. Some kinds of decision that usually do:

- **Architectural shape.** "We're using a monorepo." "The write model is event-sourced, the read model is projected into Postgres."
- **Integration patterns between contexts.** "Ordering and Billing communicate via domain events, not synchronous HTTP."
- **Technology choices that carry lock-in.** Database, message bus, auth provider, deployment target. Not every library: just the ones that would take a quarter to swap out.
- **Boundary and scope decisions.** "Customer data is owned by the Customer context; other contexts reference it by ID only." The explicit no-s are as valuable as the yes-s.
- **A construction technique for the whole system.** "We're using manual SQL instead of an ORM because X." These stop the next engineer from "fixing" something that was deliberate.

## Significance criteria

After Zimmermann's test for architectural significance. A decision is significant when at least one of these holds:

1. It carries high business value or business risk.
2. It is a concern of a key stakeholder.
3. It asks for a quality of service at least ten times beyond what the system gives today.
4. It adds or changes an external dependency whose behaviour the project does not control.
5. It is cross-cutting: it affects several parts of the system and how they interact.
6. It is the first of its kind for the team.
7. Decisions like it caused trouble in the past.

Criteria 6 and 7 depend on the team and its history, so each counts only together with another criterion.

## What is never an ADR

A decision of one of these kinds fails the tests, however important it is:

- **The design of one part.** A type, a function, a file layout, a name, or the logic inside one part behind an interface that the decision does not change.
- **A rule, a policy or a how-to.** A rule for how code is written goes into the repo's rules. A rule for how the system behaves goes into a spec.
- **Behaviour.** What the system does for its user, and how anyone can tell that it works, goes into a spec.
- **The design of a test, an experiment or a trial.**
- **A decision whose only argument is that it is hard to change.** Being slow or costly to change does not make a decision architectural.
- **A decision with one option.** With no real alternative there is nothing to decide.
- **Several decisions in one record.** Offer one ADR for each decision.

## Changing an ADR

Before an ADR reaches the default branch, change it freely. After that, make only small amendments: a correction of wording, of a fact or of a link, and a change of the status. Each amendment updates the `Date:` line. A change to the chosen option, to a driver or to a consequence is a new decision: write a new ADR, and set the status of the old one to `Superseded by ADR-NNN`. Never reuse a number.

## Review

Verify reviews each ADR that the diff adds or changes, after Zimmermann's review questions. Each "no" is a finding:

1. Does it pass the tests of [SKILL.md](./SKILL.md), Put ADRs to the owner sparingly, and is it none of What is never an ADR? This question passes for a record whose decision the `decisions.md` of the change shows as ticked by the owner on an ADR card: the owner chose to record it, whatever the card recommended. Every other question holds for such a record.
2. Can each option solve the problem, and is no valid option missing that the context names?
3. Do the decision drivers cover the problem without overlap, and are they ranked where they conflict?
4. Does the chosen option solve the problem, and do its reasons follow from the drivers?
5. Are the good and the bad consequences stated as facts, with at least one bad consequence?
6. Does the Confirmation, or the same point in the folder's own form, say how a review or a test checks the code against the decision?
7. For an ADR that is on the default branch already: is each change to it a small amendment of Changing an ADR?

## Sources

- What an ADR and an architecturally significant requirement are: https://adr.github.io/
- The five kinds of architectural decision: Michael Nygard, "Documenting Architecture Decisions", https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- The significance criteria: Olaf Zimmermann, "Architectural Significance Criteria and Some Core Decisions Required", https://www.ozimmer.ch/practices/2020/09/24/ASRTestECSADecisions.html
- Hard to change is not architectural: Pierre Pureur and Kurt Bittner, "Has Your Architectural Decision Record Lost Its Purpose?", https://www.infoq.com/articles/architectural-decision-record-purpose/
- What is never an ADR: Olaf Zimmermann, "How to create Architectural Decision Records (ADRs), and how not to", https://www.ozimmer.ch/practices/2023/04/03/ADRCreation.html, and his post on ten common mistakes, https://www.ozimmer.ch/practices/2026/09/12/ADRMistakes.html
- The template: MADR 4.0.0, https://adr.github.io/madr, and the Y-statement, https://adr.github.io/adr-templates/
- The review: Olaf Zimmermann, "How to review Architectural Decision Records (ADRs), and how not to", https://www.ozimmer.ch/practices/2023/04/05/ADRReview.html

---
name: domain-modeling
description: Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.
---

# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline: challenging terms, inventing edge-case scenarios, and writing each settled term or decision down at once, as soon as the owner agrees. (Merely *reading* `GLOSSARY.md` for vocabulary is not this skill: that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)

## Project rules

Outside the four step commands (explore, propose, build and verify), first look for an old place: a rules section of the six in the repo guide (`AGENTS.md`, else `CLAUDE.md`) or in its rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. In a repo with no `i2c.yaml` and no old place, go on with the defaults of this skill. Inside a step command, the command made this check at its start.

Then read the switch of this part in the `parts` block of `i2c.yaml` at the root of the repo. When `parts.glossary_and_decision_records` is `off`, offer no capture of a term or of a decision record, and ask no capture question, whatever the rules below hold. A write that the owner asks for in this session still runs.

Before you write a term or a decision record, read the section `rules.decision_records` in the `rules` block of `i2c.yaml` at the root of the repo.

The rest of this skill names a rule by its section heading and its label. `## Decision records` is `rules.decision_records`. A label is the key of the same words in snake case, under its section: the `ADR folder:` of `## Decision records` is `rules.decision_records.adr_folder`.

A key replaces only the default of the same label, and the value `none` switches that default off. An absent key keeps the default of this skill, and so does an absent section. Each item of the list `added` of a section is an added rule: follow it as written. An added rule wins over a default of this skill that has no label. A default that has a label changes only through its key. Each item of the list `read` of a section is a pointer line: open its `file` only before its `before` task. Read a section under `rules.own` only when a rule of the project points at it. The flow rules of this skill hold in every repo: a rule of the project adds to them and never removes one.

When a path that a rule of the project names is not in the repo, stop and put it to the owner as one question in the form of the `idea-to-code:grilling` skill. The question offers three options: correct the rule (fix or remove the path), create the file, or stop. The recommended option is to correct the rule. It never offers to go on without the file.

In your report, write one line that starts with `Project rules:` and names `i2c.yaml` with each section of it that you read (for example `Project rules: i2c.yaml rules.decision_records`), or write `Project rules: defaults`.

## File structure

Most repos have a single context:

```
/
├── GLOSSARY.md
├── adr/
│   ├── 001-event-sourced-orders.md
│   └── 002-postgres-for-write-model.md
└── src/
```

If a `GLOSSARY-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── GLOSSARY-MAP.md
├── adr/                              ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── adr/                      ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── adr/
```

Create files lazily: only when you have something to write. Write every term into the repo's glossary (`GLOSSARY.md`, or the glossary file the repo guide names). The repo guide is `AGENTS.md`, else `CLAUDE.md`. When the repo has neither, create `GLOSSARY.md` when the owner agrees to write the first term.

## During the session

Put every question and every capture offer to the owner in the form of the `idea-to-code:grilling` skill: one lettered question per message. The quoted lines below show what to ask, not how to ask it.

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in the repo's glossary, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y. Which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account': do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible. Which is right?"

### Write a settled term at once

When a term is resolved, put its write to the owner as a capture question. On the owner's yes, write it for the repo's glossary as After a write says. It reaches the glossary before the change is built, so the test writer, the code writer and the reviewer all read it. Use the format in [GLOSSARY-FORMAT.md](./GLOSSARY-FORMAT.md), or, in a glossary file the repo guide names, that file's own form and the guide's rules for it. When the `Term backing:` of `## Decision records` (default: no backing rule) requires a term to be backed by its spec or code, the term reaches the default branch in the same PR as its backing, and a term whose backing the change dropped is removed before that PR merges. Then follow After a write.

`GLOSSARY.md` should be totally devoid of implementation details. Do not treat `GLOSSARY.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Put ADRs to the owner sparingly

An ADR records an architectural decision: one that changes a quality attribute of the system, such as its availability, performance, security or cost, and binds the whole system or a core component. A decision that is only important, or only hard to change, is not architectural. Before you decide, read What is architectural, Significance criteria and What is never an ADR in [ADR-FORMAT.md](./ADR-FORMAT.md).

Only put a decision to the owner as an ADR, in a capture question, when all five are true:

1. **The owner's answer to an architecture question**: a question about the parts of the system and how they talk, the `architecture` scope of the `LEDGER.md` of `idea-to-code:grilling`. An answer to a product question or a program-design question, and a choice of your own, never becomes an ADR.
2. **A quality attribute**: you can name the quality attribute that the decision changes, and in which direction. The `facing` and `to achieve` parts of its Y-statement hold a real quality.
3. **System scope**: you can name the parts that it binds: the whole system, a core component, or an interface between parts. A decision inside one part, behind an interface that it does not change, fails.
4. **Significance**: one of the Significance criteria in [ADR-FORMAT.md](./ADR-FORMAT.md) holds, and you can give one sentence of evidence for it.
5. **A real trade-off**: two or more options solve the same problem at the same level, and the owner chose one for stated reasons.

A decision of a kind in What is never an ADR fails, even when the five seem to hold. When any test fails, offer no ADR. The decision stays in the record of decisions, and the propose step writes it into the change: into its `design.md`, and, where it states how the system behaves, as a requirement of a spec.

The capture question shows the evidence of tests 2 to 5 in its background: the quality attribute, the parts, the criterion with its sentence, and the options. The owner then judges whether the decision is architectural. One ADR holds one decision: when one answer settles several architectural decisions, offer one ADR for each.

A decision that binds more than one repo is not an ADR. Follow the `Cross-repo decisions:` of `## Decision records` (default: the decision is not written into this repo: name it to the owner as an open next step). An ADR may record this repo's own rule that follows from it.

On the owner's yes, write the ADR in the form of [ADR-FORMAT.md](./ADR-FORMAT.md), into the ADR folder: the `ADR folder:` of `## Decision records` (default: `adr/` where it exists). Then follow After a write. Never create the ADR folder, whether `adr/`, `docs/adr/` or the folder that point names. With the value `none`, or with no point and no `adr/` folder, the repo has no ADR folder. A folder of the same name inside a context's folder holds that context's ADRs. To change an ADR that exists, follow Changing an ADR in [ADR-FORMAT.md](./ADR-FORMAT.md).

In a repo with no ADR folder, write the same decision, on the owner's yes, into the decision home: the place that the `Decision home:` of `## Decision records` names for decisions a future maintainer needs (default: no decision home), in that place's form. Never write it only into the change's design: that is archived with the change. With no ADR folder and no decision home, the capture question offers a new reference file of the repo, with one line that names it. On the owner's yes, write both. That line is the key `rules.decision_records.decision_home` of `i2c.yaml`, so that the next decision finds the file. Where the repo holds no `i2c.yaml`, write the reference file only, and name the key and its value in your report, for the setup of the repo.

### After a write

These rules hold for every file that this skill writes: a term, an ADR, or a decision in the decision home. Write each one as soon as the owner says yes.

Where the file goes depends on the step of the session. Inside a run (a step command of the flow printed its `Run folder:` line in this session, as the `RUN.md` of the `idea-to-code:grilling` skill says), the step is the step command that printed that line last, also after that command has ended.

In explore, and in propose until propose has written the captures (its step 7), write a capture and change no file of the repo: the capture waits in the run folder while propose can still write it. A capture in `captures/` is one Markdown file. Its first line is `Target: <path of the repo file>`, or `Target: ADR folder` for a decision record, and the rest is the text in the form of that file: the entry of a term, the whole ADR with no number, the text of a decision for the decision home. One capture holds the text for one file, so a new decision home and its `Decision home:` line are two captures. Create the folder with `mkdir -p "<run folder>/captures"`, and name the file after the term or the decision in kebab-case, for example `captures/upload-retry.md`. When that name exists, take another. Propose writes each capture into its target, and the build asks the owner whether its first commit carries the files that propose wrote. Done when the capture file exists and its first line is its `Target:` line.

In propose after that step, in build and in verify, and outside a run, write the file into the repo at once, because no later step reads `captures/`. Inside a read-only step, such as the repo's `openspec-explore` skill on its own, pause that step for the write and resume it after. Commit the file only when the owner asks.

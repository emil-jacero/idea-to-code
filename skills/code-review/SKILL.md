---
name: code-review
description: "Review a diff against this repo's written standards and a code-smell baseline. Use once in each verify run, or when the user asks for a review of a branch, a PR or the changes since a fixed point."
---

One-axis review of the diff between `HEAD` and a fixed point: does the code follow this repo's written standards? It runs in one sub-agent with a fresh context window, so the diff is read without the context that wrote it. During verify it runs once in each verify run: the repo's `openspec/verify.md` calls it, and in a repo without that file the verify command, `/idea-to-code:verify`, loads it. Outside verify, it runs on any branch. Whether the code matches its spec, and whether it adds behaviour the spec and tasks did not ask for, is verify's check, not this skill's.

## Project rules

Outside the four step commands (explore, propose, build and verify), first look for an old place: a rules section of the six in the repo guide (`AGENTS.md`, else `CLAUDE.md`) or in its rules file, the `Rules file:` line, or a command line or a gate line outside `i2c.yaml`. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. In a repo with no `i2c.yaml` and no old place, go on with the defaults of this skill. Inside a step command, the command made this check at its start.

Before you list the standards sources, read the sections `rules.written_standards` and `rules.decision_records` in the `rules` block of `i2c.yaml` at the root of the repo.

The rest of this skill names a rule by its section heading and its label. `## Written standards` is `rules.written_standards`, a list of paths inside the repo with no label. `## Decision records` is `rules.decision_records`. A label is the key of the same words in snake case, under its section: the `ADR folder:` of `## Decision records` is `rules.decision_records.adr_folder`.

A key replaces only the default of the same label, and the value `none` switches that default off. An absent key keeps the default of this skill, and so does an absent section. Each item of the list `added` of a section is an added rule: follow it as written. An added rule wins over a default of this skill that has no label. A default that has a label changes only through its key. Each item of the list `read` of a section is a pointer line: open its `file` only before its `before` task. Read a section under `rules.own` only when a rule of the project points at it. The flow rules of this skill hold in every repo: a rule of the project adds to them and never removes one.

When a path that a rule of the project names is not in the repo, stop and put it to the owner as one question in the form of the `idea-to-code:grilling` skill. The question offers three options: correct the rule (fix or remove the path), create the file, or stop. The recommended option is to correct the rule. It never offers to go on without the file.

In your report, write one line that starts with `Project rules:` and names `i2c.yaml` with each section of it that you read (for example `Project rules: i2c.yaml rules.written_standards`), or write `Project rules: defaults`.

## Process

### 1. Resolve the repo

When `parts.many_repos` is `off` in `i2c.yaml`, the work is in the current repo: ask no question on the repo. Otherwise first resolve the repo the work is about. Run every git and file command from the root of that repo. In a lone clone, that is the current repo.

### 2. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, the default branch, `HEAD~5`, etc.). When verify called you without one, use the merge-base with the branch the work merges into (the default branch, unless the branch was cut from another long-lived branch such as a maintenance branch) and ask nothing. Otherwise, with none given, put it to the owner as one question in the form of the `idea-to-code:grilling` skill, with that merge-base as the recommended option.

Capture the diff command once: `git diff <fixed-point>...HEAD` (three-dot, so the comparison is against the merge-base). Also note the list of commits via `git log <fixed-point>..HEAD --oneline`.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. When the fixed point does not resolve or the diff is empty, stop here: report it, start no sub-agent, and when verify called you, hand that back as the result.

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When the repo guide (`AGENTS.md`, else `CLAUDE.md`), `openspec/config.yaml`, `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists in the repo, it must be on the list, and so must the repo's glossary (`GLOSSARY.md`, or the glossary file the repo guide names) and the ADRs in the `ADR folder:` of `## Decision records` (default: `adr/` where it exists) that cover the area the diff touches, where they exist. Every file that the repo's `## Written standards` section lists must be on the list too: that section adds to this default list and never shortens it. Read only files inside the repo.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs no caller in the diff or the repo has yet. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Start the sub-agent

Start one sub-agent in the foreground and wait for its report. If you are already a sub-agent, apply the brief below yourself instead.

**Standards sub-agent prompt** should include:

- The full diff command and commit list.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule). When the diff breaks one rule in several places, list each place, not only the first; (b) any baseline smell you spot: name it and quote the hunk; and (c) each commit message of the listed commits that breaks the commit rules of the repo (the section `rules.commit` in the `rules` block of `i2c.yaml` at the root of the repo, else the defaults of the `idea-to-code:commit` skill): name the commit, quote its title and cite the rule. Report such a breach as a Past commit finding. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces. This review has one axis: breaches of the listed files, and baseline smells. Do not report whether the code matches a spec, or whether it adds behaviour the spec and tasks did not ask for. Another check does that. A breach of a rule in a listed file stays a finding. A step that the flow itself skips by its own rule is no breach: the check command does not run before a tests commit (a commit with a `Tests-For` trailer), so `commands.check` in `i2c.yaml` is no standard that such a commit breaks. Under 400 words. Do not invoke the `idea-to-code:code-review` skill or start more agents: do this review yourself."

### 5. Report

Present the report under a `## Standards` heading, verbatim or lightly cleaned. Put the `Project rules:` line directly under that heading. End with a one-line summary: the number of findings and the worst one, if any. When verify called you, hand the report back to verify.

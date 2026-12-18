---
name: code-review
description: "Review a diff with two briefs: this repo's written standards, and smells, test smells and CWE weaknesses. Use on every pass of a verify run, or when the user asks for a review of a branch, a PR or the changes since a fixed point."
---

Review of the diff between `HEAD` and a fixed point with two briefs: the standards brief asks whether the code follows this repo's written standards, and the smell brief asks which smells, test smells and CWE Top 25 weaknesses the change holds. Each brief runs in a sub-agent of its own with a fresh context window, so the diff is read without the context that wrote it. During verify, the verify command, `/idea-to-code:verify`, loads it and starts each brief as a reader of its own on every pass of a run, with or without an `openspec/verify.md` in the repo. Outside verify, it runs on any branch. Whether the code matches its spec, and whether it adds behaviour the spec and tasks did not ask for, is verify's check, not this skill's.

## Project rules

Outside the four step commands (idea, build, verify and ship), first look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. In a repo with no `i2c.yaml` and no old place, go on with the defaults of this skill. Inside a step command, the command made this check at its start.

Before you list the standards sources, read the sections `repo.rules.written_standards` and `repo.rules.decision_records` in `i2c.yaml` at the root of the repo.

The rest of this skill names a rule by its section heading and its label. `## Written standards` is `repo.rules.written_standards`, a list of paths inside the repo with no label. `## Decision records` is `repo.rules.decision_records`. A label is the key of the same words in snake case, under its section. The ADR folder is no label of that section: it is the place `repo.adr_folder`.

A key replaces only the default of the same label, and the value `none` switches that default off. An absent key keeps the default of this skill, and so does an absent section. Each item of the list `added` of a section is an added rule: follow it as written. An added rule wins over a default of this skill that has no label. A default that has a label changes only through its key. Each item of the list `read` of a section is a pointer line: open its `file` only before its `before` task. Read a section under `repo.rules.own` only when a rule of the project points at it. The flow rules of this skill hold in every repo: a rule of the project adds to them and never removes one.

When a path that a rule of the project names is not in the repo, stop and put it to the owner as one question in the form of the `idea-to-code:grilling` skill. The question offers three options: correct the rule (fix or remove the path), create the file, or stop. The recommended option is to correct the rule. It never offers to go on without the file.

Write one line that starts with `Project rules:` and names `i2c.yaml` with each section of it that you read (for example `Project rules: i2c.yaml repo.rules.written_standards`), or write `Project rules: defaults`.

## Process

### 1. Resolve the repo

First resolve the repo the work is about. Run every git and file command from the root of that repo. In a lone clone, that is the current repo. In a workspace, `WORKSPACE.md` of the `idea-to-code:grilling` skill names it.

### 2. Pin the fixed point

In verify, the pass gives the range of its commits: the readers read it, and this step only confirms that it resolves and holds a diff. Otherwise whatever the user said is the fixed point (a commit SHA, branch name, tag, the default branch, `HEAD~5`, etc.). When verify called you without one, use the merge-base with the branch the work merges into (the default branch, unless the branch was cut from another long-lived branch such as a maintenance branch) and ask nothing. Otherwise, with none given, put it to the owner as one question in the form of the `idea-to-code:grilling` skill, with that merge-base as the recommended option.

Capture the diff command once: `git diff <fixed-point>...HEAD` (three-dot, so the comparison is against the merge-base). Also note the list of commits via `git log <fixed-point>..HEAD --oneline`.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. When the fixed point does not resolve or the diff is empty, stop here: report it, start no sub-agent, and when verify called you, hand that back as the result.

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When the repo guide (`AGENTS.md`, else `CLAUDE.md`), `openspec/config.yaml`, `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists in the repo, it must be on the list, and so must the repo's glossary (the file of `repo.glossary` in `i2c.yaml`, else `GLOSSARY.md` or the glossary file the repo guide names) and the ADRs in the repo's ADR folder (`repo.adr_folder` in `i2c.yaml`) that cover the area the diff touches, where they exist. Every file that the repo's `## Written standards` section lists must be on the list too: that section adds to this default list and never shortens it. Read only files inside the repo.

## The two briefs

The two briefs are independent: each reads the whole diff and answers for itself. Fill each `<placeholder>`. In verify each is the second part of the prompt of a reader, after Every brief of [READERS.md](../slice-build/READERS.md); the check of the standards brief is `code_review` and the check of the smell brief is `smell`. Where the prompt holds the record commands of Every brief, the reader records with them and replies with its ids. Outside verify there are no records: each reader replies with its items under the three headings `Findings`, `Leads` and `Outside the change`, each item with its place and its one-sentence why.

### The standards brief

Your check is `code_review`. Read the diff and these standards sources: `<standards sources>`. Report, per file or hunk where relevant: (a) every place the diff violates a documented standard, as a finding that cites the standard (file and rule); when the diff breaks one rule in several places, list each place, not only the first; (b) each commit message of the listed commits that breaks the commit rules of the repo (the section `repo.rules.commit` in `i2c.yaml` at the root of the repo, else the defaults of the `idea-to-code:commit` skill): name the commit, quote its title and cite the rule, as a Past commit finding. The length of a title is a guideline of the commit skill and never a finding: report no commit for it, in any repo. Skip anything tooling enforces. This brief has one axis: breaches of the listed files. Do not report whether the code matches a spec, or whether it adds behaviour the spec and tasks did not ask for, and do not judge smells: other checks do that. A breach of a rule in a listed file stays a finding. A step that the flow itself skips by its own rule is no breach: the check command does not run before a tests commit (a commit with a `Tests-For` trailer), so `repo.commands.check` in `i2c.yaml` is no standard that such a commit breaks. Mark the check with `done` and put `<Project rules line>` in its `--note`. Do not invoke the `idea-to-code:code-review` skill or start more agents: do this review yourself.

### The smell brief

Your check is `smell`. Read in full each file that the diff touches, not the hunks alone, and for a test file also the code that the test calls, in a file that the diff does not touch too: read it before you judge the test. Judge the code of the change against three lists. Each match is a judgement call and never a hard violation: name it with its list ("possible Feature Envy") and quote the hunk.

**Fowler's 24 smells** (_Refactoring_, 2nd edition, ch.3):

- Mysterious Name: a name that does not reveal what the thing does or holds.
- Duplicated Code: the same logic shape in more than one place.
- Long Function: a function that is hard to take in at one glance, or whose parts need comments to say what they do.
- Long Parameter List: a function with so many parameters that a call is hard to read.
- Global Data: data that any code can change from anywhere.
- Mutable Data: data that changes where a copy or a constant would do.
- Divergent Change: one module edited for several unrelated reasons.
- Shotgun Surgery: one logical change forces scattered edits across many files.
- Feature Envy: a function that reaches into another object's data more than its own.
- Data Clumps: the same few fields or parameters keep travelling together.
- Primitive Obsession: a primitive or string standing in for a domain concept.
- Repeated Switches: the same `switch` or `if`-cascade on the same type in several places.
- Loops: a loop where a pipeline of operations reads better.
- Lazy Element: a function, class or module that does too little to earn its place.
- Speculative Generality: abstraction, parameters or hooks for needs that no caller in the diff or the repo has yet.
- Temporary Field: a field that holds a value only in some cases.
- Message Chains: long `a.b().c().d()` navigation that the caller should not depend on.
- Middle Man: a class or function that mostly delegates onward.
- Insider Trading: modules that trade data behind the scenes, with too much coupling.
- Large Class: a class that does too much or holds too many fields.
- Alternative Classes with Different Interfaces: two classes that do the same job under different interfaces.
- Data Class: a class that holds fields and nothing else, with its data worked on from outside.
- Refused Bequest: a subclass that ignores or overrides most of what it inherits.
- Comments: a comment that makes up for unclear code, where a rename or an extraction would say it.

**Test smells** (van Deursen and others, Meszaros, tsDetect): Mystery Guest (a test that depends on an external file or resource that it does not show), Resource Optimism (a test that assumes a resource is there), Test Run War (tests that share a resource and fail when they run side by side), General Fixture (a set-up wider than each test needs), Eager Test (one test that checks several behaviours), Lazy Test (several tests that check the same behaviour), Assertion Roulette (several assertions with no message to tell them apart), Indirect Testing (a test that reaches its target through another object), For Testers Only (production code that only a test uses), Sensitive Equality (a check on a string that a format or `toString` makes, which breaks on a small change), Test Code Duplication, Conditional Test Logic (a branch or loop in a test), Empty Test, Ignored Test, Unknown Test (no assertion), Magic Number (a bare number in an assertion), Sleepy Test (a sleep to wait for a result), Redundant Print, Duplicate Assert, Exception Handling (a test that catches an exception where the framework can expect it).

**The CWE Top 25** of 2025 (MITRE, https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html), judged on the touched code and the code it calls: CWE-79 cross-site scripting, CWE-89 SQL injection, CWE-352 cross-site request forgery, CWE-22 path traversal, CWE-78 OS command injection, CWE-306 missing authentication for a critical function, and the other entries of that list. The authorization entries (CWE-862, CWE-863, CWE-639) need the access rules of the whole system: judge them only where the diff shows the missing check.

What each match becomes:

- A smell or a test smell in the change is a lead: `--kind lead --type code` for a smell of code and `--type test` for a smell of a test, with `--where`. A lead starts no fix round.
- A weakness of the CWE Top 25 in the change is a finding: `--kind finding --type security --cites CWE-<n>`, also where it is a smell of code or of a test too. A shell command built from a value that a caller gives, with no quoting, is `CWE-78`. The fix round fixes it.
- What you find in the files you read, in lines that the change did not touch, is an item outside the change: `--kind outside` with its `--type` (`code`, `test` or `security`). Debt next to the change is such an item.
- A documented repo standard wins: where it endorses what a smell would flag, record nothing. Skip anything tooling already enforces.

Do not judge whether the code matches a spec or adds behaviour that nobody asked for, and do not report a breach of a written standard: other checks do that. Mark the check with `done`, also when you found nothing. Do not invoke the `idea-to-code:code-review` skill or start more agents: do this review yourself.

## Run and report

Start the two readers side by side in the foreground, each with its own brief, and wait for both. They run at the size `large`; [MODELS.md](../grilling/MODELS.md) holds the model of that size, and you name no model. In verify, the verify command starts them, each with Every brief and its brief, and the report is the one that `findings.py report` prints; this skill reports nothing more. Outside verify, start them yourself with the diff command, the commit list and, for the standards brief, the standards sources from step 3. If you are already a sub-agent, apply both briefs yourself instead.

Outside verify, give one report with both briefs: a `## Standards` heading with the `Project rules:` line directly under it and the findings of the standards brief, then a `## Smells` heading with the findings, the leads and the items outside the change of the smell brief, verbatim or lightly cleaned. End with a one-line summary: the number of findings and the worst one, if any.

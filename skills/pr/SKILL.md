---
name: pr
description: "Pull request rules: the title, the body, the draft after the plan gate, the push of the working branch, Ship and the merge. Use before you push a working branch, open, edit or mark ready a pull request, or merge one."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

## Project rules

Outside the four step commands (idea, build, verify and ship), first look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. In a repo with no `i2c.yaml` and no old place, go on with the defaults of this skill. Inside a step command, the command made this check at its start.

Before you write a pull request body, read the sections `repo.rules.pull_request`, `repo.rules.release` and `repo.rules.merge` in `i2c.yaml` at the root of the repo. Also read the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`): the text rules stay there, because a harness loads only the repo guide at session start. A point of that section is a line that starts with its label and a colon. A heading that differs only in letter case is the section: report it.

The rest of this skill names a rule by its section heading and its label. `## Pull request rules` is `repo.rules.pull_request`, `## Release rules` is `repo.rules.release`, and `## Merge rule` is `repo.rules.merge`, one text with no label. A label is the key of the same words in snake case, under its section: the `Word cap:` of `## Pull request rules` is the key `word_cap` of `repo.rules.pull_request`. The value of that label is the word number of a body: an indicator, no hard rule (The body). `## Text rules` and its labels stay in the repo guide.

A key replaces only the default of the same label, and the value `none` switches that default off. An absent key keeps the default of this skill, and so does an absent section. Each item of the list `added` of a section is an added rule: follow it as written. Every line of `## Text rules` that starts with no label is an added rule too. An added rule wins over a default of this skill that has no label. A default that has a label changes only through its key or its point. Each item of the list `read` of a section is a pointer line: open its `file` only before its `before` task. Read a section under `repo.rules.own` only when a rule of the project points at it. The flow rules of this skill hold in every repo: a rule of the project adds to them and never removes one.

When a path that a rule of the project names is not in the repo, stop and put it to the owner as one question in the form of the `idea-to-code:grilling` skill. The question offers three options: correct the rule (fix or remove the path), create the file, or stop. The recommended option is to correct the rule. It never offers to go on without the file.

In your report, write one line that starts with `Project rules:` and names `i2c.yaml` with each section of it that you read, and the file of the repo guide when you read its `## Text rules` (for example `Project rules: i2c.yaml repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules`), or write `Project rules: defaults`.

## Steps

1. Load the `idea-to-code:commit` skill.
2. Write the title, then the body.
3. Check the text, by the **Done when** line of Sections.
4. Run the push check, then push.
5. At the plan gate, open the draft pull request. At Ship, mark it ready for review, then apply Merge.

Sections holds the rule of each step. Draft and Ship says what each moment adds.

## The body

The word number of a body is the `Word cap:` of `## Pull request rules` (default: 250). It is an indicator: the prose of the body aims at no more words than that. Take the count from the command that Sections names, never from reading. Name the number that the command printed in your report at every count, and when it is over the word number, say so and go on. What does not count is the `Not counted:` of `## Pull request rules` (default: fenced code, URLs, trailer lines and the breaking footer block). Write the body in the `Style:` of `## Pull request rules` (default: short sentences, one idea each, active voice, no hedging). The `Exempt:` of `## Pull request rules` names the bodies that its points do not bind (default: no exempt body). Write only what the diff and the title cannot tell the reviewer: why, when the reason is not visible; where to look first, when the diff is large; the risk; what the reviewer must do (a migration, a dependency bump, a manual check). Add every line a repo rule puts in the body: the `Required lines:` of `## Pull request rules` (default: no required line), and each line that `openspec/config.yaml` asks for in the body. Link the OpenSpec change (after the archive commit, its folder under `openspec/changes/archive/`) instead of restating it. Never write a list of the commits, a "Not in this change" section unless someone asked, a list of tests or gates (name a test only when the reviewer must act on it), a file-by-file walkthrough, a restatement of the title, a summary of what the code plainly does or a generated checklist.

The body of the pull request of a run starts with the note box and nothing above it. Take the box from `python3 <plugin root>/skills/context/context-print.py block --run "<run folder>"` (`context-print block`), with `<run folder>` the run folder that the step command found. Its second line is `> **Thread:** <thread name>` when the log holds a thread, and `> **Run:** <run name>` when it holds none, as with `global.plannotator` off. Paste its two lines above the Summary section as they print, and never write the box by hand. Run it before you write the body, at the draft and again at Ship. For a part after the first of a cut run, first find the pull request of the part before with `gh pr list --head <after> --state all --json number --jq '.[0].number'`, where `<after>` is the `after` of the newest `part` event in `log.jsonl`, and pass the number as `context-print block --run "<run folder>" --after-pr <number>`. The words of the box do not count toward the word number. A pull request outside a run (no run folder) has no box.

Use this template. Every section is optional, except the squash footer under a `!` title:

```markdown
## Summary

<optional: why, when the reason is not visible; then a visual only when it shows where to look first>

## Risk

**Reversible:** <yes or no>

<optional: more detail>

**What breaks if this is wrong:** <one sentence, and what the change does not cover>

<optional: what else can break>

## Reviewer action

<optional: what the reviewer must do>

## Squash footer

<only when the title has `!`: the exact footer in a fenced text block, last in the body>
```

## Sections

Use the user's domain language from the repo's glossary (the file of `repo.glossary` in `i2c.yaml`, else `GLOSSARY.md` or the glossary file the repo guide names).

The title of the pull request takes the title form of the repo's `## Commit rules`. The `idea-to-code:commit` skill holds that form: load it, and write the title by its rules for the title of a commit. Load that skill before you write the title or the body. A stop that the `idea-to-code:commit` skill puts on the repo's rules (the value `none` on a ban label, or a path that is missing) stops this skill too, before you write the title and the body.

The title and the body never carry a session ID, a session link, a "Generated with" footer, or a model or version name in an attribution or signature line. The only attribution line is the `Attribution:` of `## Text rules` (default: no attribution line). In the title and the body, follow the `Mentions:` of `## Text rules` (default: no `@` before a word, code spans and fenced code included. Glue the `@` to a word (`upload-client@2`) or drop it. Search the text for `@` before it is sent). A bare `@name` never goes in the title or the body: that is a flow rule, and no section removes it. These bans hold against any default of the agent tool that asks for such a line. Only the owner, in this session, lifts one.

Before each push of an OpenSpec change, load the `idea-to-code:owner-gate` skill and run its push check; the archive commit of Ship is the one exception, which the stage Archive of the `idea-to-code:ship` skill pushes with no check, because the merge test and `ship.py unseen --change`, which Ship runs before the archive, stand in its place. Push the working branch only with a lease push (`git push --force-with-lease origin <branch>`), never with `--force` or `-f`. Never push to the default branch. When a hook blocks a command, put it to the owner as one question in the form of the `idea-to-code:grilling` skill. Never work around the hook.

Before you create or update the PR, count the prose words with a command, never by reading (`sed -e '/^```/,/^```/d' -e '/^>/d' <body file> | wc -w` on the file that holds the body: it cuts the fenced code blocks and the lines of the note box) and search the title and body for `@`. **Done when:** the body of a run's pull request starts with the output of `context-print block` and nothing stands above it, the prose words are counted by the command (the box and the code blocks left out), your report names the number that it printed, a count over the `Word cap:` is said as over it, no bare `@` is left, every required line is there, and a body under a `!` title ends with its squash footer block.

### Summary

Add a visual only when the diff is large or the load-bearing part is buried. Then read [VISUALS.md](VISUALS.md) and pick the smallest view that shows the reviewer where to look first. Never repeat what the diff view shows. For a visual change, a screenshot can be that view.

### Risk

Say if the change is reversible. A change that is cheap to roll back is lower risk. A destructive action or a decision that is hard to reverse is not reversible.

Then say in one sentence what breaks if the change is wrong (for example a layout shift or a break for the consumers of an API), and what the change does not cover.

### Reviewer action

Write each action as an order, one imperative per sentence: "Run the migration script again."

### Squash footer

When the title has `!`, end the body with the exact squash footer in a fenced `text` block. Nothing follows the block. This block is the breaking footer block that `Not counted:` names. It is a flow rule: it holds in every repo, and no section removes it. A breaking PR waits for the owner's approval. How the footer then reaches the default branch is the `Squash commit:` and the `Breaking footer:` of `## Release rules` (default: whoever merges a breaking pull request gives the text of the footer block as the squash commit message. The footer stands in the footer block of the pull request body, not in a commit body). Give the text without the fence lines. By that default, the merge command is `gh pr merge <n> --squash --body-file <file>`. The file holds that text and nothing else. Write it in the repo root, add it to no commit, and delete it after the merge. With the merge button, paste the same text into the commit message box. By the default of `Not counted:`, the block does not count toward the word number, because it is quoted commit text.

Start the footer with `BREAKING CHANGE:` and say what broke and how a consumer migrates. Write it by the rules of a commit body, which the `idea-to-code:commit` skill holds: no bare `@name` (the `@` rule above), and no line shape that the `Body traps:` of `## Release rules` names (default: no body trap).

Example: for the title `feat(upload)!: rename the name field to filename`, the body ends like this:

````markdown
## Squash footer

```text
BREAKING CHANGE: the upload request field name is now filename, with the same value.
Clients rename the field in each request; nothing else changes.
```
````

## Draft and Ship

At the plan gate, the `idea-to-code:owner-gate` skill sends you here: run steps 1 to 4, then create the draft with `gh pr create --draft`. The draft holds only the change folder and the files that the write stage wrote from captures, because its diff is the plan commits. Give the draft the title of the change as it will merge (its type and `!` from the change folder), not the title of the plan commit. Its body starts with the box, then gives the why and links the change folder; Risk and Reviewer action wait for Ship. The pull request stays a draft until Ship.

A change that is part of a tracking item ends its body with `Part of <item URL>` as its last line, before a squash footer when the title has one. At the draft, the session adds the change name and the link of the pull request to the line of its repo in the item, by Join an item of the `ITEM.md` of the `idea-to-code:tracking` skill, which reads the body of the item first.

At Ship, run steps 1 to 4 for the built diff, and write the body before the push of the stage Push and checks: run `context-print block` again and keep the box first, write the body from the built diff of the working branch, the build report and the verify report in the change folder, so that it tells what the built diff does, check the title against the built change, and run the Done when check again. Then Ship marks the draft ready for review with `gh pr ready`, the last act before Merge. Ship marks the draft ready only after the archive commit and the green or absent checks of its push, and only while the head of the branch is that archive commit. Before the result gate has its outcome, no pull request is marked ready.

## Merge

After the PR is marked ready, apply the `## Merge rule` of the repo's rules (default: the owner merges, and the agent merges no pull request). A breaking PR waits for the owner's approval under every merge rule. When the rule lets the agent merge, the agent merges only a PR that it opened, whose head is the archive commit that Ship made, with nothing unseen since the approved commit of the final review, only after every required check is green, verify has passed, every review finding on the PR is closed and the title and the body keep the text rules above (the bans, the attribution line and the mentions). It uses a plain squash merge that bypasses no protection of the host. Then give the owner the link to the pull request. Under the default merge rule, say that the owner merges.

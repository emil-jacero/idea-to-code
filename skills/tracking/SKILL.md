---
name: tracking
description: Find and pick an open tracking item. The user invokes it to list the open tracking items of the tracker and to pick the next step of one.
---

# Tracking

A tracking item is one issue on the git host that names the repos of one piece of work, in merge order. `ITEM.md`, beside this file, holds the form of an item and how the agent writes it. Read it before you write an item.

The skill runs only when the user invokes it or asks for the list of open items. No session lists the items at the start of a session: no hook and no first act of a worker names it.

## Find the open items

The tracker is `workspace.tracker` in a workspace and `repo.tracker` in a repo, read from `i2c.yaml`; its `place` is the repo of the issues.

With no tracker, the skill says that the folder names no tracker and lists nothing.

Run, with the `place` of the tracker:

```
gh issue list --repo <place> --state open --search '"Repos, in merge order" in:body' --json number,title,url,body
```

## Read each item

Each item shows its title, its link and its count of ticked lines, as `<n> of <m> repos merged` (such as `2 of 5 repos merged`), counting the lines of `## Repos, in merge order` that hold `- [x]` against all of them.

For each linked pull request of a line, run:

```
gh pr view <link> --json state
```

A line whose pull request is `MERGED` and that is not ticked is shown as merged, next to its item.

## In a repo

In a repo the list holds only the items with a line of that repo.

The repo of a line is the folder name of the repo's main checkout.

## The pick

The user picks one item. A merged line that is not ticked is offered for a tick first, by Tick and close of `ITEM.md`; the skill ticks it only on the owner's yes.

Then take the first line in merge order whose pull request is not merged.

When the line names no change, start `/idea-to-code:idea` in the repo of the line, with the line as the idea and its `Part of` line.

When the line names a change with an open draft pull request, start `/idea-to-code:build <change>` in that repo.

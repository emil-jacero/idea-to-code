# Work in a workspace

A **workspace** is a folder that holds child repos. A folder is a workspace when the folder that the session starts in holds an `i2c.yaml` with the block `workspace`. Read this file when a step command starts in such a folder: the idea, build, verify and ship commands read it first, because a child repo that runs in `agy` never reads a guide above its git root.

## Where the work goes

Name the place of the work before the checks of the start and before any other write. Build, verify and ship name the repo that holds the change; the Idea phase names the repo, the store or the run that the idea belongs to (Sort an idea).

- Run the check script and the other checks of the start at the root of the repo of the work.
- Run every git and file command in the repo of the work, from its root.
- Make each commit from the root of that repo.
- The Idea phase names the place before it runs any git command, so that a workspace folder that is no git repo works.

When the place of the work is unclear, for example when an idea fits two child repos equally, ask the owner one question that names both repos, before any write. Put it in the form of the `idea-to-code:grilling` skill, with the repos that fit as its options.

## Sort an idea

The Idea phase sorts an idea that starts in a workspace into one of three places:

- An enhancement, a major feature of several repos, goes to the OpenSpec store that `workspace.openspec_store` names, and the session names that store as the place of the work.
- One change in one repo goes to that repo, and the Idea phase runs there with the repo's own `i2c.yaml`. The run is a run of that repo, with its own run folder. The change folder is written in that repo.
- Work of several repos that is no enhancement becomes one run of the workspace.

With no `workspace.openspec_store` in the workspace file, the sort offers no store.

## A run of the workspace

A run of the workspace has its own run folder, ledger and thread (`RUN.md` holds the run folder, and The thread of a run of the workspace there holds its name). Its Idea phase grills only what spans the repos: the intent, the repos, their order and what passes between them. The run writes no change folder. It writes no file of a repo.

The run ends with the repos in merge order and one idea line for each. Each line starts the Idea phase of one change in its repo, with the idea for that repo.

With `workspace.tracker` in the workspace file, the run writes one tracking item. The run shows the owner the list of repos in merge order, and the item goes to the place of the tracker. The run writes the item by Write an item of the `ITEM.md` of the `idea-to-code:tracking` skill only after the owner approves the list, and it writes no item before that. Then each idea line ends with the item: `<repo>: <idea> · Part of <item URL>`. The run then makes the Board initiative of the item, one initiative for each item, named by its title, as The Board in the `idea-to-code:inbox` skill says.
With no `workspace.tracker`, the run writes no item, and it ends as above: the idea lines go to the owner in the thread of the run.

The repos run one at a time, in that order. The session names the first line as the next run. It starts no run of a second repo before the change of the first has ended.

## What a run writes into a workspace

A workspace stores no term and no decision. No skill of a run writes or commits a file of the workspace folder itself; the child repos inside it keep their own commits. The run folder of a run of the workspace stands outside the workspace. Setup is the only writer of the files of a workspace, and the owner commits the files that setup writes into a workspace.

A decision that binds several repos goes to the OpenSpec store of the workspace, to a tracking issue, or nowhere when it needs no record. A term that several repos use goes to the glossary of each repo that uses it: the session names the term for each of those glossaries and writes nothing into the workspace.

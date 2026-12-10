# Workspace and repo: the settled design

Settled in the thread `idea-to-code/workspace-vs-repo` on 2026-12-09. Nothing here is built. It is the input of three changes, in the order of section 9. Comment on any line.

**Names:** the names of the owner's other projects are replaced in this copy: `repo-a`, `repo-b`, `folder-c`, `folder-d` and `example-platform` stand for them.

**Changed since draft 3:**

- Your three answers are in. A tracking item lives on the git host or in a file, behind one form. `global` holds the keys that mean the same in both kinds, and the workspace wins. The keys of a repo move under `repo` in a change of its own, first.
- The key of the store is `workspace.openspec_store`.
- The `tracker` key arrives with the third change, so the second change is complete without it.
- Section 9 lists what the Idea phase of each change still has to settle. Section 11 lists what I did not check.

## 1. The words

| Word | What it is |
|---|---|
| Workspace | A folder that holds the checkouts of several repos, each with its own git history. It holds no product code of its own. It may be a git repo or a plain folder. A monorepo is one repo, not a workspace. |
| Workspace file, repo file | The `i2c.yaml` of a workspace, and the `i2c.yaml` of a repo. |
| Enhancement | A major feature of several repos. Its design record is one entry in the OpenSpec store. |
| OpenSpec store | A standalone OpenSpec repo that holds the entries of enhancements. `enhancements/` in `example-platform` is one. |
| Tracking item | The record of one piece of work that spans repos, or is bigger than one change, and is no enhancement. An epic is one. |
| Place | A path or a repo that a key of the workspace file names. A present key names the place. An absent key means: none. |

## 2. What you decided

| # | Decision | Your answer |
|---|---|---|
| 1 | What a workspace is for | It routes work to a repo. It holds the terms and decisions that several repos share. It holds the plan of work that spans repos: an entry in the OpenSpec store, or a tracking item. |
| 2 | How a file says its kind | By its block: `workspace` or `repo`, never both. `global` sits beside it. |
| 3 | A workspace that is no git repo | Setup sets it up, for routing and the Plannotator switch. Shared terms and decisions need a git repo. |
| 4 | `parts.many_repos` | Removed. Setup mends the old files. |
| 5 | Where a tracking item lives | An issue on the git host, or a file in a git repo. One form for both, and the `tracker` key says which. |
| 6 | What `global` holds | The keys that mean the same in a repo and in a workspace. The workspace wins over each repo below. |
| 7 | When the keys of a repo move under `repo` | In a change of its own, before the workspace change. |

Your comments, all applied:

- A workspace file holds no key of one repo: no test command, no check command, no test-file pattern, no gate, no commit rule.
- No switch for a shared thing. Each one is a place, as the ADR folder is.
- The store key is `openspec_store`.

Two things that I added and you did not reject:

- The OpenSpec store may be the workspace repo itself (`path: "."`), not only a child repo.
- A plain-folder workspace can name a place inside one of its child repos.

## 3. The config file

A file holds `global`, and then exactly one of `workspace` and `repo`. The check script refuses a file that holds both, and names the key.

```yaml
# i2c.yaml of a workspace (the values of example-platform, as an example)
global:
  plannotator: on
  autonomy: run
workspace:
  glossary: "GLOSSARY.md"        # the file of the terms that several repos share
  adr_folder: "adr/"             # the folder of the decisions that bind several repos
  openspec_store:                # the design record of features of several repos
    id: platform-enhancements
    path: "enhancements/"        # a child repo, or "." when the workspace repo itself is the store
  tracker:                       # where work that spans repos and is no enhancement is tracked
    kind: issues                 # issues: on the git host. files: in a folder
    place: "example-org/.github"
```

```yaml
# i2c.yaml of a workspace with no shared place (folder-c)
global:
  plannotator: on
workspace: {}
```

```yaml
# i2c.yaml of a repo
global:
  plannotator: on
  autonomy: step
repo:
  parts: { specs: on, side_steps: on, check_scripts: off }
  gates: { plan: on, result: on }
  commands: { check: "make check", test: "make test", test_files: ["**/*_test.go"] }
  rules: { merge: "The owner merges." }
```

**The `global` block.** Four keys, the same in both kinds of file:

| Key | Key of today |
|---|---|
| `global.plannotator` | `parts.plannotator`, and `workspace.plannotator` of the file above |
| `global.compaction_hooks` | `parts.compaction_hooks` |
| `global.autonomy` | `agents.autonomy` |
| `global.models` | `agents.models` |

The rule of who wins, per key:

- A key that the workspace file states wins over the same key of each repo one folder below.
- A key that the workspace file leaves out leaves the value of the repo.
- A repo cloned alone uses its own `global` block.
- The check script and the owner gate name the file that a value came from, as they do today for the Plannotator switch.

**The `workspace` block.** Each key is optional. No key is a switch.

- A path counts from the workspace folder. It may point into a child repo, such as `core/GLOSSARY.md`.
- A place must lie inside a git repo: the workspace when it is one, or a child repo. Setup refuses a place with no git history.
- With `tracker.kind: issues`, the place is a repo on the git host. With `files`, it is a folder.

**The `repo` block.** It holds the blocks `parts`, `gates`, `commands` and `rules` of today, with their keys unchanged, apart from the keys that moved to `global` and the removed `parts.many_repos`.

## 4. Where work goes from a workspace

A session that starts in a workspace first names where the work goes. This is the track question of today, moved in front. Today it is asked inside one repo, after the repo is picked.

| The idea is | It goes to | The key that names the place |
|---|---|---|
| an enhancement | the OpenSpec store, as one entry | `workspace.openspec_store` |
| work of several repos that is no enhancement, or work bigger than one change | a tracking item, which ties one change per repo | `workspace.tracker` |
| one change in one repo | that repo. The Idea phase runs there, with the repo's own `i2c.yaml` | the table of repos in the guide |

The plan of work that spans repos is the entry or the tracking item. The code of each repo is still planned and built in that repo, as one OpenSpec change there.

Build and Verify, started in a workspace, name the repo of the change first and run in it. The kind of the file says this, in place of the switch `parts.many_repos`: a repo file means the current repo, with no question.

## 5. The tracking item

**Today.** The reference describes it as one issue on the git host. The skills hold only the question that sorts the work. No skill opens the issue, writes to it or closes it. So this part is to be built.

**The form.** One text, the same in an issue and in a file:

```markdown
# <title>

State: open

<What the work is and why, in one to three sentences.>

## Repos, in merge order

- [ ] core: <what changes there> · change `<name>` · <pull request link>
- [ ] cli: <what changes there>

## Not affected

- portal: <the reason>
```

**The life of an item:**

1. An idea arrives in a workspace session, and the sort of section 4 names it a tracking item.
2. The session grills only what spans repos: the intent, the repos, their order and what passes between them.
3. You approve the list of repos. Then the session writes the item. Without your approval it writes none.
4. Each repo line becomes one run of the Idea phase in that repo, in the order of the list. The item and the line are the idea. The proposal and the pull request of that change name the item, in a `Part of` line.
5. The item gets three kinds of write: a link when a pull request opens, a tick when it merges, and the close after the last tick.

**How you track it:**

- A session that starts in the workspace lists the open items first, each with its count, such as `2 of 5 repos merged`.
- On the Plannotator Board, each item is one initiative, and the card of each repo run sits in it.

**One script.** Several sessions write the same text, one line each. An agent that edits it by hand can overwrite the tick of another session. So one script creates an item, lists the open items and does the three writes, as `ledger.py` does for the ledger. Only the read and the write of the text differ between an issue and a file.

## 6. What setup asks and writes in a workspace

Setup first names the kind of the folder, before any other question:

| What setup finds | Kind |
|---|---|
| An `i2c.yaml` that holds the `workspace` block | workspace, no question |
| No git repo, and child folders that are git repos (`folder-c`) | workspace, one question to confirm |
| A git repo whose child folders are git repos of their own (`repo-a`, `example-platform`) | one question: workspace or repo |
| Anything else | repo, no question |

Then, in a workspace, six questions in place of more than twenty. Each of the last four asks for a place, and "none" is an answer:

1. Plannotator: on or off.
2. The autonomy.
3. The file of the shared terms.
4. The folder of the decisions that bind several repos.
5. The OpenSpec store. Setup recommends a child folder that is a store, when it finds one.
6. The tracker: issues on the git host, files in a folder, or none. This question arrives with the third change.

| Setup writes in a workspace | Setup does not write in a workspace |
|---|---|
| `i2c.yaml` with the blocks `global` and `workspace` | the `repo` block, and so no command, gate or rule of one repo |
| the two sections of section 7 in the guide (`AGENTS.md`) | the build line and the verify line of the guide |
| `CLAUDE.md` with the line that loads `AGENTS.md` | `openspec/config.yaml` and `openspec/verify.md` of a repo |
| the plugin in `.claude/settings.json`, so that a session started here has the skills | |

At its end, setup names each child repo that has no `i2c.yaml`, and the command to run there.

**A workspace that was set up as a repo**, such as `repo-a`, is converted: setup shows each key that it removes, and asks what becomes of the `openspec/` folder: the store of the workspace, or removed.

**Setup in a repo below a workspace** recommends the store and the tracker of the workspace as the values of the repo's own keys. The repo still writes them into its own file, so that a lone clone knows them.

## 7. The two sections of the workspace guide

Setup writes these into the `AGENTS.md` of the workspace. The form follows what `example-platform` and `folder-c` already have by hand. Setup leaves out a row or a line whose place the workspace does not have.

```markdown
## Workspace

This folder is a workspace: it holds the checkouts of several repos, and no code of its own.
Each repo below is its own git repo, with its own guide and its own `i2c.yaml`. Its rules hold inside it.

| Repo | Path | What it is | Work goes here when |
|---|---|---|---|
| core | `core/` | <one line> | <the words that point at it> |
| cli | `cli/` | <one line> | <the words that point at it> |

Before you edit a file, name where the work goes:

1. A major feature of several repos is an enhancement. It goes to the OpenSpec store, `enhancements/`.
2. Work of several repos that is no such feature, or work bigger than one change, becomes a tracking item: <the tracker of the workspace>.
3. One change in one repo goes to that repo. Run `/idea-to-code:idea`, `/idea-to-code:build` and `/idea-to-code:verify` for it: read its guide and its `i2c.yaml`, and run every command from its root.

When the place is still unclear, ask one question.

## Shared terms and decisions

Write a term or a decision here only when no single repo can own it.

| | Here, in the workspace | In the repo |
|---|---|---|
| A term (`GLOSSARY.md`) | Two or more repos use the word, and it must mean the same in each. It names a thing that crosses a repo boundary: a message, a resource of an interface, a role. | Only the code, the specs or the docs of this repo use the word. |
| A decision (`adr/`) | It binds two or more repos, or the interface between them: which repo owns what, a contract, a shared format. | It binds parts inside one repo, also when it follows from a decision of the workspace. |

Why here: a term that two repos each define drifts apart, and a decision written into one repo is not read in a session of the other.

Why not here: a repo must build from its own files when it is cloned alone, and a long shared glossary hides the few terms that really cross repos.

When in doubt, write it in the repo. Move it here on the day a second repo needs it.

A repo's glossary never defines a term of this glossary a second time.
```

## 8. Every key of today's file, and where it goes

| Key of today | Where it goes | Why |
|---|---|---|
| `parts.plannotator`, `parts.compaction_hooks`, `agents.autonomy`, `agents.models` | `global`, in both kinds of file | How a session runs and reaches you. |
| `workspace.plannotator` | `global.plannotator` of the workspace file | The same rule as today: the workspace wins. |
| `commands.*`, `gates.*`, `rules.commit`, `rules.release`, `rules.pull_request`, `rules.merge`, `rules.written_standards`, `rules.own` | `repo`, never in a workspace file | The tests, gates, commits, releases and pull requests of one repo. |
| `parts.specs`, `parts.side_steps`, `parts.check_scripts`, `parts.commit_type_releases` | `repo` | Parts of a run in a repo. |
| `parts.glossary_and_decision_records`, `rules.decision_records.*` | `repo`, for the repo's own terms and decisions | The workspace names its own two places. |
| `parts.enhancement_store`, `parts.tracker_issues`, `rules.tracking` | `repo` | A repo cloned alone must still know its store and its tracker, and OpenSpec reads the store from the repo's own config. |
| `parts.many_repos` | gone | The kind of the file says it. |

## 9. The three changes

Each one is its own run of the Idea phase, in this order. Each list of open points is for the Idea phase of that change, with the way I lean.

### Change 1: the form of the config

In it:

- The blocks `global` and `repo`. Every key of a repo file moves under one of them.
- `parts.many_repos` is removed. The two skills that read it, `slice-build` and `code-review`, read the kind of the file.
- `workspace.plannotator` of the file above becomes `global.plannotator` there. The `workspace` block is accepted with no key.
- The check script, with the map from each old key to its new place. The mend in setup.
- Every key name in the skills, the reference, the specs, the examples and the tests: 545 mentions in 47 files, 17 test files and 33 test fixtures.

Not in it: any new key of the `workspace` block, and any new question of setup.

It breaks every repo that is set up: the check script fails there until setup has mended the file.

Open for its Idea phase:

- Which keys of `global` a repo file must state. I lean to `plannotator` only, as today.
- Whether the mend asks first. A requirement of today says that setup asks before it mends the file of a workspace. I lean to: it shows the moves and asks once.

### Change 2: the workspace

In it:

- Setup names the kind, runs in a plain folder, and has the short path of section 6 with its first five questions.
- The keys `glossary`, `adr_folder` and `openspec_store`, and the rule on a place, in the check script.
- The two sections of the guide. The routing of Idea, Build and Verify from a workspace.
- The domain modeling skill offers the glossary and the decision folder of the workspace, by the rule in the guide.
- The conversion of a workspace that was set up as a repo.

Not in it: the tracking item and its key.

Open for its Idea phase:

- Commits to a workspace that is a git repo: a term, a decision. No key of the workspace file covers them. I lean to the defaults of the commit skill, and no push without your word.
- What the conversion removes in `repo-a` beside the keys: the `openspec/` folder, the twelve generated skills, and the build line and the verify line of the guide.
- The repo key `rules.decision_records.cross_repo_decisions` below a workspace that names a decision folder. I lean to: setup recommends a text that names that folder, and the default stays for a lone repo.

### Change 3: the tracking item

In it:

- The key `workspace.tracker`, the sixth question of setup, and rule 2 of the routing in the guide.
- The form, the script, the `Part of` line, the list at the start of a session, and the Board initiative.

Open for its Idea phase:

- How the list reaches a session at its start: a line in the guide, or a hook of the plugin. I lean to the hook, because a line in a guide is easy to skip.
- The repo keys `parts.tracker_issues` and `rules.tracking`. The first name says issues, and a tracker may now be a folder of files.
- With `files`: who commits the tracking file. I lean to: the script commits it alone, in one commit, and never pushes.
- With `issues`: a public issue must not name a private repo. I lean to: the script stops and asks before it writes such a name.

## 10. Left out, on purpose

- The chief of staff at a workspace root, which starts a worker in a child repo.
- Hard rules in a workspace guide that hold in every repo below, as `example-platform` has them. Claude Code loads them in each child repo. A repo cloned alone lacks them.
- A workspace inside a workspace, such as `folder-d` in `folder-c`.
- How an entry is written in the OpenSpec store. The enhancement store part of today keeps that.

## 11. What I did not check

- **The workspace repo as the store.** The help of `openspec store register` says that it registers "an existing local store", and that `--yes` creates the identity "for a healthy OpenSpec root". I did not run it on a workspace root.
- **The guide of a parent folder in `agy`.** Claude Code loads the `CLAUDE.md` of each folder above the working folder, by its docs. Whether `agy` reads the `AGENTS.md` of a parent folder, I did not check. The routing of a workspace rests on it only for a session started in a child repo.
- **A change started at a workspace root today.** I read from the skill text that its plan lands in the `openspec/` folder of the workspace and its code in a child repo. I did not run it.

# The tracking item

The agent writes a tracking item with `gh`, by the steps below. No script and no hook writes one.

## The item

A tracking item is one issue in the place of the tracker on the git host, and never a file in a folder. Its body has the form below.

```
<what the work is and why, in one to three sentences>

## Repos, in merge order

- [ ] <repo>: <what changes there>
- [ ] <repo>: <what changes there>

## Not affected

- <repo>: <why the work leaves it alone>
```

- The body opens with one to three sentences on what the work is and why.
- The section `## Repos, in merge order` has one line for each repo that changes, in merge order. A new item writes each line unticked, as `- [ ] <repo>: <what changes there>`.
- The section `## Not affected` has one line for each repo that the work leaves alone, with its reason. The section stays when no repo is left alone, with the word `none`.
- The body holds no state line: the ticks and the links are the state.

## Write an item

Write an item only after the owner approves the list of repos in merge order.

1. Write the body in the form of The item to a file outside the repo.
2. The place is the tracker of the work: `workspace.tracker` in a workspace, `repo.tracker` in a repo. Run:

```sh
gh issue create --repo <place> --title "<title>" --body-file <file>
```

3. Keep the URL that the command prints: it is the item URL, and each idea line of the work ends with `Part of <item URL>`.

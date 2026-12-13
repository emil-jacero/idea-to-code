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

## Join an item

A change of a repo that is part of an open item joins it. Read the body of the item before each edit.

1. The change names the item. Its proposal ends the Why section with the line `Part of <item URL>` as its last line, and the body of its pull request ends with the same line, before a squash footer.
2. At the draft, read the body of the item first:

```sh
gh issue view <item> --json body
```

3. At the draft, add the change name and the link of the pull request to the line of the repo of the change in `## Repos, in merge order`, so that the line ends ` · change <name> · <pull request link>`.
4. Write the body to a file outside the repo, then write it back:

```sh
gh issue edit <item> --body-file <file>
```

The body that you write back differs from the body that you read in the one line of the repo and in no other line.

## Tick and close

Tick a line only when the owner asks for it or says yes to your offer. A merge with no ask ticks nothing, and the agent asks nothing on its own. The owner may tick a line and close the item by hand.

1. Read the state of the pull request of the line:

```sh
gh pr view <link> --json state
```

2. On the state `MERGED` only, tick the line. On any other state, such as a pull request that is still open, tick nothing and say that the pull request is not merged.
3. Read the body of the item before its edit:

```sh
gh issue view <item> --json body
```

4. Change the line of the repo so that it starts with `- [x]`. Change that one line and no other line.
5. Write the body to a file outside the repo, then write it back:

```sh
gh issue edit <item> --body-file <file>
```

6. After the last line is ticked, close the item. The close stands after the edit:

```sh
gh issue close <item>
```

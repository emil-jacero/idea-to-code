# PR and thread survey, 2026-12-13

Read by the session on origin/main 84e30c5. Sources: `gh pr list --state all`, `gh pr view`, `gh api repos/<owner>/idea-to-code`, the Inbox thread list of the project, `plannotator inbox --help`.

## Open pull requests (9)

| PR | Draft | Branch | Thread that owns it (by hand) |
| --- | --- | --- | --- |
| #65 | no | release-please--branches--main | none: release PR |
| #64 | yes | testing-optimization | "Testing optimization" |
| #63 | yes | tracking-item | not found by name |
| #61 | yes | context-reconcile | "Ledger/Capture system" |
| #60 | yes | context-leads | "Ledger/Capture system" |
| #59 | yes | context-capture | "Ledger/Capture system" |
| #58 | yes | context-artifacts | "Ledger/Capture system" |
| #57 | yes | context-inbox | "Ledger/Capture system" |
| #56 | yes | context-core | "Ledger/Capture system" |

## What a PR says about its run and thread

- Bodies of #64, #59 and #61: a Summary, a link to the change folder, a draft note. No run name, no thread name, no thread link.
- The branch name is the change name, which is the run name after the write stage (idea-phase spec, the change's own branch; RUN.md, the rename at the write stage).
- Six PRs (#56 to #61) come from one run cut into six changes; all talk in one thread, "Ledger/Capture system". The PR names "change N of 6" but not the thread.

## Thread names in the project

- The spec (`openspec/specs/plannotator-inbox/spec.md`, One name for a run's thread, folder and card) names a thread `<project>/<run>`.
- Open threads now: "Testing optimization", "PR Rewrite", "idea-to-code/workspace", "Ledger/Capture system", "Phases review: Verify", "Improve reporting". One of six has the form `<project>/<run>`.
- The owner names threads by topic, and the session keeps the owner's name (this run did so for "PR Rewrite").

## The Inbox can link a PR to its thread

- `send_message` takes `pulls`: "Pull/merge requests this thread is responsible for: added to the thread, so the person sees their live state on its row." `thread_pulls` adds or removes one with no message. The card tool has `op: link` with `pr`.
- No skill of the repo passes `pulls`, calls `thread_pulls` or links a PR to a card (grep of `skills/`).
- The Inbox search by PR number is noisy: "#59" matched line numbers like ":59" in three other threads.

## Where PR text ends up

- Repo settings: squash merge, `squash_merge_commit_title: COMMIT_OR_PR_TITLE`, `squash_merge_commit_message: COMMIT_MESSAGES`. The PR body never reaches the default branch; the commit messages do, as the squash body.
- release-please builds the changelog from the squash title, which is the PR title for a PR of several commits. A prefix in the title would reach the changelog.
- The repo is public. The Inbox URL holds a private host name of the owner's network, so it cannot go in a PR.
- Labels on the repo: the GitHub defaults and the two release-please labels. No run label.

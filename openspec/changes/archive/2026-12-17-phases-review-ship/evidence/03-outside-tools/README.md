# What three outside tools do, read on 2026-12-16

Each fact below was read from the tool itself in the session that planned the Ship change. Nothing here was run against a pull request of the change.

## Plannotator 0.29.30: the rules of a guided review

From `plannotator inbox call get_guide_brief '{}'`, the section Hard constraints and the list `rules`:

- "A file appears in exactly one section, or in unplacedFiles. Never twice, never neither."
- "Typically 2-6 sections. Never more than 10."
- "Every `diffs[].file` is a path from the patch, copied exactly."
- "Code diffs only: `patch` is unified diff output (`git diff`)."
- A note on lines "must sit inside one hunk", and its line numbers "come from the patch's hunk headers".
- A chapter may hold one Mermaid diagram (`sections[].diagram`), and the guide may hold `overview.text`.

The schema of the tool `submit_guide` holds `guide`, `patch`, `review`, `reply_to`, `body`, `subject`, `thread`, `snapshot` and `walkthrough`. It holds no field for an attached file. `review: true` asks the person for a verdict, and the verdict comes back as a reply in the thread.

## Plannotator 0.29.30: the skill for a second review

The person can attach the Inbox skill `review-recheck` to feedback on a guided review. A session cannot ask for it: its text arrives inside the feedback, "at the person's request". Its text, as it arrived in the thread of the Ship phase on 2026-12-10:

> The person reviewed your earlier review in this thread and sent a verdict or comments. Send a review of only what you changed since then: the diff from the code that review showed to the code now, not the diff against the base branch. If you cannot separate the two, send the whole diff and say in the body which chapters changed.
>
> Give one chapter to each comment you acted on, titled with the comment's file and line. In the message body, list each comment you did not act on, with why.
>
> If a chapter of the earlier review had a diagram and you changed what it shows, draw it again in the chapter of this review that covers that change (`sections[].diagram`).
>
> Call get_guide_brief, then submit_guide with `review: true` and `reply_to` set to this reply. Do not change code while you write it. If submit_guide takes no `review` field in this session, send it without one. If you changed nothing since that review, say so in one sentence instead.

## gh 2.107.0: the checks of a pull request

From `gh pr checks --help`:

- "Additional exit codes: 8: Checks pending".
- With `--json`, each check holds a `bucket`, "which categorizes the `state` field into `pass`, `fail`, `pending`, `skipping`, or `cancel`".
- `--watch` watches the checks until they finish, `--fail-fast` leaves the watch at the first failure, and `--required` shows only the required checks.

Run in the repo of the plugin:

```text
$ gh pr checks 70 --json name,bucket,state
[{"bucket":"pass","name":"check","state":"SUCCESS"}]
exit 0

$ gh api "repos/{owner}/{repo}/commits/<first commit of the repo>/check-runs" --jq '{total: .total_count}'
{"total":0}

$ gh api "repos/{owner}/{repo}/commits/<head of main>/check-runs" --jq '{total: .total_count, runs: [.check_runs[] | {name, status, conclusion}]}'
{"runs":[{"conclusion":"skipped","name":"stable","status":"completed"},{"conclusion":"success","name":"deploy","status":"completed"},{"conclusion":"success","name":"check","status":"completed"},{"conclusion":"success","name":"build","status":"completed"},{"conclusion":"success","name":"release","status":"completed"}],"total":5}
```

So a commit with no check is `total_count` 0 in the check-runs API. Not run: `gh pr checks` on a pull request with no check, so its exit code there is not known from this read.

## git 2.56.1

Not run here: `git show --remerge-diff` and `git merge-tree --write-tree`, which the design may use to tell a clean merge of the default branch from one with a hand-made resolution.

## GitHub Actions: a pull request with a merge conflict

From the page "Events that trigger workflows" of the GitHub documentation (docs.github.com), section `pull_request`, read on 2026-12-16:

- "Workflows will not run on `pull_request` activity if the pull request has a merge conflict."
- "The merge conflict must be resolved first."
- "Note that `GITHUB_SHA` for this event is the last merge commit of the pull request merge branch."
- "Your CI tests run against the merged result, not just the head branch alone"

So the checks of a pull request test the branch merged with the default branch, also when the branch is behind. With a conflict no check starts, and a wait for the checks would never end.

## The last pull requests of this repo

From `gh pr view <n> --json commits`: pull request 68 holds the commit `16c3edb chore(verify): merge main with the pr rewrite change` after the record of its result gate, and pull request 67 holds `bbe4d8a chore(git): merge main into the pr rewrite branch` after its archive commit. No rule of the flow says when or how such a merge is made.

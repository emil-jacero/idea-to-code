# Design

## Context

See `proposal.md` for the why. This section holds only the state that shapes the approach.

- The result gate is applied today by the last stage of verify (`skills/verify/SKILL.md`, "Result gate and hand-off"), with the rules of `skills/owner-gate/SKILL.md`. Its record in `gates.json` names no commit.
- Ship is three sentences of `skills/pr/SKILL.md` ("Draft and Ship") and the reference document `docs/reference/ship.md`. Its order is archive, push, mark ready. No tool and no stage of the runner belongs to it.
- At the result gate, a change that the owner asks for is already a finding record of the check `result_gate`, followed by a fix round of its own and the next pass of verify (`skills/slice-build/FIX-ROUND.md`, The rounds). The roads back from Ship reuse that road.
- The record tool takes a finding only with a file and a line. A red check of the host and a conflict have neither.
- A scoped pass of verify reads `git diff <from> <to>`. After a merge of the default branch, that diff holds everything that the default branch brought.
- A fix round checks that its code writer changed no test file since the commit that it started from. A merge brings the test files of the default branch, so a merge cannot be the work of that writer. The test lock at verify reads no merge commit.
- Three facts were checked by running them, and the record is in `evidence/04-git-and-gh-for-ship/README.md`:
  - `git merge-tree --write-tree` tests a merge with no write to the working tree, and says which files conflict.
  - The diff from the automatic merge of a seen commit with the default branch, as far as the head holds it, to the head is exactly what a reader has not seen: nothing after a clean merge, and only the resolution after a merge with a conflict.
  - `gh pr checks` cannot tell a red check from no check by its exit code. `gh pr view` gives the count of the checks, the head and the merge state of a pull request, and `gh pr checks --json` gives each check a bucket.
- The list of the files and tests that the change touches is in `evidence/05-what-the-change-touches/README.md`.

## Goals / Non-Goals

**Goals:**

- One home for each rule. The ship skill holds the four stages, their order and what sends a change back. The rules of the gate stay in the owner-gate skill, the push and the text of the pull request stay in the pull request skill, and the rounds stay in the fix round. The ship skill points to each.
- The four questions of Ship that rest on git and on the host are answered by a tool with a test, and never worked out by a session.
- A change that is verified and not shipped when this change is merged is shipped with the new command, with no migration.

**Non-Goals:**

- A rule for the chapters of the guide of the final review. The guide is written as today.
- A new key of `i2c.yaml`, or a new version of the config.
- A host other than GitHub behind the command `checks`.

## Decisions

The decisions are in `decisions.md`.

## Risks / Trade-offs

- [The flow of Ship is skill text, which no test proves] → The four answers that the flow rests on come from the ship tool, which is tested at its command line. The readers of verify check each rule of the texts against its requirement, and the owner reads the texts at the result gate of this change.
- [A host that lists its checks later than 120 seconds after a push reads as having none, and Ship archives] → Ship waits for the checks a second time, after the push of the archive commit, and marks nothing ready on a red check. The settle time is an option of the tool.
- [A repo whose checks take longer than about 30 minutes stops once in each Ship] → The stop tells the owner. Before the archive, the command goes on from the wait when it is started again. After the archive, a new start finds no change to ship, because the folder is archived: the same session goes on when the owner says so, or the owner marks the pull request ready by hand. A key for the wait can come when a repo needs it.
- [The test lock reads no merge commit, so a wrong resolution inside a test file passes the lock] → The writer of a merge may change only the conflicted files, the session checks that, the readers of the next pass read the resolution, and the owner reviews it.
- [A clean merge of the default branch needs no review, and can still break behaviour] → The whole suite runs in the merge round, the mechanical checks of the next pass run on the whole change, and the host tests the pull request merged with the default branch.
- [Every scoped pass of verify now rests on the ship tool] → With no merge in the range, the tool gives the plain diff of the commits, and a test holds the two equal.
- [A change of one line that the owner asks for at the final review costs a second, small review] → It is what an approval of one commit means. The second review shows the new commits only.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The ship tool | its command line, run as a process on temporary repos with a bare repo as the remote `origin`, and with a stand-in program named `gh` first on the path | each of the four answers with its exit code (whether verify passed on the head; what is unseen, in the cases of the evidence; a clean, a behind and a conflicting merge; green, red, no, running and conflicting checks), and each refusal | what the real host answers, and when it lists a check after a push | git, real, in temporary repos; the host, as a stand-in `gh` that answers in the form of a recorded answer of `gh` |
| The record tool | its command line, on a change folder in a temporary repo, as the tests of the finding records do now | that a finding of the two new checks is taken with no place and shown in the report, and that every other check still needs a place | when Ship writes such a record, which the skill text says | git, real, in a temporary repo |
| The runner | its command line, as today, with commands written into a temporary `i2c.yaml` | that each stage of Ship is taken and logged, and that the old sixth stage of verify is refused | which stage a skill names | the commands of the repo: small stand-in commands in the temporary config |
| The ledger tool | its command line, on a temporary run folder, as the tests of the ledger do now | that an event and an entry of the step `ship` are written, and that an unknown step is still refused | when a skill writes the event | the file system, real, in a temporary folder |
| The tree check | the tree check run on a copy of the tree, as the tests of the step commands do now | that the tree needs the folder of the ship command with its `SKILL.md` alone, and fails without it | what the skill says | the file system, real, in a temporary copy |
| The skill texts | Not proven by a test | nothing | The order of the stages, the gate and its record, the roads back, the merge round and the text of the pull request are skill text that an agent reads, and the suite holds no test of their words; the readers of verify check each rule against its requirement | none |
| The documents and diagrams | the tree check, the page check and the tests of the diagrams and of the stage maps, on the real tree | a link to a heading that is gone, a stage map that is missing, a colour outside the tokens, a page over its word limit | a stale sentence, which the docs reader of verify judges | none |

## Interface sheet

Settled at Program design.

### The ship tool

- Command: `python3 <folder of the slice-build skill>/ship.py <command> ...`, run inside the repo, from any folder of it.
- `verified --change <name>`: whether verify passed on what the working branch holds.
  - Exit 0, and the line `verified: pass <n>`: the change holds a pass, no record of the kind `finding` is open, and no commit after the last pass changes a file outside the change folder.
  - Exit 1, and one line that starts with `not verified:`: the change holds no pass; or findings are open, named by their ids; or a commit after the last pass changes a file outside the change folder, named with the commit and the file.
- `unseen --base <branch> (--change <name> | --since <commit>) [--patch]`: what is unseen since a commit.
  - With `--change`, the commit is the `commit` of the result record in `gates.json` of the change, and `gates.json` of the change is left out. With `--since`, the commit is as given.
  - `--base` names the default branch. The tool looks at the local branch and at its remote-tracking branch, so a local branch that is behind the remote changes no answer.
  - Exit 0, and no output: nothing is unseen. What the default branch brought in a merge is never unseen.
  - Exit 1: the path of each file that holds something unseen, one on a line. With `--patch`, the patch in the form of `git diff` in place of the paths.
  - With `--change` and a result record that holds an outcome and no commit (the outcome `off` or `skipped`, or a record from before this change): exit 0, no output, and one line on standard error that says so.
  - With `--change` and no outcome of the result gate: exit 2.
  - With neither `--change` nor `--since`: exit 2.
- `merge --base <branch>`: whether the working branch merges with the default branch.
  - It fetches the branch from the remote `origin` where the repo has that remote, and tests the merge against what it fetched. It writes nothing to the working tree and nothing to the index.
  - Exit 0, and the line `merge: clean, behind <n>`, where `<n>` is the count of the commits of the default branch that the head does not hold.
  - Exit 1, and the line `merge: conflict`, then the path of each conflicted file, one on a line.
  - A branch that neither the repo nor its remote holds: exit 2.
- `checks [--pr <number>] [--wait <seconds>] [--every <seconds>] [--settle <seconds>]`: what the checks of the host say for the head of the pull request. Without `--pr`, the pull request of the current branch.
  - It asks through `gh`, every `--every` seconds (15 when not given), for at most `--wait` seconds (480 when not given).
  - It prints one line for each check, `<bucket>  <name>  <link>`, where the bucket is `pass`, `fail`, `pending`, `skipping` or `cancel`, and then one last line.
  - Exit 0 with `checks: green`: every check passed or was skipped. Exit 0 with `checks: none`: the host listed no check for `--settle` seconds (120 when not given).
  - Exit 1 with `checks: red`: a check failed; the tool leaves at the first failure. Exit 1 with `checks: conflict`: the host says that the pull request does not merge.
  - Exit 3 with `checks: running`: a check has not finished after the wait. A cancelled check counts as running. The tool also says `checks: running` when the wait is over before the settle time and the host has listed no check: `checks: none` comes only after the whole settle time.
  - While the host shows another head for the pull request than the head of the local branch, the tool keeps asking, within the wait: a host can show the old head for a moment after a push. Still another head after the wait: exit 2. The settle time counts from the first ask at which the host shows the head of the local branch.
  - `gh` is missing or leaves with an error: exit 2, with the error of `gh` in the line.
- Every command: exit 2 is a refusal or a failure of git or of `gh`, with one line on standard error that starts with `ship:` and nothing on standard output. The tool refuses, before it runs git or `gh`, a change name that is no plain name (an empty value, `.`, `..`, a path separator, an absolute path), a value of `--base` or `--since` that starts with a dash, and a value of `--pr` that is no whole number. `checks` also refuses, before it asks the host, a value of `--every` under one second, and a value of `--wait`, `--every` or `--settle` that is no whole number of seconds.
- What a caller must know: the tool changes no file, nothing of the index and no branch, and the fetch of `merge` is its only write. `verified` and `unseen --change` read the change folder under `openspec/changes/<name>/`, so they are asked before the archive.
- What the tool hides: how it finds the commit of the default branch that the head holds, how it builds the automatic merge that it compares the head with, which calls of `gh` it makes, and how it maps the answers of the host to the five last lines.

### The record tool

- `findings.py add` takes two more checks for `--check`: `host_check` and `merge`. The tool then takes twenty-three checks, and its refusal of an unknown check names each.
- A record of the kind `finding` of the check `host_check` or `merge` needs no `--where`; it still needs `--why` and `--cites`. A lead or an item outside the change of one of the two keeps the rule of the place, because its debt entry holds a place.
- A record of every other check keeps the rule of the place: every kind but `answered` needs `--where <path>:<line>`.
- The report of a pass shows a record with no place without a place, in the section of its check.

### The runner

- `--stage` takes the stages of the build, the five stages of verify (Intake, Mechanical checks, Reading checks, Report and verdict, Fix round) and the four stages of Ship (Final review, Push and checks, Archive, Ready and merge).
- `--stage "Result gate and hand-off"` is refused as any unknown stage is, and nothing runs.

### The ledger tool

- `event --step` takes `ship` beside `idea`, `build` and `verify`.
- `--phase` of a new write takes `ship` beside `idea`, `build` and `verify`, and the check of a ledger takes an entry of that phase.

### The tree check

- The step commands are `build`, `idea`, `ship` and `verify`. The check wants a folder of each under `skills/`, twenty-four folders in all.
- The folder `skills/ship/` holds `SKILL.md` and no other file and no folder. Its front matter holds `name: ship`, a description and an argument hint, as that of the other step commands.

### The skill texts

- The command: `/idea-to-code:ship <change>`, in `skills/ship/SKILL.md`. Its stages are Final review, Push and checks, Archive, and Ready and merge.
- The record of the result gate in `gates.json`: a record with the outcome `reviewed` gains the field `commit`, the full hash of the head that the last approved review showed. `source` gains the value `always`, for a review that ran with no criterion, with an empty list `criteria`. The outcome `passed` is no longer written for the result gate. A record with no `commit` still counts as an outcome.
- The event of a review that waits: `ledger.py event --step ship --event stopped --note 'final review at <commit>'`. A session that starts Ship again reads the last event of the step before it appends its own `started`, takes the commit from that note and gives it to `ship.py unseen --since`, before it applies the gate.
- The push of the archive commit: no push check of the owner gate. The merge test and `ship.py unseen --change`, which Ship runs before the archive, stand in its place, and the push rule of the pull request skill and the push check of the owner-gate skill name this exception.
- The route `merge` of the fix round: the session starts the merge of the default branch, one fresh writer of the size `medium` resolves the conflicted files and changes no other file, the session checks that, runs the whole suite and commits one merge commit.
- A scoped pass: the brief of a reader names `ship.py unseen --base <Base> --since <from> --patch` as the diff of the pass, in place of `git diff <from> <to>`.
- The findings of Ship: `findings.py add --change <name> --pass <the last pass> --check host_check --kind finding --why <one sentence> --cites <the name and the link of the check>`, and the same with `--check merge` and `--cites <the default branch and its commit>`.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The phase Ship with its command `/idea-to-code:ship <change>` and its four stages, one stage section each, in `docs/reference/ship.md`; its stage map `diagrams/ship-stages.svg` holds four boxes and draws the way back to verify as its loop.
- The ship tool, with its four commands and what each exit code means, in `docs/reference/ship.md`.
- The approval of one commit, the field `commit` of the result record and the source `always`, in the part on the owner gates of `docs/reference/optional-parts.md`.
- The checks `host_check` and `merge`, and the merge round, in the stage Fix round of `docs/reference/verify.md`.
- The terms Final review and Merge round, in `GLOSSARY.md`.

### Changed

- Verify has five stages and ends at its verdict: search `six stages`, `Stage 6`, `stage-6-result-gate-and-hand-off`, `ends with the result gate`; the stage sections of `docs/reference/verify.md`, the stage lists of `docs/reference/README.md`, `workflow.html` and the stage map `diagrams/verify-stages.svg`.
- The result gate is applied by Ship, for every change: search `result gate after`, `after a passed verify`, `when its criteria`, `criteria hold`.
- The order of Ship is final review, push, checks, archive, ready: search `archives the change first`, `Archive, push`, `stage-2-pull-request`, `stage-3-merge`, `comes before the push`; `docs/reference/ship.md`, `docs/reference/README.md`, `docs/reference/optional-parts.md`, `docs/reference/other-roads.md`, `workflow.html`, `diagrams/the-path-overview.svg` and `profiles/TEMPLATE.md`.
- Ship has a command, and the plugin has four step commands: search `three step commands`, `No step command starts`, `No command starts this phase`, `idea to verify`; `README.md`, `docs/reference/setup.md`, `docs/reference/ship.md`, `docs/reference/verify.md`, `profiles/TEMPLATE.md`, `GLOSSARY.md` and `workflow.html`.
- The word number of a pull request body is an indicator: search `word cap`; `docs/reference/ship.md`.
- A finding record can have no place: search `result_gate`; `GLOSSARY.md` and `docs/reference/verify.md`.
- `workflow.html` stays under the word limit of the page check.

### Retired

- `Result gate and hand-off`
- `Stage 2: Pull request`
- `Stage 3: Merge`

### Removed

- The section Stage 6: Result gate and hand-off of the verify document: `docs/reference/verify.md#stage-6-result-gate-and-hand-off`.
- The three old stage sections of the Ship document, Stage 1: Archive, Stage 2: Pull request and Stage 3: Merge: `docs/reference/ship.md#stage-1-archive`, `docs/reference/ship.md#stage-2-pull-request` and `docs/reference/ship.md#stage-3-merge`. The four new stage sections take their place.

## Slices

### S1: The ship command takes in a verified change
Delivers: The owner starts Ship; A change that verify passed; A change with an open finding; A change with no pass; A code commit after the last pass; A commit of the change folder after the last pass; Ship meets a change that is not verified; A change name that is no plain name; Ship starts; A question in Ship; Ship ends; Ship waits for the final review; The folder of the ship command is missing; Another file in the folder of the ship command; The repo tree as it stands; A missing fixed phrase passes; Ship finds old places; A request to change the repo; A skill that asks the owner; A method skill runs alone; A file name that holds a command
Seam: The ship tool; The ledger tool; The tree check; The skill texts
May affect: maintainer/test_idea_skill.py, maintainer/test_tree_check_rules.py, maintainer/test_tree_check_files.py, maintainer/test_ledger.py, maintainer/test_workflow_html.py
Depends on: none
Done when: In a temporary repo with a change whose last pass holds no open finding, `ship.py verified --change <name>` prints `verified: pass <n>` and exits 0, `ledger.py event --step ship --event started` writes its event, and the tree check passes on the repo tree with `skills/ship/SKILL.md` among four step commands.
Evidence: evidence/05-what-the-change-touches/README.md (the tests and the lists of the tree check that name the three step commands)

### S2: The final review at Ship and its record
Delivers: The result gate is off; The owner skips the gate for a change; The review waits for the owner; Plannotator is off; A change with no criterion; A change with a criterion; The overview lists the open leads; The owner names a lead; A commit follows the approved commit; A change that has its outcome; Nothing follows the approved commit; Only the record of the gate follows; A source file changes after the approved commit; A clean merge of the default branch follows; A merge with a resolution follows; The local default branch is behind its remote; Since a named commit; A record with no commit; A change with no outcome of the gate; An approved review; A second approval; A gate that is off; A refusal; A base or a commit that starts with a dash; A stage of Ship; The retired stage is refused; Verify applies no gate; A passed verify at the autonomy run; A passed verify at the autonomy step; A verify that ends with the owner; The verify skill names the five stages; A changed decision of Product design; A changed choice of Program design; Verify passes at run; A criterion of the result gate holds at run; Verify passes and Ship follows; A second run beside Ship; A worker after the plan gate; The result gate in the Inbox; The result gate waits at Ship; The result gate is on; Verify has passed; The writer of the result-gate guide; Ship starts again and nothing is unseen; Ship starts again after a new commit; Ship starts again after the approval; Ship starts again while a later review waits; The tool fails while a review waits; A change is not verified while a review waits
Seam: The ship tool; The runner; The skill texts
May affect: maintainer/test_runner.py, maintainer/test_reference_docs.py
Depends on: S1
Done when: In a temporary repo, `ship.py unseen --base <branch> --change <name>` exits 0 after a commit of `gates.json` alone and after a clean merge of the default branch, and exits 1 with only the resolved file after a merge with a conflict; `runner.py` takes the stage `Final review` and refuses `Result gate and hand-off`; and the verify skill names five stages and applies no gate.
Evidence: evidence/04-git-and-gh-for-ship/README.md (the rule for what is unseen, checked in five cases; outside tool)

### S3: The roads back from the final review
Delivers: A comment asks for a change to code; A comment asks for a change to a doc; A comment adds a requirement; The owner puts a requirement off; An approval with comments; A review after feedback; The owner asks for the whole diff again; A comment of the owner on a doc; A change that the owner asks for at the result gate; The owner adds a requirement at the final review; The plan gate shows the changed plan; A finding of verify is no refine; A red check or a conflict is no refine; No criterion holds at step; The plan gate is off for the refine
Seam: The skill texts
May affect: none
Depends on: S2
Done when: The owner-gate skill sends each comment of the final review on one of the three roads and holds no answer that lets the session change code and go on, the fix round gives a finding of the check `result_gate` on a doc the route Docs, and the Idea skill names a requirement of the final review as a road into a refine.
Evidence: none

### S4: Push and the checks of the host
Delivers: Ship meets a red check; Ship meets no check; The checks still run after four waits; A host that the tool cannot ask; The pull request is behind the branch; One line for each check; Every check is green; A skipped check; A check is red; The host reports no check; The checks still run after the wait; A cancelled check; The host says that the pull request does not merge; The host program fails; A pull request that is no number; A finding of a check of the host with no place; A finding of the check merge with no place; A finding of the check merge with no why; A record with no place in the report; A red check of the host; A round of its own; A body over the number; Code and the box are not counted; The body at Ship; The word count; Ship rewrites the body; No word cap in the file; The host shows the pushed head a moment later; No pause between two asks; A wait value that is no whole number; The wait is shorter than the settle time; The pushed head shows late; Ship meets a branch that is not pushed; A lead of a check of the host with no place
Seam: The ship tool; The record tool; The skill texts
May affect: maintainer/test_finding_records.py
Depends on: S2
Done when: With a stand-in `gh` on the path, `ship.py checks` exits 0 with `checks: green` or `checks: none`, 1 with `checks: red` or `checks: conflict`, 3 with `checks: running` and 2 when the pull request is not at the head of the branch; `findings.py add` takes a finding of the check `host_check` and of the check `merge` with no place; and the pull request skill names the word number as an indicator.
Evidence: evidence/04-git-and-gh-for-ship/README.md (what `gh pr view` and `gh pr checks` answer for a pull request with and without checks; outside tool); evidence/03-outside-tools/README.md (the buckets of `gh pr checks`, and that the host runs no check on a pull request with a conflict; outside tool)

### S5: A conflict with the default branch
Delivers: Ship meets a conflict; Ship meets a branch that is only behind; The branch merges cleanly; The branch is only behind; The branch has a conflict; The default branch moved on the remote; Ship meets a conflict on the host; A branch that the repo does not hold; The tool leaves the repo as it was; A conflict is resolved; The writer changed another file; The suite fails after the merge; A merge round does not count; A scoped pass with no merge in its range; A scoped pass after a merge of the default branch; The writer of a merge conflict
Seam: The ship tool; The skill texts
May affect: none
Depends on: S4
Done when: In a temporary repo with a bare remote, `ship.py merge --base <branch>` exits 0 with `merge: clean, behind <n>` for a branch that is behind and 1 with `merge: conflict` and the file for a conflict that only the remote holds, the working tree is as it was, `ship.py unseen --since <commit> --patch` prints the plain diff of the commits when no merge lies among them, and the fix round holds the route `merge`.
Evidence: evidence/04-git-and-gh-for-ship/README.md (the merge test with no write, and the diff of a pass after a merge; outside tool); evidence/03-outside-tools/README.md (the merges of the default branch that two earlier changes needed after their result gate)

### S6: Archive, ready and merge
Delivers: The stages run in their order; The archive follows the checks; Something is unseen before the archive; A red check after the archive; The draft is marked ready; The owner merges; The head moved after the archive; The merge rule says that the owner merges; The archive commit is pushed; A conflict after the archive; The checks of the archive push still run; The owner tells the session to go on; A new session starts Ship on an archived change
Seam: The skill texts
May affect: none
Depends on: S4, S5
Done when: The ship skill archives only after the checks of the pushed branch, waits for the checks of the archive push, marks the draft ready only while the head is the archive commit, and ends with the event `ended` of the step `ship`; and the pull request skill lets the agent merge only when nothing is unseen since the approved commit.
Evidence: none

### S7: The record tool takes the route merge
Delivers: The corrected behaviour, a fix slice that the build added: `findings.py set --route merge` writes the route `merge` into a record, so that the session writes the route of a finding of the check `merge` into its record before the merge round starts (scenarios: A conflict is resolved; The routes of a round)
Seam: The record tool
May affect: maintainer/test_finding_routes.py
Depends on: S4, S5
Done when: In a temporary repo with a change folder that holds a finding of the check `merge`, `findings.py set --change <name> --id <id> --route merge` exits 0 and the record holds the route `merge`, and `findings.py set` with a route that the tool does not take still exits 2, writes nothing, and names each route that the tool takes, `merge` among them.
Evidence: none

### S8: The body links the archived change
Delivers: The corrected behaviour, a fix slice that the build added: after the archive commit, Ship points the link of the pull request body to the folder of the change under `openspec/changes/archive/`, as The body of the pull request skill asks, because Ship now writes the body before the archive (scenarios: The archive follows the checks; The draft is marked ready)
Seam: The skill texts
May affect: none
Depends on: S6
Done when: The stage Archive of the ship skill edits the body of the pull request after the push of the archive commit and before the wait for its checks, so that its link to the change names the archived folder and the rest of the body stays as it is, and a draft that Ship marks ready holds no link to a folder that the branch no longer holds.
Evidence: none

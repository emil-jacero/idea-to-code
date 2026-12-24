# Idea to Code

The words of the Idea to Code flow: one piece of work that goes from an idea to a merged pull request, in steps that an owner and an agent session share.

## Language

**Autonomy**:
How much of the flow a session drives by itself. It is one of `step`, `run` and `chief`: the owner starts each step command; the session walks a run to the draft pull request marked ready for review; or the chief of staff takes the owner's ideas and starts one worker per run.
_Avoid_: Level, agentic level, slider, handover

**Size**:
The model class of a sub-agent that the flow starts: `small`, `medium` or `large`. A role has a size, and a size names a model.
_Avoid_: Tier, model tier

**Docs pass**:
The one pass at the end of a build in which a docs writer corrects each doc that the change made false or incomplete.
_Avoid_: Docs step, docs slice

**Idea**:
The first phase of the flow. It asks the grill of an idea, then writes the change in the same session, commits it as the plan commit and applies the plan gate. One command starts it, `/idea-to-code:idea`.
_Avoid_: Explore, propose

**Parked change**:
A change whose plan is written, approved and pushed on its own branch with a draft pull request, and whose build has not started. Any session may pick it up.
_Avoid_: Shelved change, backlog item

**Refine**:
A new pass of the Idea phase on a written or part-built change, started with `/idea-to-code:idea <change>`. It keeps each closed slice and rewrites the open ones.
_Avoid_: Re-propose, replan

**Ship**:
The last phase of the flow. It runs the final review, pushes the branch and reads the checks of the host, archives the change, and marks the draft pull request ready for review. One command starts it, `/idea-to-code:ship <change>`.
_Avoid_: Publish, land

**Final review**:
The first stage of Ship, where the session applies the result gate and the owner reviews the verified result. The owner sees it for every change while the gate is on. In the Inbox it is up to three guided reviews, of the code, the tests and the docs, each with its own verdict. An approval covers the commit that the reviews showed and no more.
_Avoid_: Last review, sign-off

**Merge round**:
The round of the fix round that a finding of the check `merge` starts, when the working branch conflicts with the default branch. One fresh writer resolves the conflicted files, the session makes the one merge commit, and the next pass of verify follows. It is a round of its own, outside the count of three.
_Avoid_: Rebase round, conflict fix

**Migration**:
The move of a repo that is set up from the version it holds to the version of the installed plugin. Setup runs it: the migration program rewrites `i2c.yaml`, and the session follows the migration guide for the rest.
_Avoid_: Mend, upgrade

**Version**:
The whole number on the first line of `i2c.yaml`. It says which setup the repo holds, and each change to what setup writes raises it by one.
_Avoid_: Schema version, release number, alpha and beta names

**Seam map**:
The table of a plan that says, for each part of a change, through which interface its tests go, what those tests catch and miss, and what stands in for each outside system. The Idea phase writes it at Architecture design.
_Avoid_: Test plan, test matrix

**Test list**:
The tests that one slice runs: the tests of the tests commits since the base, the paths of its `May affect` line, and each test that its test writer adds. The command runner builds it and runs it with the command of `repo.commands.test_scope`.
_Avoid_: Test set, affected tests

**Command runner**:
The script `runner.py` of the slice-build skill. It runs a command of `repo.commands` by its key, logs the run with its time in the run folder, builds the test list of a slice, and prints the numbers of the build report.
_Avoid_: Test runner, task runner

**Reader**:
A sub-agent of a pass of verify that runs one reading check, such as the code review or the check for unasked work, and records what it finds. The mechanical sub-agent is the one beside the readers that runs the mechanical checks.
_Avoid_: Reviewer, checker

**Finding record**:
One entry of `findings.yaml` in the change folder, written by a reader or the mechanical sub-agent with `findings.py add`, or by the session for a change that the owner asks for at the final review (check `result_gate`), for a failed check of the host (check `host_check`) or for a conflict with the default branch (check `merge`). Its kind is finding, lead, outside or answered, and a finding cites what it breaks. It names a place, a file and a line, except an answered record and a finding of the check `host_check` or `merge`, which has none (a lead or an item outside the change of those checks still names one).
_Avoid_: Issue, report line

**Lead**:
A record of a smell or a suggestion that cites no written rule. The report lists it, it does not keep verify from passing, and it goes to the debt log. The run's context log keeps a note of it, a `lead` record that names its debt entry and has no state.
_Avoid_: Warning, nit

**Debt log**:
The file `debt.yaml` under `<home>/.i2c/debt/<project>/`, outside every repo, with the open and picked entries of debt that no change has fixed, and `debt.archive.yaml` beside it for the closed ones. The debt tool `debt.py` writes both, and the debt skill tidies, sorts and picks up the entries.
_Avoid_: Backlog, tech-debt list

**Picked entry**:
An entry of the debt log that a piece of work has taken. It holds the state `picked`, the branch of the work and the thread of the run that picked it, and stays in `debt.yaml` until a ticked proposal of tidy closes it or puts it back to open.
_Avoid_: Claimed entry, entry in progress

**Tidy**:
The step of the debt skill that proposes closes for the owner's yes: an entry that repeats an older one, an entry whose place is gone or whose problem no longer stands, and a picked entry whose work merged or stopped.
_Avoid_: Cleanup, prune

**Full pass**:
A pass of verify whose readers read the whole diff of the change from the merge base. The first pass is full, and a later pass is full when the last full pass recorded at least `repo.verify.full_pass_at` findings.
_Avoid_: Complete pass, second round

**Scoped pass**:
A pass of verify whose readers read only the commits after the last commit of the pass before, and nothing that the default branch brought in a merge. The mechanical checks still run on the whole change.
_Avoid_: Partial pass, incremental pass

**Departure**:
A writer's change of a choice of the agent in `decisions.md`, with its reason. The writer lists it in its report, and the session records it in the log of the run, as a decision that replaces the earlier one, before the code commit. A writer departs from no answer of the owner.
_Avoid_: Deviation, override

**Test strategy document**:
The file that `repo.test_strategy` names: the kinds of test of the repo, its outside systems with their stand-ins, what it leaves untested, and its own criteria of a critical behaviour. Setup drafts it and the owner approves it; the Idea phase proposes edits to it.
_Avoid_: Test plan, test policy

**Unknown**:
A fact that the work rests on and that the session cannot state with a source yet. It stands in the log of the run as an open claim, worded as a guess, until a lookup or the owner settles it.
_Avoid_: Open question, gap, open point

**Workspace**:
A folder that holds the checkouts of several repos, each with its own git history, and no product code of its own. Its `i2c.yaml` holds the block `workspace`. It stores no term and no decision, and setup is the only writer of its files.
_Avoid_: Monorepo, umbrella repo

**Child repo**:
An immediate child folder of a workspace that is a git repo. It has its own `i2c.yaml`, its own runs and its own commits.
_Avoid_: Sub-repo, member repo

**Run of the workspace**:
A run for work that spans several child repos and is no enhancement. It grills only what spans the repos, writes no change folder and no file of a repo, and ends with the repos in merge order and one idea line for each. It writes a tracking item when the workspace names a tracker.
_Avoid_: Workspace change, cross-repo run

**Tracking item**:
One issue on the git host that names the repos of one piece of work in merge order. A run of the workspace writes it, and `/idea-to-code:tracking` lists and picks it.
_Avoid_: Epic, umbrella issue

**OpenSpec store**:
A repo that holds the OpenSpec changes of an enhancement of several repos, named by its id in `workspace.openspec_store` (or `repo.openspec_store` in a repo). The session names it as the place of the work.
_Avoid_: Spec repo, central repo

**ADR card**:
The multi-choice question at the end of Architecture design. It lists each answer of the owner at that level, and each ticked box becomes a decision record.
_Avoid_: ADR offer

**Glossary card**:
The multi-choice question at the end of a design level that brought a new term. It lists each new term with its definition, and each ticked box goes into the glossary.
_Avoid_: Term offer

**Stage opener**:
The first message of a stage of a run: a diagram of the stages of its phase with the current one marked. The opener of a build draws the slice diagram in place of the stages, with the finished slices marked and no slice current. At Architecture design, Program design and Slices and tests it also lists what the level before settled.
_Avoid_: Stage summary, level summary

**Round**:
The questions that a session can ask at one time, sent to the owner as one message.
_Avoid_: Batch, question set

**Free message**:
A message whose words the agent writes itself, in a text file that the tool sends as it is.
_Avoid_: Free answer, hand-written message

**Explained question**:
A question to the owner that needs context by one of the four tests of a question: it names something that the thread has not shown, it has a shape, a wrong pick is hard to undo, or its choices lead to different work. It is sent as a section above its card.
_Avoid_: Complex question, long question

**Quick question**:
A question to the owner that needs no context by the four tests of a question. It is sent as a plain card.
_Avoid_: Simple question, tiny question

**Part of a run**:
One change of a run that is cut into several changes, with its own pull request.
_Avoid_: Phase, sub-change

**Part of a question**:
What a yes of one of the four tests adds to a question: one of `topic`, `shows`, `cost` and `leads`.
_Avoid_: Field, section

**Sandbox**:
The isolated Substrate actor that holds one run: its checkout, its Claude session and its own Inbox.
_Avoid_: Actor, container, VM

**Hub Inbox**:
The owner's Plannotator Inbox in the cluster, linked to every sandbox's Inbox, where all threads are read and answered.
_Avoid_: Central inbox, shared inbox

**Management UI**:
The owner's web page that starts runs in new sandboxes, lists them with their threads and opens their terminals.
_Avoid_: Dashboard, console

**Start server**:
The small HTTP server in each sandbox that takes a run's settings and tokens from the management UI and starts the run.
_Avoid_: Init script, bootstrap, agent server

**Slice summary**:
The short text on one finished slice of a build: what the slice added, how it works and each departure from the plan, in at most 250 words of prose. It is kept as one file for each slice in the change folder.
_Avoid_: Slice report, slice note

**Drafter**:
The fresh sub-agent that writes the slice summary from the commits of the slice, after its code commit.
_Avoid_: Summary writer, summarizer

**Slice diagram**:
The diagram of the slices of a change with the finished ones marked. The send command draws it in the first message of a build and in the message of each finished slice.
_Avoid_: Progress diagram, build diagram

**Plain explanation**:
The part of a finding record that says what is wrong and why it matters, in two to four sentences, for a junior developer who has not seen the code.
_Avoid_: Description, rationale

**Explained file**:
The print of one pass of verify that holds each finding with its plain explanation and the code lines of its place. The owner gets it in place of the report of the pass.
_Avoid_: Explained report, verify summary

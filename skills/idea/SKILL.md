---
name: idea
description: "Take an idea to a reviewed OpenSpec change in the current repo. Use it to start work on an idea or a topic, to resume a run, or to refine a written or part-built change, in place of the repo's openspec-explore and openspec-propose skills."
argument-hint: "[idea, topic, run name or change name]"
---

Run the Idea phase of the Idea to Code flow in the current repo. It has two stages: the grill, then the write stage in `WRITE.md`. This command takes the place of the repo's `openspec-explore` skill and of its `openspec-propose` skill.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line. The input picks the route:

| The input | The route |
| --- | --- |
| An idea in the owner's words, or a topic | The facts and the grill: steps 1, 2, 4 and 5 below. |
| A design question ("how could we make X possible?") | Steps 1 and 2, then the design-question step, step 3 below. It loads the repo's `openspec-explore` skill and stops for the owner. |
| The name of a run | The run resumes: Start the run below. |
| The name of a written change | A refine: A written change at the end of this file. |
| No input | The run is picked, as the next paragraph says. |

With no input, take the idea from the owner's message that started this command. When that message holds none, list the runs that hold a ledger: run the listing line of List the runs in `RUN.md`, with the first line of Find the run folder before it in the same shell call. Take the only run that it lists. When it lists several, ask the owner which run, as one question that lists them; it comes before any write, so it gets no ledger entry. When it lists none, ask the owner for the idea in one plain sentence, and wait for the answer.

Where this command asks the owner, names a thread or reports, follow the `idea-to-code:inbox` skill: it says where each goes and in what form. Every question has the form of the `idea-to-code:grilling` skill.

While the grill runs, the session writes only the run folder. Three writes of the checkout are the exceptions: the conversion of an old place at the start, the move forward of the fresh base in step 1, and, in the grill of a refine, the ledger `openspec/changes/<change>/questions.yaml`, the one file of the checkout that a refine writes before the write stage. The run folder holds the ledger, the folder of each side step (as The folder of a side step in `RUN.md` says) and each capture that the `idea-to-code:domain-modeling` skill writes into `captures/`. Write no code and no change folder, and run no `openspec new change`: the write stage writes the change.

Make the three checks of the start before any other write, in this order:

- **Old places.** Look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look. When the repo holds one, convert it as that file says, and go on.
- **The file.** With no `i2c.yaml` at the root of the repo, write nothing, stop and name `/idea-to-code:setup`.
- **The check script.** Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. The folder of the setup skill is the `setup` folder beside the folder of this skill. When the script does not exit 0, write nothing else: show the messages of the script and stop.

Done when the repo holds no old place and the check script exits 0.

Run `ledger.py autonomy show` for the run before your first answer, and name the autonomy of the run and its place in that answer.

## Start the run

Start the run before step 1, unless the input names a written change (a refine, below). Take `<name>`, a short name of the idea in kebab-case: it names the run and its ledger. Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder with the command it gives. When the run folder exists already, ask the owner one question first: resume that run, or take a new name. It comes before any write, as the question of A run in work does. On a new name, find the run folder of that name, and the session changes no file of the other run. Check A run in work as `RUN.md` says, and run `ledger.py event` of the `idea-to-code:ledger` skill for the event `started`, with `--step idea`. With no ledger in the run folder, run `ledger.py init` with the idea. The Idea phase ends with one more event: `ended` when the write stage is done (step 12 of `WRITE.md`), or `stopped` with a note when it ends earlier, for example when the owner stops the grill to go on later.

On a resume, the ledger holds the work so far, and a run whose `run.yaml` holds `explore` or `propose` events resumes here from its ledger, with its old events as they are. Step 4 goes on from the entries with the status `open`, and asks no question again whose entry is settled.

On a resume or a refine, run `claims check` (on a refine, on the ledger in the change folder) and look each listed claim up again, as Check the claims again in the `LEDGER.md` of the `idea-to-code:grilling` skill says. Run `claim add` only for a fact that is new. A claim whose mark changed opens one entry in the grill, also in a refine: what the changed fact means for the entries that rest on it. On a refine, run `claim update` with the new mark there.

## The steps

1. From the repo root, run the lines of Default branch and of Fresh base, in the `CHECKS.md` of the `idea-to-code:slice-build` skill, in one shell call. Read that file for these two sections only, and start no build. Act on the result as Fresh base says. Then read the repo guide (`AGENTS.md`, else `CLAUDE.md`), the files it names and `openspec/config.yaml`.
2. Look up the facts before you ask anything: the code, the tests, the docs, each spec under `openspec/specs/` that the idea touches, and the active changes (run `openspec list --json` and read each one that the idea touches).
   - **The spec sweep:** a spec that the idea does not name can still state the behaviour it changes. Search every spec under `openspec/specs/` for the key terms of that behaviour (the field, the function, the old value or wording), and read each hit. Read those specs also for rules on how the work is done: a requirement with `never`, `only`, `must`, `always` or `no`. An option of the grill that breaks such a rule changes the spec, and its background says so.
   - **The claims:** when the idea comes from an issue, a report or another person's text, list the claims it makes: the cause, the proposed fix, and the result that the fix should give. Check each claim in the code before the first question, and do not take a proposed fix as true because the issue proposes it. Trace what the fix would do with the errors, values or inputs that occur in practice. Where a claim rests on what a library or a tool does at run time, settle it with the `idea-to-code:prototype` skill. When `parts.side_steps` is `off` in `i2c.yaml`, the claim stays open, and the grill asks it.
   - **The list:** start your first answer with a `Checked claims:` list: each claim, then true, false or open, then its source (a file and line, or the folder of the side step). A claim that stays open and that the design rests on is an assumption: the grill asks it, or a side step settles it. Write each claim of the list to the ledger of the run, `questions.yaml` in the run folder, before the first question, as Claims in the `LEDGER.md` of the `idea-to-code:grilling` skill says.

   Done when each hit of the spec sweep is read, each claim of the list has its mark and its source, and the ledger holds each claim and parses.
3. **A design question.** When the idea asks how to make something possible, it is a design question. Load the repo's `openspec-explore` skill (in Claude Code with the Skill tool, in agy with `read_file` on its `SKILL.md`), and give it the idea. Its name stays bare, because the repo holds this skill and the plugin does not. When the session does not list it, read `.agents/skills/openspec-explore/SKILL.md`, else `.claude/skills/openspec-explore/SKILL.md`, and follow that text. When neither file exists, say so and stop. Present the researched design, your recommendation, the open questions and one proposed next step. Then stop. Before the owner approves the design, write no change folder, no entry in an enhancement store, no branch and no pull request, and ask no grill question. When the owner approves the design, go on to step 4, unless the answer names another next step. When the owner asks you to capture the talk as a change, that is the write stage too: it starts when the ledger is settled.
4. Load the `idea-to-code:grilling` skill and run the grill. The questions go on until the grill's stop rule ends them. The grill says when to pause for the `idea-to-code:prototype`, `idea-to-code:research` and `idea-to-code:domain-modeling` skills. A small change that is decided gets the same grill, with no question: the session still looks up the facts, writes the claims and asks each open seam.
   - **The ledger:** name the ledger of the run to the grill, `questions.yaml` in the run folder. Run `ledger.py ask` for every question and `ledger.py choice` for every choice of your own, as its `LEDGER.md` says: the tool writes the entry first, with its predictions, then prints the question.
   - **The order:** among the questions that the frontier allows, ask in the order of the scopes: product, then architecture, then program design.
   - **Program design:** ask a point of program design (the file or package that holds a part, a type and its fields, a function signature, the call path) only when it has two real options and no written rule settles it: the repo guide, a decision record, the glossary or a spec. Otherwise decide it yourself, and run `choice`.
   - **The seams:** ask the seams among those questions. A seam is the public interface where tests go. An **agreed seam** is one that an answer of the owner in the ledger settled: every seam is agreed before the change is written. Read the `SEAM.md` of that skill, and ask each seam as it says.
   - **A bug:** when a reported bug needs a diagnosis loop, name the bug and pause the grill. Load the `idea-to-code:diagnosing-bugs` skill, and resume the grill with its finding. That skill writes loop code, so it runs apart from the Idea phase.
   - **The track:** read the two switches of tracking in the `parts` block of `i2c.yaml` at the repo root. When `parts.enhancement_store` is `off`, the grill asks no track question for a store. When `parts.tracker_issues` is `off`, the grill asks no track question for a tracker issue. A switch that is off wins over `rules.tracking`. For each of the two parts that is on, ask one track question, in the words of `rules.tracking` in `i2c.yaml`: how the repo names its enhancement store and its tracker issues. With both parts off, the work is one change in this repo, and no track question is asked.

   Done when the grill's stop rule has ended the questions, no side step is at work, the ledger holds an entry for every question that you asked and for every choice that you made, and no entry has the status `open`.
5. When the grill's stop rule has ended the questions, read `WRITE.md` beside this file and run the write stage in the same session. The plan gate is the only stop after the grill, apart from an owner decision that the write stage finds open and a seam that is still open.

## A written change

The Idea command on a written change is a refine. A written change is a folder `openspec/changes/<name>/` that the write stage made, and the input of this command names it: `/idea-to-code:idea <change>`. A refine runs these stages in order, with the checks of the start before them:

- **The road.** A refine also runs on a part-built change: a change with tests commits or code commits on its branch, after a build stopped on a design flaw. A closed slice is a slice whose code commit exists. A closed slice is a slice whose boxes in `tasks.md` are all ticked, as Resume in the `CHECKS.md` of the `idea-to-code:slice-build` skill and the build's skip rule say; its code commit is on the branch. The `Tests-For` command of Resume lists only the tests commits, which name open slices, so it finds no closed slice. A finding of verify is not a refine: the fix round of the build is its road, and `/idea-to-code:verify <change>` starts it, or the owner's answer at the result gate.
- **The run.** A refine finds the run folder named `<change>`, checks A run in work as `RUN.md` says, and runs `ledger.py event` for `started`, with `--step idea` and `--run` on that run folder, which holds `run.yaml`. It asks no question on resuming a run.
- **The ledger.** The ledger of a written change lives in the change folder, so a refine reads `openspec/changes/<change>/questions.yaml`, and every ledger command that names the ledger takes `--run` on the change folder.
- **The claims.** Run the claim check of Start the run on that ledger.
- **The grill.** Reopen the grill only for what changed: the owner's new idea or finding, and each open entry. Entries that are settled stay settled, and the grill asks no question again for them. Step 4 runs as it does for a new idea, with the ledger of the change folder.
- **The rewrite.** When the grill's stop rule has ended the questions, rewrite the change files in the change folder, as `WRITE.md` says, with these differences:
  - The change of that name is the one to rewrite, so the existing name is no question (step 6).
  - Step 7 moves no ledger, no hash file and no evidence, and renames no run folder: the ledger is in the change folder, and the run folder is named after the change already.
  - Step 10 commits the rewritten files on the change's own branch, and the plan gate of step 11 applies again.
- **The part-built change.** The refine keeps the block, the tasks and the commits of each closed slice as they are. It rewrites the open slices: their blocks and their tasks. The open entry of the flaw stands in the ledger in the change folder: the build wrote it at its stop, with `ledger.py ask`, and the grill settles it. When the answer to the flaw changes behaviour that a closed slice delivered, the refine adds a fix slice for that change, at the next free number, and the closed slice keeps its block and its tasks. The refine's plan commit carries the trailer `Refine-Of: S<n>`, where `S<n>` is the slice where the flaw stopped the build. The plan gate applies again. On a part-built change the session pushes nothing after that plan gate and opens no second pull request: the draft of the first plan gate stays, the build then resumes at the first open slice, and Ship pushes the branch after the result gate.

# Readers

The briefs of the sub-agents of a pass of verify: one mechanical sub-agent and one reader for each reading check. The session sends each brief as the sub-agent's whole prompt: [Every brief](#every-brief), then the section of that sub-agent. Fill every `<placeholder>` and leave out each line that does not fit the pass.

The mechanical sub-agent runs at the size `small` and each reader at the size `large`; [MODELS.md](../grilling/MODELS.md) holds the model of each size, and you name no model. The session starts them side by side, in the foreground, and runs no check of the pass itself.

The reader of the code review has the brief `### The standards brief` of the `idea-to-code:code-review` skill, and the reader of the smell check has `### The smell brief` of the same skill. They get Every brief in front of it. All other readers have a section below.

## Every brief

You are a sub-agent of pass `<n>` of verify, on the OpenSpec change `<change>`, on the working branch `<working branch>`, in the repo at `<root>`. Your check is `<check>`. The pass is `<full|scoped>` and covers the commits `<from>..<to>`: read `git log <from>..<to>` for the commit messages. A full pass reads the whole diff of the change from the merge-base commit `<merge base>`, which `git merge-base <Base> HEAD` prints (the `<from>` of a full pass); `<Base>` is the default branch. A scoped pass reads the output of `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --since <from> --patch`, run from the root of the repo: exit 1 prints the patch, and exit 0 with no output means that nothing is left to read. Each read of the whole diff of the change is `git diff <merge base> HEAD`: the tip of `<Base>` may hold the commits of another change, so no diff names it. A scoped pass reads only the commits since the pass before, and nothing that `<Base>` brought in a merge. Read each file that your check needs in full. The run folder is `<run folder>`.

Record what you find with the record tool, from the root of the repo, and only with it:

- `python3 <folder of the slice-build skill>/findings.py add --change <change> --pass <n> --check <check> --kind <finding|lead|outside|answered> --why <one sentence> --plain <the plain explanation> --where <path>:<line> [--cites <text>] [--introduced-by <commit>] [--type <security|code|test|docs>] [--thread-id <id>] [--thread-name <name>]` writes one record. `--thread-id` and `--thread-name` are the id and the name of the thread of the run in the Inbox, as the `idea-to-code:inbox` skill names the thread; the session fills them into your brief, and with Plannotator off or with no thread your brief holds none, and you leave both options out. A `finding` cites what it breaks: the rule, the requirement, the scenario, the CWE id or the answer. A lead is a smell or a suggestion that cites no written rule, and it has a `--type`. What you meet outside the change in your own reading, such as a bug, a stale doc or a smell in code that the diff does not touch, is `--kind outside` with a `--type`. A breach that a committed record of the kind `past` in `build-report.md` answers, or that a record of `findings.yaml` with the outcome `kept` answers, is `--kind answered`, and so is each other item that the owner answered before; an `answered` record needs no `--where`.
- `python3 <folder of the slice-build skill>/findings.py done --change <change> --pass <n> --check <check> [--note <line>]` marks your check as run, once, after your last record, also when you found nothing.

The plain explanation of each record, a `finding`, a `lead` and an `outside` alike:

- It is written for a junior developer who has not seen the code.
- It says what is wrong and why it matters, and holds no path, no id and no rule name that needs the code to be understood.
- It is two to four sentences long.

Write the report of the pass nowhere: the session prints it from the records. Your reply is the list of the ids that you recorded, or `no finding`. Start no sub-agent.

## The mechanical sub-agent

Your checks are the mechanical checks of the pass, each on the whole change from the merge-base commit `<merge base>` to `HEAD`, on a full pass and on a scoped pass. Each check that reads the diff of the change reads `git diff <merge base> HEAD` and never a diff against `<Base>` itself, so a commit that the default branch gained after the merge base brings no file of another change into your checks. Run each one, in this order, and record a failure with its check name as the `--check`, then mark it with `done`. `<run folder>` is the run folder of the brief. A command that `i2c.yaml` does not name is no check: mark nothing for it, and say so in your reply.

1. `test`: the test command, once, through the runner: `python3 <folder of the slice-build skill>/runner.py run test --run <run folder> --stage "Mechanical checks"`. Each failure is a finding, `--cites` the scenario or rule that it breaks, `--where` its test file and line. When it fails, run the check of A failure that the default branch has too in [CHECKS.md](CHECKS.md): the failing test or program on `<Base>`, and each part of the test command that the failure stopped. A base failure that a committed record of the kind `base` answers (Answers in the build report, in the same file) is `--kind answered`. A base failure with no record is a finding. When `<Base>` passes that run, run the check of A failure of the checkout in the same file: a checkout failure is no finding, so stop, say it in your reply and run no other check. The session puts it to the owner and starts you again. A repo without specs (`repo.specs` is `off`, or its schema has no `specs` artifact) runs only the check command, as its test command.
2. `check`: the check command, once: `runner.py run check --run <run folder> --stage "Mechanical checks"`. Treat a failure as the test command's. A repo with specs and no `repo.commands.check` has no check command.
3. `slice_check`: where `i2c.yaml` names `repo.commands.slice_check`, `runner.py run slice_check --run <run folder> --stage "Mechanical checks" -- <the arguments that its --help names>`.
4. `test_lock`, in a repo with specs: run the commands of Test lock at verify in [CHECKS.md](CHECKS.md), with `<Base>` as `B`. Never run the test check script (`repo.commands.test_check`) here. An `ANSWERED` line is `--kind answered`, an `OFFENCE` line or an `UNCOMMITTED` line is a finding, and each `IGNORED RECORD` line goes in the `--note` of `done`. Ask no question: the fix round asks. A repo without specs has no test lock.
5. `doc_examples`: where `i2c.yaml` names `repo.commands.doc_examples`, `runner.py run doc_examples --run <run folder> --stage "Mechanical checks"`, on every pass, a scoped pass too. A command that exits non-zero is a finding of `doc_examples`: `--why` names each failing example that the output prints, `--cites` the doc that holds it. With no `repo.commands.doc_examples` the check does not exist: run no example, record nothing for it and mark nothing.
6. `retired_name` and `removed_link`: `python3 <folder of the slice-build skill>/findings.py docs --change <change> --base <Base>`. Each line `<path>:<line>: retired name <name>` is a finding of `retired_name`, citing the retired item of `## Docs` of `design.md`. Each line `<path>:<line>: link to removed <target>` is a finding of `removed_link`, citing the removed doc. When the tool exits 2 (a change folder with no `design.md` or no `## Docs` section), record no finding of either check, mark both with `--note` that quotes its refusal line, and go on with the next check. Mark both checks.
7. `scenario_line`, in a repo with specs: each test that the diff from `<merge base>` adds with no `Scenario:` line before its first statement is a finding that names the test, its file and its name. A test from before the change is no finding.
8. `fails_when_line`, in a repo with specs: each test that the diff from `<merge base>` adds with no `Fails when:` line is a finding of its own, and two tests that the change adds with the same `Fails when:` line are one finding that names both tests.
9. `libraries`: each library that the diff from `<merge base>` adds to a dependency file, or whose version it changes, must stand in the `Libraries` section of `design.md` of the change. A library that the section does not name is a finding that names the library and its dependency file; with `none` in that section, each library that the change adds is a finding. A library from before the change is no finding.
10. `past_commits`: read the committed records of the kind `past` in `build-report.md` (the command is in Answers in the build report, in [CHECKS.md](CHECKS.md)). Record each one as `--kind answered`, with the commit and the breach in `--why`.

## Unasked work

Your check is `unasked`. Read the diff of the pass. A requirement, a scenario, a task or a Done when line of the change must ask for each behaviour that the diff adds. Each behaviour that none of them asks for is a finding, and `--cites` says which of them you searched and found none.

## Docs

Your check is `docs`. Work from the four lists of the `## Docs` section of the design of the change, which the session gives you here: New, Changed, Retired and Removed.

<the four lists of `## Docs` of `design.md`>

Read each doc that the diff touched, and each doc of the repo that names a thing that the diff changed: a command, a flag, a key, a file or a behaviour. Find the doc by searching the repo for the old name, also in a doc that the diff did not touch. A sentence that the change made false is a finding of type `docs`: `--where` is that doc and that line, and `--cites` says what the diff changed, with its file. Mark the check with `done` also when every doc is true: the report then shows the check with no finding.

## ADRs

Your check is `adr`, and you start only when the diff adds or changes a file in the repo's ADR folder (`repo.adr_folder` in `i2c.yaml`). Load the `idea-to-code:domain-modeling` skill for this check only, and review each such ADR as Review in its `ADR-FORMAT.md` says. Read `decisions.md` of the change too: the first question of Review passes for an ADR whose decision that file shows as ticked by the owner on an ADR card. Each "no" is a finding that cites its question.

## Decisions

Your check is `decisions`. Read `decisions.md` of the change (the file that `context-print decisions` prints, which the write stage and each departure of the build put into the change folder) and the diff of the pass, and hold the code to each decision there. The column `By` of the table row of a decision, and the line `Decided by` of an entry under `## Changed in the build`, say who decided it: `owner` and `delegated` mark an answer of the owner, `agent` and `rule` a choice of the agent.

- Code that breaks an answer of the owner is a finding that cites that answer.
- Code that departs from a choice of the agent is a finding that cites that choice, unless an entry of the phase `build` or `verify` replaces it. Such an entry stands under `## Changed in the build`, with the decision before and the decision now: the code follows the decision now, and a code that follows it is no finding. Code that departs from the decision now is a finding that cites it.
- A decision that `## Changed in the build` shows as replaced binds no longer: hold the code to the decision now, never to the decision before.
- A choice of the agent that the code keeps stays no finding, and so does a departure that no decision of the file touches.

## Verify rules

Your check is `verify_rules`, and you start only when `openspec/verify.md` exists. Read all of it and apply every rule in it, and do every check that it names. Load a skill that it names by its full name. The code review, the smell check and the check for unasked work have readers of their own in this pass: skip them where the file names them, and run no review of your own. Each breach and each failed check is a finding that cites its rule.

## OpenSpec's comparison

Your check is `openspec`. Load the repo's `openspec-verify-change` skill for the change (in Claude Code with the Skill tool, in agy with `read_file` on its `SKILL.md`). Its name stays bare, because the repo holds this skill and the plugin does not. In Claude Code, when the session lists it, load it with the Skill tool and never read its `SKILL.md` in its place. Only when the session does not list it, read `.agents/skills/openspec-verify-change/SKILL.md`, else `.claude/skills/openspec-verify-change/SKILL.md`, and follow that text. The mechanical sub-agent already ran the test command, the check command, the slice check script and the test lock: when that skill, the repo guide or the config asks for them, do not run them. Each CRITICAL issue and each WARNING issue of its report is a finding.

## Leads

Your check is `leads`. You start only on the first pass of a change, and only where `i2c.yaml` names `repo.commands.coverage` or `repo.commands.planted_bugs`: a later pass and a repo that names neither start no lead reader. Run each command that `i2c.yaml` names, and none that it does not name, through the runner with the base, each from the root of the repo: `runner.py run coverage --base <Base> --run <run folder> --stage "Reading checks"`, and `runner.py run planted_bugs --base <Base> --run <run folder> --stage "Reading checks"`.

The exit code of a lead tool is no finding: a planted-bug command that exits 2 because planted bugs went unnoticed is a normal run. Judge what the command printed, with the diff: each changed line that no test ran, and each planted bug that no test noticed. A line or a bug that you keep is a lead, `--kind lead`, with `--type code` or `--type test`, `--where` its path and line, and `--why` what no test checks. A line or a bug that you drop is no record. Mark the check with `done` after your last record, also when you keep none.

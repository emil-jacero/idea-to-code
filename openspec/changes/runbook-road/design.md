# Design

## Context

The research read two private operations workspaces, the Claude Code sessions of their routine work, and what Plannotator and Claude Code offer. The short form of what it found is in [evidence/summary.md](evidence/summary.md). The full ledger and the raw evidence stay private, outside the repo, because they hold the names of private repos and the owner's own words.

The best session was a kernel upgrade over four clusters. It worked because of one plan file with a status table and notes, stop rules for values that must not change, one go of the owner per cluster, backups proved before each change, and lessons written back into the plan. It hurt where state was lost at a compaction, where a reply of the owner raced a destructive step, and where a command taken for read-only changed a machine.

The flow today has four step commands for changes. Their run folder, `run.yaml` and the ledger tool are the parts that this change reuses.

## Goals / Non-Goals

**Goals:**

- Capture a well-run operation as a runbook that the next run follows.
- Run a runbook with one go per target, and an ask before each destructive command.
- Keep a record of every run in git, so that each run can improve the runbook.
- Keep the state of a run in files, so that a compaction or a new session loses nothing.

**Non-Goals:**

- Runbooks that run on a schedule with no person in the session (emil-jacero/idea-to-code#18).
- Generic runbooks in the plugin: the folder ships empty.
- A scan for secrets, and any command that runs on a cluster during the build of this change.

## Decisions

### The procedure is called a runbook

The rerunnable procedure is a runbook, and its commands are `runbook-capture`, `runbook-run` and `runbook-learn`. One of the private workspaces already keeps dozens of RUNBOOK files. The word routine was not taken, because Plannotator uses it for a scheduled prompt and Claude Code used it for cloud scheduled tasks.

### A road beside the step commands, with no OpenSpec change

The three runbook commands form a road of their own. They write no change folder and call no step command. An operation that needs new code starts a normal change instead. The commands share the run folder, `run.yaml` and the ledger tool with the step commands, so `run.yaml` and the ledger tool accept the three runbook steps.

### Runbooks run with a person in the session

The first release runs a runbook only in a session where the owner can answer. Plannotator has no gate that blocks unattended work, so read-only runbooks on a schedule wait for the later change.

### Three layers: runbook, target facts, run plan

- The runbook, `runbooks/<name>.md` in the operations repo, is the generic procedure. Its front matter holds its name, description, parameters and destructive commands. Its body holds the sections Why, Preflight, Stop rules, Steps, Verify and Rollback.
- The facts of a target (addresses, versions, the node that holds a GPU) stay in the documents of the target, and the runbook points to them.
- The run plan, `runbooks/runs/<yyyy-mm-dd>-<runbook>/plan.md`, holds what one run needs: the trigger, the values of the parameters, a status table with one row per target, and notes.

A runbook belongs in the repo whose systems it changes, so that the repo works in a lone clone. The plugin gets an empty `runbooks/` folder with a README, for generic runbooks later.

### Capture reads the plan file, the transcript, or both

Not everyone writes a plan file, so capture works from a transcript alone too. Where both exist, it reads both. Transcripts are deleted after 30 days by default and can hold secrets that a command printed, so capture copies the transcript into the run folder first and reads only the copy. The run folder is outside the repo, so no commit can hold it. Capture finds the transcript by the session that the owner names; else it lists the newest sessions of the repo and the owner picks one. It asks the owner each gap that neither source fills.

### One go per target, and stop rules that stop the run

The owner says go once per target, and the run does the steps of that target without more questions. A stop rule of the runbook names a value that must not change. When a check shows that it changed, the run stops before the next step and records a finding. Before each destructive command, the run reads the plan and the owner's answers again, so that a late "check it first" still stops the command.

### Destructive commands ask first, also in auto mode

A runbook lists its destructive commands in its front matter. In Claude Code, the check script copies each pattern into `permissions.ask` of the committed `.claude/settings.json` of the operations repo. A prototype showed that such a rule stops a matching command even in auto mode, and that the same command runs without it. The rule then holds in every session of that repo, also outside a runbook run. `agy` has no such rule, so there the go and the re-read before the command are the gate. A hook script was not chosen: it needs code to keep, and the flow may require no hook.

The script only adds rules. It prints each ask rule that no pattern of the runbook names, and removes none, because it cannot tell the rules of the runbook from the owner's own, and a rule left behind only asks once more.

### Every run is kept, with its findings

The state of a run is in three files: `run.yaml` and the ledger in the run folder, and the run plan in the repo. A new session reads them and goes on from the first target that the status table does not show as done.

The ledger of a run holds each go and each stop of the owner with its why, as decisions, and each deviation, issue or problem as a finding. A finding holds the step, the kind and what happened, and it is open until learn fixes it. When the run ends or stops, it moves its ledger and the hash file beside the plan and commits all three. So every run of a runbook stays in git. A Markdown section in the plan was not chosen, because a tool cannot read its state, and a separate log was not chosen, because the ledger tool already writes, hashes and checks one file per run.

### Learn turns findings into fixes of the runbook

Learn reads the committed ledgers of the runs of a runbook and lists the open findings. It proposes a change of the runbook, which the owner reviews. When the owner takes it, learn commits the runbook, runs the check and the ask rules again, and marks each finding it fixed with that commit.

### A method skill holds the form and the check script

The form of a runbook and of a run plan, and the check script, live in a method skill, `skills/runbook/`, beside the three command folders. A command folder holds only its `SKILL.md`, and three commands read the same form, as the config check lives in the setup skill. The script runs with `python3` and a YAML parser only. Its commands are `runbook <file>`, `plan <file>` and `ask-rules <runbook> --settings <file>`, with exit 0 on success, 1 with one line per fault, and 2 for a wrong call or a missing file.

### The runbook commands need no config file

An operations repo may use no OpenSpec at all, and the road writes no change. So a runbook command reads `i2c.yaml` where the repo has one (the review tool, the commit rules) and runs its check script then, and goes on with defaults where it has none. The step commands keep their rule that the file must exist.

### Plannotator is optional

Where the review tool is Plannotator, the commands ask their questions and each go in the Inbox, and offer the runbook and each run plan for a review with a gate. Otherwise they ask in the chat. Every command works the same in Claude Code and in `agy`, except the ask rules, which only Claude Code reads.

### A tenth reference document and a raised cap

The rules of the road go into `docs/reference/operations.md`, listed in the reference README and built as a page of the site. The nine documents hold 19,159 words against a cap of 19,166, so the cap rises to 21,500 words for the ten documents together. A cap per document was not chosen: one total keeps the check as it is.

### The private record stays outside the repo

The ledger of this change and the raw evidence hold the names of private repos and the owner's words. They stay in the run folder outside the repo. The change folder holds one redacted summary of the evidence instead, and this design states every decision in plain words.

## Risks / Trade-offs

- **A secret in a committed record.** A run plan and a ledger are committed in the operations repo. The skill text forbids a secret there, and the owner reviews the plan at its gate, but nothing scans for one. A later change can add a scan.
- **Ask rules only in Claude Code.** In `agy`, a destructive command depends on the go and the re-read alone.
- **Ask rules that stay.** A rule that no runbook names any more keeps asking until the owner removes it; the script names each one.
- **Behaviour that no test covers.** What capture, run and learn do is agent behaviour. Verify checks it once with a real capture, as the behaviour check below says.

## Behaviour check

What the three commands do is checked at verify, not by an automated test. Verify runs capture on the plan file of the kernel upgrade in the private operations repo, which writes a runbook there, and runs run for a made-up next version up to the first go, which writes a run plan. The owner reads both, and the check script passes on both. No command touches a cluster, and nothing is committed in that repo without the owner's word.

## Slices

### S1: Ledger additions
Delivers: the ledger tool takes the three runbook steps as events, refuses an unknown step, and writes and fixes findings (the scenarios of the ledger tool, the question ledger and the run folder in this change)
Seam: the command line of ledger.py on a scratch run folder
Depends on: none
Done when: `ledger.py finding add`, `finding fix` and `event --step runbook-run` work on a scratch run folder, and `check` passes on a ledger that holds a finding

### S2: Runbook check script
Delivers: the runbook check, the plan check and the ask rules (the scenarios of the check script and the ask rules)
Seam: the command line of the check script, run on runbook files in a scratch operations repo
Depends on: none
Done when: the script exits 0, 1 and 2 as specified on runbook and plan files, and `ask-rules` adds rules to a settings file without removing any

### S3: Runbook skill and the three commands
Delivers: the `runbook` skill, the three runbook commands in both harnesses, and the empty `runbooks/` folder of the plugin (the scenarios of the commands and the generic runbooks folder)
Seam: maintainer/check_tree.py on a copy of the repo tree
Depends on: S1, S2
Done when: `maintainer/check_tree.py` passes with the four new skill folders, and fails on a second file in a runbook command folder or in `runbooks/`

### S4: Reference document and word cap
Delivers: `docs/reference/operations.md`, its listing in the reference README, and the cap of 21,500 words (the scenarios of the reference documents)
Seam: maintainer/check_tree.py on a copy of the repo tree
Depends on: S3
Done when: `maintainer/check_tree.py` passes with ten reference documents under the new cap, and fails without `operations.md`

### S5: Site page of the tenth document
Delivers: the site holds 14 pages, with the page of `operations.md` (the scenarios of the site)
Seam: the command line of build_site.py on the repo tree
Depends on: S4
Done when: the site build on the repo tree writes 14 pages, `docs/reference/operations.html` among them

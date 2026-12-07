## ADDED Requirements

### Requirement: Three runbook commands ship in the plugin
The plugin SHALL ship three runbook commands as skill folders: `runbook-capture`, `runbook-run` and `runbook-learn`. Each SHALL be listed as `/idea-to-code:<command>` in Claude Code and in `agy`, and each folder SHALL hold only its `SKILL.md`. The runbook commands SHALL NOT be step commands: they write no OpenSpec change, and the four step commands do not call them.

#### Scenario: The commands in the plugin
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and `skills/runbook-capture/SKILL.md`, `skills/runbook-run/SKILL.md` and `skills/runbook-learn/SKILL.md` exist with the folder name as their `name:`

#### Scenario: A runbook command folder with a second file
- **GIVEN** a copy of the repo tree where `skills/runbook-run/` holds a file `notes.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `skills/runbook-run/notes.md` and exits non-zero

### Requirement: A runbook is one file in the operations repo
A runbook SHALL be one Markdown file, `runbooks/<name>.md`, in the repo whose systems it changes. Its body SHALL hold the sections `## Why`, `## Preflight`, `## Stop rules`, `## Steps`, `## Verify` and `## Rollback`, in this order. The facts of a target, such as its addresses and versions, SHALL stay in the documents of the target, and the runbook SHALL point to them.

#### Scenario: A runbook in the form
- **WHEN** the runbook check runs on a runbook with the four front matter keys and the six sections
- **THEN** the exit code is 0

### Requirement: The front matter of a runbook
The front matter of a runbook SHALL hold `name` (the file name without `.md`), `description`, `parameters` (a list of items with `name` and `description`) and `destructive` (a list of command patterns).

#### Scenario: A runbook without its destructive list
- **WHEN** the runbook check runs on a runbook whose front matter has no `destructive` key
- **THEN** the exit code is 1, and the output names the file and the missing key

### Requirement: The runbook check is a script of the plugin
The `runbook` skill SHALL hold a check script that runs with `python3` and a YAML parser only. Its command `runbook <file>` SHALL check the form of a runbook, and its command `plan <file>` SHALL check the form of a run plan. Each SHALL exit 0 on a file in the form, 1 with one line per fault (the file, the line where there is one, and the fault), and 2 when the file is missing or the call is wrong. The script SHALL NOT change the file it checks.

#### Scenario: A section out of order
- **WHEN** the runbook check runs on a runbook whose `## Verify` stands before `## Steps`
- **THEN** the exit code is 1, and the output names the file and both sections

#### Scenario: A missing file
- **WHEN** the runbook check runs on a path that does not exist
- **THEN** the exit code is 2

### Requirement: The destructive commands become ask rules
The check script SHALL have a command `ask-rules <runbook> --settings <file>` that adds one rule `Bash(<pattern>)` to `permissions.ask` of the JSON settings file for each pattern of the `destructive` list that the file does not hold yet. It SHALL keep every other key and rule of the file, create the file when it does not exist, write valid JSON, and remove no rule. It SHALL print each rule that it added, and each `Bash` ask rule of the file that no pattern of the runbook names.

#### Scenario: Rules are added
- **GIVEN** a settings file with one allow rule and no ask rule
- **WHEN** `ask-rules` runs for a runbook with the destructive pattern `talosctl upgrade *`
- **THEN** the file parses as JSON, still holds the allow rule, and `permissions.ask` holds `Bash(talosctl upgrade *)`

#### Scenario: A second run changes nothing
- **WHEN** `ask-rules` runs twice for the same runbook
- **THEN** the file after the second run equals the file after the first run

#### Scenario: A rule that the runbook no longer names stays
- **GIVEN** a settings file whose `permissions.ask` holds `Bash(kubectl delete *)`
- **WHEN** `ask-rules` runs for a runbook that does not list `kubectl delete *`
- **THEN** the rule is still in the file, and the output names it

### Requirement: Capture writes a runbook from a session
`runbook-capture` SHALL read the plan file of the session, its transcript, or both, as the owner has them. It SHALL ask the owner each gap that neither source fills, write `runbooks/<name>.md`, run the runbook check until it passes, and run `ask-rules` on the Claude Code settings of the repo.

#### Scenario: Capture from a plan and a transcript
- **WHEN** the owner runs `runbook-capture` with a plan file and a session
- **THEN** the run folder holds a copy of the transcript, `runbooks/<name>.md` passes the runbook check, and no commit holds the transcript

#### Scenario: Capture with no plan file
- **WHEN** the owner runs `runbook-capture` with only a session
- **THEN** the runbook is written from the transcript copy and the answers of the owner

### Requirement: A transcript is read from a private copy
Before `runbook-capture` reads a transcript, it SHALL copy it into the run folder and read only the copy. It SHALL commit no transcript and no copy. It SHALL find the transcript by the session that the owner names, else list the newest sessions of the repo for the owner to pick.

#### Scenario: The owner names no session
- **WHEN** the owner runs `runbook-capture` and names no session
- **THEN** the command lists the newest sessions of the repo and asks the owner to pick one

### Requirement: Every run keeps a record in git
`runbook-run` SHALL write a run plan, `runbooks/runs/<yyyy-mm-dd>-<runbook>/plan.md`, with the trigger, the values of the parameters, a status table with one row per target, and a notes section. It SHALL keep the ledger of the run in its run folder while the run is at work, and, when the run ends or stops, SHALL move the ledger and its hash file beside the plan and commit them with the plan. A second run of one runbook on the same day SHALL take the suffix `-2`, then `-3`.

#### Scenario: A run ends
- **WHEN** a run of the runbook `talos-upgrade` ends on 2026-12-08
- **THEN** `runbooks/runs/2026-12-08-talos-upgrade/` holds `plan.md`, `questions.yaml` and `questions.yaml.sha256` in one commit, and the plan passes the plan check

### Requirement: A go per target and a stop on a stop rule
Before the first step on each target, `runbook-run` SHALL ask the owner for a go on that target, and SHALL write the question and the answer with its why to the ledger of the run. When a stop rule of the runbook is broken, the run SHALL stop before the next step, and SHALL write the stop as a finding. Before each command of the `destructive` list, the run SHALL read the plan and the answers of the owner again, and run the command only when no answer since the go holds it back.

#### Scenario: The owner holds a target back
- **GIVEN** the owner gave the go for a target, and later wrote "check if it is empty first"
- **WHEN** the run reaches a destructive command on that target
- **THEN** the run does not run the command, and asks the owner first

#### Scenario: A stop rule is broken
- **WHEN** a check of the run shows that a value the runbook names as fixed has changed
- **THEN** the run stops before the next step, and the ledger holds a finding of the kind `problem` for that step

### Requirement: A run goes on after a compaction
The state of a run SHALL be in its files: `run.yaml`, the run plan and the ledger. When a session goes on with a run, `runbook-run` SHALL read the three files and go on from the first target and step that the status table does not show as done.

#### Scenario: A new session goes on
- **GIVEN** a run whose status table shows the first two targets done
- **WHEN** a new session runs `runbook-run` on that run
- **THEN** it asks for the go on the third target, and asks no question again whose answer the ledger holds

### Requirement: What goes wrong is a finding
Each deviation from the runbook, each issue and each problem that a run finds SHALL be a finding in the ledger of the run, with the step, the kind and what happened. A secret SHALL NOT be written into a finding, the run plan or the ledger.

#### Scenario: A deviation
- **WHEN** a run takes a step that the runbook does not hold
- **THEN** the ledger holds a finding of the kind `deviation` that names the step

### Requirement: Learn fixes the runbook from the findings
`runbook-learn` SHALL read the ledgers of the runs of a runbook under `runbooks/runs/`, list each open finding, and propose a change of the runbook for the owner to review. When the owner takes a change, learn SHALL commit the runbook, run the runbook check and `ask-rules`, and mark each finding that the change fixes as fixed with that commit.

#### Scenario: A finding is fixed
- **GIVEN** a committed ledger with one open finding
- **WHEN** the owner takes the change of the runbook that learn proposes for it
- **THEN** the finding holds the state `fixed` and the commit of the runbook

### Requirement: The runbook commands need no config file
A runbook command SHALL read `i2c.yaml` when the repo holds one, and SHALL go on with the defaults when it does not. Where the repo holds `i2c.yaml`, the command SHALL run the config check script before its first other write, and SHALL stop when it fails.

#### Scenario: An operations repo with no config file
- **WHEN** the owner runs `runbook-capture` in a repo that holds no `i2c.yaml`
- **THEN** the command goes on, and asks its questions in the chat

### Requirement: Plannotator is an optional part of the road
Where `parts.review_tool` is `plannotator`, the runbook commands SHALL ask their questions and the go of each target in the Plannotator Inbox, and SHALL offer the runbook and each run plan for review with a gate. Without it, they SHALL ask in the chat. A runbook command SHALL work the same in Claude Code and in `agy`, except the ask rules, which only Claude Code reads.

#### Scenario: No review tool
- **WHEN** a runbook command runs in a repo whose `parts.review_tool` is not `plannotator`
- **THEN** it asks each question in the chat

### Requirement: The plugin holds a place for generic runbooks
The plugin SHALL hold a folder `runbooks/` with one `README.md`, which says that the folder holds generic runbooks and holds none yet. `maintainer/check_tree.py` SHALL fail when the folder holds another file.

#### Scenario: The folder ships empty
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and `runbooks/` holds only `README.md`

---
name: verify
description: "Verify a built OpenSpec change in the current repo. Use it whenever the user asks to verify a change, in place of the repo's openspec-verify-change skill."
argument-hint: "[change-name]"
---

Run the verify step of the Idea to Code flow in the current repo. A line of the check script that starts with `news:` is shown in the first answer, and the command goes on.

The input of this command is the text that the owner typed after the command, if any. Claude Code also shows that text on an `ARGUMENTS:` line. For this command, the input is a change name.

Where this command asks the owner or reports, follow the `idea-to-code:inbox` skill, which says where each goes and in what form, and the `idea-to-code:writing-for-owner` skill, which says how it is worded; and "the session" is the agent that starts the sub-agents.

Where the folder that the session starts in is a workspace (its `i2c.yaml` holds the block `workspace`), read `WORKSPACE.md` of the `idea-to-code:grilling` skill first, before the checks of the start. It names the repo that holds the change, and the checks of the start and every command then run at the root of that repo.

Make the three checks of the start before any other write, in this order:

- **Old places.** Look for an old place. What an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill, lists each one: read that section before you look, and read that section only. When the repo holds one, do not convert: write nothing, stop and name `/idea-to-code:setup`, which converts the repo. Then the owner starts this command again.
- **The file.** With no `i2c.yaml` at the root of the repo, write nothing, stop and name `/idea-to-code:setup`.
- **The check script.** Run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`. The folder of the setup skill is the `setup` folder beside the folder of this skill. When the script does not exit 0, write nothing else: show the messages of the script and stop.

Done when the repo holds no old place and the check script exits 0.

Select the change first. When the input holds a name, use it. When there is no input, use the change that this conversation names. With none named, run `openspec list --json` and use the only active change. With several active changes, ask the owner which one, as one question in the form of the `idea-to-code:grilling` skill. With no active change, say so and stop: there is nothing to verify. Say which change you use.

Then start the run, with the change name as its `<name>`. Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder with the command it gives. Check A run in work as that file says: it starts with `context-print resume --run <run folder>`. Then write the event `started` with `context-record add event --kind started --step verify --run <run folder>` of the `idea-to-code:context` skill. Verify ends with one more event, the last record of the run: `ended` or `stopped`, as the section The end says, or `stopped` with its note (`--note`), written before the turn ends, when it ends before it.

Run `context-print autonomy --run <run folder>` for the run before your first answer, and name the autonomy of the run and its place in that answer.

Verify runs in five stages, in this order: Intake, Mechanical checks, Reading checks, Report and verdict, and Fix round. A stage starts only when the stage before it is done, with one exception: the readers of Reading checks start in the same message as the mechanical sub-agent of Mechanical checks. The stage Fix round runs only when a finding of the change is open, one of the pass or one from an earlier pass.

At the start of each stage run `context-send stage "<stage name>" --run <run folder>`, with the name of the stage: `context-send stage "Intake"`, `context-send stage "Mechanical checks"`, `context-send stage "Reading checks"`, `context-send stage "Report and verdict"` and `context-send stage "Fix round"`. Run the three stages of a pass again in every later pass, so that `context-send stage "Mechanical checks"` opens each pass with a stage opener in the thread of the run.

Verify keeps a clean context. In every session, one that built and one that did not, a worker included, the session runs no check of a pass itself: it starts the sub-agents of a pass, and the sub-agents run the checks and record what they find. In the stage Fix round the session runs the checks of the fix round itself, as that stage says. The session starts the sub-agents with the briefs of [READERS.md](../slice-build/READERS.md), and names the change, the working branch, the pass and its commits, and nothing of the build. No brief names a path under `evidence/`. The mechanical sub-agent runs at the size `small` and each reader at the size `large`; [MODELS.md](../grilling/MODELS.md) holds the model of each size, and the session names no model.

## Intake

1. Work from the repo root. Read the repo guide (`AGENTS.md`, else `CLAUDE.md`), the files it names and `openspec/config.yaml`.
2. Read the state of the change: `openspec instructions apply --change <name> --json`. Verify takes in a change whose every slice is closed. When the state is blocked, show what is missing and stop. When a task is not complete (`progress.remaining` is above 0), the build has not ended. Report each task section that holds an open box, name `/idea-to-code:build <name>`, which resumes the build, and stop.
3. Test whether the verify rules file exists: `openspec/verify.md`, from the repo root. Do this on every run, with a command or a file read. Do not answer it from memory or from a line of the config. OpenSpec's own verify skill does not name this file, so this command does. Test also that the repo's `openspec-verify-change` skill is there: the session lists it, or `.agents/skills/openspec-verify-change/SKILL.md` exists, or `.claude/skills/openspec-verify-change/SKILL.md` exists. When it is not there, say so and stop. Start no sub-agent first.
4. Find the default branch, once, with the lines of Default branch in the `CHECKS.md` of the `idea-to-code:slice-build` skill, and keep the name: it is `Base`.
5. When `i2c.yaml` does not name a command that the mechanical checks need (the test command in a repo with specs, the check command in a repo without specs), ask the owner one question in the form of the `idea-to-code:grilling` skill, with the command that you find in the repo's build files as the recommended option. The command of the owner's answer holds for this run and for its fix round, and goes into the brief of the mechanical sub-agent. An answer that names the check command also holds for each commit: give it to the `idea-to-code:commit` skill.

Done when the repo holds no old place, the check script exits 0, the change is selected and its build has ended, and `Base` and each command that the checks need are known.

## A pass

Each pass runs the stages Mechanical checks, Reading checks and Report and verdict. The session starts a pass with `python3 <folder of the slice-build skill>/findings.py pass --change <name> --base <Base> --rules <openspec/verify.md, or none>`, from the repo root. It prints `pass <n> <full|scoped> <from>..<to>`: keep `<n>`, the kind and the range. The first pass of a change is full: its readers read the diff from the merge base of `Base` to `HEAD`. A later pass is full when the last full pass recorded at least `repo.verify.full_pass_at` findings of the change (3 when the key is absent), and otherwise scoped: its readers read only the commits after the last commit of the pass before, through `ship.py unseen --since`, so they read nothing that `Base` brought in a merge. A lead and an item outside the change do not count. The tool decides, and the session follows its line.

## Mechanical checks

Start the mechanical sub-agent with Every brief and The mechanical sub-agent of [READERS.md](../slice-build/READERS.md). Fill `<merge base>` of Every brief, in this brief and in each reader's, with the commit that `git merge-base <Base> HEAD` prints (the `<from>` of a full pass): give the commit itself, not only `<Base>`. It runs the mechanical checks on the whole change on every pass, a scoped pass too: the test command, the check command, the slice check, the test lock, the examples of the docs, the two docs checks by machine (retired names and links to removed docs), the tests that the diff adds with no `Scenario:` line, the tests that it adds with no `Fails when:` line and the tests that it adds with the same `Fails when:` line as another, the libraries of the change, and the owner's answers on past commits. It runs each command through the runner, with the stage `Mechanical checks`. Start it in the same message as the readers of the next stage, so that they run side by side. When its reply puts a checkout failure to the owner, ask the owner as that failure says in `CHECKS.md`, and start the mechanical sub-agent again after the answer.

Done when the mechanical sub-agent has replied and has marked each of its checks with `findings.py done`.

## Reading checks

Start one reader for each reading check of the pass, each with Every brief and its section of [READERS.md](../slice-build/READERS.md), together with the mechanical sub-agent:

- the code review (`code_review`), with `### The standards brief` of the `idea-to-code:code-review` skill, and the smell check (`smell`), with its `### The smell brief`: two readers, each with a brief of its own. Load the `idea-to-code:code-review` skill, take the standards sources of its step 3 and its `Project rules:` line, and fill `<standards sources>` and `<Project rules line>` of the standards brief with them;
- the check for unasked work (`unasked`);
- the docs (`docs`): each doc that the diff touched or that names a thing that it changed, and each sentence that the change made false; fill its brief with the four lists New, Changed, Retired and Removed of the `## Docs` section of `design.md` of the change, copied as they stand;
- the ADRs (`adr`), only when the diff of the pass adds or changes a file in the repo's ADR folder (`repo.adr_folder` in `i2c.yaml`);
- the decisions (`decisions`);
- the verify rules of the repo (`verify_rules`), only when `openspec/verify.md` exists;
- OpenSpec's comparison (`openspec`);
- the leads (`leads`), on the first pass only, where `i2c.yaml` names `repo.commands.coverage` or `repo.commands.planted_bugs`.

Each reader reads the diff of the pass: the whole diff on a full pass, the output of `ship.py unseen --base <Base> --since <from> --patch` on a scoped pass. Each records with `findings.py add` and ends with `findings.py done`.

Done when each reader has replied and has marked its check with `findings.py done`.

## Report and verdict

Print the explained file of the pass: run `python3 <folder of the slice-build skill>/findings.py explain --change <name> --pass <n>` and keep its output in the run folder as `<run folder>/explained/pass-<n>.md` (make the folder `explained` first). Show that file to the owner word for word, where the `idea-to-code:inbox` skill says a report goes: with Plannotator on, in the thread of the run, as a file attached to one short message of `context-send say --run <run folder> --file <text> --attach <run folder>/explained/pass-<n>.md`, whose text names the pass, the count of its findings and what comes next, in the form of the `idea-to-code:writing-for-owner` skill, and the chat holds one line that names the thread; with Plannotator off, as text in your reply. The session changes no word of the file and adds none. The file is kept in no commit. A pass with no finding sends the message too. A tool call or a loaded skill is no show. Do this on every pass, on a pass of the fix round too, before the fix round. `findings.py report` stays the report that a tool or a gate reads for itself, and the owner is shown the explained file.

Give the verdict only after the explained file of this pass is shown. Verify has passed when no record of the kind `finding` of the change is open, one of this pass or one of an earlier pass (the section `## Open from earlier passes` of the report of `findings.py report`): a record whose outcome in `findings.yaml` is empty or `open`. A finding that the owner kept after the third round has the outcome `kept` and is no longer open. A lead stays in the report and does not keep verify from passing, unless the repo guide says that a listed lead is an open finding. With findings, go to the stage Fix round.

Then note each lead in the log of the run, for each `Debt entry: D<n>` that the report names under `## Leads` or `## Outside the change`. Run `context-print resume --run <run folder>` first: when a `Leads:` line of it names that id, the note exists and you write no second one. Otherwise write one `lead` with `context-record add lead --run <run folder> --text "<why the record is a lead>" --file "<its place, with :line when known>" --read-at <HEAD of the pass, `git rev-parse HEAD`> --found-by "<its check, from the record in findings.yaml>" --debt D<n>`. The call exits 1 when `--text`, `--file` or `--found-by` is missing, or when `--file` names a line and `--read-at` is missing. A lead takes no status: write no `status` on it. A finding that a fix round fixes is no lead and gets no note. A finding that the owner keeps after the third round gets its debt entry from `findings.py set --outcome kept` (the fix round of the `idea-to-code:slice-build` skill), and its note the same way, with that D number.

## Fix round

Only when the verdict above is not passed. Load the `idea-to-code:slice-build` skill and run its fix round (After verify). A verify run runs up to three rounds by itself. After each round, start the next pass: run `findings.py pass` again as A pass says, and run the stages Mechanical checks, Reading checks and Report and verdict again, with new sub-agents and a report of its own. A finding of the change that is still open in the pass after the third round goes to the owner as one question, all in one Inbox message, and no fourth round starts before the answers: an answer that asks for a fix starts the next round, and an answer that keeps a finding sets its outcome `kept`, as that skill says.

## The end

This section is no stage. Verify applies no owner gate, pushes nothing and marks no pull request ready: the result gate is the first stage of Ship.

- Verify has passed (the verdict above, with the explained file of the pass that passed shown): write `ended` with `context-record add event --kind ended --step verify --run <run folder>`, and name `/idea-to-code:ship <change>`. At the autonomy `run`, the session then starts Ship itself, in the same session, with no word of the owner. At `step`, the session starts no Ship: the owner starts it in a fresh session.
- A finding of the change is still open after the third round and waits for the owner's answer: write `stopped` with `context-record add event --kind stopped --step verify --note "<that finding>" --run <run folder>`, and name no Ship. List what is with the owner.

End as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says: it says what follows verify.

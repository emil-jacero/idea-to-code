# Design

## Context

The question ledger and `run.yaml` are YAML files that agents write by hand. The rules sit in `skills/grilling/LEDGER.md` and `skills/grilling/RUN.md`: double-quote each text value, write the entry before the question, write both predictions before the answer, parse the file after each write. The evidence shows how that fails: 794 of 5,197 text values break the quote rule, 30 sessions hit a YAML error, 34 questions lack a prediction, and the copy of an Inbox answer into the ledger is manual. The evidence is in five folders: [the use of ledgers on this machine](evidence/01-ledger-usage/), [the answers of the Plannotator Inbox](evidence/02-plannotator-answers/), [the existing designs for a capture system](evidence/03-existing-designs/), [the design options for the tool](evidence/04-design-options/) and [the check of a scratch Inbox](evidence/05-scratch-inbox-check/).

The pains are at the write and at the copy, not in storage. So the base is one script that is the only writer of the files, with the existing YAML storage. The decisions below say why.

## Goals / Non-Goals

**Goals:**

- A ledger and a `run.yaml` that parse and hold the form by construction.
- Each question holds both predictions, and each owner answer holds its why.
- A hand edit of the ledger is found.
- A question goes to the Plannotator Inbox, and its answer comes back, with one command each.

**Non-Goals:**

- The `observed` field and its command. The improve step is a later change.
- Record types other than decisions. The form leaves room for them.
- A hook, an MCP server, or an event log as the store.
- A rewrite of the archived ledgers.

## Decisions

The owner decided most of these in a question round. Where the owner gave a reason, it is quoted. Where the owner picked the recommendation with no note, the reason is the one that the recommendation carried, and the text says so. The decisions that the agent took itself are in the last group.

### A command-line tool writes the ledger
The owner chose one script, a ledger command line, as the only writer of `questions.yaml`, with an optional send to the Plannotator Inbox and an optional pull of the answers. The owner picked the recommendation with no note. The reason of the recommendation: all four pains are at the write and at the copy, not in storage.
- Not chosen: an event log as the store. It would decide the storage of the capture log too early.

### The first change covers the ledger and the run events
The ledger and the events of `run.yaml` both go through the tool. The owner said the tool "should be primed to be generic but we focus on questions for the moment". `run.yaml` has the same hand-written YAML rule and the same risk, and one more command is small.
- Not chosen: questions only, which would leave `run.yaml` hand-written. Not chosen: a full capture system for every record type, which is too large for one change.

### The tool sends to the Inbox when asked
`ask --via inbox` sends the question and records the message id. The owner picked the recommendation with no note. One command removes the manual copy step and the drift between question and copy, and `send_message` takes an idempotency key.
- Not chosen: the agent sends the message and copies the answer by hand, as today.

### The tool needs python3 and PyYAML
The owner picked the recommendation with no note. The config check already needs both, and the ledger stays YAML.
- Not chosen: a tool in another language, or a new storage format.

### Archived ledgers stay, open ledgers are rewritten once
An archived ledger is history and the tool never touches it. An open ledger is rewritten in the strict form on its first tool write, and keeps every entry and value. The owner picked the recommendation with no note.
- Not chosen: a rewrite of the archived ledgers, and a tool that refuses every old open ledger.

### A question needs both predictions
`ask` refuses a question without a prediction of the answer and a prediction of the outcome. The outcome may be `none`. The owner said: "The most important part is the prediction. And on the answer side it is the WHY behind the answer that is the most important. We should include WHY".
- Not chosen: predictions that are optional.

### A hash of the file catches a hand edit
After each write the tool keeps a hash of the file, and `check` fails when the file no longer matches. The owner picked the recommendation with no note. A hash gives tamper evidence at small cost, while the tool alone is append-only only by its own commands.
- Not chosen: no check at all, and an event log that is provable but is a later decision.

### The script has a skill folder of its own
The script lives in `skills/ledger/`. The owner picked the recommendation with no note. Explore, propose, build, verify and later the runbook learn step all write to the ledger, so each can load one skill.
- Not chosen: a place inside the grilling skill, which only one step owns.

### Each owner answer carries its why
The owner said the why "helps with improvement and understanding why a decision was made". It lets a later review tell a wrong reason from a wrong prediction. Today the reason of the owner lands only in a field that the agent writes, or nowhere.

### An answer with no why is refused, except a plain pick of the recommendation
The why of that pick is the reason of the recommendation, marked as such. The owner picked the recommendation with no note. A plain pick already agrees with a written reason, and asking again would slow every round.
- Not chosen: refusing every answer without a why. Not chosen: no rule on the why.

### The recorded outcome waits for the improve step
There is no `observe` command in this change. The owner said: "We should keep the changes small. So the improve system comes later".
- Not chosen: a command that records what happened, in this change.

### Each entry holds a type
Each entry holds `type: decision`, and `check` accepts only `decision` for now. The owner picked the recommendation with no note. The capture-system design names five input types, and a type field now avoids a break of the form later.
- Not chosen: no type field, and a type field with free values.

### The tests of the commands run the command line
The tests run `skills/ledger/ledger.py` on a temp run folder and a temp git repo, and read the exit code, the output and the file. The owner picked the recommendation with no note. The skills call the command line, so it is the contract, and a temp git repo covers `claims check`.
- Not chosen: tests that import the functions of the script.

### The Inbox tests run the real plannotator where it is installed
The tests of the send and the pull run the real `plannotator` against a scratch Inbox on every local test run where it is installed. A fake `plannotator` first on the PATH covers CI. The owner said: "It makes sure we test against the real plannotator and discover schema changes immediately". The owner first picked a real-only test, and then the real test plus a fake. The real test is not opt-in, because the owner wants a schema change found at once. The fake keeps CI from passing with no Inbox test.
- Not chosen: a fake only, which hides a schema change. Not chosen: a real test that is opt-in.

### Change files name no ledger ids
Each change file must be readable by a human: no ledger ids, no option letters (such as "Design A"), no evidence or decision numbers. Each decision in `design.md` gets a `###` title and a plain explanation of what it is, why, and what was not chosen. The owner decided this in the review of 2026-12-06, and wants it fixed in the skills of the plugin, as a slice of this change. The owner said: "It is rather simple and easy so we can include it now." A command `ledger lint` finds an id in a change file, and the propose skill runs it with its other checks.
- Not chosen: a rule in the tree check of this repo only, which would leave every other repo that uses the plugin with the fault. Not chosen: skill text only, which no check enforces.

### Decisions of the agent

The agent took these as assumptions, with no question to the owner.

### The hash sits in a file beside the ledger
The file is `questions.yaml.sha256`, and it moves with the ledger at propose. A hash inside the file that it covers cannot cover itself. The agent decided this.

### An entry records where it was asked
The field `asked_in` holds `via` (`chat` or `inbox`), `message` and `key`. Plannotator keys are a hash of the prompt text, so the tool stores the message id and the key to pull the answer, and does not compute the key again. The agent decided this.

### The why is the field answer.why
It holds the words of the owner, or a marked copy of the reason of the recommendation when the owner picked the recommendation with no note. The agent decided this.

### The commands

`python3 skills/ledger/ledger.py <command> --run <run folder> ...`. Exit 0 is done, 1 is a refusal or a failed check, 2 is a wrong call or a missing file.

- `init --idea`, `idea --text`, `claim add`, `claim update`, `claims check`.
- `ask` (with `--format chat|inbox`, `--via chat|inbox`), `choice`, `answer`, `replace`, `drop`. `answer`, `choice` and `replace` take `--thoughts`, `--evidence` and `--leads-to`.
- `pull`, `check`, `lint`, `event`, `rename --name`.

The tool takes each time from the clock. A test sets the clock with an environment variable.

### The write

Every write loads the file, changes it in memory, dumps it with PyYAML with forced double quotes and the key order of the form, writes a temporary file, renames it over the ledger, parses it again, and then writes the hash file. A lock file in the run folder keeps two writers apart. The first write of an open ledger in the old form is a rewrite of the whole file in this form, and keeps every entry and value. The tool refuses a path under `openspec/changes/archive/`.

### The Inbox

`ask --via inbox` writes the entry, builds a `:::question` block from it, and calls `plannotator inbox call send_message` with an idempotency key made of the ledger path and the entry id. It stores the message id and the key that the send returns. `pull` calls `read_thread` with the format `full` for each open entry that went to the Inbox, matches by the stored message id and key, and maps the answer: a selected label to its letter, a note to the why, an "Other" or a text answer to `other` with the words, a skip to nothing. Plannotator is optional: without it, `ask` in the chat and `answer` work the same way.

### Skill text

A new skill `skills/ledger/SKILL.md` says when to call each command, and names the script by its path. `skills/grilling/LEDGER.md` keeps the form as a reference and swaps its writing prose for the commands. `skills/grilling/RUN.md` swaps the event writing for `event`. The four step commands call the tool at the places where they wrote the ledger or `run.yaml`. The `writing-for-agents` skill rules apply to each file under `skills/`. `docs/reference/` names the tool by a link to `skills/ledger/SKILL.md` and holds no command line: it holds 18,7xx words of its 19,166 cap, so each added sentence is counted.

## Slices

### S1: The store, the check and the hash
Delivers: scenarios The tool runs by its path, A wrong call, No run folder, A value with a colon and a quote, A write that fails, A new ledger, A ledger exists, A new entry (the type), Another type, The ledger is as the tool left it, The ledger was edited by hand, The hash file is missing, A duplicate id, A replaced entry with no successor, An old entry with no prediction, An open ledger in the old form, An archived ledger, and the claim write of `claim add`
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder and reads the exit code, the output and the file
Depends on: none
Done when: `init`, `claim add` and `check` pass on a fresh ledger, `check` exits 1 on a ledger edited by hand and on a duplicate id, a fixture ledger in the old form is rewritten with every value kept, and a fixture under an archive path is refused and unchanged

### S2: Ask, choice and answer
Delivers: scenarios A question with both predictions, A question with no prediction, The outcome is none, A replacing entry in build, A choice of the agent, A choice by a rule with no rule file, An owner answer with a why, The recommendation with no note, Another option with no why, A second answer, The owner answers in words
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder
Depends on: S1
Done when: `ask` writes the entry before it prints, exits 1 with no entry on a missing prediction, `answer --by owner` refuses an empty why for a non-recommended choice and marks the why for the recommended one, and a second answer exits 1

### S3: Replace and drop
Delivers: scenarios An answer is replaced, A question is dropped, A drop of a settled entry
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder
Depends on: S2
Done when: `replace` leaves the old answer byte for byte and links the new entry, `drop` of a settled entry exits 1, and `check` passes on the result

### S4: The claims check with git
Delivers: scenarios A tracked file is unchanged, A tracked file changed, An untracked source, A commit that the repo does not hold, The mark changes
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder and a temp git repo
Depends on: S1
Done when: in a temp git repo `claims check` lists no claim for an unchanged tracked file, and lists the claim for a changed file, an untracked file and an unknown commit, and `claim update` reports a changed mark

### S5: The events of run.yaml
Delivers: scenarios A step starts, A step stops without a note, The events stay
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder
Depends on: S1
Done when: `event` creates `run.yaml` with the name and the creation time, appends in order, exits 1 on `stopped` with no note, and `run.yaml` parses after each call

### S6: Send a question to the Inbox
Delivers: scenarios A question goes to the Inbox, Plannotator is missing, A question asked in the chat
Seam: The Inbox send: the real `plannotator` against a scratch Inbox (`PLANNOTATOR_DATA_DIR`) on every local test run where `plannotator` is installed, and a fake `plannotator` first on the PATH for CI
Depends on: S2
Done when: with the fake, the call that the tool makes holds the block of the entry and the idempotency key, and the entry holds `asked_in`; with the real tool, the scratch Inbox holds the message and the Inbox of the person holds none; with no `plannotator`, the exit code is 1 and the entry is open with `via: chat`

### S7: Pull the answers from the Inbox
Delivers: scenarios A selected option with a note, The recommendation with no note (the pull), Another option with no note, An Other answer, A question that is skipped, The schema of the Inbox changed, CI has no plannotator, A local run with plannotator
Seam: The Inbox pull: the real `plannotator` against a scratch Inbox on every local test run where it is installed, and a fake `plannotator` first on the PATH for CI. The real test records the answer through the undocumented endpoint of the scratch server (see [the check of a scratch Inbox](evidence/05-scratch-inbox-check/))
Depends on: S6, S3
Done when: with the fake and with the real tool, `pull` settles an entry for a pick with a note, settles the recommended pick with the marked why, keeps a skipped question and a pick with no why open, and names the missing field when the reply has none of the fields it reads; the real tests are skipped, not failed, with no `plannotator`

### S8: The skill text
Delivers: scenarios Explore asks a question, A hand edit, A question with no prediction, The owner explains the pick, The owner picks another option and gives no reason, A new entry (the ledger), Propose moves the ledger, The mark changes, Explore ends, Propose waits at the plan gate, The file parses after each write
Seam: The command line: the test runs each example command line of `skills/ledger/SKILL.md` in order on a temp run folder and a temp git repo, and the same test reads the text of the other skills for the retired lines that wrote the ledger and `run.yaml` by hand
Depends on: S3, S4, S5, S7
Done when: the example lines of `skills/ledger/SKILL.md` all exit 0 in order, no skill holds the old line that tells the agent to write the ledger or `run.yaml` by hand or to parse it with a one-line script, the four step commands and the grilling skill name the tool where they wrote the files, the plugin count phrase counts the new skill in every place that states it, `docs/reference/` holds one link to the tool and stays under its word cap, and `python3 -I -B maintainer/check_tree.py` and `python3 -m unittest` pass

### S9: Change files in plain English
Delivers: scenarios A clean change folder, An id in a change file, A claim id in a change file, No change folder (the lint), and the two skill texts: propose runs `ledger lint` in its check step and states the rule for change files, and explore states that the record for the owner names no ids
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py lint` on a temp change folder that holds a ledger, and reads the exit code and the output
Depends on: S1, S8
Done when: `lint` exits 0 on a clean change folder, exits 1 and names the file and the line for a ledger id in `design.md`, and the propose skill names the command in its checks

### S10: The fields that no command wrote
Delivers: the corrected behaviour: the tool writes every field of the form that an agent filled by hand before. `answer`, `choice` and `replace` take the thoughts of the answer, the folder of the side step that settled the entry and the document that the answer led to, and write them to `thoughts`, `evidence` and `leads_to`. A command changes the idea and moves the old wording to `idea_history`. A command sets the name of `run.yaml` for the rename at propose. `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md` and `skills/ledger/SKILL.md` name these options in place of the text that says the tool leaves the fields empty.
Seam: The command line: `maintainer/test_ledger.py` runs `skills/ledger/ledger.py` on a temp run folder
Depends on: S2, S5, S8
Done when: an owner answer with a why, thoughts, an evidence folder and `leads_to: adr` holds all three after `check` passes; the idea command leaves the old wording last in `idea_history`; the rename command sets `name` in `run.yaml` and keeps every event; and no skill text says that the tool leaves `thoughts`, `evidence`, `leads_to` or the idea empty

## Risks / Trade-offs

- **The real-Inbox test records an answer through an undocumented endpoint.** [The check of a scratch Inbox](evidence/05-scratch-inbox-check/) shows that `plannotator` has no documented way to record a person's answer. The test calls `POST /api/inbox/messages/<id>/picks` and then `/reply` on the scratch server. These are internals and can change between Plannotator versions. The owner chose this test on purpose, so that a schema change shows at once. A change of the endpoint then fails the local test run, and the fix is in the test helper, not in the tool. Other costs: a server process per test run, a port read from `inbox status --json`, a pinned `plannotator` version in the test, and a skip where `plannotator` is not installed.
- **Append-only holds by the API and the hash, not by proof.** A person with an editor can change the file and the hash together. The hash finds the edit of an agent that does not know it exists. A provable record needs an event log, a later decision.
- **Two Plannotator facts are not verified.** Whether `send_message` returns the question keys in `actions`, and the exact form of `selected` (with or without the `why` part of a label). Slices S6 and S7 settle both against the real tool; the tool matches by prompt on the first pull when the keys are not returned.
- **A ledger of another run is not touched.** The tool works on one run folder per call.

## Assumptions

- **Exit codes.** 0 is done, 1 is a refusal or a failed check, 2 is a wrong call or a missing file, as in the config check.
- **A command to update a claim.** `claim update` is a command of its own, because the claims check needs a way to record a new lookup. The owner named `claim add` and `claims check` only.
- **Old gaps are warnings.** A missing prediction, a missing why and a missing `evidence` key on an entry from the old form are warnings of `check`, not failures. The tool refuses to write the same gaps in a new entry. A failure would fail every rewritten ledger.
- **What the rewrite adds.** The rewrite of an open ledger adds `type: decision` to each entry and `why: null` to each settled answer that has none.
- **The mark of a recommended why.** The marked why of a recommendation is the reason of the entry with a fixed prefix, `recommendation: `. The exact prefix is a detail for slice S2.
- **Who needs a why.** An owner answer needs a why. A `delegated`, `agent` or `rule` answer does not.
- **The flag for no note.** `ask` takes the flag for "the owner gave no note" from the agent, because only the agent knows that the owner picked the recommendation with no note.
- **A note is the why in a pull.** A pull maps a note on a selected label to the why, because Plannotator has no field that is only for a why.
- **A failed send leaves a chat question.** A failed Inbox send leaves the entry open with `via: chat`, so the question can still be asked in the chat.
- **The skill text slice uses the command line seam.** It has no seam of its own: the test runs the example lines of the skill and reads the old lines in the skill text. This is the nearest of the two seams that the owner chose.
- **The skill count rises to thirteen.** The new skill folder raises the count of method skills, and the count phrase changes in every place that states it.
- **The lock is a lock file.** It uses `fcntl`, as the chosen design says, and works on Linux and macOS.
- **What lint reads.** `lint` reads `questions.yaml` in the change folder, and takes the id of each entry and each claim. It reads `proposal.md`, `design.md`, `tasks.md` and each `spec.md` under `specs/`. A hit is an id as a whole word, so a longer word that holds the id does not count. It reads no other file, so `questions.yaml` and `evidence/` keep their ids.
- **Option letters and step numbers.** The skill text states the rule for option letters and step numbers. `lint` does not check them, because it cannot tell them from normal words.
- **No gate record here.** The change has no gate or `owner-gate` record of its own in this folder: the calling session adds `gates.json` and the ledger.

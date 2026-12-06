---
name: ledger
description: Write and check the question ledger and the events of a run. Use whenever a step command or a skill records a question, a choice, an answer or a claim, or appends an event to `run.yaml`.
---

# The ledger tool

`ledger.py` is the one writer of the ledger (`questions.yaml`) and of the events of a run (`run.yaml`). The form of the files is in [LEDGER.md](../grilling/LEDGER.md) and [RUN.md](../grilling/RUN.md) of the `idea-to-code:grilling` skill. This file says which command to call and when.

## Run it

`ledger.py` stands for the full path of the file beside this SKILL.md, in the folder of this skill. The harness shows that folder when it loads the skill. Run `python3` with that path, from the repo that holds the work. It needs `python3` and PyYAML. `<run folder>` is the full path that the `Run folder:` line of RUN.md prints. Each command takes `--run <run folder>`, and `--help` lists the options of a command.

Exit codes of every command:

- Exit 0: the command did its work.
- Exit 1: the command refused the call, or a check failed. Read the output, fix the call or the fact it names, and run it again. The files are not changed.
- Exit 2: the call is wrong or a file is missing. Fix the call.

No one edits `questions.yaml`, `questions.yaml.sha256` or `run.yaml` by hand or with an editor. Each command writes the whole file in the strict form and a hash beside it, so `check` finds any edit made outside the tool.

## The commands

Each line below runs in order on one run folder. The ids are `q1`, `q2` and on, in the order of writing.

```sh
python3 ledger.py init --run "<run folder>" --idea "Upload retries are configurable"
python3 ledger.py claim add --run "<run folder>" --claim "The retry count is a constant" --mark open --source "<source file>:1"
python3 ledger.py claim update --run "<run folder>" --index 1 --mark true --source "<source file>:2"
python3 ledger.py claims check --run "<run folder>"
python3 ledger.py ask --run "<run folder>" --phase explore --scope program-design --question "Where does the retry count live?" --option "a=A key in the service config" --option "b=A constant in the code" --recommended a --reason "The count is expected to change." --predicted-answer a --predicted-outcome "One slice, and no change to the public schema"
python3 ledger.py answer --run "<run folder>" --id q1 --choice b --by owner --why "No new config key before the service has users."
# expect exit 1
python3 ledger.py answer --run "<run folder>" --id q1 --choice a --by owner --why "Changed my mind."
python3 ledger.py choice --run "<run folder>" --phase explore --scope flow --question "Which name does the run take?" --option "a=upload-retries" --option "b=retries" --reason "The name says what the run is for." --pick a --predicted-outcome none
python3 ledger.py check --run "<run folder>"
python3 ledger.py idea --run "<run folder>" --text "Uploads retry with a backoff"
python3 ledger.py event --run "<run folder>" --step explore --event started
python3 ledger.py event --run "<run folder>" --step explore --event ended
python3 ledger.py event --run "<run folder>" --step propose --event started
python3 ledger.py event --run "<run folder>" --step propose --event stopped --note "The plan gate waits for the owner"
python3 ledger.py rename --run "<run folder>" --name "upload-retries"
```

- `init`: start the ledger of a run, with the idea in its current wording. It refuses when the ledger exists.
- `claim add`: record a fact that the design rests on, with the mark of the lookup (`true`, `false` or `open`) and its source. The tool takes `read_at` from the checkout, and gives the claim the id `c<N>`: the first number from the count of claims plus one up that no entry and no claim of the ledger holds.
- `claim update`: record a new lookup of claim number `--index`. The output names the old and the new mark when they differ.
- `claims check`: list each claim whose source file changed since `read_at`, is untracked, or names a commit the repo does not hold. Exit 1 lists claims that need a new lookup: look each one up again with `claim update`. A claim whose source is a side step folder keeps its mark.
- `lint <change folder>`: list each entry id and claim id that stands in `proposal.md`, `design.md`, `tasks.md` or a spec of the change folder, with file and line. Call it in the check step of propose. Exit 1 lists hits: correct each one. Exit 2: the folder holds no `questions.yaml`. It writes nothing.
- `ask`: write an open entry, then print the question in the form of the `idea-to-code:grilling` skill. Show that printed question to the owner, word for word. The call needs `--predicted-answer` and `--predicted-outcome` (`none` when nothing can see the outcome); without both it exits 1 and writes nothing. A question in `build` or `verify` that replaces an entry needs neither prediction: pass `--replaces <id>`.
- `answer`: settle an open entry. A second answer exits 1. Use `--choice other --text "<the owner's words>"` when the owner picks no letter, and `--by delegated` for "you decide". `answer`, `choice` and `replace` take `--thoughts "<text>"`, `--evidence <folder>` (relative to the ledger folder) and `--leads-to adr|glossary|guide|idea|none`; `replace` takes them only with `--choice`.
- `choice`: write a settled entry for a choice of your own, with `--pick`. Use `--by rule --rule <file>` when a written rule settles it.
- `replace`: when a later answer overturns a settled entry, write a new entry that replaces it. It takes the options of `ask`, and may take the answer of the new entry in the same call. The old entry and its answer stay.
- `idea`: change the idea with `--text`; the old wording goes last into `idea_history`.
- `rename`: set `name` in `run.yaml` with `--name`; `created` and every event stay.
- `drop`: set an open entry to dropped when an answer makes it pointless. A settled entry exits 1.
- `check`: confirm that the ledger parses, holds no broken link and matches its hash. Run it before a step ends, and before propose moves the ledger.
- `event`: append `started`, `ended` or `stopped` of a step to `run.yaml`. `stopped` needs `--note` that says what the run waits for. The first event creates `run.yaml`; `--name` sets its name.

## The why

Each owner answer holds a why. When the owner picks another option than the recommended one and gives no reason, ask the owner for the why, then call `answer --by owner --why`. Without it the call exits 1. When the owner takes the recommended option and gives no note, pass `--no-note`: the why is then the reason of the entry, marked as taken from the recommendation. Give a `--why` in the owner's own words, not a summary of yours.

## The Inbox, optional

The owner may keep a Plannotator Inbox. Use it only when the owner asks, or when the calling command says so. The tool never calls `plannotator` unless a command asks for it.

```sh
python3 ledger.py ask --via inbox --run "<run folder>" --phase explore --scope flow --question "Which name does the run take?" --option "a=upload-retries" --option "b=retries" --recommended a --reason "The name says what the run is for." --predicted-answer a --predicted-outcome none
python3 ledger.py pull --run "<run folder>"
```

- `ask --via inbox` writes the entry first, then sends the question as an Inbox message. When `plannotator` is missing or refuses, it exits 1 and the entry stays open: ask the question in the chat.
- `pull` reads the answers of the open Inbox questions and settles each answered entry. A question that is skipped stays open. A non-recommended pick with no note stays open and is listed as needing a why: ask the owner for it.
- A decision that waits in the Inbox is not asked again in the chat.

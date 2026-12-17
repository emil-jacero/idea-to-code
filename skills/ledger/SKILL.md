---
name: ledger
description: Write and check the question ledger and the events of a run. Use whenever a step command or a skill records a question, a choice, an answer or a claim, or appends an event to `run.yaml`.
---

# The ledger tool

`ledger.py` is the one writer of the ledger (`questions.yaml`) and of the events of a run (`run.yaml`). The form of the files is in [LEDGER.md](../grilling/LEDGER.md) and [RUN.md](../grilling/RUN.md) of the `idea-to-code:grilling` skill. This file says which command to call and when.

## Run it

`ledger.py` stands for the full path of the file beside this SKILL.md, in the folder of this skill. The harness shows that folder when it loads the skill. Run `python3` with that path, from the repo that holds the work. It needs `python3` and PyYAML. `<run folder>` is the full path that the `Run folder:` line of RUN.md prints. Each command takes `--run`, and `--help` lists the options of a command. `--run` names the folder that holds the file: for `event`, `rename`, `thread`, `part` and `autonomy`, the run folder of `run.yaml`; for the ledger commands, the run folder until the write stage moves the ledger, then the change folder, `openspec/changes/<change>/`.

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
python3 ledger.py critical add --run "<run folder>" --behaviour "Who may read a stored file" --criterion security --why "A wrong check shows a private file to a stranger."
python3 ledger.py critical drop --run "<run folder>" --behaviour "Who may read a stored file" --why "The owner says a wrong check here only shows the owner's own file." --by owner
python3 ledger.py critical add --run "<run folder>" --behaviour "Who may read a stored file" --criterion security --why "A wrong check shows a private file to a stranger." --by owner
python3 ledger.py ask --run "<run folder>" --phase idea --scope program-design --opened-by idea --question "Where does the retry count live?" --background "The upload job retries a failed call. Today the count is fixed in the job." --option "a=A key in the service config" --option "b=A constant in the code" --pro "a=The count changes with no new release" --pro "b=One place less to read" --con "a=A new key that every deploy must set" --con "b=Each change of the count is a release" --recommended a --reason "The count is expected to change." --predicted-answer a --predicted-outcome "One slice, and no change to the public schema"
python3 ledger.py cards --run "<run folder>"
python3 ledger.py place --run "<run folder>" --id q1 --message "msg_01J8K2M3N4P5Q6R7S8T9V0W1X2" --key "q-0f3a9c21"
python3 ledger.py answer --run "<run folder>" --id q1 --choice b --by owner --why "No new config key before the service has users."
# expect exit 1
python3 ledger.py answer --run "<run folder>" --id q1 --choice a --by owner --why "Changed my mind."
python3 ledger.py choice --run "<run folder>" --phase idea --scope flow --opened-by q1 --question "Which name does the run take?" --option "a=upload-retries" --option "b=retries" --con "b=A bare name hides what the run is for" --reason "The name says what the run is for." --pick a --predicted-outcome none
python3 ledger.py replace --run "<run folder>" --id q1 --phase build --scope program-design --question "Where does the retry count live?" --option "a=A key in the service config" --option "b=A constant in the code" --reason "The owner now wants the count to change with no release." --recommended a --choice a --by owner --why "The count must change with no release."
python3 ledger.py keep --run "<run folder>" --id q2 --why "The name of the run does not depend on where the retry count lives."
python3 ledger.py doubt --run "<run folder>" --id q2 --text "A longer name may not fit where the run name is shown."
python3 ledger.py decisions --run "<run folder>"
python3 ledger.py check --run "<run folder>"
python3 ledger.py settled --run "<run folder>"
python3 ledger.py idea --run "<run folder>" --text "Uploads retry with a backoff"
python3 ledger.py event --run "<run folder>" --step idea --event started
python3 ledger.py event --run "<run folder>" --step idea --event stopped --note "The plan gate waits for the owner"
python3 ledger.py rename --run "<run folder>" --name "upload-retries"
python3 ledger.py name --title "Upload retries" --new
python3 ledger.py thread --run "<run folder>" --name "Upload retries" --id "msg_01"
python3 ledger.py autonomy set --run "<run folder>" --value run --source owner
python3 ledger.py autonomy show --run "<run folder>"
python3 ledger.py ask --multi --run "<run folder>" --phase idea --scope architecture --opened-by idea --question "Which of these records does the change write?" --background "The change settles three points, and each may be a record of its own." --option "a=Retries live in the config" --option "b=One queue per tenant" --option "c=Uploads go through the gateway" --detail "a=passes all five tests" --recommended a,c --reason "The first and the third pass all five tests." --predicted-answer a,c --predicted-outcome "Two decision records in docs/adr"
python3 ledger.py answer --run "<run folder>" --id q4 --choice a,c --by owner
```

- `init`: start the ledger of a run, with the idea in its current wording. It refuses when the ledger exists.
- `claim add`: record a fact that the design rests on, with the mark of the lookup (`true`, `false` or `open`) and its source. The tool takes `read_at` from the checkout, and gives the claim the id `c<N>`: the first number from the count of claims plus one up that no entry and no claim of the ledger holds.
- `claim update`: record a new lookup of claim number `--index`. The output names the old and the new mark when they differ.
- `claims check`: list each claim whose source file changed since `read_at`, is untracked, or names a commit the repo does not hold. Exit 1 lists claims that need a new lookup; the calling step says when `claim update` records it. A claim whose source is a side step folder keeps its mark.
- `critical add`: mark a behaviour of the change as critical, with `--behaviour` (the name of a requirement of the change), `--criterion` (`money`, `lost-data`, `security`, `public-contract`, or a criterion that the test strategy document of `repo.test_strategy` lists under `## Criteria of a critical behaviour`) and `--why` (one sentence). The record goes to the list `critical` of the ledger, which the call creates when it is missing, and holds `by: agent`, or `by: owner` when the call passes `--by owner`. A criterion of the document adds `criterion_from`, the path as `repo.test_strategy` writes it; a mark by one of the four holds none. An unknown `--by` exits 2. An unknown criterion, an empty `--behaviour`, an empty `--why`, and a behaviour that already holds a mark that stands, exit 1 and write nothing; the refusal of a criterion names each criterion that the call accepts. When a `decisions.md` stands beside the ledger, the call prints it again: the block `### Critical behaviours` at the end of `## Product design` holds one row for each mark that stands. A ledger with no list `critical` prints no such block, and `check` reads no document and fails a mark with no behaviour, with a criterion outside the four and no `criterion_from`, or with a `by` that is not `agent` or `owner`.
- `critical drop`: drop the mark that stands on a behaviour, with `--behaviour` and `--why` (one sentence), and `--by agent` or `--by owner`: the owner's correction at the plan gate is `critical drop --by owner` with the owner's reason. The record stays in the list `critical` and holds who dropped it, the why and the time; its behaviour and criterion stay. An empty `--why`, and a behaviour that holds no mark that stands (no mark at all, or a dropped one), exit 1 and write nothing. The print of `decisions.md` leaves out a dropped mark, and `critical add` on that behaviour adds a new record.
- `lint <change folder>`: list each entry id and claim id that stands in `proposal.md`, `design.md`, `tasks.md`, a spec of the change folder or the `decisions.md` that stands there, with file and line. It makes three more checks. It lists each mark that stands on a name that is no requirement of the change folder (the text after `### Requirement:` in a spec): `critical: the mark on Who may read a stored file names no requirement of the change folder`. A dropped mark is left out. It makes two checks of `design.md`. Where `design.md` holds `## Seam map`, it lists each name on a `Seam:` line of a slice block that is no first cell of a row of that table, with a semicolon between two names: `design.md:240 S2: the name The upload page is no row of the seam map`. Where the ledger holds the list `critical` and `design.md` holds `## Slices`, it lists each of `## Seam map`, `## Interface sheet`, `## Libraries` and `## Docs` that is missing, out of order or after `## Slices`: `design.md: the section ## Libraries is missing`. Both checks read no line inside a fenced code block of `design.md` (from a line that starts with three backticks or three tildes to the next line that starts with the same mark). Call it in the check step of the write stage. Exit 1 lists hits: correct each one. Exit 2: the folder holds no `questions.yaml`. It writes nothing.
- The scopes of `--scope` (`ask`, `choice` and `replace`) are `product`, `architecture`, `program-design`, `flow` and `slices`: `slices` is the scope of a decision about the cut into slices, and `architecture` is the scope of a seam.
- `ask`: write an open entry, then print the question in the form of the `idea-to-code:grilling` skill. Show that printed question to the owner, word for word. The call needs `--background`, one `--pro` and one `--con` for each option (`<letter>=<text>`), `--predicted-answer` and `--predicted-outcome` (`none` when nothing can see the outcome); without them it exits 1 and writes nothing. `--opened-by` names the parent: the id of the entry whose answer opened this question, or `idea` for a question that the idea itself opened. Without it the call exits 1 and writes nothing, unless it passes `--replaces`, which takes the parent of the replaced entry. `--stakes` says what hangs on the question; `--stopped` and `--holds-up` need it. A question in `build` or `verify` that replaces an entry needs neither prediction: pass `--replaces <id>`.
- `ask --multi`: write a card, an open entry of the kind `multi` that the owner answers with several picks, then print it. A card takes `--option <letter>=<label>` for each box, `--detail <letter>=<text>` for a box that needs a line of detail, and `--recommended` and `--predicted-answer` as letters with commas between them (`a,c`), or `none` for no box. The call needs the same `--background`, `--reason`, `--opened-by` and both predictions as a question, and takes no `--pro` and no `--con`. It exits 1 and writes nothing for a label `None of these`, a label that holds a dash with a space on each side, two boxes with one label, and a letter that names no box. The tool adds the last box `None of these` to every card; with `--format inbox` it prints one `:::question-multi` block, with no `--format` the chat form, which ends with a line that asks for the letters to tick, or for none. Show the printed card to the owner, word for word.
- `answer` on a card: `--choice` takes the letters of the ticked boxes with commas between them (`a,c`), `none` for no box, or `other` with `--text`. The answer holds the letters as a list, and the note of `--why` as its why; with no `--why` it holds no why, and no `--no-note` is needed. `--by owner` and `--by delegated` settle a card; `--by agent`, `--by rule` and a letter that names no box exit 1 and leave the card open.
- `answer`: settle an open entry. A second answer exits 1. Use `--choice other --text "<the owner's words>"` when the owner picks no letter, and `--by delegated` for "you decide". `answer`, `choice` and `replace` take `--thoughts "<text>"`, `--evidence <folder>` (relative to the ledger folder) and `--leads-to adr|glossary|guide|idea|rule|none` (`rule` for an answer that the owner kept as a rule of the repo); `replace` takes them only with `--choice`.
- `choice`: write a settled entry for a choice of your own, with `--pick`. It needs `--opened-by`, as `ask` does. It needs a `--con <letter>=<text>` for each option that is not picked: why that option lost. The entry holds them in `cons`, with none for the picked option. A call that lacks one exits 1, names the letter and writes nothing. A choice of one option needs no `--con`. Use `--by rule --rule <file>` when a written rule settles it.
- `doubt`: mark a settled choice of the agent (`by: agent`, whichever command wrote the entry) with `--id` and `--text`, one sentence on what could make the choice wrong. The entry holds it in `doubt`, and its answer stays. An entry with no doubt holds `doubt: null`. It exits 1 and writes nothing for any other entry (an answer of the owner, a choice by a rule, a delegated or open entry) and for an empty text.
- `decisions`: print `decisions.md` beside the ledger, from the settled entries of the scopes `product`, `architecture`, `program-design` and `slices`. The sections and the form of the file stand in The decisions file of `skills/grilling/LEDGER.md`. It exits 1 and writes nothing when the ledger holds a settled choice of the agent at those scopes and none holds a doubt: run `doubt` first. The file is the tool's print: no one edits it. When a `decisions.md` stands beside the ledger, each command that writes the ledger prints it again in the same call, and that print never refuses for a missing doubt: `## Least confident` says that no choice holds a doubt. A ledger with no `decisions.md` gets none from a write: run `decisions` once to start the file.
- `replace`: when a later answer overturns a settled entry, write a new entry that replaces it. It takes the options of `ask`, and may take the answer of the new entry in the same call. With no `--opened-by` the new entry takes the parent of the old one, which may be `null` for an entry from before. The old entry and its answer stay. When the old entry holds an answer of the owner (`by: owner`), the new entry is settled only with `--by owner` or `--by delegated`: `replace` with `--by agent` or `--by rule`, and `answer` with either on the new entry, exit 1 and write nothing.
- The mark: when an entry that replaces another entry is settled with another answer than the old one held (another letter, the same letter with another text of the option, or `other` with other words), the call that settles it writes its id to `second_look` on each settled entry whose parent is the old entry, or an entry that the old entry replaced, back through every earlier replacement of the decision. That call is `replace` with an answer, `answer` or `pull`. The status and the answer of a marked entry stay. The same answer marks nothing, and `replace` with no answer marks nothing: the mark comes with the answer.
- `keep`: take the mark off a marked entry with `--id` and `--why`, one sentence on why the choice still stands. The entry then holds the list `kept`, which gains one record for each keep, the oldest first: the id of the replacing entry, the reason and the time. A new mark leaves the list as it is. It exits 1 and writes nothing for an entry with no mark, for a call with no `--why`, and for an entry whose answer is `by: owner`: the owner answers that entry again, so run `replace` with the same options and the earlier answer as the recommendation. A marked choice of the agent, of a rule or a delegated one is kept with `keep` or replaced.
- `idea`: change the idea with `--text`; the old wording goes last into `idea_history`.
- `rename`: set `name` in `run.yaml` with `--name`; `created` and every event stay.
- `name`: check `--title` as the name of a run and print its kebab form (`Upload retries` prints `upload-retries`). A title of more than 3 words or 24 characters, and a title with no letter or digit, exit 1 and name the limit. With `--new` it also exits 1 and names the place that holds the name: a local or remote branch, an active change folder (not one in the archive) or a run folder of the project. `--root` names the checkout, the current directory by default. It needs no run folder and writes nothing.
- `thread`: write `thread` (`name` and `id`) into `run.yaml` with `--name` and `--id`, before `events`; `id` is `null` without `--id`, and a second call replaces the block. An empty name exits 1 and writes nothing. It needs a `run.yaml`, so call `event` first.
- `part`: write `part` (`number`, `of`, `after`) into `run.yaml` with `--number`, `--of` and `--after`, before `events`, for a change that is a part of a cut run; `after` is `null` without `--after`, and a second call replaces the block. A number below 1 or above the total, a total below 2, and a number above 1 with no `--after` exit 1 and write nothing. It needs a `run.yaml`.
- `block`: print the note box that starts the body of the pull request of a run: `> [!NOTE]`, then `> **Thread:** <thread name>` from `thread` of `run.yaml`, or `> **Run:** <name>` when `run.yaml` holds no thread. When `run.yaml` holds a part, the line ends with ` · **Part:** <n> of <total>`, and for a part after the first with `, after #<number>`, taken from `--after-pr <number>`; a part after the first with no `--after-pr`, and a run whose `run.yaml` holds no thread and no name, exit 1 and print nothing. Exit 2 when the folder holds no `run.yaml`. It writes nothing. The `idea-to-code:pr` skill runs it before it writes a body.
- `autonomy set`: write `autonomy` into `run.yaml` with `--value` (`step` or `run`) and `--source` (`owner` or `thread`), before `events`; another value exits 1 and writes nothing. It needs a `run.yaml`, so call `event` first.
- `autonomy show`: print the value that holds, then its place: `run.yaml` with its source, else `global.autonomy` of the workspace file, which it names by its path, else `global.autonomy` of `i2c.yaml` (`chief` reads as `run` in both), else `default`, which is `step`. The checkout is the current directory, or `--root`. The workspace file is the `i2c.yaml` above the main checkout, and counts only when it holds the block `workspace`.
- `drop`: set an open entry to dropped when an answer makes it pointless. A settled entry exits 1.
- `settled`: list each open entry and each settled entry that waits for a second look (it holds `second_look`), one line each that says `open` or `second look`, and exit 1 when it lists one. Exit 0 when no entry is open and none waits. It exits 2 when the run folder holds no `questions.yaml`. It writes nothing.
- `check`: confirm that the ledger parses, holds no broken link and matches its hash, and that a `decisions.md` beside it equals the print of the ledger (a hand edit fails, and a ledger with no `decisions.md` passes). Run it before a step ends, and before the write stage moves the ledger.
- `event`: append `started`, `ended` or `stopped` of a step (`idea`, `build`, `verify` or `ship`) to `run.yaml`. `stopped` needs `--note` that says what the run waits for. It writes `session` as the last key of the event: the value of `CLAUDE_CODE_SESSION_ID`, or `null`. The first event creates `run.yaml`; `--name` sets its name.

## The phases

A new write takes `idea`, `build`, `verify` or `ship` as `--phase` or `--step`. A ledger or `run.yaml` from before the Idea phase may hold `explore` or `propose`: read those as the Idea phase. `check` still accepts them and `event` still reads them; a new write with either exits 2 and writes nothing.

## The why

Each owner answer holds a why. When the owner picks another option than the recommended one and gives no reason, ask the owner for the why, then call `answer --by owner --why`. Without it the call exits 1. When the owner takes the recommended option and gives no note, pass `--no-note`: the why is then the reason of the entry, marked as taken from the recommendation. Give a `--why` in the owner's own words, not a summary of yours.

## The Inbox round

The owner may keep a Plannotator Inbox. Use it only when the `idea-to-code:inbox` skill says the switch is on. The tool never calls `plannotator` for these commands. A round has four steps:

1. `cards` prints one message body with a question block for each open entry not yet sent, built from the ledger in the form of the `idea-to-code:inbox` skill.
2. The session sends that body with its Inbox tool, as the `idea-to-code:inbox` skill says.
3. `place` records the message id and the question key that the send returned, for one entry. Call it once for each entry of the body.
4. `pull` reads the threads and settles each entry whose question the owner answered and sent.

```sh
python3 ledger.py pull --run "<run folder>"
```

- `cards` writes nothing and prints no block when no open entry waits. `place` exits 1 for an id that is no entry or an entry that is not open.
- `pull` settles an entry only when its question is sent: a pick that the owner saved and did not send leaves the entry open. A skipped question stays open. A non-recommended pick with no note stays open and is listed as needing a why: ask the owner for it.
- A card is an entry of the kind `multi`, and it goes through the same four steps: `cards` and `ask --multi --via inbox` send its `:::question-multi` block. `pull` settles a card from its ticked labels: each label gives the letter of its box, `None of these` alone gives an empty list, a note gives the why, and words with no tick give `other`. A card with picks and no note is settled with no why.
- `pull` leaves a card open when `None of these` is ticked with a box: it lists the id as a pick that contradicts itself and exits 1, so ask the owner again. A card with no tick, no words and no note stays open, as a skipped question does. A ticked label that is no box of the card refuses the whole pull with exit 1, names the label and changes no entry.
- Each `pull` saves the full read of each thread it read as `inbox/<thread id>.json` in the run folder, over the file of the earlier pull. The file stands outside the repo.
- A decision that waits in the Inbox is not asked again in the chat.
- When the send fails, ask the question in the chat.

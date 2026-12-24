---
name: inbox
description: "How a run of the flow reaches the owner through Plannotator: the switch, the tool, the thread, the question block, the Board cards and the messages of a run. Load it whenever you ask the owner, apply an owner gate, report to the owner or name a thread."
---

# Inbox

The one home of the rules on Plannotator. Every other skill points here where it asks, gates or reports. Plannotator's own guide, `plannotator inbox --help`, holds every form that this skill does not repeat.

Load the `idea-to-code:writing-for-owner` skill before the first message of a run: it holds how a message is worded, which is its reader, its level, its length and the background of a question. This skill says where each message goes and which command sends it, and holds no rule on wording.

## The switch

- `global.plannotator` in `i2c.yaml` at the root of the repo is `on` or `off`.
- The file `i2c.yaml` in the folder that holds the main checkout of the repo (the parent of the primary checkout) can hold the workspace block, and the rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins for `global.plannotator`.
- With no `i2c.yaml` in the folder above the main checkout, as in a lone clone, the switch is `global.plannotator` of the repo file.
- Before the first message of a run, the session names the file that the switch came from, in one line.

## The tool

- In Claude Code the tool is the Inbox tool of the Plannotator plugin, `plannotator_inbox` (`send_message`, `reply_to`, `read_thread`, `rename_thread`).
- In `agy` the tools are those of the stdio server `plannotator inbox mcp`.
- A round of questions goes through `context-send ask`, the start of a stage through `context-send stage "<stage name>" --run <run folder>`, and each message whose words the session writes itself goes through `context-send say --run <run folder> --file <text file>`: the three send with the script command of Plannotator; a fourth word, `slice` (`context-send slice S<n> --run <run folder>`), sends the message of a finished slice from the file `slices/S<n>.md`; `say` takes `--reply-to`, `--attach`, `--pull`, `--print`, `--done <message id>/<key>` and `--supersedes <message id>/<key>`, the last two as often as needed. Three sends stay with the session: the first message of a thread and every send of the debt skill, with the tool of your harness, and the guided review of a gate, as the next item says.
- **A guided review of a gate.** Where the shell names a session, send it from its files with the script below: a session cannot write out a patch of some thousand lines as an argument of a tool. It prints the result, with the id of the message. The last two words are `thread '<Thread>'`, for the thread of the run, or `reply_to <message id>`; each `'` inside a value is written as `'\''`. Where the shell names no session, use `submit_guide` of the tool of your harness, with the same fields.

  ```bash
  python3 - '<guide file>' '<patch file>' '<message file>' thread '<Thread>' <<'PY' | plannotator inbox call --session "$CLAUDE_CODE_SESSION_ID" submit_guide -
  import hashlib, json, sys
  guide, patch, body, key, value = sys.argv[1:]
  def read(path):
      with open(path, encoding="utf-8", errors="replace", newline="") as file:
          return file.read()
  send = {"guide": json.loads(read(guide)), "patch": read(patch), "body": read(body), "review": True, key: value}
  send["idempotency_key"] = "review-" + hashlib.sha256(json.dumps(send, sort_keys=True).encode()).hexdigest()[:32]
  print(json.dumps(send))
  PY
  ```
- `--print` shows a message and sends nothing. Only where the shell names no session (no `CLAUDE_CODE_SESSION_ID`) does the session send the body that the command printed, with the tool of its harness (in `agy`, the tools of `plannotator inbox mcp`), for a round under the `idempotency_key` that the command prints.
- With the switch `on` and no Inbox tool in the session, the session says that Plannotator is missing in this session, and the question or the gate goes to the chat.
- When the Inbox tool says that an agent that another agent started reports to that agent, a worker that the chief of staff started sets that line aside and reports in its thread.

## Where a run talks

- With the switch `on`, every question, gate and report of a run goes only to the thread of the run, also when the owner types in the chat.
- The chat gets one line for each message that went to the thread: what went there, and the link of the thread, with no copy of the message.
- Words that the owner types in the chat are answered in the chat, with no message to the thread for that answer. The next question of the run goes to the thread, and the chat line says so.
- The send command withdraws the card of a question that was answered in the chat or dropped, and the card of a question that a new question replaces (with a `Replaces:` line in its block), so the session sends no message for it. A message that the session writes with `context-send say` needs no `--supersedes` for these cards.
- A worker session is exempt from the two rules above: it answers the owner in its thread.
- With the switch `off`, the session asks in the chat, with lettered options in the form of the `idea-to-code:grilling` skill.
- With the switch `off`, the session sends no Inbox message and calls no Inbox tool.
- Setup is no run and has no thread: its questions stay in the chat.
- The debt skill is no run either, and with the switch `on` it talks in a thread of its own: each run of the skill asks the name question of the Idea phase in the chat, starts the thread with the picked name, and sends its proposals, picks and reports there. The steps are in the `idea-to-code:debt` skill.
- A run that a pick-up of the debt skill starts takes the name of that thread as its run name, and its send with that name joins the open thread, so the questions of its Idea phase are messages of that thread and the Inbox holds no second thread of that name.
- The name question of the Idea phase, asked when the owner gives no name or one over the limit, goes to the chat, because it comes before the thread (a thread that the owner started stays as it is until the answer renames it) and before the run folder. The question that asks again after the Inbox refuses the thread name as taken goes to the chat too.

## The question block

- A question of a run is in the log before it is sent (the `idea-to-code:context` skill). Ask a round with `context-send ask --run <run folder> --file <JSON file>`, a list with one object for each question: it writes each question, sends every open question that has no status `sent` as one message to the thread of the run, and writes a `status` `sent` for each. Run `context-send ask --run <run folder>` with no file to send what waits; a rerun posts once. The command writes the blocks below from the records, so no block is written by hand. Link the thread with `context-record add event --kind thread --thread <thread id> --name "<thread name>" --run <run folder>` before the first `context-send` of the run.
- A send that Plannotator refused or that could not run exits 1, writes its code and message on standard error and prints the round in the lettered chat form on standard output: put that text to the owner in the chat, and send the round again with `context-send ask --run <run folder>` once Plannotator takes it; the same questions go out under the same key. With the switch off, with `--print` or with no session in the shell, the command prints and sends nothing: the chat form with the switch off, else the body of the Inbox message with `idempotency_key: <key>` on standard error. With `--print` the session sends nothing. With no session in the shell it sends the printed body with the tool of its harness, with that key as its `idempotency_key`, and writes no second `status`.
- Before you act on a reply, run `context-inbox read --run <run folder>`: it copies the linked threads into the log, writes each answer of the owner as an `answer` and each sent card that holds no `status` `sent` yet as a `status` `sent`. With the hooks on it has already run, and it finds nothing new.
- All questions of a round that can be asked now go in one Inbox message, one block each, and a question that waits on running work goes in a later message.
- Each choice has a plain label with no letter in it.
- A block opens with a background, as the `idea-to-code:writing-for-owner` skill says.
- A question holds the answers of the four tests `new`, `shape`, `weight` and `fork`, each `yes` or `no`, as `tests` of an item of `context-send ask` (`--test <key>=<yes|no>` of `context-record add question`). A `yes` for `new` needs the part of a question `topic` (`--topic`); a question with a yes goes out as a section above its block, with the heading of its first line and one part of a question for each yes (`topic`, `shows_file`, `cost`, `leads` on each choice); the questions with four answers of no stand together after the sections under `Quick questions`; the command writes both.
- Under each choice stands a `Pros:` line and a `Cons:` line.
- After the choices stand a `Recommended: <label>` line and a `Why:` line.
- A `Stakes:` line follows, with one `Stopped:` line and one `Holds up:` line.
- No label holds "(recommended)", and the recommended choice keeps its place in the natural order of the choices.
- A question of several picks in a run is one `:::question-multi` block, the block that `context-send ask` sends for a question of the kind `multi`: the question, a background, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line and a `Stakes:` line. It holds no `Pros:` or `Cons:` line and no mark of the recommendation in a label. Send the block as the command wrote it; the cards print gives the same block but for the `Replaces:` line that only the send adds.
- The cards that one level of the design ends with (The cards in the `LEVELS.md` of the `idea-to-code:idea` skill) go in one message, one block each.
- The tidy question of the `idea-to-code:debt` skill is the exception: one `:::question-multi` block with one box for each proposed close and several picks, as the `idea-to-code:grilling` skill names it, so it needs no `Pros:`, `Cons:` or `Recommended:` line.

## A gate that waits

- Each guided review that asks a verdict at a gate carries one action item in its note, the `body` of `submit_guide`: the plan gate, the plan gate of a refine and each review of the result gate. While the item is open, the thread of the run stands under "Stopped on you".
- The first line of the item is the order, with the change named by its name: give your verdict on the plan of it, or, at the result gate, on the code review, on the test review or on the docs review of it, after the review that carries the item.
- The next lines say in one or two sentences what the review shows and what the run does when the verdict arrives, and that the session closes the item.
- The item holds a `Stopped:` line that names the gate and a `Watching:` line that names the verdict:

  ```text
  :::action
  Give your verdict on the <plan | code review | test review | docs review> of <change>
  <What the review shows, and what the run does when the verdict arrives.> I close this item when your verdict arrives.

  Stopped: the run waits at the <plan | result> gate
  Watching: your verdict on the review; I close this item when it arrives
  :::
  ```

- A review that takes the place of a review that still waits, at the result gate only one of its own kind (code, tests or docs), adds a `Replaces:` line after the `Watching:` line: `Replaces: <message id>/<key>`, the id of the open item of the review that waits, which the session reads from the thread. With no open item of that review in the thread, the item has no `Replaces:` line.
- When the verdict arrives, whatever it is, the session closes the item in its next message to the thread, which goes with `context-send say --run <run folder> --file <text file> --done <message id>/<key>`, by the id and the key of the item of the review. A session that does not hold that id reads the thread first.
- In that message the session also withdraws a build-or-park question of the plan gate that is still open, with `--supersedes <message id>/<key>`. When the owner ticked a choice on that question and did not send it, Plannotator keeps it and the message still goes; the question stays as the owner left it, and the session sends no second message on it, because the verdict of the review is the outcome of the gate.
- A new review after Send feedback carries a new item.
- A Done, a Can't do it or a Skip on the item is no verdict. The gate has no outcome and keeps waiting, the session says once in the thread that the verdict is still owed, and it sends no new item.
- At the result gate each sub-agent that writes a guide writes the item into the note of its review, with the words that the session gives in its brief, and hands guide and note to the session, which sends them and keeps the id of each message.
- A gate that is shown in the chat has no item.

## The thread

- The thread of a run carries the run name, a short title of at most 3 words and 24 characters, with no project part. The run folder takes the kebab form of the run name (`context-print name --title "<title>"`), and the Board card takes the title. The change and its branch take the same kebab form, and the thread keeps the run name as the owner typed it.
- The Idea phase starts the thread with that name and a Board card with a link to it before it makes the run folder, then records the thread with `context-record add event --kind thread --thread <thread id> --name "<thread name>" --run <run folder>` once the folder exists, at its first send, as Start the run of its skill says. A later session that creates or joins the thread of a run records it the same way, and again when it learns the thread id.
- When the owner started the thread, the thread keeps the owner's name when `context-print name --title "<name>"` accepts it. A name that fails the check is a title to shorten: ask the name question of the Idea phase, and rename the thread with `rename_thread` to the answer.
- When the name does not hold (the thread that the owner started still has no name after the first reply), the session renames it with `rename_thread` to the run name.

## The Board

- One Board card per run, linked to the thread; the run card goes to In review with a "You:" line that names the gate while a gate waits, the result gate at the stage Final review of Ship included.
- The card of a parked run leaves In review and names its draft pull request.
- Each background side step gets a card that the session makes when the side step starts and closes when it reports.
- A side step whose finding needs a decision of the owner puts its card in In review, with a "You:" line.
- Work that runs in parallel stays read-only: research and runnable checks.
- One Board initiative per tracking item, named by the title of the item. The run of the workspace makes the initiative after it writes the item.
- The card of a repo run whose idea names the tracking item (its `Part of` line) names that initiative.

## Who writes

- Only the session writes to the owner; a sub-agent reports to the session and sends nothing to the owner.
- This holds for the writers of the guides of the result gate too: the session sends every guided review.
- The skills say "the session" for the agent that starts sub-agents and side steps.

## The messages of a run

With the switch `on` these messages go to the thread of the run, and with it `off` to the chat; the length of each is in the `idea-to-code:writing-for-owner` skill. A session sends the message of a finished slice with `context-send slice S<n>`, which takes no file, and each other message with `context-send say`, from a text file; the command prints the text when the switch is `off`.

- One message when a slice finishes, after its code commit and the drafter: the slice, its summary, its slice diagram and the progress line `S<n> of <total> done · <done>/<all> tasks`. It is sent with `context-send slice S<n> --run <run folder>`, which holds the drafter's file `slices/S<n>.md`. A tests commit and the start of a writer send nothing.
- One message when a side step finishes, with its finding and its folder.
- A hand-over when a step command ends, which names what follows: the next command, a park (the branch, the draft pull request and `/idea-to-code:build <change>` for any session), or the end of the run.
- The first message after the session opens the draft pull request of a run passes that pull request with `--pull`, which adds it to the list of pull requests of the thread. A bare mention of the pull request in the text adds nothing. Each draft of a run cut into several changes goes in with `--pull` the same way, so the list of the thread holds every part.
- A park is one message with its action item, sent with `context-send say`; the item is the `:::action` block of the section A gate that waits.
- One message when the run waits for the owner, with what it waits for.
- One message when the run ends, with the pull request. A run at `run` ends when the draft pull request is marked ready for review, and the card of the run names the pull request at its end.

### The checklist of a build

With the switch `on`, `context-send` builds the checklist of the thread of the run at every send, from the log and from `tasks.md`. A session sends the message and leaves its steps to the command.
- The checklist holds one step `Build: S<n>` for each slice of the build, from the first `stage` record of the build. A stage of a slice is recorded with `stage <name> --slice S<n>`.
- A step is `doing` while the newest `stage` record names its slice, `done` when every box of its section of `tasks.md` is ticked, and `todo` otherwise.
- A fix slice that the build adds to `design.md` and `tasks.md` gets its own step, and the total of the progress line grows by one.
- `context-send stage` also replaces the checklist of the thread at each stage that has no opener, with no message, so the step of a slice shows `doing` from its first stage. A refused update writes one line on standard error and stops nothing.
- When Plannotator refuses a message for its checklist (a `validation_error` of the list of any kind, or an `invalid_arguments` whose message holds `steps:`, its size included), the command sends the message again with no checklist; when Plannotator takes it, one line on standard error says that the checklist was refused. When Plannotator refuses that send too, the send has failed, except for a message that carries `supersedes` whose second refusal is `invalid_supersedes`: the command sends a third time with no `supersedes`, and one line on standard error names the refs not withdrawn.
- A checklist past twelve steps is folded by the command in five folds, each only while the list passes twelve: the parts that ended into one step; the parts to come into one step; `Verify` and `Ship` into one step; each run of two or more done slices in a row into one step, with the progress line in the note of the last such step; the open slices furthest ahead into one last step. The slice in work and the open slice right after it keep a step of their own.
- The progress line in the message of a closed slice has the form `S<n> of <total> done · <done>/<all> tasks`, as in `S2 of 4 done · 7/16 tasks`.
- `<n>` and `<total>` come from the slices of the change, and `<done>` and `<all>` from the ticked and all boxes of `tasks.md`, which `context-send slice` counts itself.
- With the switch `off`, the progress line goes to the chat in the message of the closed slice.

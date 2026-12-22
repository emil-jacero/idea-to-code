# Context system reference

The context system keeps the questions, answers, decisions, claims and artifacts of a run as one append-only log, `log.jsonl`, in the run folder. A record is one JSON object on one line. A record never changes: a later record that names it in `about` changes what it counts for.

This file is the reference of what is built: the core library, the type files, nine commands (one of them the entry of the plugin hooks) and the config key that sets what a proposal does. Agents that write or read the log, and agents that add a type, read it. Why the system exists and how it is cut into changes: [the design](../../docs/design/context-system.md).

How the parts fit:

- The core library `skills/context/context_core/__init__.py` is the only code that writes `log.jsonl`. It checks each record, then appends it under a lock.
- The type files in `skills/context/context_core/types/` say what a record of each type may hold. The core reads them at each call, so a new type is a new file.
- The commands call the core. `context-record` writes records by hand and checks the log. `context-print` prints views of the log and writes none. `context-inbox` copies the Plannotator Inbox into the log. `context-artifacts` finds artifacts in text and transcripts. `context-propose` asks a model for the records that no one wrote and writes them as proposals. `context-search` finds the earlier records that may say the same thing as a text and writes nothing. `context-output` turns the owner's answers into drafts. `context-send` writes a round of questions, sends it to the thread of the run and records the send, and sends a free message. `context-capture` is the entry of the plugin hooks: it runs the others when an event of the session fires.
- A command is run as `python3 skills/context/<command>.py <subcommand> ...`.

Contents:

1. The record
2. Record types
3. The type-file format
4. The core library
5. Commands
6. Environment variables
7. Files of the run folder

## 1. The record

### The envelope

The core writes each field of the envelope. A caller sets only `type`, `body` and the options of `append`.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `v` | integer | yes | `1` | Version of the envelope (`ENVELOPE_VERSION`). |
| `id` | string | yes | `r-` and 12 characters | Id of the record. See Ids. |
| `at` | string | yes | clock form | Time of the write. |
| `run` | string | yes | any | Name of the run folder at the time of the write (the last part of the `--run` path). |
| `phase` | string | yes | `idea`, `build`, `verify`, `ship`, `none` | Step the record belongs to. Default: the `step` of the newest `event` of kind `started`, else `none`. |
| `type` | string | yes | name of a type file | The record type. |
| `type_v` | integer | yes | any | The version of the type file that the body fills. By default it is the `version` of the file; `append` writes an older version when the body lacks a field that the file requires from a later version (`required_from`), so a question with no `tests` written through the core under a type file of version 3 gets `type_v` 2. A caller may give the version (`append(..., version=)`). |
| `by` | string | yes | `owner`, `agent`, `model`, `rule`, `tool` | Who made the record. |
| `source` | string | yes | `<kind>:<ref>` | Where the record came from. Default: `tool:context-record`. |
| `about` | list of strings | yes | ids of records | Every record this record names. May be empty. |
| `body` | object | yes | fields of the type | The fields of the type. |

A key that the core does not write is read as written. A line that holds fields the type file does not list keeps them.

### Ids

An id is `r-`, then 7 characters for the time of the write in seconds, then 5 random characters. The characters come from the alphabet `234567abcdefghijklmnopqrstuvwxyz` (in byte order), so ids sort by time. A record of one run may name a record of another run folder of the same project (the folders next to the run folder) by its bare id. Nothing checks that an id is unique: the 5 random characters make a clash between two records of the same second unlikely, not impossible.

### Source form

`<kind>:<ref>`, with a non-empty `ref`. `source_problem` refuses any other form.

| Kind | Used for | Ref written by the commands |
| --- | --- | --- |
| `chat` | A record from the session's chat | The session id (`CLAUDE_CODE_SESSION_ID`). |
| `inbox` | A record from the Plannotator Inbox | One of six forms, by the line it came from (see 5.3): `<message id>#<seq>` (a reaction or a verdict); `<message id>/<key>#<seq>` (the status, answer, late answer or fault of a card; the card id is `<message id>/<key>`); `<message id>/<attachment id>#<seq>` (an attachment); `<annotation id>#<seq>` (a comment or an annotation); `<message id>` (the extractor's records of a message, the fault of a failed scan, the fault of a kept message whose line is gone); `<file>/<sha256>` (the fault of a malformed line, `<file>` the Plannotator file name). |
| `hook` | A record from a hook | Not written by a built command. |
| `transcript` | A record from a transcript | `<session id>#<line>` or `<session id>/<sub-agent id>#<line>`. |
| `tool` | A record from a command | The name of the command: `context-record`, the core's default source (`context-record` writes it when `CLAUDE_CODE_SESSION_ID` is unset, and `context-inbox` writes it on its `off` status); `context-capture` for its faults; `context-output` for the `drafted` status of `context-output draft`. No other command picks a name by itself: `context-record add --source tool:<name>` and `context-artifacts scan --source tool:<name>` take any name, and `stamp` copies the source of the pending record. |

The ref names the place, never the text.

### The `by` values

| Value | Meaning |
| --- | --- |
| `owner` | The owner said it. `context-record` refuses a record by `owner` of a type with a `quote` field and no `quote`. The core does not check it, and `context-inbox` writes an `answer` by `owner` with no `quote` when the card has no note. |
| `agent` | An agent session wrote it. The default of `context-record add`. |
| `model` | A model call wrote it (`context-propose`, 5.5). |
| `rule` | A rule answered or decided, with the rule's name in `rule`. |
| `tool` | A command wrote it from data it read. |

### Phases

`idea`, `build`, `verify`, `ship` and `none`. The default is the step of the newest `started` event (the `run.phase` rule of `event.yaml`), read from the log at the write.

### Clock form

`YYYY-MM-DDTHH:MM:SSZ`, UTC, to the second (`CLOCK_FORMAT`). The value must be a real date. `CONTEXT_NOW` and the `at` argument of `append` are refused in any other form.

### Home-path rewrite

Before the write, the core rewrites each absolute path under the home folder to `<home>` plus the rest, in every string, list item, group value and object key of the record. It matches the home folder as `os.path.expanduser` gives it and its resolved form (a home folder behind a symlink). A match has no word character, dot or hyphen next to it. `holds_home_path` tells a check whether a value still holds one.

### How a record changes

A record is never edited. A later record names the earlier one in `about`:

- An `answer` names its question; the question is settled.
- A `status` names a record and sets its state, when the type file of the named record lists that state.
- A record with a `replaces` field replaces the earlier record that the field names (`replace_field` of the type file), when the type of that record can be replaced too: its type file holds a `replace_field`. So a `question` and a `decision` replace each other: a question replaces a choice of the agent that turns out to be the owner's, and a decision replaces a question. A `replaces` that names a record of another type is no replacement.
- A record that names an earlier record of the same type starts or extends a chain; a `chain` replay rule keeps the newest value of the chain.
- A `question` or `decision` with `opened_by` names the record that opened it.

A field that a type file marks `names: about` is added to `about` by the core when it is not there yet.

### Replay

`replay(records)` reads the lines in order and returns a `State`. Nothing is stored beside the log. The rules come from the type files:

| Part of the state | Filled by |
| --- | --- |
| `states` | The newest state word each `status` (with no `part`) set on a record, when the named record's type lists it. |
| `waiting` | Records whose type file has `waits_for` and that no record of that type names. Only `proposal` sets `waits_for` (it waits for a `confirm`). |
| `named` | For each id, the records that name it, by type, in log order. |
| `replaced_by` | For each id, the newest record whose `replace_field` names it, when the type file of the named record holds a `replace_field` too. |
| each `list` or `map` of a `replay` rule | The rule of its kind. See the type-file format. |

The lists and maps the built types add: `open_questions`, `needs_why` (question), `second_looks` (decision), `critical` (critical), `stages` (stage), `artifact_states` (artifact), and `marks` (claim).

Reading the log (`read`, `scan`) skips each line that is not UTF-8 or not a JSON object, and reports it with its line number. A blank line is skipped with no report. A torn last line (no newline) is read like any other line: a whole JSON object is kept as a record, and anything else is skipped and reported. The next append starts on a new line. With `read`, a line whose `type_v` is newer than the type file is kept whole in the records and reported; `scan` does not compare versions.

## 2. Record types

Fifteen types are built, in name order. Field names are `snake_case` in the body and `--kebab-case` as options of `context-record add` (the `snake_case` form works there too). A field marked "list" takes its option once for each item. A boolean field is a flag with no value; it may also take a word `true` or `false` after it (`--keep true`). In the tables, "required" is the type file's `required` unless the meaning column says otherwise. An empty string, an empty list, a null and a missing key all count as absent; an empty object counts as absent only for a field of the type `answers` (`tests` of a `question`), and every other field refuses `{}`.

Every type has `version: 1`.

### answer

The owner's, an agent's or a rule's answer to a question. Written by `context-record answer` and by `context-inbox`.

About: exactly a `question` (`about: [question]`). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `choice` | string | no | a label of the question (`context-record` checks it) | The picked label. `context-inbox` joins several picks with a comma and a space, and does not check them. |
| `picks` | list of strings | no | labels of a card, or `None of these` alone | The ticked boxes of a card (a question of the kind `multi`), in the order of the boxes. `context-record answer --pick` writes it and checks it against the card; `context-inbox` writes it from the ticks of the Inbox. |
| `other` | string | no | any | The answerer's own words, when no label fits. |
| `why` | string | no | any | The reason: of a chat answer, of a delegated answer or of a rule. Needed when the owner picks a label other than the recommended one and gives no `note` (see question). A card needs none. |
| `doubt` | string | no | any | The agent's doubt about an answer that the agent gave (`by` agent). `note` holds only the owner's words. `context-record add answer --doubt` writes it. |
| `note` | string | no | any | The owner's note from the Inbox, verbatim, on an answer of any kind of question. `context-inbox` writes it, with the same words as `quote`. A note meets the need of a why. `context-record answer` takes no `--note`. |
| `quote` | string | no | any | The owner's words as said. Required by `context-record` when `by` is `owner`. `context-inbox` leaves it out when the card has no note. |
| `rule` | string | no | any | Name of the rule, with `by` `rule`. |
| `delegated` | boolean | no | true or false | True when an agent answered for the owner under the autonomy rule. |

Exactly one of `choice` (`picks` on a card) and `other` is set by `context-record answer`; the type file does not require either.

### artifact

One mention of an artifact, by its place. Written by `context-artifacts` and, for attachments, by `context-inbox`. Never holds the content of the artifact or the text around the mention.

About: an `artifact` (the earlier record of the same place whose state it stamps). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `kind` | string | yes | `attachment`, `url`, `path`, commit (as a word), `pr_or_issue`, `claude_artifact`, `other` | What kind of artifact. |
| `location` | string | yes | any | The place as written. |
| `normalized` | string | yes | any | The place in normal form. One normal form is one artifact. |
| `subkind` | string | no | any | A finer kind: `inbox_message_ref` or `session_id` for `other`; the attachment's own kind for `attachment`. |
| `author` | string | no | `owner`, `agent`, `tool`, `session` | Who named the artifact. |
| `in_fence` | boolean | no | true | The mention stands only inside a fenced code block. |
| `maybe_example` | boolean | no | true | The mention looks like an example (`localhost`, `127.0.0.1`, `example.` or `owner/repo#123`). |
| `ambiguous` | boolean | no | true | A bare file name that several tracked files have. |
| `candidates` | list of strings | no | any | The tracked paths of an ambiguous bare name. |
| `repo_assumed` | boolean | no | true | The repo of a `#N` was taken from the `origin` remote. |
| `exists` | boolean | no | true or false | Whether the path existed at the scan (a commit named by a hex word: true; a commit link has none). |
| `mtime` | string | no | clock form | Modification time of an existing path at the scan. |
| `is_dir` | boolean | no | true or false | Whether the path is a folder at the scan. |
| `repo` | string | no | `owner/repo` | Repo of a pull request, issue or commit. An `owner/repo#N`, a pull request or issue link, a commit link and a `pr-link` line always carry it. A `#N` after a word and a hex word take it from the `origin` remote, and leave it out with no GitHub remote. |
| `state` | string | no | `pending`, `open`, `closed`, `merged`, `unknown` | State of a pull request or issue that has a repo. |
| `name` | string | no | any | File name of an attachment. |
| `size` | integer | no | whole number | Size in bytes of an attachment. |
| `media_type` | string | no | any | Media type of an attachment. |
| `sha256` | string | no | any | Hash of an attachment as Plannotator sent it. |

Replay: `chain` rule, map `artifact_states`, field `state`. The map holds the newest `state` for the first record of each chain of artifact records.

### claim

A fact that was checked.

About: a `claim` (the earlier claim it updates). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `claim` | string | yes | any | The fact, as a sentence. |
| `mark` | string | yes | `true`, `false`, `open` | What the check found. |
| `source` | string | yes | any | Where it was read: a path with a line, a URL or a command. |
| `read_at` | string | no | a git revision | The commit it was read at. `check --claims` compares the source with it. |

`source` collides with the envelope option, so a claim is written with `--body-file`.

Replay: `chain` rule, map `marks`, field `mark`.

### confirm

The owner's word on a proposal: keep it or drop it, and what it becomes. Written by `context-inbox` from the answer to a batch card, and by hand with `context-record add confirm --about <proposal id> ...`.

About: a `proposal`, and at least one (the type file sets `about_required`). States a status may set: `drafted`, which `context-output draft` writes (5.9).

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `keep` | boolean | yes | true or false | True: the proposal counts. False: the owner dropped it. |
| `type` | string | no | `want`, `like`, `correction`, `decision`, `claim` | The type the owner gives, when it differs from the proposed type. |
| `output` | string | no | `none`, `rule`, `check`, `decision-record`, `glossary-term` | What the kept proposal becomes. |
| `why` | string | no | any | The owner's note or own words. |

A proposal that a `confirm` names, whatever its `keep`, no longer waits and gets no batch card. A boolean field takes the word after its flag: `--keep false`.

### correction

The owner or a reviewer rejects what an agent made.

About: any record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `text` | string | yes | any | What is rejected and why. |
| `quote` | string | no | any | The words as said. Required by `context-record` when `by` is `owner`. |
| `of` | string | no | any | What it is about: a path, a commit or a review. |
| `applies_to` | list of strings | no | any | Paths, parts, roles or phases it reaches. |

### critical

A behaviour marked critical.

About: no record (`about: []`). States a status may set: `dropped`.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `behaviour` | string | yes | any | The behaviour. `check --change` expects it to equal a requirement name of a spec of the change. |
| `criterion` | string | yes | `money`, `lost-data`, `security`, `public-contract`, or a criterion of the project's test strategy (below) | Why it is critical. |
| `criterion_from` | string | no | any | The path of the test strategy document, as `repo.test_strategy` of `i2c.yaml` writes it. `context-record add` writes it when `criterion` is a name of that document and none of the four; a mark by one of the four holds none. |
| `why` | string | yes | any | The reason. |

A criterion of the project's test strategy: `context-record add critical` accepts, beside the four, a name that the document of `repo.test_strategy` lists under `## Criteria of a critical behaviour` (one line `- <name>: <text>` for each criterion). The repo is the git repo of the current folder, else that folder; its `i2c.yaml` names the document. A repo with no `i2c.yaml`, no key or no such document accepts the four only. Any other criterion exits 1, writes nothing, and names on standard error each criterion that the call accepts. The type file holds this as the `allowed_also` key of the field `criterion` (3, Field specs); the core names no type.

Replay: `open` rule, list `critical`, `until: []`, `states: [dropped]`. A critical mark is in `critical` until a status `dropped` names it.

### decision

A choice that an agent or a rule made without asking.

About: any record. States a status may set: `kept`.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `ask` | string | yes | any | The question that was decided; its first line is the title. |
| `choice` | group | yes | list of groups; sub-fields below | The options. |
| `choice.label` | string | yes | any | The label of an option. |
| `choice.con` | string | no | any | What speaks against the option. |
| `pick` | string | yes | a `label` of `choice` | The option that was chosen. |
| `reason` | string | yes | any | Why. |
| `doubt` | string | no | any | What could make it wrong. The decisions print needs one on at least one of the decisions that count for it: by `agent`, with a `scope` of a level (not `flow`, not none), and replaced by no later decision. |
| `scope` | string | no | `product`, `architecture`, `program-design`, `flow`, `slices` | The level of the decision. |
| `opened_by` | string | no | a record id | The record that opened it. Added to `about`. |
| `replaces` | string | no | a record id | The decision or the question it replaces. Added to `about`. |
| `evidence` | list of strings | no | any | Paths of evidence folders. |
| `rule` | string | no | any | Name of the rule, with `by` `rule`. |

Replay: `replace_field: replaces`. The `second_look` rule fills `second_looks`: a decision whose `opened_by` record was replaced, and whose newest replacement was settled by an `answer`, waits for a second look when that answer's label (`choice`, else `other`, else the set of `picks`) differs from the label of the newest answer of the replaced record, or when the replaced record has no answer. It waits until a status `kept` names it or a later decision replaces it.

### event

A step of the run, or a link of the run to a thread.

About: no record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `kind` | string | yes | `started`, `ended`, `stopped`, `autonomy`, `rename`, `thread`, `part` | What happened. |
| `step` | string | no | `idea`, `build`, `verify`, `ship` | The step, for `started` and `ended`. |
| `note` | string | when `kind` is `stopped` | any | What the run waits for. |
| `session` | string | no | any | The session id that wrote the event. |
| `value` | string | no | `step`, `run`, `chief` | The autonomy, for `autonomy`. |
| `name` | string | no | any | The new name (`rename`) or the thread's name (`thread`). |
| `thread` | string | no | any | The Plannotator thread id, for `thread`. |
| `number` | integer | when `kind` is `part` | 1 to `of` | The place of this change in a run cut into several changes. |
| `of` | integer | when `kind` is `part` | 2 or more | The number of changes of the run. |
| `after` | string | when `number` is above 1 | any | The change before this one. |

The thread of a run is the newest `thread` event that holds a name, and its part is the newest `part` event; `context-print block` reads both. `name` and `thread` of a `thread` event are each optional, so a thread can be linked by its id alone. `context-record add event --kind part` with a total below 2, a number outside 1 to the total, or a number above 1 with no `after` exits 1 and writes nothing; the type file holds these rules as `min`, `at_most` and `required_when_above`.

The type file's `run` key says: the newest `event` with `kind` `started` gives the phase (`step` field), and the `session` field is the session id that `run_of_session` matches.

### interaction

What the owner did in the Inbox besides an answer. Written by `context-inbox`.

About: a `question` (for a late answer). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `kind` | string | yes | `reaction`, `comment`, `annotation`, `verdict`, `late-answer` | What the owner did. |
| `of` | string | yes | any | What it is on: a message id (reaction, comment), `<file>:<first>-<last>` (the file alone when the review gives no first line) or `<attachment id>:<path>` (annotation), the review's `of` or an attachment id (verdict), the card `<message id>/<key>` (late answer). |
| `text` | string | no | any | The comment or note. |
| `words` | string | no | any | The words the comment is anchored on. |
| `reaction` | string | no | any | The label of a reaction. |
| `pick` | string | no | any | The label or words of a late answer. |
| `verdict` | string | no | `approved`, `changes_requested` | The verdict. |

### lead

The note, in the log of a run, of a debt entry that a verify pass put in the debt log: a lead (a smell or a suggestion that cites no written rule), or a finding that the owner kept. The debt log holds the entry and its state (`debt.py list`, `debt.py close`); the note lets the run's log, `context-print resume` and `context-search find` see it. Written by `context-record add lead`.

About: no record (`about: []`). `states: []`: a lead takes no status, and `context-record add status` on a lead exits 1 and says that a lead lists no state. The type has no replay rule.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `text` | string | yes | any | What the pass saw and did not act on. Searched. |
| `file` | string | yes | any | A repo path, with `:line` when known. |
| `found_by` | string | yes | any | The check, the review or the pass that found it. |
| `read_at` | string | when `file` names a line (ends in `:<line>`, `:<first>-<last>` or `#L<line>`, also `#L<first>-L<last>`) | a git revision | The commit it was read at: the commit at which the line of `file` was read. A file with no line needs none. |
| `why_left` | string | no | any | Why the verify pass did not act on it, or why the owner chose to leave it. Searched. |
| `debt` | string | no | any | The id of its entry in the debt log, such as `D12`. |

`context-record add lead` refuses a lead with no `text`, `file` or `found_by`, and a lead whose `file` names a line (it ends in `:<line>`, `:<first>-<last>`, `#L<line>` or `#L<first>-L<last>`) with no `read_at` (exit 1, the message names `read_at` and says a file with a line needs it, the log is unchanged). The type is at `version: 1`: no merged log holds a lead of an older form.

### like

Taste about how the work is done.

About: no record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `text` | string | yes | any | The taste. |
| `quote` | string | no | any | The words as said. Required by `context-record` when `by` is `owner`. |
| `applies_to` | list of strings | no | any | Paths, parts, roles or phases it reaches. |

### proposal

A record that no one wrote down and that someone may want kept, waiting for the owner. Written by `context-propose`, one for each candidate the model found; `context-record add proposal` writes one by hand.

About: no record. A proposal waits (`waits_for: confirm`): it is in `State.waiting` until a `confirm` names it, and `context-record check --settled` reports it as `<id>: record waits for its answer record`. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `type` | string | yes | `want`, `like`, `correction`, `decision`, `claim`, `unsure` | The type the model proposes; `unsure` when it cannot tell. The owner may change it in the confirm. |
| `summary` | string | yes | any | One sentence. The first line of the batch card holds it. |
| `quote` | string | yes | any | The owner's own words; for a choice of the net, the model's words for the agent's choice, or the summary when it gives none. The background of the batch card. |
| `body` | string | no | any | For a `decision` of the net: the ask of the choice. |
| `tags` | list of strings | no | any | A few nouns. |
| `general` | boolean | no | true or false | The model's mark that the item reaches past the task it came from. |
| `may_repeat` | boolean | no | true or false | Nothing writes it. The batch card shows its `May repeat` line from a search at print time (5.2, `batch`) and does not read this field. |

### question

A question put to the owner, in the chat or the Inbox.

About: any record. States a status may set: `sent`, `dropped`, `kept`, `withdrawn`.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `ask` | string | yes | any | The question. Its first line is the key that matches a card. |
| `background` | string | yes | any | What the owner needs to know to answer. |
| `choice` | group | unless `kind` is `text` | list of groups; sub-fields below | The options. |
| `choice.label` | string | yes | any | The label of an option. |
| `choice.detail` | string | no | any, one line | The detail of a box. A card only (`kind` `multi`); any other kind refuses it. |
| `choice.pro` | string | no | any | What speaks for it. Not on a card. |
| `choice.con` | string | no | any | What speaks against it. Not on a card. |
| `tests` | object | from version 3 | keys `new`, `shape`, `weight`, `fork`, each `yes` or `no` | The answers of the four tests. A question of version 3 needs all four; a question of an older version holds none and stays valid. |
| `topic` | string | when `tests.new` is `yes` | any | The part of a question that the test `new` adds: what the question is about. Refused when `tests.new` is not `yes`. |
| `shows` | string | when `tests.shape` is `yes` | one fenced block | The part of a question that the test `shape` adds: the fenced block, with its fence. Refused when `tests.shape` is not `yes`, and when it holds no block or more than one. |
| `cost` | string | when `tests.weight` is `yes` | any | The part of a question that the test `weight` adds: what a wrong pick costs. Refused when `tests.weight` is not `yes`. |
| `choice.leads` | string | on each choice when `tests.fork` is `yes` | any | The part of a question that the test `fork` adds: what the choice leads to. Refused when `tests.fork` is not `yes`, and on a question of the kind `multi` or `text`. |
| `recommended` | string | no | a `label` of `choice` | The label the asker recommends. Not on a card. |
| `recommended_picks` | list of strings | on a card | labels of `choice`, or `None of these` alone | The labels the asker recommends on a card. A card needs it; another kind refuses it. |
| `predicted_picks` | list of strings | no | the same | The labels the agent expects on a card. Another kind refuses it. |
| `why` | string | no | any | The reason for the recommendation. |
| `kind` | string | no | `single`, `multi`, `text` | The form of the answer. |
| `stakes` | string | no | any | What is at stake. |
| `stopped` | string | no | any | What has stopped. |
| `holds_up` | string | no | any | What this holds up. |
| `scope` | string | no | `product`, `architecture`, `program-design`, `flow`, `slices` | The level of the question. |
| `opened_by` | string | no | a record id | The record that opened it. Added to `about`. |
| `replaces` | string | no | a record id | The question or the decision it replaces. Added to `about`. |
| `evidence` | list of strings | no | any | Paths of evidence folders. |
| `predicted` | string | no | any | The label the agent expects. Not on a card. |

Replay:

- `replace_field: replaces`.
- `open` rule, list `open_questions`: a question is open until an `answer` names it, a status `dropped` or `withdrawn` names it, or a later question replaces it.
- `lacks` rule, list `needs_why`: a question needs a why when the newest `answer` that names it is by `owner`, has a `choice` that differs from the question's `recommended`, and has neither a `why` nor a `note`.

A question that has fewer than the four answers is refused, exit 1, nothing written, with each test that has no answer named by its key on standard error; the parts of a question are not checked then. A key that is no test, an answer that is not `yes` or `no`, a `yes` for a test with no part of a question, and a part of a question whose test is not `yes` are refused too, naming the test and the part (`topic`, `shows`, `cost`, `leads`). An empty `--topic` counts as no part of a question. The type file holds these checks, so that `context-record add question` and `context-send ask` refuse alike; a log that holds a question of version 2 (no answers) passes `check` and replays as before. Version 3 of the type file added `tests`, `topic`, `shows`, `cost` and `choice.leads`.

`fork` is `yes` only on a question of one pick: on the kind `multi` or `text` it is refused, naming the test `fork` and the kind, also when no `leads` is given; `leads` on some choices and not on all is refused, naming `fork` and `leads`. A shows file that holds no fenced block, or two, is refused with exit 1 (`must hold one fenced block`); a path that names no file exits 2 (`cannot read <path>`), with nothing written. The record keeps the block and no path of the file.

`context-record add question` refuses a question whose first line (see `first_line_key`) equals that of an open question of the run, unless the question replaces that open question (`--replaces <id>`). The state `withdrawn` has two writers. `context-send` writes it when it takes the card of a question out of the Inbox, and its `ref` then holds the card (`<message id>/<key>`), or `refused: <card>` when Plannotator refused the withdrawal. `context-record add status --state withdrawn` writes it by hand, with any `ref`, on a question that an answer, a status `dropped` or a replacing question already closed. On a question that is still open it exits 1 with `question <id> is still open: a withdrawal settles no question`, and writes nothing.

A status `kept` on a question is a note that its answer was looked at again and stands. No rule of the replay reads it: the question stays as open or as settled as it was, and no question waits for a second look. `context-print decisions` prints its why on the `**Kept:**` line of the question, and `context-convert` writes one for each keep of an old entry of the kind `question`. Version 2 of the type file added the state.

A **card** is a question of the kind `multi`: the owner ticks none, one or several boxes. `add question --kind multi` takes a `--detail` after each `--choice` and `--recommended-picks` (and `--predicted-picks`) once for each label. The type file refuses, with exit 1, nothing written, each cause on a line of standard error: on a card a `pro`, a `con`, a `recommended`, a `predicted`, or no `recommended_picks`; a box labelled `None of these` in any case (the label stands once, in the type file: the prints add that box last); a label that holds a dash with a space on each side, which the Inbox reads as the start of the detail; two boxes with one label; a pick that is no label; `None of these` beside another label; and a `detail`, `recommended_picks` or `predicted_picks` on a question of another kind. A question that replaces a card is written as a card again.

### stage

The stage of a run: the part of a phase that the session works in.

About: no record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `name` | string | yes | the stage names of the phase of the envelope (`allowed_by_phase`) | The stage that starts. |
| `slice` | string | no | any | The slice that the stage works on, when it has one. |
| `session` | string | no | any | The session id that wrote the record. |

The type file holds the stage names of each phase, the same as in `docs/reference/README.md`, and a record is refused when the phase of its envelope does not hold its name. The stage of a run is its newest `stage` record: the record of the last id of the list `stages`. A `stage` record is no `event`: the newest event of a run, the run of a session and the `Last event:` line of the resume print do not change with it.

Replay: `open` rule, list `stages`, with no `until`, `states` or `replaced`. Every `stage` record is in `stages`, in log order; a log with no `stage` record gives an empty list.

### status

The new state of a record, or a note on a part of the system.

About: any record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `state` | string | yes | a state that the type of each named record lists; with `part`: `off` or `fault` | The new state. |
| `why` | string | no | any | The reason. |
| `ref` | string | no | any | An issue, a commit, a message or a path. A `sent` status holds the card id `<message id>/<key>`; the fault of a failed scan or of a kept message whose line is gone holds the message id. |
| `part` | string | no | `inbox`, `proposer`, `capture` | Set for a note on a part. The note names no state of a record. |
| `card` | string | not listed | any | Not in the type file. `context-inbox` writes it on a fault; the command writes it as written. |

Rules the core applies (`state_field: state`, `part_field: part`, `part_states: [off, fault]`):

- With `part` set, `state` must be `off` or `fault`.
- With no `part`, the status must name at least one record, and each named record's type must list the state (a status `sent` on a question, `dropped` on a question or critical, `kept` on a decision or a question).
- A status with no `part` sets `state` for replay in `states`.

The `card` field is kept as written, because the check keeps a field that the type file does not list. `context-record add` would refuse `--card` as an unknown option, and a body-file key `card` as an unknown field.

### want

What a change must do.

About: a `want` (the earlier want it rewords). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `text` | string | yes | any | What the change must do. |
| `quote` | string | no | any | The words as said. Required by `context-record` when `by` is `owner`. |
| `idea` | boolean | no | true | True for the idea of the run. `context-print resume` prints the newest. |

## 3. The type-file format

A type file is `skills/context/context_core/types/<name>.yaml`. `types()` loads each `*.yaml` file of the folder and keys it by its `name`. A replay rule of a kind the core does not know, or one that names no `list` (no `map` for `chain`), refuses the load with `TypeFileError`.

| Key | Type | Meaning |
| --- | --- | --- |
| `name` | string | The type name, the value of `type` in a record. Required. |
| `version` | integer | Written as `type_v` unless the body fills only an older version (see `type_v`). A version adds an optional field or a value, or a field with `required_from` set to that version, which a record of an older version need not hold; any other change is a new type. Version 3 of `question` added `tests` that way and kept the type name. Required. |
| `about` | list | The types a record's `about` may name: type names, or `[any]`. `[]` allows no record. A missing key means `[any]`. |
| `about_required` | boolean | When true, a record of this type must name at least one record in `about`. Only `confirm` sets it. |
| `fields` | map | Field name to field spec. Required. See below. |
| `states` | list | The state words a `status` may set on a record of this type. |
| `state_field` | string | Marks the type as the one that sets states (`status`): the body field that holds the state word. |
| `part_field` | string | With `state_field`: the body field that, when set, makes the record a note on a part. |
| `part_states` | list | With `part_field`: the state words allowed on a note on a part. |
| `replace_field` | string | The body field that names the record that this record replaces: a record of any type whose type file holds a `replace_field`. Fills `replaced_by`. |
| `waits_for` | string | A record of this type waits (in `State.waiting`) until a record of the named type names it. |
| `replay` | list | Replay rules. See below. |
| `run` | map | Marks the type as the one that holds the events of a run: `phase` (`when`: body values to match, `field`: the body field that gives the step) and `session` (the body field that holds the session id). |

### Field specs

| Key | Meaning |
| --- | --- |
| `type` | `string` (the default), `boolean`, `integer`, `list` (a list of strings), `group` (a list of objects whose values are strings) or `answers` (see below). An integer is a whole number and not a boolean. |
| `required` | True: a record without the field is refused. |
| `search` | True: `context-search` reads the field of a record of this type (a string, or a list of strings). The core does not read the key. See 5.8. |
| `required_when` | Map of body field to value: the field is required when any named field has its value. |
| `required_from` | Integer, a version of the type file: the field is required from that version on, so a record of an older version stays valid. `append` writes the older version when the body lacks the field. |
| `type: answers` | An object with one answer for each of its `keys`, each answer one of its `allowed` values. A key that the field does not list, an answer that is not allowed and each key with no answer are refused. |
| `keys` | With `type: answers`: the list of the names of the answers. |
| `parts` | With `type: answers`: a map of a key to the field that a `yes` of that key needs (`leads` stands on each choice of the group `choice`). A `yes` with no such field, and such a field beside an answer that is not `yes`, are refused. |
| `one_fenced_block` | True on a string: the value must hold exactly one fenced block. |
| `required_unless` | Map of body field to value: the field is required unless every named field has its value (a missing field counts as another value). |
| `allowed` | List of allowed values of a string field. Compared as strings. |
| `allowed_also` | For a string field with `allowed`: a map `config`, `section`, `note`. `config` is a dotted key of `i2c.yaml` that names a document, `section` is a heading of that document, and `note` is a field of the record. `context-record add` accepts a value that the document lists under the heading (each line `- <name>: <text>`) and writes the path of the document in the field `note`; a stored record whose `note` is set is not checked against `allowed`. Any other value is refused with the values that the field accepts. |
| `min` | For an integer field: the lowest value. |
| `at_most` | For an integer field: the name of another integer field of the body that the value may not exceed. |
| `required_when_matches` | Map of body field to a regular expression: the field is required when a named string field matches it (`read_at` of `lead` holds `{file: '(:[0-9]+(-[0-9]+)?|#L[0-9]+(-L[0-9]+)?)$'}` and the reason text in `required_reason`). |
| `allowed_by_phase` | For a string field: a map of phase (`idea`, `build`, `verify`, `ship`) to the list of values that the phase holds. The value must stand in the list of the phase of the envelope; a phase with no list holds no value. `name` of `stage` holds the stage names. |
| `required_when_above` | Map of body field to a whole number: the field is required when a named field holds a whole number above it. |
| `only_when` | Map of body field to value: the field may be set only when every named field has its value (`detail`, `recommended_picks` and `predicted_picks` of `question` hold `{kind: multi}`). Also a sub-field of a group. |
| `not_when` | Map of body field to value: the field is refused when any named field has its value (`pro`, `con`, `recommended` and `predicted` hold `{kind: multi}`). Also a sub-field of a group. |
| `labels_of` | For a list field: the name of a group field. Each item must be a label of the group, or the group's reserved label alone; no item stands twice. |
| `label_of` | Name of a group field: the value must be one of its labels. Checked only when the group itself passes its checks. |
| `names` | The value `about`: the value of the field is a record id and is added to `about`. |
| `label_rules` | For a group: `when` (a map of body field to value; the rules apply only then), `reserved` (a label that no item may take, in any case, and that a `labels_of` list may hold alone), `distinct` (no label twice) and `avoid` (strings that no label may hold). |
| `fields` | For a group: the sub-fields (name to spec, with `required` and string values only). The first sub-field is the label of an item. A key of an item that is no sub-field is kept and not checked. |

### Replay rules

Each rule has a `rule` kind and the name of the list (`list`) or map (`map`) of the state it fills. `RULE_KINDS` is `open`, `lacks`, `second_look`, `chain`.

| Kind | Keys | What it does |
| --- | --- | --- |
| `open` | `list`, `until` (types), `states`, `replaced` | A record of the type goes in `list` until a record of a type in `until` names it, a status sets a state in `states`, or (with `replaced`) a later record replaces it. |
| `lacks` | `list`, `of`, `by`, `field`, `differs_from`, `lacks` | A record goes in `list` when the newest record of type `of` that names it is by `by`, has a `field` value that differs from the record's `differs_from` field (both set and non-empty), and leaves the field `lacks` empty. `lacks` is one field or a list of fields, any one of which meets the need (`[why, note]` for `question`). |
| `second_look` | `list`, `link`, `settled_by`, `label` (fields), `states`, `replaced` | A record goes in `list` when the record its `link` field names was replaced, and the newest replacement was settled by a record of type `settled_by` whose label (the first set field of `label`; a list is the set of its items, so the same picks in another order are no difference) differs from the label of the newest such record of the replaced record, or the replaced record has no such record. Left out when a state in `states` was set on it or (with `replaced`) it was replaced. |
| `chain` | `map`, `field` | The map holds, for the first record of each chain of records of the type, the newest value of `field`. |

### Checks the core applies to a body

- `by`, `phase` and `source` must be valid.
- The body must be an object.
- A required field must be present. A field that is present must fit its type and `allowed`, and an integer its `min` and `at_most`.
- A field with `label_of` must name a label of the group.
- Each id in `about` must name a record of the project, and its type must be one the type file's `about` allows. A type with `about_required` must name at least one.
- A type with `state_field` checks the state as the status rules above say, only when the record has no other cause.
- Fields that the type file does not list stay in the record.

## 4. The core library

`import context_core` after putting `skills/context` on `sys.path`. Names with a leading underscore are private and are not listed.

### Constants

| Name | Value | Meaning |
| --- | --- | --- |
| `ENVELOPE_VERSION` | `1` | The `v` of each record. |
| `DEFAULT_MODEL` | `claude -p --model haiku --output-format json` | The model command when `CONTEXT_MODEL` is unset. |
| `LOG` | `log.jsonl` | Name of the log file. |
| `LOCK` | `log.lock` | Name of the lock file. |
| `CLOCK_FORMAT` | `%Y-%m-%dT%H:%M:%SZ` | The clock form. |
| `TYPES_DIR` | path | The folder of the type files. |
| `RULE_KINDS` | `open`, `lacks`, `second_look`, `chain` | The replay rule kinds. |
| `BY_VALUES` | `owner`, `agent`, `model`, `rule`, `tool` | Allowed `by`. |
| `PHASES` | `idea`, `build`, `verify`, `ship`, `none` | Allowed `phase`. |
| `SOURCE_KINDS` | `chat`, `inbox`, `hook`, `transcript`, `tool` | Allowed source kinds. |
| `RULES` | dict | Rule kind to the function that applies it in `replay`. |

### Classes

| Name | Meaning |
| --- | --- |
| `Refused` | An exception: an unknown type, a record that fails its check, a guard that refuses it, or a clock value that is badly formed. Its text holds one cause per line. |
| `TypeFileError` | A `ValueError`: a type file the core cannot load (a replay rule of an unknown kind, or one that names no `list` or `map`). |
| `ModelOff` | An exception: no model command to run. |
| `State` | What `replay` returns. Attributes: `states`, `waiting`, `named`, `replaced_by`, and each list and map that a replay rule names (an empty list or dict until filled). `State(known)` takes the loaded types. |

### Functions

| Signature | Returns | Raises | What it does |
| --- | --- | --- | --- |
| `wrong(message)` | `2` | none | Prints the message on standard error. |
| `body_of(record)` | dict | none | The body when it is an object, else `{}`. |
| `types()` | dict, name to spec | `TypeFileError`; a YAML or OS error, a `KeyError` for a file with no `name`, or an `AttributeError` for an empty or non-mapping file | Loads each type file, checks its replay rules. |
| `source_problem(source)` | string or `None` | none | Why a source is not `<kind>:<ref>` with a known kind. |
| `holds_home_path(value)` | bool | none | True when a string, a list or an object (keys included) holds a path under the home folder. |
| `widen_allowed(spec, body)` | refusal text or `None` | none | Settles a field with `allowed_also` before a write: a value outside `allowed` that the named document lists is kept and the path of the document is set in the body; any other value gives the refusal text, which names each value the field accepts. `context-record add` calls it. |
| `record_problems(run, record)` | list of strings | none | Every cause that a stored record does not fit its type file, one string each. An `about` id that names no record of the project is left out (the caller reports it). |
| `group_labels(field, value)` | list | none | The labels (the first sub-field) of a group value, in order. `[]` when the value is no list. |
| `append(run, type, body, *, by, phase=None, source=None, about=(), at=None, guard=None, version=None)` | the record (dict) | `Refused` | Checks and appends one record. With `version` none, the record is written as the newest version of the type file that its body fills (`type_v`, see the envelope). See below. |
| `scan(run)` | `(lines, ends_in_newline)` | none | The non-blank lines of the log as `(number, record, why)`; `record` is `None` and `why` says why when the line is not UTF-8 or not a JSON object. `([], True)` when no log exists. |
| `read(run)` | `(records, problems)` | none | Every whole record, and `(number, cause)` for each skipped line and each line with a newer `type_v`. A newer line is still in `records`. |
| `project_records(run)` | list of records | none | Every record of every run folder next to the run folder (the project), the one reader of them all: the records are ordered by when they were written (the `at` of each record, then the name of its run folder, then its place in its log). A record with no `run` field gets the name of its folder. A folder with no log adds none. `context-search find --all`, `context-print batch` (its `May repeat` line), and the core's `about` check (`append` and `context-record check`, through `_project_records`) read the project through it. |
| `load_command(name)` | module | an error of the file when it fails to load | The module of the command file `context-<name>.py` beside the package, loaded once (`context-print` and `context-propose` load `context-search`, `context-propose` also loads `context-artifacts`, and `context-record` loads `context-print`, through it). |
| `first_line_key(ask)` | string | none | The first line of a question, lower case, without `*`, `_` and backticks, spacing normalized, closing `? ! . : ; ,` removed. |
| `same_first_line(records, body)` | question id or `None` | none | The open question of `records` whose first line equals that of the question `body`, unless `body` replaces it (its field `replaces`). |
| `replay(records)` | `State` | `KeyError` if a loaded rule lacks a key | The state of a run from its records. |
| `run_of_session(project_runs, session)` | run folder or `None` | none | Among the run folders, the one whose newest record of a type with a `run` key names the session in its `session` field. The newest `at` wins; of equal times, the first given. |
| `model(prompt, text)` | string | `ModelOff`; `subprocess.CalledProcessError` when the command exits non-zero; `ValueError` when `CONTEXT_MODEL` has an unclosed quote | Runs the model command once: `prompt`, a blank line and `text` go on standard input, with no shell. |

Each function that loads the type files (`record_problems`, `append`, `read`, `replay`, `run_of_session`) also raises what `types()` raises.

`append` in detail:

- Arguments: `run` is the run folder. `type` is a type name. `body` is the body object. `by` is required. `phase` defaults to the newest started step, `source` to `tool:context-record`, `at` to `CONTEXT_NOW` or the clock (an empty `phase` or `source` counts as none given, and an empty `CONTEXT_NOW` as unset; an empty `at` is refused). `about` is a list of ids; ids named by a field marked `names: about` are added. `guard`, when given, is called under the lock with the records the log holds then; a problem text it returns refuses the append. `version`, when given, is the version of the type file that the record follows (the checks treat a field with `required_from` above it as optional); with none, the version is the version of the file, lowered to one below the first `required_from` of a field that the body lacks.
- Order: refuses an unknown type, then a bad `at` or `CONTEXT_NOW`, then every cause of the checks in "Checks the core applies to a body" (all causes in one `Refused`, one per line). It builds the record, rewrites home paths, takes an exclusive lock on `log.lock`, runs the guard, and writes the line, repeating the write until every byte is written, then fsyncs. When the log does not end in a newline, a newline goes before the line in the same write.
- It does not create the run folder: the folder must exist.

`model` details: with `CONTEXT_MODEL` unset or empty it needs `claude` on the PATH (else `ModelOff`) and returns the `result` string of the JSON that the default command prints, or the raw output when that output is no JSON object with such a string. With `CONTEXT_MODEL` set it returns the raw output. A `CONTEXT_MODEL` that holds only spaces, or a command that is not found, raises `ModelOff`.

## 5. Commands

All four are Python files in `skills/context/`. Exit codes common to all: 0 done; 1 refused (a record or print was refused, or a check found something); 2 a wrong call, a missing folder or file. An unknown or missing subcommand exits 2 in each command. An option of the command-line parser (`context-inbox`, `context-artifacts`) with a missing or bad value exits 2 with the parser's usage text on standard error.

### 5.1 context-record

Writes records and checks a log.

#### answer

```
context-record answer <question id> --run <run folder> (--by owner | --delegated | --by agent | --by rule)
    (--choice <label or letter> | --pick <label or letter or none> ... | --other <text>)
    [--why <text>] [--quote <text>] [--rule <name>] [--phase <phase>] [--source <kind>:<ref>]
```

On a question of one pick, `--choice` or `--other`. On a card, `--pick` once for each ticked box (a label as written wins over a letter), or `--pick none` alone, or `--other`; the answer holds `picks` in the order of the boxes, or `None of these` alone. A card needs no why. Exit 1, nothing written, for: `--choice` on a card (standard error names `--pick`), `--pick` on another kind (names `--choice`), `--by agent` with no `--delegated` or `--by rule` on a card (names the owner and the delegated answer: only those settle a card), `none` beside a box (names `None of these`), and a pick that names no box (lists the labels). The answer takes no `--note`: the note of the owner comes from the Inbox, and the reader writes it.

#### add

```
context-record add <type> --run <run folder> [--phase <phase>] [--by <by>]
                          [--source <kind>:<ref>] [--about <id>]... [--<field> <value>]...
                          [--body-file <file> | --body-file -]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--phase` | newest started step, else `none` | The phase of the record. |
| `--by` | `agent` | Who made the record. Checked by the core (exit 1). |
| `--source` | `chat:<CLAUDE_CODE_SESSION_ID>` when that variable is set, else `tool:context-record` | The source. A bad form exits 2. |
| `--about` | none | An id the record names. Repeat for more. |
| `--body-file` | none | A JSON object file, or `-` for standard input, that is the whole body. Not combined with field options (exit 2). A key that is no field of the type exits 2. |
| `--<field>` | none | A field of the type, with `_` written as `-` (or as `_`; each `-` of an option is read as `_`). A list field takes the option for each item. A boolean field is a flag that sets true; it also takes a following `true` or `false` as its value (`--keep false`). An integer field takes a whole number (any other text stays text and is refused). |
| `--test <key>=<yes\|no>` | none | `add question` only: one answer of a test; give it once for each of `new`, `shape`, `weight` and `fork`. |
| `--topic` | none | `add question` only: the part of a question that the test `new` adds. |
| `--shows-file <file>` | none | `add question` only: the part of a question that the test `shape` adds; a file of one fenced block. The record keeps the block and no path. A file with no block or two exits 1; a path that names no file exits 2. |
| `--cost` | none | `add question` only: the part of a question that the test `weight` adds. |
| `--leads` | none | `add question` only: the part of a question that the test `fork` adds; it binds to the `--choice` before it, and each choice needs one. |
| `--<sub-field>` | none | A sub-field of a group other than its label (`--pro`, `--con` of `question`; `--con` of `decision`). It binds to the group item of the `--choice` before it. Without one it exits 2. |

The options `--run`, `--phase`, `--by`, `--source` and `--about` keep their envelope meaning, so a body field of the same name (the `source` of a claim) goes in a body file. `--choice <label>` starts an item of the group `choice`.

Input: the options, or a body file. Output: the new id on one line on standard output. Writes one line to `log.jsonl` (and `log.lock`).

| Exit | Cause |
| --- | --- |
| 0 | Record written. |
| 1 | The core refused the record (a missing or wrong field, an unknown `by`, a bad `--phase`, a `CONTEXT_NOW` not in clock form, an `about` id with no record, a state the named record's type does not list); a record `by owner` of a type with a `quote` field and no `quote`; a question whose first line equals that of an open question, unless the question replaces that open question. One line for each cause on standard error. |
| 2 | No type, an unknown type, an unknown option, an option with no value, an unexpected argument, a sub-field option with no group item, no `--run`, no run folder, a bad source, a bad body file, a `--shows-file` path that names no file, a body-file key that is no field of the type, field options with a body file. |

#### answer

```
context-record answer <question id> --run <run folder> --by owner|agent|rule
                      (--choice <label or letter> | --other <text>) [--why <text>] [--quote <text>]
                      [--rule <name>] [--delegated] [--phase <phase>] [--source <kind>:<ref>]
```

| Flag | Meaning |
| --- | --- |
| `--run` | The run folder. Required. |
| `--by` | `owner`, `agent` or `rule`. Required unless `--delegated`. |
| `--choice` | A label of the question as written, or a letter in either case (`a` is the first label). A label as written wins over a letter. |
| `--other` | The answerer's own words. Give exactly one of `--choice` and `--other`. |
| `--why` | The reason. Written when non-empty. |
| `--quote` | The owner's words. Required when `--by owner`. |
| `--rule` | Name of the rule. Required with `--by rule`, refused with any other `--by`. |
| `--delegated` | Writes the answer `by agent` and sets `delegated` true. A `--by` other than `agent` exits 1. |
| `--phase`, `--source` | As in `add`. |

The command reads the log, finds the question, and writes an `answer` that names it, with a guard that rechecks under the lock that the question is still open or needs a why. Output: the new id on standard output. After a write, when the question now needs a why, one line on standard error says so; the exit stays 0.

| Exit | Cause |
| --- | --- |
| 0 | Answer written. |
| 1 | `--delegated` with another `--by`; the question is settled, dropped or replaced (and does not need a why); both or neither of `--choice` and `--other`; a `--choice` that is no label or letter (the labels are listed); `--rule` missing for `--by rule` or given for another; no quote from the owner; the core refused it (a bad `--phase` or `CONTEXT_NOW` among the causes). |
| 2 | No question id, an unknown option, an option with no value, an unexpected argument, no `--run`, no run folder, no `--by`, a `--by` that is not `owner`, `agent` or `rule`, no record of that id in this run, a record that is no question, a bad source. |

#### check

```
context-record check --run <run folder> [--settled] [--claims] [--change <change folder>]
```

| Flag | Meaning |
| --- | --- |
| `--run` | The run folder. Required. |
| `--settled` | Also report what is not settled. |
| `--claims` | Also report each claim whose source changed since its `read_at` commit. |
| `--change` | Also check the change folder against the log. |

Writes nothing. Prints one line for each finding on standard output. The findings, with their line forms:

| Check | Line form |
| --- | --- |
| A line that does not parse | `line <n>: <cause>`; when that line is the last and the log does not end in a newline: `line <n>: torn last line (<cause>)`. A last line with no newline that parses is no finding. |
| A record that does not fit its type | `<id> (line <n>): <cause>` (`line <n>: <cause>` when the record has no id). Causes come from `record_problems`, such as `unknown type: x` or `about is not a list of ids`. |
| An `about` id that is no record of the project | `<id> (line <n>): about <id> names no record of the project`. |
| A home path | `<id> (line <n>): holds a home path`. |
| `--settled` | `<id>: open question`, `<id>: question needs a why`, `<id>: decision waits for a second look`, `<id>: record waits for its answer record`. |
| `--claims` | `<id>: source <source> changed since <read_at>`; `<id>: cannot run git: <error>`; `<id>: cannot compare <source> with <read_at>: <git error>`. A claim that a later claim names, a source that is a URL, holds a space, or has no `read_at` is skipped. A `:<line>` or `:<first>-<last>` suffix of a source is dropped. Runs `git diff --quiet <read_at> -- <path>` in the current folder. |
| `--change`, record id | `<file>:<line>: holds the record id <id>` for each id of the form `r-` and 12 characters in any file under the change folder. |
| `--change`, critical | `critical <id>: behaviour "<text>" is no requirement name of a spec of the change`. Requirement names are the `### Requirement:` headings of `specs/**/spec.md`. |
| `--change`, design | Only when `design.md` has a `## Slices` heading: `design.md: section ## <name> is missing` for each of `Seam map`, `Interface sheet`, `Libraries`, `Docs`, `Slices`; `design.md:<n>: section ## <name> comes after ## Slices`; `design.md:<n>: section ## <name> is out of order: it comes after ## <name>`; `design.md:<n>: seam name "<name>" is no row of the seam map` for each name on a `Seam:` line (split at `;`) of a slice block (a `###` heading under `## Slices`, outside a code fence). A row of the seam map is a table row of the `## Seam map` section; its first cell is the part name. |
| `--change`, decisions | `decisions.md: missing or unreadable`; `decisions.md: the print cannot be made: <cause>`; `decisions.md: differs from the decisions print; print it again`. |

A record whose `type_v` is newer than its type file is no finding: the check reads the lines of the log with `scan`, which does not compare versions.

| Exit | Cause |
| --- | --- |
| 0 | No finding. |
| 1 | One or more findings. |
| 2 | An unknown option, an option with no value, an unexpected argument, no `--run`, no run folder, no change folder. |

### 5.2 context-print

Prints views of the log. Writes nothing to the log. Each print checks its standard output for a home path before it writes; a print that finds one writes nothing and exits 1 with `the print would hold a home path: nothing is written` on standard error.

Arguments are fixed in order and count: `--run <folder>` comes first, then the optional flag. `name` takes `--title`, `--new` and `--root` in any order. `cards` and `batch` take `--chat` anywhere.

#### resume

```
context-print resume --run <run folder>
```

Prints these lines, each only when it has content:

| Line | Meaning |
| --- | --- |
| `The run holds no record.` | The log has no record. Nothing else is printed. |
| `Idea: <text>` or `The run holds no idea.` | The `text` of the newest `want` with `idea` true. |
| `Autonomy: <value> (<source>)` | As the `autonomy` print gives it, with the current folder as repo. |
| `Last event: <kind>[, step <step>][: <note>]` | The newest event whose kind is not `thread`, `autonomy` or `rename`. |
| `Stage: <name>[ (<slice>)]` | The record of the last id of the list `stages`, with its slice when it holds one. A run with no `stage` record prints no such line. |
| `Threads:` and `- <thread id> <name>` | Each `event` of kind `thread`. |
| `Open questions:` and `- <first line of ask> (<ref>)` | Each open question. `<ref>` is the `ref` of the newest status `sent` on it (`sent` when it has no ref), else `not sent`. |
| `Proposals that wait:` and `- <type>: <summary>` | Each proposal that no `confirm` names, of any phase, in log order. |
| `Leads:` and `- <debt>: <text> (<file>)` | Each lead note of the run, in log order; `- <text> (<file>)` for a lead with no `debt`; `(<file> at <read_at>)` in place of `(<file>)` for a lead that holds a `read_at`. No line when the run holds no lead. |
| `Decisions:` and `- <first line of ask>: <pick>, because <reason>[ [second look]]` | Each decision that no later decision replaced. |
| `The Inbox was not read.` | No `inbox-cursor.json` in the run folder. Otherwise: |
| `Inbox brought:` and one line each | The records with source kind `inbox` that stand after the newest `event` in the log: `- answer to <first line of ask>: <given>` (`(unknown question)` when the log holds no record of the question it names; `<given>` is `choice`, else `other`, else `text`), or `- <type> <kind, else state, else type>[: <detail>]` (`<detail>` is `reaction`, else `text`, else `note`, else `why`); `- nothing after the last event` when there is none. |
| `Inbox seq: <n>` | The `seq` of `inbox-cursor.json`, else `unknown`. |

#### autonomy

```
context-print autonomy --run <run folder> [--repo <folder>]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--repo` | the current folder | The repo folder whose `i2c.yaml` counts. Must exist (exit 2). |

Prints one line, `<value> (<source>)`, from the first that gives a value of `step`, `run` or `chief`:

1. The newest `event` of kind `autonomy` of the run: source `run`.
2. `global.autonomy` of the `i2c.yaml` in the folder above the primary checkout of the repo, counted only when that file holds a `workspace` block: source `workspace`. The primary checkout of a worktree is found through its `.git` file and `commondir`.
3. `global.autonomy` of the `i2c.yaml` of the repo, with any blocks: source `repo`.
4. `step (default)`.

#### decisions

```
context-print decisions --run <run folder> [--out <file>]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--out` | standard output | A file to write. The folder of the file must exist (exit 2). With it the print writes the file and prints nothing. |

The print is Markdown: the title `# Decisions` and a line that says the context tool printed it; `## Least confident` (a `### <ask>` block with the decided label and `**Doubt:**` for each decision of the agent that holds a doubt, and for each question settled by an answer of the agent that holds a `doubt` (the doubt shows here and never as a `**Note:**`), or `The agent made no decision of its own.`); `## Changed in the build` (only when an item that replaces another was made in phase `build` or `verify`: for each, `- **Before:**` with the newest answer of the replaced record, or the `pick` of a replaced `decision`, printed only when that record has one, then `- **Now:**` and `- **Decided by:**`); then one section for each level `Product design`, `Architecture design`, `Program design`, `Slices and tests` (scopes `product`, `architecture`, `program-design`, `slices`; the scope `flow` has no section), each a table `Decision | Decided | By` and, for each item, a block: `### <ask>`, the decided label, `**Why:**`, `**Kept:**` (the `why` of a status `kept`, only when it has one) and `**Not chosen:**` with a line `- <label>[: <con>]` for each option that was not picked. A `---` line stands between two blocks of a level. A level with none prints `This level holds no decision.` Product design ends with `### Critical behaviours`, a table `Behaviour | Criterion | Why | Marked by` or `No behaviour of this change is marked as critical.`

An item is a `question` with an answer or a `decision`, with a `scope` of a level, that no later record replaced. A question shows its newest answer. A settled card stands with its picks in Decided and in the quoted line (`; ` between two, `None of these`, or the words of `other`), a `**Note:**` line with the note of the answer or `The owner gave no note.`, a `**Why:**` line only when the answer holds a why, and `**Not picked:**` with each box not picked, no con. Any other item whose answer holds a note has a `**Note:**` line after its `**Why:**` line. A card shows under `Least confident` only when its newest answer is by the agent and holds a doubt (only a converted old run holds one). The decisions of the agent are the items that are a `decision` by `agent` (a delegated answer is no decision of the agent); `Least confident` lists those with a doubt, and also each question whose newest answer is by `agent` and holds a `doubt`; such a doubt counts for the refusal below.

| Exit | Cause |
| --- | --- |
| 0 | Printed or written. |
| 1 | The agent has decisions and none holds a doubt: `no decision of the agent holds a doubt: record a doubt on the decisions that are least sure`. Or the text holds a home path. Nothing is written. |
| 2 | A wrong call, no run folder, no folder for `--out`. |

#### name

```
context-print name --title <title> [--new] [--root <checkout>]
```

Checks a title as the name of a run and prints its kebab form. It reads no log. The title is trimmed; it may hold at most 3 words (split on white space) and 24 characters. The kebab form is the title folded to ASCII, in lower case, each run of other characters one dash, no dash at either end. With `--new` the print also refuses a form that is taken: a local or remote branch of the checkout, an active change folder `openspec/changes/<form>` (a folder under `openspec/changes/archive/` does not count), or a run folder `<form>` of the project, written from `<home>/`. `--root` is the checkout, by default the current folder. The start script of the chief of staff checks the name of a worker with this print, without `--new`.

| Exit | Cause |
| --- | --- |
| 0 | The kebab form is printed. |
| 1 | More than 3 words, more than 24 characters, a title that gives no name (no letter or digit), or with `--new` a taken name. One line on standard error names the limit or the place; nothing goes to standard output. |
| 2 | A wrong call, or with `--new` no checkout folder. |

#### block

```
context-print block --run <run folder> [--after-pr <number>]
```

Prints the note box of the pull request of the run, two lines: `> [!NOTE]`, then `> **Thread:** <name>` from the newest `thread` event that holds a name, else `> **Run:** <name of the run folder>`. The newest `part` event adds ` · **Part:** <number> of <total>`, and for a number above 1 also `, after #<number>` from `--after-pr`. A part of 1 takes no `after`, with or without `--after-pr`.

| Exit | Cause |
| --- | --- |
| 0 | Printed. |
| 1 | A part above 1 with no `--after-pr`, or a home path in the box. Nothing is printed. |
| 2 | A wrong call, or no run folder. |

#### cards

```
context-print cards --run <run folder> [--chat]
```

| Flag | Meaning |
| --- | --- |
| `--run` | The run folder. Required. |
| `--chat` | Prints the chat form: the ask, the background, and the choices lettered `a.`, `b.`, ... with `Pros:` and `Cons:`, then `Recommended:` and `Why:`. Prints no key. A card has its own chat form (below). |

Without `--chat`, prints the round of the open questions that have no status `sent`, in the order of the body: first each explained question (its `tests` hold a `yes`), as the section of the question above its block (the heading `### <first line of the question>`, then, for each test that is `yes` in the order `new`, `shape`, `weight`, `fork`: `**What this is about.**` and the `topic`, the `shows` block, `**What a wrong pick costs.**` and the `cost`, `**What each choice leads to.**` and one line for each choice with its `leads`); then the quick questions (no `yes`), after the heading `### Quick questions` when a section stands above them (a round of quick questions alone has no heading). Each question has one Inbox question block (`:::question` to `:::`, a blank line between two blocks): the ask on one line, the background, a `- [ ] <label>` line for each choice with `Pros:` and `Cons:`, `Recommended:` and `Why:` (only with choices and a recommended label), then `Stakes:`, `Stopped:`, `Holds up:`. A line whose field is empty is left out. After the blocks it writes `idempotency_key: <16 hex characters>` on standard error: the first 16 characters of the SHA-256 of the question ids, joined by newlines. A question of `kind` text has no choice lines. With no waiting question, nothing is printed and the exit is 0.

A card (a question of the kind `multi`) is printed as a `:::question-multi` block: the ask, the background, a `- [ ] <label>` line for each box (`- [ ] <label> — <detail>` with a detail), `- [ ] None of these`, a blank line, `Recommended: <labels>` (`A`, `A and B`, `A, B and C`; `None of these` for a card that recommends no box), `Why:`, `Stakes:`, `Stopped:`, `Holds up:` and `:::`. It holds no `Pros:` or `Cons:` line. The `--chat` form puts the same sections and the same heading above its blocks. The chat form of a card letters the boxes `a.`, `b.`, ..., puts the detail on the line under its box, puts `None of these` last with no letter, then `Recommended:` and `Why:`, and ends with the line `Answer with the letters of the boxes to tick, or with none.` The key covers cards and questions alike.

Exit: 0 done; 1 the text holds a home path; 2 a wrong call or no run folder.

#### batch

```
context-print batch --run <run folder> [--phase <phase>] [--chat]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. Must exist (exit 2). It comes first. |
| `--phase` | the step of the newest `started` event of the run, else `none` | The phase whose proposals are printed: a proposal counts when its envelope `phase` equals it. It follows `--run`. |
| `--chat` | off | The chat form, for `global.plannotator` off. It may stand anywhere. |

The print is the phase-end batch: one card for each proposal of the phase that no `confirm` names, in log order. Other arguments, or `--phase` and `--run` in another order, exit 2 with `batch needs --run <run folder> [--phase <phase>] [--chat]`. A card holds no record id.

**The `May repeat` line.** For each waiting proposal the print searches the records of every run folder of the project (the folders next to the run folder; a record with no `run` field gets the folder name) for an earlier one that may say the same thing. The search is the keyword search of `context-search` (5.8) over the proposal's summary and quote, and calls no model. It counts only a record written before the proposal (by `at`) and never a `proposal`, so a proposal never repeats itself or a proposal that no one has kept. The best record that shares at least two words with the proposal gives the line; the stop words of the print are set aside before any word is stemmed, so `this` is no word and does not count as its stem `thi` (`the`, `a`, `an`, `and`, `or`, `of`, `to`, `in`, `on`, `at`, `for`, `with`, `by`, `is`, `are`, `was`, `be`, `it`, `its`, `this`, `that`, `not`, `no`, `but`, `as`, `from`, `they`, `them`, `you`, `your`, `we`, `our`, `i`). The line is `May repeat: <what it says> (run <run>)`. What it says is the first of its summary, text, quote or marked fields that has words, spacing made single, cut to 100 characters with `...` at the end when longer. A match is a suggestion for the owner: no confirm reads it and nothing depends on it.

Inbox form (no `--chat`): one question block for each proposal, a blank line between two blocks:

```
:::question
Keep this as a <type>: <summary>?

<the quote of the proposal, spacing made single>

May repeat: <what an earlier record says> (run <run>)

- [ ] keep as it is
- [ ] keep, and make it a rule
- [ ] keep, and make it a check
- [ ] keep, and make it a decision record
- [ ] keep, and make it a glossary term
- [ ] drop
:::
```

The `May repeat` line is there only when the search finds an earlier record (see below); a card with none has no line and no blank line for it.

Chat form: the same first line, the quote, the `May repeat` line when there is one, and the six choices lettered `a.` to `f.` in the order above, a blank line between two cards, no key.

The card of a proposal of type `unsure` holds one more plain line, after the `May repeat` line when there is one and before the choices: ``The type is not set: your own words set the type, such as `a decision`.`` None of the six choices names a type, so only the owner's own words set it. The first line stays `Keep this as a unsure: <summary>?`. The first line, the six choices and the `output` each gives stand in one place, `skills/context/context_core/__init__.py` (`batch_first_line`, `BATCH_PICKS`, `BATCH_CHOICES`, `BATCH_UNSURE_LINE`); `context-print batch` prints the card from it and `context-inbox read` matches the answer by it. The `May repeat` line is no part of the match, since the match reads the first line only.

The first line is the key that `context-inbox read` matches an answered card by (see 5.3). The six choices give, in this order, a `confirm` with `keep` true and `output` `none`, `rule`, `check`, `decision-record`, `glossary-term`, and a `confirm` with `keep` false.

Inbox form, standard error: one line `idempotency_key: <16 hex characters>`, the first 16 characters of the SHA-256 of the ids of the printed proposals, joined by newlines. Pass it to the send: the same waiting proposals give the same key and so one message; a new proposal, or a `confirm` that settles one, changes it. With no proposal waiting nothing is printed, no key either, and the exit is 0. With the key `direct` only a candidate of type `unsure` stays a proposal, so only those get a card.

| Exit | Cause |
| --- | --- |
| 0 | Printed, or nothing waits. |
| 1 | The text holds a home path (the quote, or the earlier record that the `May repeat` line names, may hold one): nothing is written. |
| 2 | A wrong call, or no run folder. |

### 5.3 context-inbox

```
context-inbox read --run <run folder> [--data-dir <folder>] [--budget <seconds>]
```

Reads the Plannotator Inbox of the threads that the run linked, into the log. It reads Plannotator's files and never writes them.

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. Missing: exit 2. |
| `--data-dir` | `PLANNOTATOR_DATA_DIR`, else `<home>/.plannotator` | The Plannotator data folder. An explicit one that does not exist exits 2. |
| `--budget` | no limit | A number of seconds, decimals allowed. It is checked before each line and before each scan: once it is spent no further line is read and no further message is handed to the extractor. Records written are whole; the cursor covers the lines consumed. The read exits as any read does (the exit table below). The reader reads every file whole, so a malformed line past the stop counts too. |

How it works:

1. A thread is linked by an `event` of kind `thread` in the run's log. With none, the command writes nothing and prints `cursor <seq>`.
2. With no data folder, one `status` `off` with part `inbox` (source `tool:context-record`) is written once for the run and printed as `<id> status off`, then `cursor <seq>` is printed; exit 0. A `PLANNOTATOR_DATA_DIR` or default folder that does not exist counts as no data folder; only an explicit `--data-dir` that does not exist is a wrong call. No cursor file is written.
3. It finds the Plannotator projects whose `project.json` names the root of the primary checkout of the current folder (the folder `core.worktree` of the shared git folder names, else the folder that holds the shared `.git` folder, else the top of the checkout, else the current folder). It reads their `messages.jsonl`, `questions.jsonl` and `annotations.jsonl` in one `seq` order, from the line after the cursor. The Plannotator files it reads, under the data folder:
   - `inbox/projects/<project>/project.json`: JSON lines; the project counts when the `record.root` of a line, resolved, is the root.
   - `inbox/projects/<project>/messages.jsonl`, `questions.jsonl`, `annotations.jsonl`: one JSON object on each line; the reader reads its `v`, `seq`, `kind`, `id` and `record`.
   - `inbox/seq.json`: its `seq` is the floor.
   - `inbox/inbox.json`: its `version` goes to the cursor.
4. Each new line of a linked thread is copied raw to `inbox/<thread id>.jsonl` (a question line goes to the thread of its message). Lines already in the file are not copied again. The copy is made before a format break stops the read, so the break line and the lines before it are copied.
5. It writes the records of the table below, each once.
6. It hands each new message (subject and body) to `context-artifacts scan --no-stamp` with the source `inbox:<message id>` and the author `owner` for a person, `agent` otherwise. A message with no subject and no body is not handed over. Messages not handed over because the budget was spent are kept as `unscanned` in the cursor. The next read hands them over first, from the newest line of each in the run folder's `inbox/` files, then the new messages of its own read; it reads the files of `inbox/` only when a message is kept. A kept message whose line is gone from `inbox/` writes one `status` `fault` (part `inbox`, `ref` the message id, `why` saying the line is gone, source `inbox:<message id>`) and leaves the kept list; a kept line with no text is dropped with no record. A scan that exits other than 0 writes one `status` `fault` (part `inbox`, `ref` the message id, `why` naming the exit, source `inbox:<message id>`), once for each message. Neither fault changes the exit of the read. The record lines that a scan printed are printed, also when the scan failed.
7. It writes `inbox-cursor.json` and prints.

A read starts from the first line again when a file is smaller than at the last read or `seq.json` is below the cursor. Each record has a key of its type, kind or state, Plannotator record and target, checked against the sources of the log, so nothing is written twice.

| Plannotator line | Record written | By |
| --- | --- | --- |
| A message whose reaction was settled and delivered | `interaction` `reaction`, `of` the message id, `reaction` the label; source `inbox:<message id>#<seq>` | `owner` |
| A card (question line) whose first line matches an open question, answered or not | `status` `sent` on the question, `ref` the card id `<message id>/<key>`; source `inbox:<message id>/<key>#<seq>` | `tool` |
| That card, with its answer sent (`sent_reply_id` set, not skipped, a pick or own words given) | `answer`: `choice` (picks joined) or `other`, `note` and `quote` from the owner's note (both left out with no note; never `why`); on a card (a question of the kind `multi`) `picks` in place of `choice`: the ticked labels in the order of the boxes, or `None of these` alone; source `inbox:<message id>/<key>#<seq>` | `owner` |
| A card of boxes whose ticks are no clear set (a ticked label that is no box, or `None of these` beside a box), answer sent | `status` `fault`, part `inbox`, `card`, `why` the cause, `about` the card; no answer, and the card stays open; exit 1 | `tool` |
| A card answered after its question was settled | `interaction` `late-answer`, `of` the card, `pick` (the picks of a card with `; ` between two), `text` the owner's note; names the newest question of that first line. When its pick differs from the settled answer (the picks of a card as a set), or the question has no answer, also a `status` `fault` (part `inbox`, `card`, `why`) that names the question and the settled answer | `owner`, `tool` |
| A card answered whose first line is the batch card of a proposal of the run (`Keep this as a <type>: <summary>?`, as `context-print batch` prints it) | `confirm` by `owner`, `about` the newest proposal of that first line, only while it still waits (a later card of the same proposal in the same or a later read writes nothing). A pick gives `keep` true and `output`: `keep as it is` gives `none`, `keep, and make it a rule` `rule`, `... a check` `check`, `... a decision record` `decision-record`, `... a glossary term` `glossary-term`; `drop` gives `keep` false and no `output`. The note is the `why`. Own words (a card answered with words and no pick) give `keep` true, the words as `why`, and `type` when the words hold exactly one of the whole words `want`, `like`, `correction`, `decision`, `claim`, in any case. A card with no sent answer writes nothing and no `status` `sent`. A batch card is never a fault, and a card of an open question with the same first line is matched as that question | `owner` |
| A card answered with no matching question, open or settled | `status` `fault`, part `inbox`, `card` | `tool` |
| A sent, not removed annotation | `interaction` `comment` (on message text, `words` the selected words) or `annotation` (on a file of a guided review or of an attachment; `of` the file and lines or `<attachment id>:<path>`), `text` the note; source `inbox:<annotation id>#<seq>`. Not written when the newest line of the annotation in the read is removed | `owner` |
| A reply of a person with a review or attachment verdict | `interaction` `verdict`, `of` the target, `verdict`; source `inbox:<message id>#<seq>` | `owner` |
| An attachment of a message of a person or an agent (a message of another author gives none) | `artifact` `attachment`: `author` (`owner` or `agent`), `location` and `normalized` the path (home written `<home>/`), `name`, `subkind`, `size`, `media_type`, `sha256`; no content; source `inbox:<message id>/<attachment id>#<seq>` | `tool` |
| A malformed line (ends in a newline, not a JSON object with a whole-number `seq`), in any project file read | `status` `fault`, part `inbox`, `why` naming the file and the line's SHA-256; source `inbox:<file>/<sha256>` | `tool` |

A card is matched to the open question of its first line first (`first_line_key`), else to the batch card of a waiting proposal, else to the newest question of that line. A card answered earlier in the same read settles its question for the later cards of that read. A card that matches an open question writes its `status` `sent` whether or not its answer was sent: a saved pick and a skipped card write that status and no `answer`. A draft, a removed comment, a saved pick or skipped card that matches no open question, and a reaction that was undone or never settled write nothing. A last line with no line break is read once it is whole and is skipped before with no fault.

A format break is a line whose `v` is not 1, whose `kind` is not the kind of its file, or that lacks a field the reader relies on (`id`, `record.thread_id` for a message or annotation; `id`, `record.message_id`, `record.key`, `record.prompt` for a question). A field the reader does not know is ignored.

Output on standard output, one line each: `<id> <type> <kind or state>` (an `answer` and a `confirm` have neither: `<id> answer`, `<id> confirm`); from the extractor `<id> artifact <kind> <normalized>`; then `cursor <seq>`. On standard error: the text of each fault of the exit 1 row (a malformed line, an unmatched card, a late answer that differs or finds no answer), or the format break as `format break in <file>: seq <n>, kind <kind>, field <field>`. The fault of a failed scan and the fault of a kept message whose line is gone go to standard output only, as their record lines.

| Exit | Cause |
| --- | --- |
| 0 | Done, including no linked thread, no data folder, a failed scan and a kept message whose line is gone. |
| 1 | A format break (no record written, nothing on standard output, cursor left, the lines up to it still copied raw); a malformed line; an answered card that matches no question, and no waiting proposal; a late answer that differs from the settled answer or finds none. The records before the fault stay and the cursor moves past it. Also the core refused a record: its causes go to standard error, the records before it stay, nothing goes to standard output and the cursor file is not written, so the next read reads the same lines again (the keys of the log keep each record of the table above to one). |
| 2 | No run folder; an explicit `--data-dir` that does not exist; a parser error. |

### 5.4 context-artifacts

Finds the artifacts that a text names and writes one `artifact` record for each location and source. A record holds no text of the message. The command writes nothing twice: a mention already in the log for the same source, kind and normal form is skipped.

#### scan

```
context-artifacts scan --run <run folder> --source <kind>:<ref> --author owner|agent|tool
                       [--repo <folder>] [--no-stamp]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--source` | none, required | The source of each record. Checked before the text is read. |
| `--author` | none, required | `owner`, `agent` or `tool`: the `author` of each record. |
| `--repo` | the checkout of the current folder | The checkout in which paths are resolved. Must be inside a git checkout. |
| `--no-stamp` | off | Runs no `gh`: a pull request or issue with a repo gets `state` `pending`. |

Input: the text on standard input. Output: one line `<id> artifact <kind> <normalized>` for each record written. A text with no mention prints nothing. A mention inside a fenced code block gets `in_fence` true, unless the same normal form is named outside a fence.

| Exit | Cause |
| --- | --- |
| 0 | Done. |
| 1 | The core refused a record. |
| 2 | No run folder, a bad `--source`, no git checkout at `--repo`, a parser error (a missing flag, an `--author` outside the three values). |

#### stamp

```
context-artifacts stamp --run <run folder> [--budget <seconds>]
```

For each place (`normalized`) of `pr_or_issue` with a repo whose newest record, of any source, holds `state` `pending`, asks `gh` for the state (one or two calls, as State of a `pr_or_issue` below says) and appends a record of that place that names the pending record in `about` and holds the state or `unknown` (the source and the other fields of the pending record are kept). Prints `<id> artifact pr_or_issue <normalized>` for each. With no pending place, writes and prints nothing. Exit 0 done, 1 the core refused, 2 no run folder or a parser error.

`--budget` is a number of seconds, decimals allowed, counted from the start of the stamp; with none, the stamp has no limit. Before each `gh` call the stamp checks the time left: it starts no call at or past the budget, and it cuts the limit of each call to the time left (never above the 5 seconds of a call), so no call runs past the budget. A place whose call the budget cut, or that it did not reach, stays `pending` and gets no record; the next stamp asks for it again. A call that reaches its own 5 second limit still gives `unknown`.

#### transcript

```
context-artifacts transcript --run <run folder> [--session <id>] [--since <time>] [--repo <folder>]
```

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--session` | `CLAUDE_CODE_SESSION_ID` | The session whose transcript is read. |
| `--since` | the time of the run's newest `event` of kind `started`, else no limit | Lines before this time are skipped. Accepts ISO 8601, with `Z` or an offset; no zone means UTC. |
| `--repo` | the checkout of the current folder | As in `scan`. |

The transcript is `<session id>.jsonl` in a project folder under `<CLAUDE_CONFIG_DIR, else the home folder's .claude>/projects/`, with the files of its sub-agents in `<session id>/subagents/agent-<id>.jsonl`. The project folder of the checkout (its path with each character that is not an ASCII letter or digit written as `-`) is tried first, then the others in name order; the first that holds the file counts. A session id that holds a `/` or starts with `.` has no transcript. Each line is scanned with `no-stamp` off, so a pull request is stamped at once. The source of a line is `transcript:<session id>#<line number>`, or `transcript:<session id>/<sub-agent id>#<line number>`; the line number counts every line of the file from 1. A line that is not a JSON object is skipped. A line whose `timestamp` is before `--since` is skipped; a line with no `timestamp`, or one that is no time, is read.

| Line | Author | Read |
| --- | --- | --- |
| A user line of the session's file | `owner` | Its text (a string, or its text blocks). |
| An assistant line | `agent` | Its text (a string, or its text blocks). Thinking and tool-call input are not read. |
| A user line of a sub-agent's file | `agent` | Its text, a string or its text blocks; the agent that started the sub-agent wrote it. |
| A tool result | `tool` | Only the kinds commit, `pr_or_issue` and `claude_artifact`. |
| A `pr-link` line | `session` | One `pr_or_issue` record from `prRepository` and `prNumber`, with `repo` set (`location` is `prUrl`, else the normal form). Written only when `prRepository` is an `owner/repo` slug and `prNumber` a whole number of 1 or more. |

A harness line writes nothing: a user line marked `isMeta` or `isCompactSummary`, or one whose `origin` holds a `kind` that is not `human`, gives no record, its tool results included; a user text that starts with `<task-notification>` (after spaces) gives none either. A line of any other type gives none.

Exit: 0 done; 1 the core refused a record; 2 no run folder, no git checkout, no transcript for the session (or no session), `--since` that is no time, a parser error.

#### Artifact kinds

Each record has `kind`, `location` (as written), `normalized` and `author`. A mention is one artifact by `(kind, normalized)`. The matchers run in this order, each on the text with the mentions of the ones before masked: pull request and issue links, `owner/repo#N` and `#N` after a word; commit links; the other URLs; hex words; `msg_` ids and UUIDs; paths; bare names. Paths in a text are cut at spaces, quotes, backticks, parentheses, square brackets, commas, semicolons and `=`. An escape of a line break or a tab (`\n`, `\r` or `\t` after one or more backslashes) ends a word, also inside it, and the text after it is read as a word of its own. Then the trailing JSON escapes (backslashes, each alone or before a letter), bold marks, a `:<line>` or `:<line>:<column>` suffix and sentence punctuation are removed.

| Kind | What it finds | `normalized` | Other fields it sets |
| --- | --- | --- | --- |
| `url` | An `http` or `https` link that is no claude.ai artifact link. A GitHub pull request, issue or commit link is masked before and gives no `url` record. | The link without trailing slashes. | `maybe_example` when the link holds `localhost`, `127.0.0.1` or `example.`. |
| `claude_artifact` | A link whose parsed host is `claude.ai` (a port, a user part and any case of the host count) and whose path starts with `/artifact/`. | The link without query, fragment and trailing slash. | none |
| `path` | A word with a slash that ends in a known extension (`md`, `py`, `yaml`, `yml`, `json`, `jsonl`, `txt`, `sh`, `toml`, `html`, `css`, `js`, `ts`) or starts with a top folder of the checkout; an absolute path under `/home`, `/var`, `/tmp`, `/etc`, `/usr`, `/opt`; a path that starts with a tilde and a slash; or `<home>/...`. The extension is read with any `#` anchor still on the word, so `notes/plan.md#part` counts only when `notes` is a top folder. | A `S<n>/` prefix, a `./` start and a `#` anchor (the `#` and what follows it) are removed; then, when the path with its symbolic links followed is inside the checkout, the path relative to the checkout; under the home folder, `<home>/...`; else the absolute path as written, cleaned. A path that is the root of the checkout writes nothing. `location` keeps the word as written. | `exists`, `is_dir`, and `mtime` (not for an absent path), taken at the scan. |
| `path` (bare name) | A name with a known extension and no folder, only when `git ls-files` lists a file of that name. | The path of the one file; with several, the name. | One file: the stamps of that file. Several: `ambiguous` true and `candidates` (sorted paths). |
| `pr_or_issue` | `owner/repo#N`; a GitHub `pull` or `issues` link (`https://github.com/...`); `#N` after `PR`, `pull request`, `pull` or `issue`, in any case, with or without spaces before the `#` (`PR#5`, `pr #5`). Not `owner/repo#N` whose repo part ends in a known extension or whose owner part is a top folder of the checkout. A bare `#N` writes nothing. | `owner/repo#N`; `#N` for a `#N` after a word when no GitHub remote. | `repo` (the `owner/repo`, or the `origin` remote's for a `#N` after a word, with `repo_assumed` true); `maybe_example` for `owner/repo#123`; `state` when it has a repo. `location` of a `#N` after a word is the words as written, spacing made single. |
| `kind: commit` | A GitHub commit link (`https://github.com/<owner>/<repo>/commit/<hash>`, a hash of 7 to 40 lower-case hex characters), or a hex word of 7 to 40 lower-case characters that `git cat-file` finds as a commit. | A link: `owner/repo@<hash as written>`, so a short hash stays short. A hex word: `owner/repo@<full hash>`, the slug of the `origin` remote; the full hash with no GitHub remote. | `repo` (always for a link; for a hex word when the remote is on GitHub), `exists` true for a hex word. |
| `other` | A `msg_` id (`msg_` and 26 letters or digits) and a lower-case UUID. | `inbox:<id>` (`subkind` `inbox_message_ref`) or `session:<id>` (`subkind` `session_id`). | `subkind`. |

The false-hit rules for `path`: a word with a placeholder sign (`<`, `>`, `*`, `{`, `}`, `$`, `|`, `...`) or `//` (the `<home>/` start itself excepted); only digits between slashes; `and/or`; a last stem that ends in `_` or `-`; an absolute path that is not under an allowed root or has one part; a `<home>/` or tilde start with nothing after it. A record on an `in_fence` mention is marked as said above.

State of a `pr_or_issue` with a repo: `gh pr view <N> --repo <owner/repo> --json state`, then `gh issue view` with the same arguments when that exits non-zero. The command is the one `CONTEXT_GH` names (default `gh`), split like a shell would split it and run with no shell, standard input closed, and a limit of 5 seconds per call. `open`, `closed` and `merged` are read from the answer in lower case; any other answer, a failure of both calls, a missing command, a `CONTEXT_GH` that does not split, or a timeout gives `unknown`. A call past the limit ends the asking: no `issue view` follows it. A `pr_or_issue` with no repo has no state.

### 5.5 context-propose

Asks a model for the records that no one wrote down, and writes each as a `proposal` that waits for the owner. The model sorts and does not decide: the owner's `confirm` decides what counts. The command is off in agy, where no hook and no model command run.

```
context-propose message --run <run folder> --source <kind>:<ref>
context-propose transcript --run <run folder> [--session <id>] [--since <time>]
                           [--passes <n>] [--rules <file>]
```

Both subcommands call the model command of `CONTEXT_MODEL` through `context_core.model` (section 4): the prompt and the text go on standard input, with no shell, so shell characters in a message reach the model as text. What a candidate becomes is set by the key `global.capture.proposals`, read from the current folder (5.7).

#### message

`--run` and `--source` are both required, in this order, and no other argument is allowed. The owner's text comes on standard input. `--source` is the source of each record written; a source that is not `<kind>:<ref>` with a known kind (`context_core.source_problem`) exits 2 with the cause on standard error, before the log is read or written and before the model is called.

The steps:

1. A missing run folder, a bad `--source` or a text with no characters but spaces exits 2.
2. With the key `off`, it prints `off` and exits 0 with no model call and no write.
3. It gives the model the prompt, which lists the open questions of the run (each ask, spacing made single; `(no open question)` when none), and the text.
4. With no model command (`CONTEXT_MODEL` unset or empty and no `claude` on the PATH, or `CONTEXT_MODEL` of only spaces) it writes one `status` `off` with part `proposer` and source `tool:context-record` per run, never a second, prints `off` and exits 0.
5. It reads the reply and writes one record for each candidate.

The reply form is one JSON object; the command reads the text from the first `{` to the last `}`:

```json
{"candidates": [{"type": "want|like|correction|decision|claim|unsure", "summary": "one sentence",
                 "quote": "the owner's own words", "tags": ["a few nouns"], "general": true,
                 "answers_open_question": false}]}
```

| Candidate | What the command does |
| --- | --- |
| Not an object | Dropped. |
| `answers_open_question` true | Dropped: the agent records the answer to an open question with its why. |
| No `summary`, or only spaces | Dropped. |
| `type` | Kept when it is one of the six; any other value becomes `unsure`. |
| `summary` | Spacing made single. |
| `quote` | Kept when it is a non-empty piece of the text, exactly; else the whole text, stripped. |
| `tags` | Kept when a non-empty list of strings. |
| `general` | Kept when a boolean. |

Output, one line for each record written, on standard output:

| Key | Record written | Line |
| --- | --- | --- |
| `confirm` (default) | `proposal` by `model`, `phase` the newest started step | `<id> proposal <type>` |
| `direct`, a candidate of type `unsure` | `proposal`, as above | `<id> proposal unsure` |
| `direct`, any other type | The record of that type by `model`: a `want`, `like` or `correction` with `text` the summary and `quote`; a `claim` with `claim` the summary, `mark` `open` and `source` the quote; a `decision` with `ask` and `pick` the summary, `choice` a list of one group whose `label` is the summary (the form of `decision.yaml`), `reason` the quote. It counts at once | `<id> <type>` |
| `off` | Nothing | `off` |

| Exit | Cause |
| --- | --- |
| 0 | Done, also when the key is `off` or there is no model command, and when no candidate is kept. |
| 1 | The model command failed (`the model command failed: <cause>` on standard error, the cause its standard error or its exit code), cannot run (`the model command cannot run: <cause>`), or its reply is not the JSON asked for (no `{`, a bad JSON object, or no list `candidates`; the cause on standard error). Nothing is written. A record that the core refuses is a traceback, also exit 1; the records before it stay. |
| 2 | No run folder, no text on standard input, or an argument list that is not the one above. |

#### transcript

The net of the end of a phase: the model reads the stretch of the session and lists the choices that the agent made and that no record holds.

| Flag | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. |
| `--session` | `CLAUDE_CODE_SESSION_ID` | The session whose transcript is read. |
| `--since` | the time of the run's newest `started` event, else the whole file | Lines before it are skipped. The forms of `context-artifacts transcript --since`. |
| `--passes` | 2 | How many times the model reads the stretch. At least 1. |
| `--rules` | none | A file of the rules that dictate choices, one rule for each line (blank lines skipped). The model leaves out a choice that a rule dictates. |

The transcript files are found as `context-artifacts transcript` finds them (section 5.4), the file of the session and the files of its sub-agents. The stretch is the text of the owner (`[owner]`), of the agent and of the agents it started (`[agent]`), in file order, from `--since`; a tool result is not in it.

The steps:

1. Exit 2 for no run folder, `--passes` below 1, a rules file that cannot be read, no transcript for the session (also no session named), a `--since` that is no time, or a source `transcript:<session id>` that `context_core.source_problem` refuses. The check comes before any model call or write.
2. With the key `off`, print `off` and exit 0.
3. For each pass, one model call; a pass is numbered in its prompt (`pass 1 of 2`). The reply form is `{"candidates": [{"ask", "summary", "quote", "tags"}]}`, with `ask` the question that the choice decided and `quote` the agent's own words, copied from the stretch. With no model command: as `message` (the `status` `off`, `off` printed, exit 0, nothing else written). A pass that fails or gives a reply that is not the JSON asked for exits 1 as `message` does, and nothing is written, also when an earlier pass gave candidates.
4. The candidates of all passes are joined. A candidate is dropped when it has no `summary`. Its `quote` is kept as the model wrote it, also when it is no piece of the stretch (spacing changed, or trimmed); with no quote (none, empty, spaces only or not a string), the quote is the summary, never the stretch. Code drops the rest whose ask (the `ask`, else the summary) equals the ask of a `decision` or a `question` of the run, or of a candidate already kept in this call, with case, `*`, `_`, backticks and `~`, spacing and closing `. , ; : ! ?` set aside, as the question check of `context-record` does. So each choice is written once.
   Then, for each candidate left, the lookup: the search of `context-search` (5.8) over the `decision` and `question` records of this run only, with the rerank, asks whether the choice is recorded in other words. The query is the `ask`, the summary and the quote, joined. A candidate that the rerank picks is dropped, and it is not added to the candidates that the equality check of this call compares against. The rerank is the match: no keyword score or threshold counts, so a candidate with no keyword hit makes no model call. A model that is off or fails, or a reply that is not the form the rerank asks for, picks none, so the candidate stays; the lookup writes no fault and changes no exit.
5. Each other candidate is a `proposal` of type `decision` by `model`, with source `transcript:<session id>`, `summary`, `quote`, `tags` and `body` the ask. The output and the key are as for `message`: `<id> proposal decision`, or in `direct` mode a `decision` record whose `ask` is the `body` and whose `choice` is a list of one group, `<id> decision`.

The exits are those of `message`, with exit 2 for the causes in step 1.

### 5.6 context-capture

```
context-capture prompt | propose | stop | compact | end
```

The entry of the plugin hooks, for Claude Code. The hook config calls it with the name of the event, and the hook's JSON comes on standard input. The script is `skills/context/context-capture.py`; the plugin config `.claude-plugin/plugin.json` names `.claude-plugin/hooks.json` in its field `hooks`.

The input fields it reads: `session_id` (the session), `prompt` (a string, for `prompt` and `propose`) and `cwd` (the folder the harness runs in; the current folder when it is missing or no folder). Other fields are ignored.

Always exit 0. A hook that exits 2 blocks the prompt, so every fault is swallowed: input that is no JSON object, a name that is no event, a missing field and an exception write and print nothing. A hook never runs the text of a message: the text goes to a subprocess on standard input, in an argument list that the code fixes, with no shell.

The run of the session. The command finds the primary checkout of the repo that holds `cwd`, takes the run folders in `<home>/.i2c/runs/<the checkout path with each `/` written `-`>/`, and the run is the one whose newest `event` names `session_id` in its `session` field (`context_core.run_of_session`, section 4). With no run, no checkout or no `session_id`, every event writes and prints nothing. The step commands write that `event` with `--session "$CLAUDE_CODE_SESSION_ID"`, so the hooks find the run through it; a session that no event names finds no run.

The events:

| Event | Hook (`.claude-plugin/hooks.json`) | Mode | `timeout` | Budget | What it does |
| --- | --- | --- | --- | --- | --- |
| `prompt` | `UserPromptSubmit` | waits | 5 s | 1 s | Skips a prompt that is empty or starts with `<task-notification>`. Runs `context-inbox read --budget` with the budget left minus 0.3 s. Unless the prompt starts with `Plannotator Inbox:` (an Inbox reply, whose words the reader records), runs `context-artifacts scan --no-stamp` with source `hook:prompt/<session id>`, author `owner` and the prompt on standard input. Runs no `gh`. Prints the line below. |
| `propose` | `UserPromptSubmit` | `async`: the session does not wait | the default | none; the proposer call may run 120 s | Skips the prompts that `prompt` skips, a session with no run, and the key `off`. Runs `context-propose message` with source `hook:propose/<ref>` and the text on standard input, then `context-artifacts stamp --budget`, with the budget of `stop` (8 s) counted from the end of the proposer, minus 0.3 s. Prints nothing. |
| `stop` | `Stop` | waits | 10 s | 8 s | Runs `context-inbox read`, so a reaction or a comment that started no turn is recorded at the end of the next turn, then `context-artifacts stamp --budget` with the budget left minus 0.3 s. Prints nothing. |
| `compact` | `PreCompact` | waits | 10 s | 8 s | Runs `context-inbox read`, so nothing waits unread across a compaction, then prints one line on standard output that names `context-print resume --run <run folder>` with its path, for the session after the compaction. |
| `end` | `SessionEnd` | waits | 2 s | 1.5 s | Runs only `context-inbox read`, the cheapest read. Prints nothing. |

A budget is below its timeout and is counted from the start of the process of the event, so the git calls that find the run spend it too. An event hands what is left of it to each call that takes a budget (`context-inbox read --budget`, and in `stop` `context-artifacts stamp --budget`) and starts no call past it. The stamp cuts the limit of each `gh` call to the time left, so a slow `gh` cannot carry `stop` past its timeout. So the harness never stops an event in the middle of an append: a record is appended whole or not at all, a read cut short goes on at the next event, and a mention that the stamp did not reach stays `pending` for the next stamp. `CONTEXT_BUDGET_FACTOR`, a number above 1, multiplies each budget (a test setting for a busy machine); the timeouts stay.

The line of `prompt`: when the reader or the scan wrote a record, or the reader exited 1 (a format break, a card fault), it prints one JSON object on standard output, `{"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "context-capture: <parts>"}}`. The parts, joined by `; `: `recorded <id> <type>, ...` for the first two words of each record line the reader and the scan printed (the `cursor` line is not one), and each line the reader printed on standard error when it exited 1, spacing made single. With no part, it prints nothing.

The `propose` hook and an Inbox reply. A prompt that starts with `Plannotator Inbox:` is a reply that the Plannotator plugin woke the session with. The hook gives the proposer the owner's words only: the lines after the first line, without a last line that is `[thread ...]`, stripped; with none, it does nothing. The `<ref>` of the source is the message id in `(msg_...)` at the end of the first line, else the session id. Any other prompt has the session id as `<ref>`.

A proposer that fails is written as one `status` with `state` `fault`, `part` `capture`, by `tool`, source `tool:context-capture`, and a `why` that names its exit and the first 300 characters of its standard error, or the 120 s limit, or the error that stopped it to run.

Not covered: a "Send now" reply that lands in a running turn and any reply in a `claude -p` run fire no prompt hook; the turn-end reader still records the answers, and the proposer misses the words. `hooks/compaction.py` stays a separate hook, registered beside these in the same file.

`.claude-plugin/hooks.json` holds, besides the entries above, the compaction hooks of `hooks/compaction.py`: `PreCompact` (`pre`), `PostCompact` (`post`), and `SessionStart` with the matcher `compact` (`start`), each `timeout` 10. Each command is `python3 "${CLAUDE_PLUGIN_ROOT}/skills/context/context-capture.py" <event>` or `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/compaction.py" <step>`. The switch `global.compaction_hooks` turns the compaction hooks off; it does not turn the capture hooks off.

### 5.7 The config key `global.capture.proposals`

```yaml
global:
  capture:
    proposals: confirm   # confirm | direct | off
```

What a proposal does. The default is `confirm`.

| Value | Effect |
| --- | --- |
| `confirm` | A proposal waits for the phase-end batch. |
| `direct` | `context-propose` writes the record of the proposed type itself, by `model`: it counts at once. A candidate of type `unsure` stays a proposal and waits for the batch. |
| `off` | `context-propose` writes nothing and prints `off`; `context-capture propose` does not call it. |

How it is read. `context-propose` reads it from the current folder, and `context-capture propose` from the `cwd` of the hook input, with `capture_proposals(folder)` of `skills/context/context_key.py`. The workspace file comes first: the `i2c.yaml` in the folder above the primary checkout of the repo, counted only when it holds a `workspace` block. Then the `i2c.yaml` of the checkout that holds the folder. A file that does not hold the key, holds another value, or cannot be read passes to the next; the answer with none is `confirm`, also outside a git checkout. An unquoted `off` is read as `off`, though YAML makes it false. The key is read at each call, in the order in which `context-print autonomy` reads `global.autonomy`.

The check script accepts the key: `skills/setup/check_config.py` takes `global.capture` as an optional block with the one key `proposals`, and fails any other key of the block and any value outside `confirm`, `direct` and `off` (write `off` in quotes). The key came with config version 8: the step of `skills/setup/migrate_config.py` to version 8 changes only the line of the version, a file of an older version still works, and `skills/setup/CONFIG.md` and `examples/i2c.yaml` name the key.

### 5.8 context-search

```
context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank] [<text>]
```

Finds the earlier records that may say the same thing as a text, in this run or in the other runs of the project. A hit is a suggestion for the owner or the agent to weigh; nothing is enforced on a match, and the search misses repeats whose statements share no words. It reads the log and writes nothing.

| Option | Default | Meaning |
| --- | --- | --- |
| `--run` | none, required | The run folder. Must exist (exit 2). |
| `--all` | off | Every folder next to the run folder, in place of the run alone. A folder with no log adds no record. |
| `--type` | every type | Keep the records of this type name. Repeat for more. A name that is no type matches none. |
| `--limit` | 5 | The most hits printed. A whole number of at least 1 (exit 2 otherwise). |
| `--rerank` | off | One model call picks the matches among the top 20 keyword hits. |
| `<text>` | standard input | The text to match. Words that stand in the argument list are joined by single spaces. With none, the text is read from standard input. |

**The ranking.** The records of the corpus that have a string `id`, a known type and at least one word to read are ranked with BM25 (`k1` 1.5, `b` 0.75) against the words of the text. Only a record that shares at least one word with the text has a hit. The best score comes first; of equal scores, the record written first (the `at` of the record, then the name of its run folder, then its place in its log; with `--all`, `context_core.project_records` gives that order).

- The words of a text are its runs of the letters `a` to `z` and the digits, in lower case; any other character, an accented letter included, ends a word.
- The stem is light: the first of the endings `ing`, `ed`, `es` and `s` that the word has comes off when at least three letters stay. So `drafting`, `drafted` and `drafts` all give `draft`.
- A record is read through its `quote`, its `summary`, its `tags` (each item) and each field that its type file marks `search: true` (see section 3). A field that no type file marks, and the other fields of the body, are not read. The built types mark these:

| Type | Marked fields |
| --- | --- |
| `correction` | `text` |
| `decision` | `ask`, `reason` |
| `like` | `text` |
| `lead` | `text`, `why_left` |
| `question` | `ask`, `background` |
| `want` | `text` |

- `quote`, `summary` and `tags` are read for every type that has them, so a word of the quote that the summary dropped still finds the record.

**The hit line.** One line for each hit, best first:

```
<id> <run> <type> <score> <what it says>
```

`<run>` is the `run` of the record, `<score>` has two decimals, and `<what it says>` is the first of the `summary`, the `text`, the `quote` and the marked fields that holds a string with a word in it, spacing made single. With no hit nothing is printed.

**The rerank.** With `--rerank`, the top 20 keyword hits go to the model command (`CONTEXT_MODEL`, section 6) in one call. The prompt asks which of the records may say the same thing as the text, and the standard input holds the prompt, a blank line, `Text:` and the text, a blank line, `Records:` and one line `<id> <what it says>` for each of the 20. The reply form is one JSON object, `{"picks": [<id>, ...]}`, with `{"picks": []}` for none. The first `{` of the reply starts the object, so text before it is allowed. Ids of the list that are not among the 20 are ignored.

- The print is then only the picks, in the order of the keyword hits, at most the smaller of `--limit` and 5, each line ending with ` [may repeat]`. The score is the keyword score.
- No pick prints nothing. No keyword hit makes no model call and prints nothing.
- A model that is off (no `CONTEXT_MODEL` and no `claude` on the PATH, or a command that is not found), a model command that fails or cannot run, or a reply that is not that form (no `{`, bad JSON, no list `picks`) gives the keyword hits, up to `--limit`, and one line on standard error, `rerank is off: no model answered, the keyword hits are shown`. The exit stays 0.

For the net of `context-propose transcript`, the lookup that decides whether a choice is recorded is this rerank over the `decision` and `question` records of the run (5.5, step 4).

| Exit | Cause |
| --- | --- |
| 0 | Done, with or without hits, also when the rerank fell back. |
| 2 | A wrong call: no subcommand `find`, an unknown option, an option with no value, a `--limit` that is not a whole number of at least 1, no `--run`, no run folder, or no text (none in the arguments and none on standard input, or only spaces). |

### 5.9 context-output

```
context-output draft --run <run folder>
```

Turns the owner's answers into drafts.

#### draft

Writes one file into `<run folder>/captures/` for each `confirm` that has `keep` true and an `output` of `rule`, `check`, `decision-record` or `glossary-term`, and that names a `proposal`. The folder is made when a file is written. It prints the path of each file on one line, in log order, and exits 0. The arguments are exactly `--run <run folder>`.

| Confirm | Result |
| --- | --- |
| `keep` true, `output` one of the four | A draft. |
| `output` `none` | No draft. |
| `keep` false (dropped) | No draft. |
| A status `drafted` already names it | No draft: a second run writes nothing, prints nothing and exits 0. |
| It names no proposal | No draft. |
| No confirm in the log | No draft; nothing is printed. |

The file holds, in this order:

```
Target: <target>

# <summary of the proposal>

Output: <output>

> <the quote of the proposal, one `> ` before each line>
```

The first line is the `Target:` line, as the `idea-to-code:domain-modeling` skill writes a capture, so the write stage of the Idea phase can move it into the repo. `<target>` is:

| Output | Target |
| --- | --- |
| `rule`, `check` | The repo guide, `AGENTS.md`, else `CLAUDE.md`: the first of the two that stands in the repo root, and `AGENTS.md` when neither does. |
| `glossary-term` | The file named by `repo.glossary` in the `i2c.yaml` of the repo root, else `GLOSSARY.md`. |
| `decision-record` | The words `ADR folder`. |

The repo root is the first folder, from the current one up, that holds `.git`; with none, the current folder.

The file is named after the summary: lower case, each run of characters that are not `a` to `z` or a digit written `-`, the dashes at both ends cut, `draft` when nothing is left, then `.md`. A name that exists in `captures/` gets a number: `<name>-2.md`, `<name>-3.md`, and so on. Each file is made new, so a draft never overwrites another. After each file the command appends a `status` `drafted` by `tool`, with the source `tool:context-output`, on the confirm, with the path in `ref` (the core writes a home folder as `<home>/`).

All drafts are checked before the first is written. A draft that would hold a home path (in its summary or quote) gives `the draft of proposal <id> would hold a home path: nothing is written` on standard error and exit 1, with no file and no status written. The core's refusal of a status also exits 1, with its cause on standard error.

| Exit | Cause |
| --- | --- |
| 0 | A draft printed, or nothing to draft. |
| 1 | A draft would hold a home path, or the core refused a status. |
| 2 | A wrong call (no subcommand `draft`, an unknown option, an option with no value, a missing `--run`), or no run folder. |

### 5.10 context-convert

```
context-convert --run <run folder> [--ledger <old ledger>] [--dry-run]
```

Turns the old ledger and the old run file of a run at work into the log of the context system, once. The old ledger is the YAML file of questions of the old tool; the old run file is the YAML file of the events and the autonomy of a run, in the run folder.

| Flag | Meaning |
| --- | --- |
| `--run <run folder>` | Required. The run folder: it holds the old run file, and the old ledger unless `--ledger` names it. The log is written here. |
| `--ledger <file>` | The old ledger when it does not stand in the run folder, as for a run whose write stage moved it into the change folder. Default: the old ledger in the run folder. |
| `--dry-run` | Builds and checks every record as a conversion would, prints the counts and writes no file. |

Reads. The old ledger: the idea and `idea_history`, the entries (kinds `question`, `multi` and `choice`), the claims and the `critical` marks; and the old run file of the run folder: its events and its `thread`, `autonomy` and `part` blocks. It changes none of these files, and reads no Inbox save under `inbox/` and no archived ledger.

Writes. `<run folder>/log.jsonl`, through `context_core.append`. Every record is built before any is written, so a run that is refused leaves no log. Each record holds the old time as `at` and the old id in `source` (`tool:<file name of the old ledger>#<id>`, `tool:<file name of the old run file>#event-<n>`, `#thread`, `#autonomy`, `#part`; an item with no id is named `idea`, `idea-history-<n>`, `claim-<n>` or `critical-<n>`). It prints one line for each record type, `<type>: <count>`, in type order.

| Old form | Record |
| --- | --- |
| `idea` | A `want` with `idea` true, at the oldest time of the run; each older wording of `idea_history` a later `want`. |
| Entry of the kind `question` | A `question` (`thoughts` go to `background`; `predicted_outcome`, `observed` and `leads_to` are dropped). A settled or replaced entry also gets an `answer` that names it: by `owner`; by `agent` with `delegated` true for a delegated answer; by `rule` with `rule` for a rule; by `agent` with no mark for an answer of the agent, whose old `doubt` is the `doubt` of the answer, never its `note`. |
| Entry of the kind `multi` | A `question` of the kind `multi`: options to boxes, `details` to the `detail` of a box, `recommended` and `predicted_answer` to `recommended_picks` and `predicted_picks`, an empty list to `None of these`. A settled or replaced card also gets an `answer` by `owner` (or by `agent` with `delegated`) whose `picks` are the labels of its letters in the order of the boxes. |
| Entry of the kind `choice` | A `decision`, by `agent` or by `rule`, with a `con` for each option not picked. The fields that a decision has no field for follow its reason as paragraphs, after the old reason and the why of the answer: each pro as `Pro of <label>: <text>`, the con of the pick as `Con of the pick: <text>`, the recommended and the predicted option by their labels, the other words the entry held (`background`, `stakes`, `stopped`, `holds_up`, `thoughts`), and the Inbox question it was asked in as `Asked in the Inbox: <message>/<key>.` |
| `asked_in` | A `status` `sent` with `ref` `<message id>/<key>`; a send in the chat has no ref. |
| `replaces`, `opened_by` | The same fields of the new record, as the new ids. |
| Status `dropped` | A `status` `dropped`. |
| `kept` | A `status` `kept` for each keep, with its why, on the `decision` or the `question` of the entry. |
| `second_look` | No record: the replay finds the second look from the links. |
| Claim | A `claim` with its mark, source and `read_at`, at the oldest time of the run. |
| `critical` mark | A `critical`; a dropped one also a `status` `dropped` by who dropped it. |
| Event of the old run file | An `event` with its kind, step, note and session. The steps `explore` and `propose` become `idea`. |
| `thread` of the old run file | An `event` of the kind `thread` with `name` and the old id as `thread`. |
| `autonomy` of the old run file | An `event` of the kind `autonomy` with its value. |
| `part` of the old run file | An `event` of the kind `part` with `number`, `of` and `after`, at the oldest time of the run. |

Refusals. Each exits 1, prints each cause on a line of its own to standard error as `context-convert: <cause>`, and leaves no log (a half-written conversion is cleaned up):

- The run folder already holds a `log.jsonl`: a run is converted once.
- The old ledger or the old run file does not parse, or is no mapping.
- An old record maps to no type: an entry of another kind or status, an answer by an author with no record, a card that holds a pro or a con, a card answered by a rule, a letter that names no option, a choice with no answer, a choice by a rule with no file of the rule, an `opened_by` or `replaces` that names no earlier entry, an old time not in the form `YYYY-MM-DDTHH:MM:SSZ`.
- A key of the old files that no record type holds (a block of the old run file of a made-up name, a field of an entry that the map does not know) is refused by its name, never dropped in silence.
- An old event names a step it cannot map: standard error lists the steps found.
- The core refused a record.

Exit codes. 0 done. 1 a refusal above. 2 a wrong call (an unknown option, a missing `--run`), no run folder, or no ledger (the message names the file).

### 5.11 context-send

```
context-send ask --run <run folder> [--file <JSON file> | --file -] [--intro-file <text file>] [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...
context-send stage <stage name> --run <run folder> [--slice S<n>] [--file <text file>] [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]...
context-send say --run <run folder> --file <text file> [--print] [--reply-to <message id>] [--attach <file>]... [--pull <ref>]... [--done <message id>/<key>]... [--supersedes <message id>/<key>]...
context-send slice S<n> --run <run folder> [--print]
```

Builds, sends and records a message of a run. The words are `ask`, `stage`, `say` and `slice`; any other word, in any case, exits 2 with nothing written and nothing sent.

`ask` writes one `question` record for each item of the file, as `context-record add question` does. Each item holds `tests`, an object with the keys `new`, `shape`, `weight` and `fork`, each `yes` or `no`, and the part of a question for each yes: `topic` for `new`, `shows_file` (the path of a file of one fenced block) for `shape`, `cost` for `weight`, and `leads` on each choice for `fork`. An item whose `shows_file` names no file exits 2 before it writes or sends; a file with no block or two exits 1 naming the item. A round with an item that the checks of a question refuse, an item with no `tests` among them, exits 1 before it writes or sends anything, and names the item and the test on standard error as `item <n>: ...`. A question with at least one yes goes out as a section above its block, with one part of a question for each yes in the order `new`, `shape`, `weight`, `fork`: `### <first line of the question>`, `**What this is about.** <topic>`, the fenced block of `shows`, `**What a wrong pick costs.** <cost>`, `**What each choice leads to.**` with a line `- **<label>:** <leads>` for each choice, then the block. The sections come first in the order of the log, then, when a section stands, the heading `### Quick questions` with the blocks of the questions that hold four answers of `no` or no answer; a round of quick questions alone has no heading. `context-print cards` gives the same body, but for the line `Replaces: <message id>/<key>` (the card of the question replaced) that the send adds to the block of a question that replaces another and that the cards print never writes (and with `--chat` the same heading and parts of a question above the lettered text). Each `status` `sent` names the card of its question by the order of the blocks in the body. The file is a JSON list of objects with the fields of a `question` record (`ask`, `background`, `kind`, `choice`, `recommended`, `why`, and the rest). `--file -` reads standard input. It then sends every open question of the run that has no `status` `sent` as one message to the thread that the newest `event` of the kind `thread` names, one block each, in the form of `context-print cards`, with the idempotency key that `context-print cards` gives for the same questions. For each question sent it writes one `status` `sent` by `tool`, with the source `tool:context-send` and `<message id>/<key>` in `ref`; `context-inbox read` writes no second one for that card. With no `--file` it writes no question and sends what waits; with nothing waiting it prints nothing. `--reply-to`, `--attach` and `--pull` are passed on to Plannotator, each as often as it is given.

The items are checked as `context-record add question` checks them, every one before a write: when one fails, the command writes no question, sends nothing and names the item (`item <n>`) and the field on standard error. An item of the kind `multi` or `text` goes out as its own block, as `context-print cards` gives it. `--intro-file` puts the text of a file in the body before the first block, also with no `--file`.

The command sends nothing, writes no `status` `sent` and exits 0 in three cases, and writes the questions of the call in each. With `global.plannotator` off (read as the other commands read `i2c.yaml`: the workspace file first, then the repo file of the working folder; unset counts as on) it prints the round in the lettered chat form of `context-print cards --chat`, and a run with no thread is no refusal. With no `CLAUDE_CODE_SESSION_ID` in the environment, or with `--print`, it prints the body of the Inbox message on standard output and `idempotency_key: <key>` on standard error, the key that `context-print cards` gives for the same questions. A round whose blocks, or whose chat form, hold a path under the home folder is refused in every case; the words of `--intro-file` before the blocks are not checked. When Plannotator refuses the send or cannot run, the command writes its code and message on standard error, prints the round in the chat form on standard output, writes no `status` and exits 1; `ask` with no `--file` then sends the same round under the same key. When Plannotator answers `replayed` true, a question that holds a `status` `sent` already (written by `context-inbox read` while the send was under way) gets no second one, and the exit code is 0.

`slice` sends the summary of a finished slice of a build. It takes the name of the slice (`S` and a whole number from 1) and `--run`, and no file: it reads `slices/S<n>.md` in the change folder of the run, `openspec/changes/<name of the run folder>/` in the checkout of the working folder, and the slices of the change from `design.md` and `tasks.md`. The checks run in this order, also with `--print`, and each refusal sends nothing: a name that is no slice of the change exits 1 and names the slices of the change on standard error; a slice with an open box in its section of `tasks.md` exits 1 and says that it is not finished; a missing summary file exits 1 and names `slices/S<n>.md`; a summary that breaks a limit exits 1 and writes one line on standard error for each cause, with its limit and its count, in this order: more than 250 words of prose (a word is a run of characters that holds a letter or a digit, and prose is every line outside a fenced block), more than one diagram (a block fenced as `mermaid`), more than one snippet (any other fenced block), a snippet of more than 15 lines between its fences, and no line that starts with `Departures:` (a line that begins with the word, with no space before it; the line that asks for it names `Departures:`). Several causes give several lines, and the check runs also with `--print`, which then prints no message. A name that has not the form `S<n>` exits 2 and names the form. The message holds, in this order, a first line in bold that names the slice and says that nothing is asked, the slice diagram, the text of the summary file and the progress line `S<n> of <total> done · <done>/<all> tasks`, where `<total>` is the number of slices of the change and `<done>/<all>` count the ticked and all boxes of the whole of `tasks.md`. The slice diagram is one Mermaid flowchart from left to right with one box `S<n>: <title>` for each slice of the `## Slices` section of `design.md`, in order, in the form and the colours of the diagram of the stages: a slice with every box of its section ticked is marked as done, the slice of the message is marked as current in place of done, and the others carry no mark. A change whose design holds no `## Slices` section, or no design, takes each section `## <n>.` of `tasks.md` as a slice, and its message holds no diagram. It goes to the thread of the run with an idempotency key made from the name of the run, the slice and the text of the summary, so a second run with the same summary posts no second message, and a changed summary posts a new one. It names in `supersedes` the card of each question that was dropped or answered outside the Inbox, and after a taken send writes the `status` `withdrawn` of each such card (see below). It prints one line, `slice <message id>`. With `global.plannotator` off, with `--print`, or in a shell that names no session, it prints the body of the message on standard output, calls no program and exits 0. A run with no thread and the switch on exits 1; a send that Plannotator refuses exits 1 with the refusal on standard error and no line on standard output. It writes no record but the `status` `withdrawn` of a card that it named.

`stage` writes one `stage` record with the name, in the phase of the newest `started` event, by `agent`, with the source `tool:context-send` and the session of `CLAUDE_CODE_SESSION_ID` when the shell names one. A name that the phase does not hold, matched exactly, exits 2 with the stages of the phase on standard error and writes nothing; a run with no `started` event exits 1. At the stages with an opener (Product design, Architecture design, Program design and Slices and tests of the Idea phase, Intake of the build, Mechanical checks of verify, and Final review of Ship; the map `OPENERS` of the command) it sends one opener to the thread: a Mermaid diagram of the stages of the phase in order, the stages before the named one marked as done and the named one as current (the opener of a build draws the slice diagram in place of the stages, one box for each slice of the `## Slices` section of `design.md` with the finished slices marked as done and no slice as current; a change whose design holds no such section keeps the six stages with Intake as current), then, at Architecture design, Program design and Slices and tests, what the level before settled, then the text of `--file` when given. That part holds the heading `### Settled at <level before>` and one line `- <first line of the question>: <pick or answer, cut at 160 characters> (you)` for each decision and each answered question of the scope of that level (`product`, `architecture`, `program-design`) since the newest `stage` record `Intake` of the Idea phase (the start of the log with none), in the order of the log, with `(the agent)` for a decision or an answer by `agent` (a delegated answer included) and `(you)` only for an answer by `owner`; the picks of a card are joined with `; `, an answer in the owner's own words (`--other`) shows that text, a record that a later record replaced has no line, and a question counts when its answer is written since that `Intake`, its line standing at the place of the answer. With no line it holds the sentence `Nothing new was settled at <level before>.` in place of the heading. Past twelve lines it holds `<n> decisions were settled at <level before>; the list is attached.` (`decisions` also for a mix) and the message carries the file `openers/<stage name in kebab form>.md` under the run folder with the heading and every line. One fixed sentence on what the level settles follows the list. Where no message goes out (the switch off, `--print`, no session in the shell, a run with no thread, or a send that Plannotator refuses) the list is whole, whatever its length, in place of the count sentence, and the command leaves no file under `openers/` and prints no path; the file is written just before the send and removed again when the send fails. With `global.plannotator` off, at Architecture design, Program design and Slices and tests, standard output holds the line of the stage names, then the list, the fixed sentence and the text of `--file`; at the other stages with an opener it holds the line of the stage names alone. With `--print`, or with no session in the shell, standard output holds the body of the message: the diagram first, then at those three stages the list and the fixed sentence, then the text of `--file`, and no line of the stage names. Mechanical checks sends an opener at each pass of verify. An opener stops nothing. At any other stage, with `global.plannotator` on, a session in the shell, a thread of the run and no `--print`, the command replaces the checklist of the thread after it writes the record: it runs `inbox call --session <session> steps -` with one JSON object on standard input that holds `thread_id` and `steps`, the list that a message of the same moment would carry, and no `body`. A refused or failed update writes one line on standard error, and the call still exits 0 with its line `stage <record id>`. A stage with an opener makes no such call, because its message carries the list. In the opener the diagram marks the stages done and the current stage with a dark text colour (`color:#000`) on the fill of the mark. It prints `stage <message id> <record id>`, or `stage <record id>` where nothing was sent. With `global.plannotator` off it prints one line of the stage names with the current one in square brackets, then (at Architecture design, Program design and Slices and tests) the list or the sentence, the fixed sentence and the text of `--file`, then `stage <record id>`; with `--print` or with no session in the shell it prints the body of the message, then `stage <record id>`. A refusal of the send of an opener prints nothing on standard output: its cause is on standard error and the exit code is 1.

`--slice S<n>` of `stage` writes the slice into the `stage` record, so that the log says which slice a stage of the build works on. The form is the letter `S` and a whole number from 1; another form exits 2, names the form `S<n>` and writes nothing.

Every message that the command sends carries the list `steps`, the checklist of the thread, built at the send from the log and from the change folder `openspec/changes/<name of the run folder>/` of the checkout of the working folder. Each step is an object with `step`, `status` (`todo`, `doing` or `done`) and, on a folded step of done slices, `note`. A phase is `doing` from its newest `started` event and `done` from the `ended` event after it. Before the first `stage` record of the build the steps are `Idea`, `Build`, `Verify` and `Ship`. From it, one step `Build: S<n>` for each slice (the headings `### S<n>:` under `## Slices` of `design.md`) takes the place of `Build`: `done` when every box of its section `## <n>.` of `tasks.md` is ticked, else `doing` when the newest `stage` record names it, else `todo`. A slice that the newest `stage` record names and `design.md` does not hold makes no step `doing`. With no change folder, or a file of it that cannot be read, the steps are those of the phases alone, and the exit code is not changed. A run cut into parts (its log holds a `part` event) has one step `Part <n>: <name of the change>`, `done`, for each part that ended, before the steps above, and one step `Part <n>`, `todo`, for each part to come, after them. A part ended with an `ended` event of the step `ship` after the first `part` event. The part in work is one more than the count of the parts that ended, and the parts to come run from the next number to the `of` of the newest `part` event. Only the events and the `stage` records after the newest such `ended` event count for the phases and the slices of the part in work, so the `stage` records of an earlier build add no slice. The name of an ended part is the name that the log gave it at its end (its newest `rename` event, else the `after` of the next `part` event), never the name of the run folder now; with no name the step is `Part <n>`. A run with no `part` event keeps its list, and an `ended` event of `ship` in such a run starts no part. A parked part and parts started out of order are not handled. A list past twelve steps (the limit of Plannotator) is folded in this order, each fold only while the list still passes twelve: first the parts that ended into one step `Parts <first> to <last>`, `done`; then the parts to come into one step of that form, `todo` (one part alone never folds, a fold of one saves no step); then `Verify` and `Ship` into `Verify and ship`; each run of two or more done slices in a row, wherever it stands, into one step `Build: S<first> to S<last>`, `done`, with the progress line `S<n> of <total> done · <done>/<all> tasks` in the note of the last such step (`<n>` the highest done slice, `<done>` and `<all>` the ticked and all boxes of the sections of the slices); the open slices furthest ahead into one last step of that form, `todo`. The slice in work and the open slice right after it keep a step of their own, and a list that still passes twelve after the five folds is sent as it is. A message that the command prints carries no checklist. When Plannotator refuses a message that carries the list with the code `validation_error`, or with the code `invalid_arguments` and a message that holds `steps:` (its failure line is `<code>: <message>` on standard error; the list of any kind, its size included), the command sends the message again with no list. When Plannotator takes that send, one line on standard error says that the checklist was refused and the message counts as sent (exit 0, and a `status` `sent` for each question of a round). When Plannotator refuses that send too, the send has failed: the error of the second call is on standard error, with no line on a refused checklist, and the exit code is 1; only a message that carries `supersedes` goes on, when that second refusal is `invalid_supersedes` (see below). A refusal with another code, or with `invalid_arguments` and a message that does not hold `steps:`, is not sent again.

The cards that the command withdraws. A card of the thread is a card that the log holds in the `ref` of a `status` `sent` (the form `<message id>/<key>`) and that was sent while the newest `thread` event of the run was the one linked: a card sent while an older thread was linked is no card of the thread, and neither the withdrawal nor a `Replaces:` line reaches it. Every message that the command sends (`ask`, `stage` with an opener, `say`, `slice`) names in its list `supersedes` the card of each question that holds such a card and no `status` `withdrawn`, and that was dropped (a `status` `dropped`) or whose newest `answer` came from outside the Inbox (a source that does not start with `inbox:`, such as `chat:<session>`); an answer that `context-inbox read` wrote from the card withdraws nothing. The ids that the caller gave with `--supersedes` come first, in the order given, and the same id found by the command stands once. After a send that Plannotator took, the command writes one `status` `withdrawn` by `tool` for each such question, with the card in `ref`, so that no later message names the card again. A message that is printed, a send that failed, and the update of the checklist (`stage` with no opener) name nothing and write nothing. When Plannotator refuses the list with the code `invalid_supersedes` (the person ticked a card that the message withdraws and did not send it), the command sends the message again with no `supersedes`, after the fallback of the list and with the rest unchanged, and never replaces the ticked card; one line on standard error names the refs not withdrawn (the error of the last call, with no such line, when that send is refused too); when that send is taken the exit code is 0 and each question that the command named itself gets a `status` `withdrawn` whose `ref` is `refused: <card>`, so that no later send names the card. When the list held only ids of the caller, no `status` is written. When the send again is refused too, the exit code is 1 and no `status` is written. When the list fallback fired first, the send with no `supersedes` is the third call: the call with the list, the call with no list, the call with no `supersedes`. A question of `ask` whose `replaces` names a question that holds a card and no `status` `withdrawn` goes out with the line `Replaces: <message id>/<key>` (the card of the replaced question) as the last line of its block, before the closing `:::`; the message does not name that card in `supersedes`, because Plannotator marks it as replaced, and after the send the command writes one `status` `withdrawn` for the replaced question with the card in `ref`. A `replaces` that names a question with no card, or one that holds a `status` `withdrawn`, gets no `Replaces:` line and no second status. A question that replaces an open question may keep its first line.

`say` sends the text of the file, byte for byte, as the body of one message to the thread of the newest `thread` event, or to `--reply-to`, with each `--attach` and each `--pull`. `--done <message id>/<key>` and `--supersedes <message id>/<key>`, each as often as needed, reach Plannotator as the lists `done` and `supersedes` of the message, in the order given, with the cards that the command withdraws after them (see above); with no option and no card to withdraw the message holds neither key. It writes no record but the `status` `withdrawn` of a card that it named, and sets no idempotency key, and it prints one line: `say` and the message id. With `global.plannotator` off (a run with no thread is no refusal), with `--print`, or with no `CLAUDE_CODE_SESSION_ID`, it prints the text on standard output, calls no program and exits 0. A run with no thread and the switch on exits 1; so does a send that Plannotator refused or that could not run, with its words on standard error and nothing on standard output. A missing file exits 2 and names the file.
Options. `--run <run folder>` is required by every word and names the run. `--file` is the JSON list of `ask` (`-` reads standard input), the text of an opener for `stage`, and the text of the message for `say`, where it is required. `--intro-file` (`ask` only) puts a text before the first block. `--slice S<n>` (`stage` only) names the slice of the stage. `--print` prints the message and sends nothing. `--reply-to <message id>` answers a message in place of the thread of the run. `--attach <file>` and `--pull <ref>` add a file or a pull request to the message, each as often as it is given. `--done <message id>/<key>` and `--supersedes <message id>/<key>` (`say` only) close an item of an earlier message and withdraw a question, each as often as it is given.

The message goes to the program that `CONTEXT_PLANNOTATOR` names (6), else `plannotator`, run as a list of arguments with no shell: `inbox call --session <session> send_message -`, where `<session>` is the value of `CLAUDE_CODE_SESSION_ID` (the command calls Plannotator only when the shell names one), with the message as one JSON object on standard input (`body`, `reply_to`, `idempotency_key` (not for `say`), and when given `attachments` and `pulls`). The text of a question never stands on a command line.

For each message sent it prints one line: `ask`, the message id, the id of each question written and the id of each `sent` status written. A `status` `withdrawn` that the send writes prints no id. Exit 0: sent, a message that went out with no checklist after a refused list, printed (the switch off, `--print` or no session in the shell), a stage whose update of the checklist was refused or failed, or nothing waited. Exit 1: an item that the checks of a question refuse, a run with no thread, a round whose answer names no card for a question (the others are recorded; standard error says how many were sent and not recorded), a run with no `started` event (`stage`; standard error names the phase and the `started` event), a round that holds a home path (`ask` only), a refused `stage` record, a `slice` that its checks refuse (a name that is no slice of the change, a slice with an open task box or with none, a missing summary file, a summary that breaks a limit), or a send that Plannotator refused or that could not run (the questions stay written and not sent). Exit 2: an unknown word or option, no run folder, a missing or unreadable file, a file that is no JSON list of objects, a name that is no stage of the phase, or a `--slice` or the name of `slice` that is not `S<n>`.

## 6. Environment variables

| Name | Read by | Meaning |
| --- | --- | --- |
| `CONTEXT_NOW` | core (`append`) | A fixed time in clock form, used as `at` and for the id. A bad form raises `Refused`. Empty counts as unset. |
| `CONTEXT_MODEL` | core (`model`), so `context-propose` and the rerank of `context-search` | The model command, split like a shell would, no shell run. `context-propose` calls it once for a message, once for each pass of the net and once for the lookup of each candidate of the net that has a keyword hit; `context-search find --rerank` calls it once; a test names a stub. Unset or empty: `DEFAULT_MODEL`, which needs `claude` on the PATH. A value of only spaces raises `ModelOff`, which `context-propose` answers with the `off` status and exit 0 and the rerank answers with its fallback line. `context-capture` passes its environment on to the proposer. |
| `CLAUDE_CODE_SESSION_ID` | `context-record` (default source `chat:<id>`), `context-artifacts transcript` and `context-propose transcript` (default `--session`) | The id of the current session. Empty counts as unset. |
| `PLANNOTATOR_DATA_DIR` | `context-inbox` | Default of `--data-dir`. Empty counts as unset. A folder that does not exist counts as no data folder (the `off` status), not as a wrong call. |
| `CONTEXT_BUDGET_FACTOR` | `context-capture` | A test setting that widens the budgets of the events: a number above 1 multiplies each budget, the budget of `stop` after the proposer included. Unset, empty, not a number or not above 1 leaves the real budgets. The hook config sets none. |
| `CONTEXT_GH` | `context-artifacts` | The `gh` command for the state of a pull request or issue, split like a shell would. Default `gh`; empty counts as unset. |
| `CONTEXT_PLANNOTATOR` | `context-send` | The program that takes the place of `plannotator`, split like a shell would. Default `plannotator`; empty counts as unset. |
| `CLAUDE_CONFIG_DIR` | `context-artifacts transcript` | The Claude Code folder. Default (also when empty): the `.claude` folder of the home folder. |
| `GIT_*` | not read | Every variable that starts with `GIT_` is removed from the environment of the git calls of `context-artifacts`. |

The home folder is the one `os.path.expanduser` gives (from `HOME`). The core, the prints and the extractor use it for the home-path rewrite and for `<home>`, and `context-capture` for the folder `<home>/.i2c/runs/`.

## 7. Files of the run folder

The run folder is the folder that `--run` names; no command checks its path. The flow keeps it at `<home>/.i2c/runs/<project>/<run>/`, and the core reads the folders next to it as the other runs of the project (for `about`). The context system writes these files in it:

| File | Written by | Form |
| --- | --- | --- |
| `log.jsonl` | the core | One record (a JSON object, UTF-8, `ensure_ascii` off) on each line, newline-ended, append only, created with mode 644 less the umask. |
| `log.lock` | the core | Empty, created by the first append. An exclusive `flock` on it guards each append. |
| `inbox-cursor.json` | `context-inbox` | A JSON object with two-space indent, written whole at the end of each read that has a linked thread and a data folder and stops at no format break and no refusal: first to `inbox-cursor.json.tmp`, then renamed over the file. `seq` (the newest `seq` consumed), `seq_floor` (the `seq` of Plannotator's `seq.json`, or null), `sizes` (`<project folder name>/<file name>` to the byte size of each Plannotator file read), `version` (the Plannotator version from `inbox.json`, or null), `unscanned` (message ids not yet handed to the extractor). `context-print resume` reads `seq`, and tells by the file whether the Inbox was read. |
| `inbox/<thread id>.jsonl` | `context-inbox` | The raw Plannotator lines of one linked thread, one per line, in `seq` order, append only, each line once. `context-inbox` reads it back when a read kept messages for the extractor: it takes each kept message from its newest line here. |
| `captures/<name>.md` | `context-output draft` | The draft of a confirmed output, made new and never overwritten (5.9). The folder is made by the first draft. |

The prints write to standard output, and `context-print decisions --out <file>` writes the file you name (the change's `decisions.md`). `context-search` writes nothing.

# Context system reference

The context system keeps the questions, answers, decisions, claims and artifacts of a run as one append-only log, `log.jsonl`, in the run folder. A record is one JSON object on one line. A record never changes: a later record that names it in `about` changes what it counts for.

This file is the reference of what is built: the core library, the type files and four commands. Agents that write or read the log, and agents that add a type, read it. Why the system exists and how it is cut into changes: [the design](../../docs/design/context-system.md).

How the parts fit:

- The core library `skills/context/context_core/__init__.py` is the only code that writes `log.jsonl`. It checks each record, then appends it under a lock.
- The type files in `skills/context/context_core/types/` say what a record of each type may hold. The core reads them at each call, so a new type is a new file.
- The commands call the core. `context-record` writes records by hand and checks the log. `context-print` prints views of the log and writes none. `context-inbox` copies the Plannotator Inbox into the log. `context-artifacts` finds artifacts in text and transcripts.
- A command is run as `python3 skills/context/<command>.py <subcommand> ...`.

Contents:

1. The record
2. Record types
3. The type-file format
4. The core library
5. Commands
6. Environment variables
7. Files of the run folder
8. Not built yet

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
| `type_v` | integer | yes | any | `version` of the type file at the time of the write. |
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
| `tool` | A record from a command | `context-record`, the core's default source. `context-record` writes it when `CLAUDE_CODE_SESSION_ID` is unset, and `context-inbox` writes it on its `off` status. No command picks another name by itself: `context-record add --source tool:<name>` and `context-artifacts scan --source tool:<name>` take any name, and `stamp` copies the source of the pending record. |

The ref names the place, never the text.

### The `by` values

| Value | Meaning |
| --- | --- |
| `owner` | The owner said it. `context-record` refuses a record by `owner` of a type with a `quote` field and no `quote`. The core does not check it, and `context-inbox` writes an `answer` by `owner` with no `quote` when the card has no note. |
| `agent` | An agent session wrote it. The default of `context-record add`. |
| `model` | A model call wrote it (reserved for the proposer of a later change). |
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
- A record with a `replaces` field replaces the earlier record of its type (`replace_field` of the type file).
- A record that names an earlier record of the same type starts or extends a chain; a `chain` replay rule keeps the newest value of the chain.
- A `question` or `decision` with `opened_by` names the record that opened it.

A field that a type file marks `names: about` is added to `about` by the core when it is not there yet.

### Replay

`replay(records)` reads the lines in order and returns a `State`. Nothing is stored beside the log. The rules come from the type files:

| Part of the state | Filled by |
| --- | --- |
| `states` | The newest state word each `status` (with no `part`) set on a record, when the named record's type lists it. |
| `waiting` | Records whose type file has `waits_for` and that no record of that type names. No built type sets `waits_for`. |
| `named` | For each id, the records that name it, by type, in log order. |
| `replaced_by` | For each id, the newest record of the same type whose `replace_field` names it. |
| each `list` or `map` of a `replay` rule | The rule of its kind. See the type-file format. |

The lists and maps the built types add: `open_questions`, `needs_why` (question), `second_looks` (decision), `critical` (critical), `artifact_states` (artifact) and `marks` (claim).

Reading the log (`read`, `scan`) skips each line that is not UTF-8 or not a JSON object, and reports it with its line number. A blank line is skipped with no report. A torn last line (no newline) is read like any other line: a whole JSON object is kept as a record, and anything else is skipped and reported. The next append starts on a new line. With `read`, a line whose `type_v` is newer than the type file is kept whole in the records and reported; `scan` does not compare versions.

## 2. Record types

Twelve types are built, in name order. Field names are `snake_case` in the body and `--kebab-case` as options of `context-record add` (the `snake_case` form works there too). A field marked "list" takes its option once for each item. A boolean field is a flag with no value; it may also take a word `true` or `false` after it (`--keep true`). In the tables, "required" is the type file's `required` unless the meaning column says otherwise. An empty string, an empty list, a null and a missing key all count as absent.

Every type has `version: 1`.

### answer

The owner's, an agent's or a rule's answer to a question. Written by `context-record answer` and by `context-inbox`.

About: exactly a `question` (`about: [question]`). States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `choice` | string | no | a label of the question (`context-record` checks it) | The picked label. `context-inbox` joins several picks with a comma and a space, and does not check them. |
| `other` | string | no | any | The answerer's own words, when no label fits. |
| `why` | string | no | any | The reason. Needed when the owner picks a label other than the recommended one (see question). |
| `quote` | string | no | any | The owner's words as said. Required by `context-record` when `by` is `owner`. `context-inbox` leaves it out when the card has no note. |
| `rule` | string | no | any | Name of the rule, with `by` `rule`. |
| `delegated` | boolean | no | true or false | True when an agent answered for the owner under the autonomy rule. |

Exactly one of `choice` and `other` is set by `context-record answer`; the type file does not require either.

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
| `criterion` | string | yes | `money`, `lost-data`, `security`, `public-contract` | Why it is critical. |
| `why` | string | yes | any | The reason. |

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
| `replaces` | string | no | a record id | The decision it replaces. Added to `about`. |
| `evidence` | list of strings | no | any | Paths of evidence folders. |
| `rule` | string | no | any | Name of the rule, with `by` `rule`. |

Replay: `replace_field: replaces`. The `second_look` rule fills `second_looks`: a decision whose `opened_by` record was replaced, and whose newest replacement was settled by an `answer`, waits for a second look when that answer's label (`choice`, else `other`) differs from the label of the newest answer of the replaced record, or when the replaced record has no answer. It waits until a status `kept` names it or a later decision replaces it.

### event

A step of the run, or a link of the run to a thread.

About: no record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `kind` | string | yes | `started`, `ended`, `stopped`, `autonomy`, `rename`, `thread` | What happened. |
| `step` | string | no | `idea`, `build`, `verify`, `ship` | The step, for `started` and `ended`. |
| `note` | string | when `kind` is `stopped` | any | What the run waits for. |
| `session` | string | no | any | The session id that wrote the event. |
| `value` | string | no | `step`, `run`, `chief` | The autonomy, for `autonomy`. |
| `name` | string | no | any | The new name (`rename`) or the thread's name (`thread`). |
| `thread` | string | no | any | The Plannotator thread id, for `thread`. |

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

### like

Taste about how the work is done.

About: no record. States a status may set: none.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `text` | string | yes | any | The taste. |
| `quote` | string | no | any | The words as said. Required by `context-record` when `by` is `owner`. |
| `applies_to` | list of strings | no | any | Paths, parts, roles or phases it reaches. |

### question

A question put to the owner, in the chat or the Inbox.

About: any record. States a status may set: `sent`, `dropped`.

| Field | Type | Required | Allowed values | Meaning |
| --- | --- | --- | --- | --- |
| `ask` | string | yes | any | The question. Its first line is the key that matches a card. |
| `background` | string | yes | any | What the owner needs to know to answer. |
| `choice` | group | unless `kind` is `text` | list of groups; sub-fields below | The options. |
| `choice.label` | string | yes | any | The label of an option. |
| `choice.pro` | string | no | any | What speaks for it. |
| `choice.con` | string | no | any | What speaks against it. |
| `recommended` | string | no | a `label` of `choice` | The label the asker recommends. |
| `why` | string | no | any | The reason for the recommendation. |
| `kind` | string | no | `single`, `multi`, `text` | The form of the answer. |
| `stakes` | string | no | any | What is at stake. |
| `stopped` | string | no | any | What has stopped. |
| `holds_up` | string | no | any | What this holds up. |
| `scope` | string | no | `product`, `architecture`, `program-design`, `flow`, `slices` | The level of the question. |
| `opened_by` | string | no | a record id | The record that opened it. Added to `about`. |
| `replaces` | string | no | a record id | The question it replaces. Added to `about`. |
| `evidence` | list of strings | no | any | Paths of evidence folders. |
| `predicted` | string | no | any | The label the agent expects. |

Replay:

- `replace_field: replaces`.
- `open` rule, list `open_questions`: a question is open until an `answer` names it, a status `dropped` names it, or a later question replaces it.
- `lacks` rule, list `needs_why`: a question needs a why when the newest `answer` that names it is by `owner`, has a `choice` that differs from the question's `recommended`, and has no `why`.

`context-record add question` refuses a question whose first line (see `first_line_key`) equals that of an open question of the run.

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
- With no `part`, the status must name at least one record, and each named record's type must list the state (a status `sent` on a question, `dropped` on a question or critical, `kept` on a decision).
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
| `version` | integer | Written as `type_v`. A version only adds an optional field or a value; any other change is a new type. Required. |
| `about` | list | The types a record's `about` may name: type names, or `[any]`. `[]` allows no record. A missing key means `[any]`. |
| `about_required` | boolean | When true, a record of this type must name at least one record in `about`. Only `confirm` sets it. |
| `fields` | map | Field name to field spec. Required. See below. |
| `states` | list | The state words a `status` may set on a record of this type. |
| `state_field` | string | Marks the type as the one that sets states (`status`): the body field that holds the state word. |
| `part_field` | string | With `state_field`: the body field that, when set, makes the record a note on a part. |
| `part_states` | list | With `part_field`: the state words allowed on a note on a part. |
| `replace_field` | string | The body field that names the record of the same type that this record replaces. Fills `replaced_by`. |
| `waits_for` | string | A record of this type waits (in `State.waiting`) until a record of the named type names it. |
| `replay` | list | Replay rules. See below. |
| `run` | map | Marks the type as the one that holds the events of a run: `phase` (`when`: body values to match, `field`: the body field that gives the step) and `session` (the body field that holds the session id). |

### Field specs

| Key | Meaning |
| --- | --- |
| `type` | `string` (the default), `boolean`, `integer`, `list` (a list of strings) or `group` (a list of objects whose values are strings). An integer is a whole number and not a boolean. |
| `required` | True: a record without the field is refused. |
| `required_when` | Map of body field to value: the field is required when any named field has its value. |
| `required_unless` | Map of body field to value: the field is required unless every named field has its value (a missing field counts as another value). |
| `allowed` | List of allowed values of a string field. Compared as strings. |
| `label_of` | Name of a group field: the value must be one of its labels. Checked only when the group itself passes its checks. |
| `names` | The value `about`: the value of the field is a record id and is added to `about`. |
| `fields` | For a group: the sub-fields (name to spec, with `required` and string values only). The first sub-field is the label of an item. A key of an item that is no sub-field is kept and not checked. |

### Replay rules

Each rule has a `rule` kind and the name of the list (`list`) or map (`map`) of the state it fills. `RULE_KINDS` is `open`, `lacks`, `second_look`, `chain`.

| Kind | Keys | What it does |
| --- | --- | --- |
| `open` | `list`, `until` (types), `states`, `replaced` | A record of the type goes in `list` until a record of a type in `until` names it, a status sets a state in `states`, or (with `replaced`) a later record replaces it. |
| `lacks` | `list`, `of`, `by`, `field`, `differs_from`, `lacks` | A record goes in `list` when the newest record of type `of` that names it is by `by`, has a `field` value that differs from the record's `differs_from` field (both set and non-empty), and leaves the field `lacks` empty. |
| `second_look` | `list`, `link`, `settled_by`, `label` (fields), `states`, `replaced` | A record goes in `list` when the record its `link` field names was replaced, and the newest replacement was settled by a record of type `settled_by` whose label (the first set field of `label`) differs from the label of the newest such record of the replaced record, or the replaced record has no such record. Left out when a state in `states` was set on it or (with `replaced`) it was replaced. |
| `chain` | `map`, `field` | The map holds, for the first record of each chain of records of the type, the newest value of `field`. |

### Checks the core applies to a body

- `by`, `phase` and `source` must be valid.
- The body must be an object.
- A required field must be present. A field that is present must fit its type and `allowed`.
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
| `record_problems(run, record)` | list of strings | none | Every cause that a stored record does not fit its type file, one string each. An `about` id that names no record of the project is left out (the caller reports it). |
| `group_labels(field, value)` | list | none | The labels (the first sub-field) of a group value, in order. `[]` when the value is no list. |
| `append(run, type, body, *, by, phase=None, source=None, about=(), at=None, guard=None)` | the record (dict) | `Refused` | Checks and appends one record. See below. |
| `scan(run)` | `(lines, ends_in_newline)` | none | The non-blank lines of the log as `(number, record, why)`; `record` is `None` and `why` says why when the line is not UTF-8 or not a JSON object. `([], True)` when no log exists. |
| `read(run)` | `(records, problems)` | none | Every whole record, and `(number, cause)` for each skipped line and each line with a newer `type_v`. A newer line is still in `records`. |
| `first_line_key(ask)` | string | none | The first line of a question, lower case, without `*`, `_` and backticks, spacing normalized, closing `? ! . : ; ,` removed. |
| `replay(records)` | `State` | `KeyError` if a loaded rule lacks a key | The state of a run from its records. |
| `run_of_session(project_runs, session)` | run folder or `None` | none | Among the run folders, the one whose newest record of a type with a `run` key names the session in its `session` field. The newest `at` wins; of equal times, the first given. |
| `model(prompt, text)` | string | `ModelOff`; `subprocess.CalledProcessError` when the command exits non-zero; `ValueError` when `CONTEXT_MODEL` has an unclosed quote | Runs the model command once: `prompt`, a blank line and `text` go on standard input, with no shell. |

Each function that loads the type files (`record_problems`, `append`, `read`, `replay`, `run_of_session`) also raises what `types()` raises.

`append` in detail:

- Arguments: `run` is the run folder. `type` is a type name. `body` is the body object. `by` is required. `phase` defaults to the newest started step, `source` to `tool:context-record`, `at` to `CONTEXT_NOW` or the clock (an empty `phase` or `source` counts as none given, and an empty `CONTEXT_NOW` as unset; an empty `at` is refused). `about` is a list of ids; ids named by a field marked `names: about` are added. `guard`, when given, is called under the lock with the records the log holds then; a problem text it returns refuses the append.
- Order: refuses an unknown type, then a bad `at` or `CONTEXT_NOW`, then every cause of the checks in "Checks the core applies to a body" (all causes in one `Refused`, one per line). It builds the record, rewrites home paths, takes an exclusive lock on `log.lock`, runs the guard, and writes the line, repeating the write until every byte is written, then fsyncs. When the log does not end in a newline, a newline goes before the line in the same write.
- It does not create the run folder: the folder must exist.

`model` details: with `CONTEXT_MODEL` unset or empty it needs `claude` on the PATH (else `ModelOff`) and returns the `result` string of the JSON that the default command prints, or the raw output when that output is no JSON object with such a string. With `CONTEXT_MODEL` set it returns the raw output. A `CONTEXT_MODEL` that holds only spaces, or a command that is not found, raises `ModelOff`.

## 5. Commands

All four are Python files in `skills/context/`. Exit codes common to all: 0 done; 1 refused (a record or print was refused, or a check found something); 2 a wrong call, a missing folder or file. An unknown or missing subcommand exits 2 in each command. An option of the command-line parser (`context-inbox`, `context-artifacts`) with a missing or bad value exits 2 with the parser's usage text on standard error.

### 5.1 context-record

Writes records and checks a log.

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
| `--<sub-field>` | none | A sub-field of a group other than its label (`--pro`, `--con` of `question`; `--con` of `decision`). It binds to the group item of the `--choice` before it. Without one it exits 2. |

The options `--run`, `--phase`, `--by`, `--source` and `--about` keep their envelope meaning, so a body field of the same name (the `source` of a claim) goes in a body file. `--choice <label>` starts an item of the group `choice`.

Input: the options, or a body file. Output: the new id on one line on standard output. Writes one line to `log.jsonl` (and `log.lock`).

| Exit | Cause |
| --- | --- |
| 0 | Record written. |
| 1 | The core refused the record (a missing or wrong field, an unknown `by`, a bad `--phase`, a `CONTEXT_NOW` not in clock form, an `about` id with no record, a state the named record's type does not list); a record `by owner` of a type with a `quote` field and no `quote`; a question whose first line equals that of an open question. One line for each cause on standard error. |
| 2 | No type, an unknown type, an unknown option, an option with no value, an unexpected argument, a sub-field option with no group item, no `--run`, no run folder, a bad source, a bad body file, a body-file key that is no field of the type, field options with a body file. |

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

Arguments are fixed in order and count: `--run <folder>` comes first, then the optional flag. `cards` takes `--chat` anywhere.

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
| `Threads:` and `- <thread id> <name>` | Each `event` of kind `thread`. |
| `Open questions:` and `- <first line of ask> (<ref>)` | Each open question. `<ref>` is the `ref` of the newest status `sent` on it (`sent` when it has no ref), else `not sent`. |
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

The print is Markdown: the title `# Decisions` and a line that says the context tool printed it; `## Least confident` (a `### <ask>` block with the decided label and `**Doubt:**` for each decision of the agent that holds a doubt, or `The agent made no decision of its own.`); `## Changed in the build` (only when an item that replaces another was made in phase `build` or `verify`: for each, `- **Before:**` with the newest answer of the replaced record, printed only when that record has an answer, then `- **Now:**` and `- **Decided by:**`); then one section for each level `Product design`, `Architecture design`, `Program design`, `Slices and tests` (scopes `product`, `architecture`, `program-design`, `slices`; the scope `flow` has no section), each a table `Decision | Decided | By` and, for each item, a block: `### <ask>`, the decided label, `**Why:**`, `**Kept:**` (the `why` of a status `kept`, only when it has one) and `**Not chosen:**` with a line `- <label>[: <con>]` for each option that was not picked. A `---` line stands between two blocks of a level. A level with none prints `This level holds no decision.` Product design ends with `### Critical behaviours`, a table `Behaviour | Criterion | Why | Marked by` or `No behaviour of this change is marked as critical.`

An item is a `question` with an answer or a `decision`, with a `scope` of a level, that no later record replaced. A question shows its newest answer. The decisions of the agent are the items that are a `decision` by `agent` (a delegated answer is no decision of the agent); `Least confident` lists those with a doubt.

| Exit | Cause |
| --- | --- |
| 0 | Printed or written. |
| 1 | The agent has decisions and none holds a doubt: `no decision of the agent holds a doubt: record a doubt on the decisions that are least sure`. Or the text holds a home path. Nothing is written. |
| 2 | A wrong call, no run folder, no folder for `--out`. |

#### cards

```
context-print cards --run <run folder> [--chat]
```

| Flag | Meaning |
| --- | --- |
| `--run` | The run folder. Required. |
| `--chat` | Prints the chat form: the ask, the background, and the choices lettered `a.`, `b.`, ... with `Pros:` and `Cons:`, then `Recommended:` and `Why:`. Prints no key. |

Without `--chat`, prints one Inbox question block (`:::question` to `:::`, a blank line between two blocks) for each open question that has no status `sent`: the ask on one line, the background, a `- [ ] <label>` line for each choice with `Pros:` and `Cons:`, `Recommended:` and `Why:` (only with choices and a recommended label), then `Stakes:`, `Stopped:`, `Holds up:`. A line whose field is empty is left out. After the blocks it writes `idempotency_key: <16 hex characters>` on standard error: the first 16 characters of the SHA-256 of the question ids, joined by newlines. A question of `kind` text has no choice lines. With no waiting question, nothing is printed and the exit is 0.

Exit: 0 done; 1 the text holds a home path; 2 a wrong call or no run folder.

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
| That card, with its answer sent (`sent_reply_id` set, not skipped, a pick or own words given) | `answer`: `choice` (picks joined) or `other`, `why` and `quote` from the note (both left out with no note); source `inbox:<message id>/<key>#<seq>` | `owner` |
| A card answered after its question was settled | `interaction` `late-answer`, `of` the card, `pick`, `text` the note; names the newest question of that first line. When its pick differs from the settled answer, or the question has no answer, also a `status` `fault` (part `inbox`, `card`, `why`) that names the question and the settled answer | `owner`, `tool` |
| A card answered whose first line is the batch card of a proposal of the run (`Keep this as a <type>: <summary>?`) | `confirm` by `owner` on the proposal that still waits: a pick gives `keep` and `output` (`none`, `rule`, `check`, `decision-record`, `glossary-term`; drop gives `keep` false), the note as `why`; own words give `keep` true, the words as `why` and `type` when they name exactly one of the five types. Never a fault | `owner` |
| A card answered with no matching question, open or settled | `status` `fault`, part `inbox`, `card` | `tool` |
| A sent, not removed annotation | `interaction` `comment` (on message text, `words` the selected words) or `annotation` (on a file of a guided review or of an attachment; `of` the file and lines or `<attachment id>:<path>`), `text` the note; source `inbox:<annotation id>#<seq>`. Not written when the newest line of the annotation in the read is removed | `owner` |
| A reply of a person with a review or attachment verdict | `interaction` `verdict`, `of` the target, `verdict`; source `inbox:<message id>#<seq>` | `owner` |
| An attachment of a message of a person or an agent (a message of another author gives none) | `artifact` `attachment`: `author` (`owner` or `agent`), `location` and `normalized` the path (home written `<home>/`), `name`, `subkind`, `size`, `media_type`, `sha256`; no content; source `inbox:<message id>/<attachment id>#<seq>` | `tool` |
| A malformed line (ends in a newline, not a JSON object with a whole-number `seq`), in any project file read | `status` `fault`, part `inbox`, `why` naming the file and the line's SHA-256; source `inbox:<file>/<sha256>` | `tool` |

A card is matched to the open question of its first line first (`first_line_key`), else to the newest question of that line. A card answered earlier in the same read settles its question for the later cards of that read. A card that matches an open question writes its `status` `sent` whether or not its answer was sent: a saved pick and a skipped card write that status and no `answer`. A draft, a removed comment, a saved pick or skipped card that matches no open question, and a reaction that was undone or never settled write nothing. A last line with no line break is read once it is whole and is skipped before with no fault.

A format break is a line whose `v` is not 1, whose `kind` is not the kind of its file, or that lacks a field the reader relies on (`id`, `record.thread_id` for a message or annotation; `id`, `record.message_id`, `record.key`, `record.prompt` for a question). A field the reader does not know is ignored.

Output on standard output, one line each: `<id> <type> <kind or state>` (an `answer` has neither: `<id> answer`); from the extractor `<id> artifact <kind> <normalized>`; then `cursor <seq>`. On standard error: the text of each fault of the exit 1 row (a malformed line, an unmatched card, a late answer that differs or finds no answer), or the format break as `format break in <file>: seq <n>, kind <kind>, field <field>`. The fault of a failed scan and the fault of a kept message whose line is gone go to standard output only, as their record lines.

| Exit | Cause |
| --- | --- |
| 0 | Done, including no linked thread, no data folder, a failed scan and a kept message whose line is gone. |
| 1 | A format break (no record written, nothing on standard output, cursor left, the lines up to it still copied raw); a malformed line; an answered card that matches no question; a late answer that differs from the settled answer or finds none. The records before the fault stay and the cursor moves past it. Also the core refused a record: its causes go to standard error, the records before it stay, nothing goes to standard output and the cursor file is not written, so the next read reads the same lines again (the keys of the log keep each record of the table above to one). |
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
context-artifacts stamp --run <run folder>
```

For each place (`normalized`) of `pr_or_issue` with a repo whose newest record, of any source, holds `state` `pending`, asks `gh` for the state (one or two calls, as State of a `pr_or_issue` below says) and appends a record of that place that names the pending record in `about` and holds the state or `unknown` (the source and the other fields of the pending record are kept). Prints `<id> artifact pr_or_issue <normalized>` for each. With no pending place, writes and prints nothing. Exit 0 done, 1 the core refused, 2 no run folder or a parser error.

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

## 6. Environment variables

| Name | Read by | Meaning |
| --- | --- | --- |
| `CONTEXT_NOW` | core (`append`) | A fixed time in clock form, used as `at` and for the id. A bad form raises `Refused`. Empty counts as unset. |
| `CONTEXT_MODEL` | core (`model`) | The model command, split like a shell would, no shell run. Unset or empty: `DEFAULT_MODEL`, which needs `claude` on the PATH. A value of only spaces raises `ModelOff`. |
| `CLAUDE_CODE_SESSION_ID` | `context-record` (default source `chat:<id>`), `context-artifacts transcript` (default `--session`) | The id of the current session. Empty counts as unset. |
| `PLANNOTATOR_DATA_DIR` | `context-inbox` | Default of `--data-dir`. Empty counts as unset. A folder that does not exist counts as no data folder (the `off` status), not as a wrong call. |
| `CONTEXT_GH` | `context-artifacts` | The `gh` command for the state of a pull request or issue, split like a shell would. Default `gh`; empty counts as unset. |
| `CLAUDE_CONFIG_DIR` | `context-artifacts transcript` | The Claude Code folder. Default (also when empty): the `.claude` folder of the home folder. |
| `GIT_*` | not read | Every variable that starts with `GIT_` is removed from the environment of the git calls of `context-artifacts`. |

The home folder is the one `os.path.expanduser` gives (from `HOME`). The core, the prints and the extractor use it for the home-path rewrite and for `<home>`.

## 7. Files of the run folder

The run folder is the folder that `--run` names; no command checks its path. The flow keeps it at `<home>/.i2c/runs/<project>/<run>/`, and the core reads the folders next to it as the other runs of the project (for `about`). The context system writes these files in it:

| File | Written by | Form |
| --- | --- | --- |
| `log.jsonl` | the core | One record (a JSON object, UTF-8, `ensure_ascii` off) on each line, newline-ended, append only, created with mode 644 less the umask. |
| `log.lock` | the core | Empty, created by the first append. An exclusive `flock` on it guards each append. |
| `inbox-cursor.json` | `context-inbox` | A JSON object with two-space indent, written whole at the end of each read that has a linked thread and a data folder and stops at no format break and no refusal: first to `inbox-cursor.json.tmp`, then renamed over the file. `seq` (the newest `seq` consumed), `seq_floor` (the `seq` of Plannotator's `seq.json`, or null), `sizes` (`<project folder name>/<file name>` to the byte size of each Plannotator file read), `version` (the Plannotator version from `inbox.json`, or null), `unscanned` (message ids not yet handed to the extractor). `context-print resume` reads `seq`, and tells by the file whether the Inbox was read. |
| `inbox/<thread id>.jsonl` | `context-inbox` | The raw Plannotator lines of one linked thread, one per line, in `seq` order, append only, each line once. `context-inbox` reads it back when a read kept messages for the extractor: it takes each kept message from its newest line here. |

The prints write to standard output, and `context-print decisions --out <file>` writes the file you name (the change's `decisions.md`).

## 8. Not built yet

A later change adds each part below, with its own section in this file.

| Part | Change |
| --- | --- |
| `context-capture` and its hook config; `context-propose` (`message`, `transcript`); the types `proposal` and `confirm`; `context-print batch`; the card match of batch cards; waiting proposals in the resume print; the config key `global.capture.proposals` | Change 4 |
| The type `lead`; `context-print leads`; `context-search`; `context-output` (`draft`, `issue`); the card match of lead cards; open leads in the resume print; the search in the net's lookup and the batch's "may repeat" line | Change 5 |
| `context-convert`; every skill moved to the new commands; the compaction hook and the chief of staff moved to the log; the old ledger removed; the config version raised | Change 6 |

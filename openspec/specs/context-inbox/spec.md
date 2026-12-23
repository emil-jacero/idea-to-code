# context-inbox Specification

## Purpose

TBD - created by archiving change context-inbox. Update Purpose after archive.

## Requirements

### Requirement: The Inbox reader stops on an unknown Plannotator format
The reader MUST check every line it reads from `messages.jsonl`, `questions.jsonl` and `annotations.jsonl`. A line whose `v` is not 1, a line of a kind the reader does not know, and a known record without a field the reader relies on are a format break. On a format break the reader SHALL write no record, keep the cursor as it was, print the `seq`, the kind and the field on standard error, and exit 1. It MUST ignore a field it does not know.

#### Scenario: A line of version 2 stops the read
- **WHEN** a linked thread has lines of `v` 1 and the file also holds a line of `v` 2
- **THEN** the exit code is 1, standard error names the `seq` of that line, its kind and the field `v`, the log has no new record, and `inbox-cursor.json` is as before

#### Scenario: An unknown kind in a file it reads stops the read
- **WHEN** `messages.jsonl` holds a line whose kind is not `message`
- **THEN** the exit code is 1, standard error names the `seq`, the kind and the file, and no record is written

#### Scenario: A known record without a field the reader relies on stops the read
- **WHEN** a question line has no `prompt`
- **THEN** the exit code is 1, standard error names the `seq`, the kind `question` and the field `prompt`, and no record is written

#### Scenario: A field the reader does not know is ignored
- **WHEN** a line of `v` 1 holds a field that no fixture knew, beside every field the reader relies on
- **THEN** the reader reads the line as usual and exits 0

### Requirement: The reader keeps the raw thread in the run folder

The reader SHALL append each line of a linked thread that it reads from Plannotator's files to `inbox/<thread id>.jsonl` in the run folder, raw and unchanged, in `seq` order, whether or not the line yields a record. A question line belongs to the thread of its message. It MUST NOT rewrite or shorten that file, and it MUST NOT copy a line of a thread that the run has not linked. The file is kept for a later Analyse and Learn skill; no command of the context system reads it back.

#### Scenario: Each line of a linked thread is copied raw
- **WHEN** a read finds three new lines of a linked thread, one of which yields no record
- **THEN** `inbox/<thread id>.jsonl` gains those three lines, byte for byte, in `seq` order

#### Scenario: A card and its answer are copied raw
- **WHEN** a linked thread holds a card, and the owner answers it and sends the answer
- **THEN** `inbox/<thread id>.jsonl` holds each question line of that card too, byte for byte, in `seq` order among the message lines

#### Scenario: A line of an unlinked thread is not copied
- **WHEN** a read finds a new line of a thread that no `event` of kind `thread` links
- **THEN** no file under `inbox/` holds that line

#### Scenario: A line that stops the read is still copied
- **WHEN** a read stops on a line of version 2 of a linked thread
- **THEN** `inbox/<thread id>.jsonl` holds that line, and the log gains no record

### Requirement: The reader reads only the linked threads of the project of the run
The reader SHALL find the Plannotator project whose `project.json` names the root of the primary checkout, found as the run folder is found: the folder that `core.worktree` of the shared git folder names, else the folder that holds the shared `.git` folder, else the top of the checkout. It SHALL keep only the lines of threads that the run linked with an `event` of kind `thread`. It MUST write nothing for a run that has linked no thread.

#### Scenario: The project is found by its root
- **WHEN** the data folder holds two projects and only one names the root of the primary checkout
- **THEN** the reader reads the files of that project and no record comes from the other

#### Scenario: A linked worktree finds the project of its primary checkout
- **WHEN** the reader runs in a linked worktree, and a project names the root of the primary checkout of that worktree
- **THEN** the reader reads the files of that project

#### Scenario: A checkout with its git folder elsewhere finds its own root
- **WHEN** the checkout was made with its git folder outside it, and a project names the top of that checkout
- **THEN** the reader reads the files of that project

#### Scenario: A line of a thread that no event links is ignored
- **WHEN** a reaction was settled in a thread that the run did not link
- **THEN** no record is written for it

#### Scenario: A read before a thread is linked writes nothing
- **WHEN** the run has no `event` of kind `thread` and the Inbox holds answered cards
- **THEN** the exit code is 0, no record is written and the output holds no record line

### Requirement: A settled reaction becomes an interaction record
When a reaction on a message of a linked thread is settled and delivered (`ack.settled_seq` is set and `not_sent` is not), the reader SHALL write an `interaction` record of kind `reaction`, by `owner`, with source kind `inbox`. It SHALL print one line `<id> <type> <kind or state>` for each record it writes, and then `cursor <seq>`.

#### Scenario: A settled reaction is recorded
- **WHEN** a message of a linked thread has an `ack` with `settled_seq` set and a label
- **THEN** one `interaction` of kind `reaction` is written with that label in `reaction` and the message in `of`, its `source.ref` holds the message id and the `seq` after a `#`, and the output is `<id> interaction reaction` and then `cursor <seq>`

#### Scenario: A reaction on a reply names the reply
- **WHEN** a reply in a linked thread, not its first message, has an `ack` with `settled_seq` set
- **THEN** the `interaction` holds the id of that reply in `of`, not the id of the thread

### Requirement: A reaction that was not delivered is not recorded
The reader MUST NOT write a record for a reaction that is not settled, or whose `not_sent` is set.

#### Scenario: A reaction that was undone is not recorded
- **WHEN** an `ack` has `not_sent` set, or has no `settled_seq`
- **THEN** no record is written for it

### Requirement: The cursor file records each read
After a read that is not a format break, the reader SHALL write `inbox-cursor.json` in the run folder with the last `seq` consumed, the floor of Plannotator's `seq.json`, the size of each file read and the Plannotator version. A line at or below the cursor MUST NOT write a record again.

#### Scenario: The cursor file records the read
- **WHEN** a read writes one record
- **THEN** `inbox-cursor.json` holds the `seq` of the newest line read, the value of `seq.json`, the size of each file and the version of Plannotator

#### Scenario: A second read writes nothing
- **WHEN** the reader runs again on the same files
- **THEN** it writes no record, exits 0, and prints only `cursor <seq>` with the same `seq`

### Requirement: The reader changes nothing in Plannotator
The reader SHALL only read Plannotator's files. It MUST NOT write to them, call `read_thread` as a session, or clear a mark in the Inbox.

#### Scenario: A read leaves the Plannotator files as they were
- **WHEN** the reader has run on a data folder
- **THEN** every file of the data folder has the same bytes and the same modification time as before

### Requirement: A card is matched to a question by its first line
The reader SHALL match each card of a linked thread to a question of the run, open or settled, by its normalized first line (case, emphasis marks, spacing and closing punctuation set aside), and the open question SHALL win a tie. It SHALL take Plannotator's `key` from the match, so an agent never gives a message id or a key. When an open question first shows in a linked thread, the reader SHALL write a `status` `sent` that names it, with `<message id>/<key>` in `ref`.

#### Scenario: A card matches the question with the same first line
- **WHEN** a linked thread holds a card whose first line equals the `ask` of an open question
- **THEN** a `status` with state `sent` is written that names that question, and its `ref` is `<message id>/<key>`

#### Scenario: Case, emphasis marks, spacing and closing punctuation are set aside
- **WHEN** the card line reads `**Where does the  COUNT live?**` and the `ask` reads `where does the count live`
- **THEN** the card matches that question

#### Scenario: A card seen again gets no second status
- **WHEN** the question already has a `status` `sent` for that card and the card changes state
- **THEN** no second `status` `sent` is written

### Requirement: A sent answer becomes an answer record
When an answer of a matched card is sent (`sent_reply_id` is set), the reader SHALL write an `answer` that names the question, by `owner`, with the picked label in `choice` or the owner's words in `other`, the owner's note in `note` and in `quote`, and source kind `inbox`. The note SHALL be kept on an answer of every kind of question, and SHALL never be written as `why`. A pick that is saved and not sent MUST get no record, and a skipped question MUST stay open. A change of state of one Plannotator record SHALL become one record.

#### Scenario: A sent pick becomes an owner answer
- **WHEN** the owner picks a label of an open question, adds a note and presses Send
- **THEN** an `answer` by `owner` names the question with that label in `choice`, the note in `note` and `quote` and no `why`, and its `source.ref` holds the message id, the key and the `seq`

#### Scenario: A sent answer in the owner's own words becomes an other answer
- **WHEN** the owner sends words that are none of the labels
- **THEN** the `answer` holds them in `other` and no `choice`

#### Scenario: A pick that is saved and not sent is not recorded
- **WHEN** a question has an answer and no `sent_reply_id`
- **THEN** no `answer` is written, and the question is still open

#### Scenario: A skipped question stays open
- **WHEN** a sent reply holds the question as skipped
- **THEN** no `answer` is written and the question is still open

#### Scenario: A pick of another label with no note is written
- **WHEN** the owner sends a label other than the recommended one with no note
- **THEN** the `answer` is written with no `note` and no `why`, the exit code is 0, and the replay of the run shows the question as needing a why

#### Scenario: A pick of another label with a note
- **WHEN** the owner sends a label other than the recommended one with a note
- **THEN** the `answer` holds the note in `note` and no `why`, and the replay of the run does not show the question as needing a why

#### Scenario: Each change of a record is written once
- **WHEN** a question has three lines, a first one unanswered, then answered and saved, then sent
- **THEN** exactly one `status` `sent` and one `answer` are written for it

### Requirement: An answered card that matches no question is a fault
When a card of a linked thread is answered and its first line matches no question of the run at all, open or settled, the reader MUST NOT skip it in silence. It SHALL write a `status` with `state` `fault` and `part` `inbox` that names the card, list the card on standard error, and exit 1. The records it wrote before that card SHALL stay in the log. The cursor SHALL move past the line of the card, so that the fault is recorded once.

#### Scenario: An unmatched answered card writes a fault and exits 1
- **WHEN** an answered card has a first line that no question of the run has
- **THEN** one `status` fault with part `inbox` names the card, standard error lists the card, and the exit code is 1

#### Scenario: Records before the unmatched card stay
- **WHEN** a reaction and a matched answer come before the unmatched card in `seq` order
- **THEN** the `interaction` and the `answer` are in the log after the exit

#### Scenario: A fault is recorded once
- **WHEN** the reader runs again after the fault of an unmatched card, with no new line
- **THEN** it writes no second `status` fault, exits 0, and `inbox-cursor.json` holds a `seq` past the line of the card

#### Scenario: A new line of an unmatched card gives no second fault
- **WHEN** after the fault of an unmatched card, Plannotator writes another line of the same card, and the reader runs again
- **THEN** no second `status` fault is written for that card, and the exit code is 0

### Requirement: A card answered after its question was settled is a late answer
When the owner sends an answer on a card whose question the run settled already (an answer in the chat, a drop or a replace), the reader SHALL write an `interaction` of kind `late-answer` that names the question, with the card in `of`, the pick in `pick` and the note in `text`, and no `answer`. A card whose answer the reader wrote from the Inbox is no late answer.

#### Scenario: A late answer with the same pick
- **WHEN** the owner answered a question in the chat, and later sends the same label on its card
- **THEN** one `interaction` of kind `late-answer` names the question, no `answer` and no fault are written, and the exit code is 0

#### Scenario: A new line of a card answered in the Inbox is no late answer
- **WHEN** the reader wrote the `answer` of a card sent in the Inbox, and a later line of that card changes another field
- **THEN** no `interaction` of kind `late-answer`, no second `answer` and no fault are written, and the exit code is 0

### Requirement: A late answer that differs is a fault
When the pick of a late answer differs from the answer that settled the question, or the question holds no answer, the reader SHALL also write a `status` fault with `part` `inbox` that names the settled answer (when there is one) and the late answer, list both on standard error, and exit 1, so that the owner is told. The cursor SHALL move past the line of the card.

#### Scenario: A late answer with another pick
- **WHEN** the owner answered a question in the chat, and later sends another label on its card
- **THEN** one `interaction` of kind `late-answer` and one `status` fault with part `inbox` that names the chat answer and the late answer are written, standard error names both picks, and the exit code is 1

#### Scenario: Two cards of one first line answered before one read
- **WHEN** an agent sent the same card twice, and the owner sent one label on the first card and another label on the second before the reader runs
- **THEN** one read writes the `answer` of the first card, an `interaction` of kind `late-answer` and a `status` fault for the second, standard error names both picks, and the exit code is 1, as when the two cards are read in two reads

#### Scenario: A late answer on a dropped question
- **WHEN** the owner sends a label on the card of a question that a status dropped
- **THEN** one `interaction` of kind `late-answer` and one `status` fault are written, and the exit code is 1

### Requirement: A comment, an annotation or a verdict becomes an interaction record
The reader SHALL write an `interaction` record by `owner` for each of these in a linked thread: a comment on message text that was sent and not removed (kind `comment`, the selected words in `words`); a comment on a file of an attachment or of a guided review that was sent and not removed (kind `annotation`, the file and lines in `of`); a review verdict on a reply, and a verdict on an attachment (kind `verdict`). A comment that is removed or not sent MUST get no record.

#### Scenario: A sent comment on message text becomes a comment
- **WHEN** an annotation record has a message target, `sent_reply_id` set and no `removed_at`
- **THEN** an `interaction` of kind `comment` is written with the comment in `text` and the selected words in `words`

#### Scenario: A sent comment on a file of an attachment becomes an annotation
- **WHEN** an annotation record has an attachment and a path, `sent_reply_id` set and no `removed_at`
- **THEN** an `interaction` of kind `annotation` is written with the attachment and the path in `of`

#### Scenario: A comment on a file of a guided review becomes an annotation
- **WHEN** an annotation record has a guide target with a file and a line range
- **THEN** an `interaction` of kind `annotation` is written with the file and the lines in `of`

#### Scenario: A review verdict on a reply becomes a verdict
- **WHEN** a reply of the owner holds a review verdict `changes_requested`
- **THEN** an `interaction` of kind `verdict` is written with `verdict` `changes_requested`

#### Scenario: A verdict on an attachment becomes a verdict
- **WHEN** a reply of the owner holds an attachment verdict `approved`
- **THEN** an `interaction` of kind `verdict` is written with `verdict` `approved` and the attachment in `of`

#### Scenario: A removed or unsent comment is not recorded
- **WHEN** an annotation record has `removed_at` set, or has no `sent_reply_id`
- **THEN** no record is written for it

### Requirement: A verdict is written once for each target
The reader SHALL write one `verdict` for each target of a reply: its review, and each attachment it judges. It MUST NOT write that verdict again for a later line of the same reply.

#### Scenario: A reply with a review verdict and an attachment verdict gives two verdicts
- **WHEN** one reply of the owner holds a review verdict and a verdict on an attachment
- **THEN** two `interaction` records of kind `verdict` are written, one for the review and one with the attachment in `of`

#### Scenario: A later line of a reply writes no second verdict
- **WHEN** a reply with a verdict was read, and a later line of the same reply changes another field
- **THEN** no second `verdict` is written for it

### Requirement: An attachment becomes an artifact record
The reader SHALL write an `artifact` record of kind `attachment` for each attachment on a message of a linked thread, from the owner or from an agent, with `author` `owner` or `agent`. It SHALL take only the structured fields of the attachment: path, name, kind, size, media type and sent hash. An artifact record MUST hold no content of the file and no text around the message.

#### Scenario: An attachment of an agent is recorded
- **WHEN** a message by an agent in a linked thread has one attachment
- **THEN** one `artifact` of kind `attachment` is written with `author` `agent`, the path in `location` and in `normalized` (with the home folder as `<home>/`), and `name`, `size`, `media_type` and `sha256` from the attachment

#### Scenario: The kind of an attachment is kept
- **WHEN** an attachment names its kind, such as `markdown`
- **THEN** the `artifact` holds that kind in `subkind`

#### Scenario: An attachment of the owner is recorded
- **WHEN** a reply of the owner has one attachment
- **THEN** one `artifact` of kind `attachment` is written with `author` `owner`

#### Scenario: An artifact record holds no content and no home path
- **WHEN** an attachment path lies under the home folder
- **THEN** the record writes it as `<home>/...`, and no field holds file content or message text

### Requirement: The interaction type file lists its fields
The type file `interaction` SHALL require `kind` (`reaction`, `comment`, `annotation`, `verdict` or `late-answer`) and `of`, and SHALL allow `text`, `words`, `reaction`, `verdict` (`approved` or `changes_requested`) and `pick`. Its `about` MAY name a question, for a late answer. `context-record add interaction` MUST refuse a record that breaks it.

#### Scenario: An interaction with a kind and an of is accepted
- **WHEN** `context-record add interaction --kind comment --of <message>` runs on a scratch run folder
- **THEN** the exit code is 0 and the new id is printed

#### Scenario: An interaction without an of is refused
- **WHEN** `context-record add interaction --kind comment` runs
- **THEN** the exit code is 1 and standard error names the field `of`

#### Scenario: An interaction of an unknown kind is refused
- **WHEN** `context-record add interaction --kind shrug --of <message>` runs
- **THEN** the exit code is 1

### Requirement: The artifact type file lists its fields
The type file `artifact` SHALL require `kind` (`attachment`, `url`, `path`, `commit`, `pr_or_issue`, `claude_artifact` or `other`), `location` and `normalized`, and SHALL allow the other fields of the design, with `candidates` as a list, `repo` that may be null, and `state` one of `pending`, `open`, `closed`, `merged` or `unknown`. Its `about` MAY name an earlier `artifact` that a later record stamps. `context-record add artifact` MUST refuse a record that breaks it.

#### Scenario: An artifact with its required fields is accepted
- **WHEN** `context-record add artifact --kind url --location <url> --normalized <url>` runs
- **THEN** the exit code is 0 and the new id is printed

#### Scenario: An artifact of an unknown kind is refused
- **WHEN** `context-record add artifact --kind poster --location x --normalized x` runs
- **THEN** the exit code is 1

#### Scenario: A later artifact record stamps an earlier one
- **WHEN** an `artifact` of kind `pr_or_issue` with the state `pending` is followed by an `artifact` of the same place with the state `merged` that names it in `about`
- **THEN** the replayed state of the first record is `merged`

### Requirement: A deleted thread is not read twice
When a file of Plannotator is smaller than at the last read, or `seq.json` is below the cursor, the reader SHALL read from the start again. On every read the reader SHALL skip each line whose `seq` and id a record of the log already names in its source, so that a read that a hook stopped at its time limit writes no record twice.

#### Scenario: A smaller file is read from the start
- **WHEN** a thread was deleted, so that a file is smaller than the size in `inbox-cursor.json`, and the other threads' lines are unchanged
- **THEN** the reader reads from the start, writes no record that the log already has, and exits 0

#### Scenario: A seq file below the cursor is read from the start
- **WHEN** `seq.json` holds a number below the cursor
- **THEN** the reader reads from the start, and a new line since the last read gets its record once

#### Scenario: A read cut short writes no record twice
- **WHEN** a read wrote the record of a line and stopped before it wrote the cursor, and the reader runs again
- **THEN** no second record is written for that line

### Requirement: A read stops at its budget
With `--budget <seconds>`, the reader SHALL read no further line once the budget is spent, SHALL write the cursor for the lines it consumed, and SHALL exit 0. Each record it wrote SHALL be whole, and the next read SHALL go on from the cursor.

#### Scenario: A read stops at its budget
- **WHEN** a linked thread holds new lines and the reader runs with `--budget 0`
- **THEN** it exits 0, every line of the log parses, and a later read with no budget writes the record of each new line once

#### Scenario: A budget stops the read across every project of the root
- **WHEN** two projects name the root of the primary checkout, each with new lines of a linked thread, and a read stops at its budget after the first line
- **THEN** a later read with no budget writes the record of each new line of both projects once

### Requirement: The reader notes once that there is no Inbox
With no Plannotator data folder, the reader SHALL write one `status` with `part` `inbox` and `state` `off` for the run, once, and exit 0. A `--data-dir` that does not exist, and a run folder that does not exist, MUST exit 2.

#### Scenario: No data folder writes one off note
- **WHEN** the reader runs twice with no Plannotator data folder
- **THEN** the log holds exactly one `status` with part `inbox` and state `off`, and both runs exit 0

#### Scenario: A read with no data folder prints its cursor line
- **WHEN** a run with a linked thread is read with no Plannotator data folder
- **THEN** the output is `<id> status off` and then `cursor <seq>`, with the `seq` of `inbox-cursor.json`, or 0 when the run has none, and a second read prints only that `cursor` line

#### Scenario: A data-dir that does not exist exits 2
- **WHEN** `--data-dir` names a folder that does not exist
- **THEN** the exit code is 2

#### Scenario: A missing run folder exits 2
- **WHEN** `--run` names a folder that does not exist
- **THEN** the exit code is 2

### Requirement: The reader reads a real Plannotator Inbox
Where Plannotator is installed, the reader SHALL read a real Inbox written in a scratch data folder without a format break.

#### Scenario: A real Inbox in a scratch data folder is read
- **WHEN** Plannotator writes a message and a reaction to a scratch data folder and the run links that thread
- **THEN** the reader exits 0 and writes the `interaction` of the reaction

### Requirement: A malformed line that is not the last line is a fault
A line that ends with a line break and is not JSON, or has no whole-number `seq`, is malformed. The reader SHALL write one `status` fault with `part` `inbox` that names the file and the sha256 of the line, list both on standard error, skip the line, read on, and exit 1. A last line with no line break SHALL be skipped with no fault, since Plannotator may still be writing it. A malformed line MUST get no second fault.

#### Scenario: A malformed line in the middle of a file is a fault
- **WHEN** `messages.jsonl` holds a line that is not JSON between two good lines of a linked thread
- **THEN** the records of the good lines are written, one `status` fault with part `inbox` names the file, standard error names the file, and the exit code is 1

#### Scenario: A torn last line is no fault
- **WHEN** the last line of `messages.jsonl` is cut short and has no line break
- **THEN** no fault is written, the exit code is 0, and once the line is whole a later read writes its record

#### Scenario: A malformed line gets one fault
- **WHEN** the reader runs again on the same files after the fault of a malformed line
- **THEN** no second fault is written, and the exit code is 0

### Requirement: A ticked card becomes an answer with its picks
When the answer of a `:::question-multi` card that matches an open card was sent, `context-inbox read` SHALL write an `answer` by `owner` whose `picks` hold the ticked labels in the order of the boxes, or `None of these` alone when only that box was ticked. The ticks SHALL be the answer, and the owner's note SHALL be kept beside them in `note` and in `quote`, with no `why`. Words with no tick SHALL give `other`. A card with ticks and no note SHALL be settled with no note.

#### Scenario: Two ticks and a note
- **WHEN** the owner ticked the third and the first box of a sent card of three boxes, wrote a note, and sent the reply, and the reader runs
- **THEN** the log holds one `answer` whose `picks` are the first and the third label in that order, with the note as its `note` and its `quote`, and no `why`

#### Scenario: Only the box for none
- **WHEN** the owner ticked only `None of these` and sent the reply, and the reader runs
- **THEN** the `picks` of the answer hold `None of these` alone

#### Scenario: Words with no tick
- **WHEN** the owner answered the card in words that tick no box, and the reader runs
- **THEN** the answer holds the words as `other` and no `picks`

#### Scenario: A tick that the card did not recommend, with no note
- **WHEN** the owner ticked a box that the card does not recommend, wrote no note, and sent the reply, and the reader runs
- **THEN** the log holds the answer with no `note` and no `why`, and `context-record check --settled` lists nothing for the card

#### Scenario: A late card with the same ticks
- **WHEN** the owner answers a settled card again with the same boxes ticked in another order, and the reader runs
- **THEN** the log holds an `interaction` `late-answer` for the card and no `status` `fault`

### Requirement: An unclear card stays open
A card whose ticks hold `None of these` beside a box, or a label that is no box of the card, SHALL get no `answer`. The reader SHALL write a `status` `fault` with part `inbox` that names the card and the cause, and SHALL exit 1, and the card SHALL stay open.

#### Scenario: None of these beside a box
- **WHEN** the owner ticked `None of these` and the first box of a sent card, and the reader runs
- **THEN** the exit code is 1, the log holds a `status` `fault` that names the card and no `answer` of it, and the card is still open

#### Scenario: A tick that is no box
- **WHEN** the answer of a sent card holds a ticked label that no box of the card holds, and the reader runs
- **THEN** the exit code is 1, standard error names the label, the log holds a `status` `fault` and no `answer` of the card, and the card is still open

### Requirement: A status of the send command counts for its card
A `status` `sent` that the send command wrote for a question, with the `<message id>/<key>` of a card in `ref`, SHALL count as the status of that card. The reader SHALL write no second `status` `sent` for the card, and SHALL write the answer of the card as for any other.

#### Scenario: A card that the send command recorded
- **WHEN** the question holds a `status` `sent` by the send command with the `ref` `<message id>/<key>` of a card, and the reader then reads that card with a sent answer
- **THEN** the reader writes no `status` `sent`, and writes the `answer` that names the question

#### Scenario: A card that no one recorded
- **WHEN** a linked thread holds a card of an open question that has no `status` `sent`
- **THEN** the reader writes the `status` `sent` for it, as before

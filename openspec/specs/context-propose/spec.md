# context-propose Specification

## Purpose

TBD - created by archiving change context-capture. Update Purpose after archive.

## Requirements

### Requirement: The proposal type holds a record that a model proposes
The type file of `proposal` SHALL require `type` (`want`, `like`, `correction`, `decision`, `claim` or `unsure`), `summary` and `quote`, and SHALL allow `body`, `tags`, `general` and `may_repeat`. A proposal SHALL name no other record. Its type file SHALL name `confirm` as the type it waits for, so the general replay of the core keeps it waiting until a confirm names it. `context-record add proposal` SHALL refuse a record that lacks a required field or holds another value of `type`.

#### Scenario: A proposal with its required fields is accepted
- **WHEN** `context-record add proposal` gets `--type want`, a summary and a quote
- **THEN** the record is appended and its id is printed

#### Scenario: A proposal with another type is refused
- **WHEN** `context-record add proposal` gets `--type story`
- **THEN** the command exits 1 and the log is unchanged

#### Scenario: A waiting proposal fails the settled check
- **WHEN** the log holds a proposal that no confirm names
- **THEN** `context-record check --settled` exits 1 and names it; once a confirm names it, the check exits 0

### Requirement: The confirm type holds the owner's word on a proposal
The type file of `confirm` SHALL require `keep` and SHALL allow `type`, `output` (`none`, `rule`, `check`, `decision-record` or `glossary-term`) and `why`. A confirm SHALL name a proposal, and `context-record add confirm` SHALL refuse a confirm that names no record, or a record that is not a proposal. A `status` of the state `drafted` SHALL be allowed on a confirm.

#### Scenario: A confirm that keeps a proposal is accepted
- **WHEN** `context-record add confirm` names a proposal with `--keep true` and `--output rule`
- **THEN** the record is appended

#### Scenario: A confirm of a record that is no proposal is refused
- **WHEN** `context-record add confirm` names a question
- **THEN** the command exits 1 and the log is unchanged

#### Scenario: A drafted status is allowed on a confirm
- **WHEN** `context-record add status --state drafted` names a confirm
- **THEN** the record is appended

### Requirement: An owner message becomes a proposal and never a record
`context-propose message` SHALL read the owner's text on standard input, ask the model whether it holds a want, a like, a correction, a decision or a fact that reaches past this one task, and write one `proposal` record by `model` for each candidate. Each proposal SHALL hold the owner's words as its quote, a one-sentence summary and a few tag nouns, and SHALL carry the source that the call names. It SHALL print one line per record, `<id> proposal <type>`.

#### Scenario: A general message becomes a proposal
- **WHEN** `context-propose message` gets a message that the stub model reports as one lasting like
- **THEN** one `proposal` record of type `like` is written by `model`, with the owner's words as the quote
- **AND** the output is one line `<id> proposal like`

#### Scenario: A proposal waits when no key is set
- **WHEN** no `global.capture.proposals` is set and a proposal is written
- **THEN** the replay of the log shows the proposal as waiting
- **AND** no record of the proposed type exists

### Requirement: A candidate that answers an open question is not proposed
`context-propose message` SHALL give the model the open questions of the run with the message. A candidate that answers an open question SHALL not become a proposal, because the agent records that answer with its why.

#### Scenario: The model gets the open questions
- **WHEN** `context-propose message` runs on a run with one open question
- **THEN** the standard input of the stub model command holds the ask of that question

#### Scenario: An answer to an open question is not proposed
- **WHEN** the message answers the open question and the stub model returns no candidate
- **THEN** no record is written and the command exits 0

### Requirement: A type the model cannot tell is unsure
When the model cannot tell the type of a candidate, `context-propose` SHALL write the proposal with the type `unsure`, and the owner SHALL choose the type when the proposal is confirmed.

#### Scenario: An unsure candidate
- **WHEN** the stub model returns a candidate of type `unsure`
- **THEN** the proposal is written with type `unsure`

### Requirement: The key sets what a proposal does
`context-propose` SHALL read `global.capture.proposals`. With `confirm`, the default, a proposal SHALL wait for the phase-end batch. With `direct`, it SHALL write the record of the proposed type itself, by `model`, and the record SHALL count at once, and its output line SHALL be `<id> <type>`. With `off`, it SHALL write nothing and print `off`. The workspace file SHALL win over the repo file.

#### Scenario: Direct writes the record itself
- **WHEN** the key is `direct` and the stub model reports one want
- **THEN** a `want` record by `model` is written and no `proposal` record
- **AND** the output is one line `<id> want`

#### Scenario: Direct writes a decision
- **WHEN** the key is `direct` and the stub model reports one decision, for `message` or for `transcript`
- **THEN** a `decision` record by `model` is written, which the core accepts, and no `proposal` record
- **AND** the output is one line `<id> decision`

#### Scenario: Off writes nothing
- **WHEN** the key is `off` and `context-propose message` runs
- **THEN** the output is `off`, the model command is not run, the log is unchanged and the exit code is 0

#### Scenario: The workspace file wins
- **WHEN** the repo file holds `confirm` and the workspace file holds `off`
- **THEN** `context-propose message` prints `off`

#### Scenario: Direct leaves an unsure candidate waiting
- **WHEN** the key is `direct` and the stub model reports one candidate of type `unsure`
- **THEN** one `proposal` of type `unsure` is written and waits for the batch, and no other record is written

### Requirement: With no model command the proposer is off
When no model command exists, `context-propose` SHALL write once per run one `status` record with `part` `proposer` and `state` `off`, print `off`, and exit 0. A second call on the same run SHALL write no second record.

#### Scenario: No model command
- **WHEN** `CONTEXT_MODEL` is unset and no `claude` command is on the path
- **THEN** one `status` record with `part` `proposer` and `state` `off` is written and the exit code is 0

#### Scenario: A second call writes no second status
- **WHEN** the same call runs again on the same run
- **THEN** the log holds still one such `status` record

### Requirement: A bad model reply writes nothing
When the model command fails, or its reply is not the JSON that the prompt asks for, `context-propose` SHALL write nothing and exit 1 with the cause on standard error.

#### Scenario: A reply that is not JSON
- **WHEN** the stub model prints text that is not JSON
- **THEN** the exit code is 1 and the log is unchanged

#### Scenario: A model command that fails
- **WHEN** the stub model exits with an error
- **THEN** the exit code is 1 and the log is unchanged

### Requirement: A wrong call exits 2
`context-propose` SHALL exit 2 for a run folder that does not exist, for a `--source` that is not `<kind>:<ref>` with a known kind, for `message` with no text on standard input, and for `transcript` with no transcript for the session, a `--passes` below 1, a `--rules` file that cannot be read, or a `--since` that is not a time. It SHALL write nothing then, and print no traceback.

#### Scenario: No text
- **WHEN** `context-propose message` gets empty standard input
- **THEN** the exit code is 2

#### Scenario: No run folder
- **WHEN** `--run` names a folder that does not exist
- **THEN** the exit code is 2

#### Scenario: No transcript
- **WHEN** `context-propose transcript` names a session with no transcript file
- **THEN** the exit code is 2

#### Scenario: A source with no kind
- **WHEN** `context-propose message` gets `--source` set to a word with no colon
- **THEN** the exit code is 2, the log is unchanged, and standard error holds no traceback

#### Scenario: A wrong option of the net
- **WHEN** `context-propose transcript` gets `--passes 0`, a `--rules` file that does not exist, or `--since` set to a word that is not a time
- **THEN** the exit code is 2 for each, and the log is unchanged

### Requirement: The net reads the stretch of the phase in two passes
`context-propose transcript` SHALL read the transcript of the session and the transcripts of its sub-agents from `--since`, by default the time of the newest `started` event of the phase, and SHALL ask the model to list the choices that the agent made. It SHALL run `--passes` passes, by default 2, and keep the union of the lists. It SHALL give the text to the model on standard input.

#### Scenario: The union of two passes
- **WHEN** the stub model lists choice A in the first pass and choice B in the second
- **THEN** the log holds a proposal for A and a proposal for B

#### Scenario: The sub-agent transcripts are read
- **WHEN** the session has one sub-agent whose transcript holds a choice
- **THEN** the standard input of the stub model command holds that transcript text

#### Scenario: The stretch starts at the phase start
- **WHEN** the transcript holds a choice before the newest `started` event and a choice after it
- **THEN** only the later text reaches the model

### Requirement: The net drops what the rules dictate and what the log holds
`context-propose transcript` SHALL give the model the rules in the file of `--rules`, one per line, and SHALL drop a choice that they dictate. Code SHALL drop a candidate that matches a `decision` or a `question` of the run. Each other candidate SHALL become a `proposal` of type `decision`, by `model`, whose quote holds the agent's words.

#### Scenario: A rule line reaches the model
- **WHEN** `--rules` names a file with one line
- **THEN** the standard input of the stub model command holds that line

#### Scenario: A recorded choice is dropped
- **WHEN** the stub model lists a choice whose ask equals the ask of a `decision` of the run, with case, emphasis marks, spacing and closing punctuation set aside
- **THEN** no proposal is written for it

#### Scenario: An unrecorded choice becomes a decision proposal
- **WHEN** the stub model lists a choice that no record holds
- **THEN** one `proposal` of type `decision` by `model` is written, with the agent's words as the quote

### Requirement: The net keeps a candidate whose quote it cannot find
When the quote that the model gives for a choice is not a piece of the stretch, `context-propose transcript` SHALL keep the candidate and SHALL write the model's words as its quote. When the model gives no quote (none, an empty one, or one that is not a string), it SHALL keep the candidate and SHALL write the candidate's summary as its quote, never the stretch. Only the two drops of the requirement above SHALL drop a candidate.

#### Scenario: A quote that is not in the stretch
- **WHEN** the stub model lists a choice that no record holds, with a quote whose spacing differs from the transcript
- **THEN** one `proposal` of type `decision` is written, with the model's words as the quote

#### Scenario: A choice with no quote
- **WHEN** the stub model lists a choice that no record holds, with no quote, and another with an empty quote
- **THEN** one `proposal` of type `decision` is written for each, with its summary as the quote and no text of the stretch

### Requirement: The Inbox reader maps an answered batch card to a confirm
`context-inbox read` SHALL match an answered card of a linked thread against the first line of the batch card of each proposal of the run, and SHALL write a `confirm` by `owner` that names the proposal, with the note as `why`. Keep as it is SHALL give `keep` true and `output` `none`; each keep that makes an output SHALL give `keep` true and that output; drop SHALL give `keep` false. A batch card SHALL count as matched, so it is never the fault of a card that matches nothing.

#### Scenario: A keep card becomes a confirm
- **WHEN** the owner sends "keep as it is" on the batch card of a waiting proposal
- **THEN** one `confirm` by `owner` names the proposal with `keep` true and `output` `none`, and the proposal no longer waits

#### Scenario: A card that makes a rule
- **WHEN** the owner sends "keep, and make it a rule" with a note
- **THEN** the `confirm` holds `keep` true, `output` `rule` and the note as `why`

#### Scenario: A drop card
- **WHEN** the owner sends "drop" on a batch card
- **THEN** the `confirm` holds `keep` false

#### Scenario: A batch card is no fault
- **WHEN** the reader reads an answered batch card
- **THEN** it writes no `status` fault and exits 0

### Requirement: An answer in the owner's own words gives the type
When the owner answers a batch card in their own words, the reader SHALL write a `confirm` with `keep` true and the words as `why`, and with `type` set when the words name one of `want`, `like`, `correction`, `decision` or `claim`.

#### Scenario: A card answered in the owner's own words
- **WHEN** the owner answers a batch card of an `unsure` proposal with the words "this is a like"
- **THEN** the `confirm` holds `keep` true, `type` `like` and the words as `why`

# Spec Delta

## ADDED Requirements

### Requirement: ask asks the four tests of each item
`context-send ask` SHALL take, in each item of its file, the answers of the four tests as `tests`, an object with the keys `new`, `shape`, `weight` and `fork`, and the parts as `topic`, `shows_file` (the path of a file that holds one fenced block), `cost`, and `leads` on each choice. It SHALL refuse a round with an item that the checks of a question refuse, an item with no `tests` among them, before it writes or sends, and SHALL name the item and the test on standard error.

#### Scenario: An item with no answers is refused
- **WHEN** a session runs `ask --file round.json` and the second item of the file holds no `tests`
- **THEN** the exit code is 1, the log holds no new question, Plannotator received no call, and standard error names `item 2` and the four tests

#### Scenario: An item names its shows file
- **WHEN** a session runs `ask` with an item that holds `shape` as `yes` and `shows_file` with the path of a file of one Mermaid block
- **THEN** the new question record holds that block as `shows`, and no path of the file

#### Scenario: An item whose shows file does not exist
- **WHEN** a session runs `ask` with an item whose `shows_file` names no file
- **THEN** the exit code is 2, the log holds no new question, and Plannotator received no call

### Requirement: ask sends an explained question as a section above its card
`context-send ask` SHALL send each question of the round in the form that `context-print cards` gives: a question with at least one yes as a section above its card, and the questions with four answers of `no` together under the heading `Quick questions`, after the sections. A round SHALL stay one message under one key, with the words of `--intro-file` first.

#### Scenario: A question with one yes goes out as a section
- **WHEN** a session runs `ask` with one item that answers the four tests, `new` as `yes`, with an `topic` text
- **THEN** Plannotator received one message whose body holds a heading with the first line of the question, a paragraph that opens with the bold words `What this is about.` and holds the `topic` text, and then the `:::question` block
- **AND** the log holds the question and one `status` `sent` for it

#### Scenario: Each yes adds its part to the section
- **WHEN** a session runs `ask` with one item with four answers of `yes`, an `topic` text, a shows file of one fenced block, a `cost` text and a `leads` text on each choice
- **THEN** the body of the message holds, above the card and in this order, the paragraph on what the question is about, the fenced block, the paragraph on what a wrong pick costs, and one line for each choice on what it leads to

#### Scenario: The sections come first and the quick questions together
- **WHEN** a session runs `ask --intro-file intro.md` with three items, the first and the third with four answers of `no` and the second with a yes
- **THEN** Plannotator received one message whose body holds the text of `intro.md`, then the section of the second question, then the heading `Quick questions`, then the cards of the first and the third question

### Requirement: The opener of a design level says what the level before settled
At Architecture design, Program design, and Slices and tests, the opener SHALL hold, after the diagram, the heading `Settled at <level before>` with one line for each decision and each answered question of the scope of that level that the log holds since the newest `stage` record `Intake` of the Idea phase and that no later record replaced: the first line of its question, its pick or answer cut at 160 characters, and who decided. It SHALL then hold one fixed sentence on what the level settles.

#### Scenario: The opener of Architecture design lists what Product design settled
- **WHEN** a session runs `stage "Architecture design"` in a run whose log holds, since its newest `stage` record `Intake` of the Idea phase, one question of the scope `product` that the owner answered and one decision of the agent of that scope
- **THEN** the body of the opener holds the diagram, then the heading `Settled at Product design` with two lines, one that names the owner and one that names the agent, each with the first line of its question and its answer or pick
- **AND** the body then holds the sentence on what Architecture design settles

#### Scenario: What a line of the list holds
- **WHEN** the log holds, since its newest `stage` record `Intake` of the Idea phase and in the scope `product`, a decision that a later decision replaced, a question that is still open, and a card that the owner answered with two picks, and a session runs `stage "Architecture design"`
- **THEN** the list holds one line for the later decision and none for the replaced decision or for the open question, and the line of the card holds both picks with `; ` between them

#### Scenario: A level before that settled nothing new
- **WHEN** a session runs `stage "Program design"` in a run whose log holds no decision and no answered question of the scope `architecture` since its newest `stage` record `Intake` of the Idea phase
- **THEN** the body of the opener holds, after the diagram, one sentence that says that nothing new was settled at Architecture design, and no list

#### Scenario: A list past twelve lines goes into an attached file
- **WHEN** a session runs `stage "Slices and tests"` in a run whose log holds fourteen decisions of the scope `program-design` since its newest `stage` record `Intake` of the Idea phase
- **THEN** the body of the opener says that fourteen decisions were settled and holds no line of the list, and the message carries one attachment, a file under the run folder that holds the fourteen lines

#### Scenario: An opener with Plannotator off prints the list and the words
- **WHEN** a session runs `stage "Architecture design" --file words.md` in a repo with `global.plannotator: off`
- **THEN** standard output holds the line of the stage names with the current one in square brackets, then the list of what Product design settled, then the text of `words.md`

### Requirement: The checklist of a cut run names its parts
In a run whose log holds a `part` event, the checklist SHALL hold one step `Part <n>: <name of the change>`, done, for each part that ended with an `ended` event of the step `ship`, then the steps of the part in work, then one step `Part <n>`, to do, for each part to come. Only the events and the `stage` records after the newest such `ended` event SHALL count for the part in work.

#### Scenario: A later part of a cut run
- **WHEN** the command sends a message in a run whose log holds the `part` event of part 1 of 3 of the change `first-change`, the `started` and `ended` events of the four steps of that part, and then one `started` event of the step `idea`
- **THEN** the send holds six steps: `Part 1: first-change` done, `Idea` doing, `Build`, `Verify` and `Ship` to do, and `Part 3` to do

#### Scenario: A run with no part event keeps its list
- **WHEN** the command sends a message in a run whose log holds no `part` event and one `started` event of the step `idea`
- **THEN** the send holds the four steps `Idea`, `Build`, `Verify` and `Ship`, and no step of a part

### Requirement: The parts of a cut run fold before the slices
When the checklist of a cut run passes twelve steps, the command SHALL first fold the parts that ended into one step `Parts <first> to <last>`, done, and the parts to come into one step of that form, to do, and SHALL apply the folds of the slices only while the list still passes twelve.

#### Scenario: A cut run past twelve steps folds its parts
- **WHEN** the command sends a message in the build of part 3 of 5 of a cut run, with nine slices of which none is done
- **THEN** the send holds the step `Parts 1 to 2`, done, and the step `Parts 4 to 5`, to do, and no step for a single other part

### Requirement: The command withdraws the card of a question that was settled outside the Inbox
Every message that the command sends SHALL name, in its list `supersedes`, the card of each question of the run that holds a `status` `sent` with a card of the thread, that an answer from outside the Inbox settled or that was dropped, and that holds no `status` `withdrawn`. After a send that Plannotator took, the command SHALL write one `status` `withdrawn` for each such question.

#### Scenario: A question answered in the chat
- **WHEN** a question of the run holds a `status` `sent` with the card `msg_1/q-1`, an `answer` that the session recorded from the chat, and the session runs `say --file note.md`
- **THEN** the message that Plannotator received holds `msg_1/q-1` in its list `supersedes`, and the log holds one new `status` `withdrawn` for that question

#### Scenario: A dropped question
- **WHEN** a question of the run holds a `status` `sent` with the card `msg_1/q-2` and a `status` `dropped`, and the session sends the opener of a stage
- **THEN** the opener holds `msg_1/q-2` in its list `supersedes`, and the log holds one new `status` `withdrawn` for that question

#### Scenario: The ids of the caller go with the list
- **WHEN** a question that was answered in the chat holds the card `msg_1/q-1`, and the session runs `say --file note.md --supersedes msg_2/q-9`
- **THEN** the message holds both `msg_1/q-1` and `msg_2/q-9` in its list `supersedes`

#### Scenario: A printed message withdraws nothing
- **WHEN** a question that was answered in the chat holds a card, and the session runs `say --file note.md --print`
- **THEN** Plannotator received no call, the log holds no `status` `withdrawn`, and the next message that is sent names the card

#### Scenario: A card is withdrawn only once
- **WHEN** the session then sends a second message with `say`
- **THEN** that message holds no list `supersedes`, and the log holds no second `status` `withdrawn`

#### Scenario: An answer that came from the Inbox withdraws nothing
- **WHEN** a question of the run holds a `status` `sent` and an `answer` that `context-inbox read` wrote from the card, and the session sends a message
- **THEN** the message holds no list `supersedes`, and the log holds no `status` `withdrawn`

### Requirement: A refused withdrawal is not tried again
When Plannotator refuses the list `supersedes` of a message with the code `invalid_supersedes` and takes the message with no list, as the requirement Refused supersedes refs never stop a message says, the command SHALL write for each card that it added to the list itself a `status` `withdrawn` whose `ref` says that the withdrawal was refused, so that no later send names the card again.

#### Scenario: Plannotator refuses the list of withdrawn cards
- **WHEN** Plannotator refuses a message that names a card in `supersedes`, which the command added for a question settled outside the Inbox, with the code `invalid_supersedes`
- **THEN** the command sends the message again with no list, the exit code is 0, one line on standard error says that the withdrawal was refused, and the log holds one `status` `withdrawn` for the question whose `ref` says that it was refused
- **AND** a later send names that card no more

### Requirement: A question that replaces an open question names its card
When an item of `ask` replaces a question of the run that holds a `status` `sent` with a card of the thread and no `status` `withdrawn`, the block of the new question SHALL hold a line `Replaces: <message id>/<key>` with that card, and after a send that Plannotator took the command SHALL write one `status` `withdrawn` for the replaced question.

#### Scenario: The block of a replacing question
- **WHEN** a session runs `ask` with one item whose `replaces` names an open question that was sent as the card `msg_1/q-1`, with the same first line as that question
- **THEN** the exit code is 0, the block of the new question in the message holds the line `Replaces: msg_1/q-1`, and the log holds one `status` `withdrawn` for the replaced question

## MODIFIED Requirements

### Requirement: A stage opener goes out where the phase has one
At a stage that has an opener, `context-send stage` SHALL send one message after the record: a Mermaid diagram of the stages of the phase in order, the stages before the named one marked as done and the named one as current, then what the level before settled, then the text of `--file <text file>` when given. The stages with an opener SHALL be the four design levels of the Idea phase, Intake of the build, Mechanical checks of verify, and Final review of Ship. An opener SHALL stop nothing.

#### Scenario: A design level opens
- **WHEN** a session runs `stage "Architecture design"` in a run whose newest `started` event has the step `idea`
- **THEN** the log holds one new `stage` record with that name, and Plannotator received one message whose body holds a Mermaid diagram with the eight stages of the Idea phase, Intake, Facts and Product design marked as done and Architecture design marked as current
- **AND** standard output holds one line with the word `stage`, the message id and the id of the record

#### Scenario: Words after the diagram
- **WHEN** a session runs `stage "Program design" --file words.md`
- **THEN** the body of the opener holds the diagram first and the text of `words.md` after it

#### Scenario: An opener with Plannotator off
- **WHEN** a session runs `stage "Product design"` in a repo with `global.plannotator: off`
- **THEN** the log holds the `stage` record, and standard output holds one line that names the stages of the phase in order with the current one in square brackets

#### Scenario: The build opens
- **WHEN** a session runs `stage Intake` in a run whose newest `started` event has the step `build`
- **THEN** Plannotator received one opener whose diagram holds the six stages of the build with Intake marked as current

#### Scenario: A pass of verify opens
- **WHEN** a session runs `stage "Mechanical checks"` twice in one verify run, once for each pass
- **THEN** Plannotator received two openers, each with the five stages of verify and Mechanical checks marked as current

#### Scenario: Ship opens
- **WHEN** a session runs `stage "Final review"` in a run whose newest `started` event has the step `ship`
- **THEN** Plannotator received one opener whose diagram holds the four stages of Ship with Final review marked as current

### Requirement: The command builds the checklist of the thread
Every message that the command sends SHALL carry the whole checklist of the thread. Before the first stage of the build it SHALL hold the steps `Idea`, `Build`, `Verify` and `Ship`. From the first stage of the build it SHALL hold `Idea`, one step `Build: S<n>` for each slice of `design.md`, `Verify` and `Ship`. A step of a phase SHALL be `doing` from the `started` event of its step and `done` from its `ended` event. In a cut run these SHALL be the steps of the part in work.

#### Scenario: Before the build
- **WHEN** the command sends a message in a run whose only `started` event has the step `idea`
- **THEN** the send holds four steps, `Idea` as `doing` and `Build`, `Verify` and `Ship` as `todo`

#### Scenario: The first stage of a build
- **WHEN** the command sends the opener of a build of a change with four slices
- **THEN** the send holds seven steps: `Idea` done, `Build: S1` to `Build: S4` to do, and `Verify` and `Ship` to do

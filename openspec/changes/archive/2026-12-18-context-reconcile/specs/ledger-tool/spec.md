## REMOVED Requirements

### Requirement: The tool is one script run by its path
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: Every write is in the strict form
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A ledger starts with init
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A question is written before it is shown, with both predictions
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: Each entry holds a type
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: An owner answer holds its why
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A choice of the agent is an entry
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: An answer writes its thoughts, evidence and outcome document
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: An evidence path is relative to the ledger
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The idea changes with its history
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A run takes a new name
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The state of a run is `event` records, written by `context-record add event` and read by `context-print resume`.

### Requirement: Nothing is deleted
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A hand edit of the ledger is found
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The check finds a broken ledger
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The check finds a broken history
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: Claims are written with git facts
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A claim is a `claim` record, written by `context-record add claim` and checked by `context-record check --claims`.

### Requirement: Claims are checked with git
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: An open ledger is rewritten in the strict form
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The tool appends the events of a run
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The state of a run is `event` records, written by `context-record add event` and read by `context-print resume`.

### Requirement: A question can go to the Inbox
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: The entry records where it was asked
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A pull reads the answers from the Inbox
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A pull keeps the rule of the why
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A lint finds ledger ids in change files
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: A question needs its background and a pro and a con per option
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The tool builds the question cards of a round
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: The place of a question is recorded
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A pull saves the thread
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A pull settles only a sent answer
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: An event names the session that wrote it
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The state of a run is `event` records, written by `context-record add event` and read by `context-print resume`.

### Requirement: A new write names the phase idea
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The state of a run is `event` records, written by `context-record add event` and read by `context-print resume`.

### Requirement: The settled command finds the open entries
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: Every new entry names its parent
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A replacing entry takes the parent of the old entry
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A ledger from before stays valid
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A replaced decision marks what it opened
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: The same answer marks nothing
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The agent keeps a marked choice with a reason
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: Every keep of an entry stays on record
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: An answer of the owner is replaced only by the owner
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A question reaches the Inbox through `context-print cards`, and its answer comes back through `context-inbox read`; no command copies a message id by hand.

### Requirement: A choice holds the reason for each option not picked
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The agent marks a choice with a doubt
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The level Slices and tests has a scope
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The tool prints the decisions file
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: The decisions command refuses an archived change
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: Each level of the decisions file opens with a table
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: A decision shows its answer, its why and what was not chosen
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: The least-confident choices stand first
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: A decision changed in the build stands in its own section
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: The decisions file follows the ledger
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: A critical mark is a record of the ledger
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: An empty or doubled mark is refused
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: A mark is dropped and not deleted
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The decisions file prints the critical behaviours
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The print of the decisions is `context-print decisions`; its form stays as today, and the requirements of the print are in the specs of the context system.

### Requirement: A ledger from before prints no block of marks
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The behaviour is held by `context-record` and the other commands of the context system, in the specs of the changes before this one.

### Requirement: The check reads the list of marks
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The lint finds a mark that names no requirement
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The lint checks the Seam lines against the seam map
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The lint checks the four sections of a new plan
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: The lint reads no line inside a code block of the design
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The checks are `context-record check` with its flags `--settled`, `--claims` and `--change`; the requirements of the checks are in the specs of the context system.

### Requirement: A criterion of the project comes from the test strategy document
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-record add critical` takes a criterion of the project's test strategy document: the requirement "The features of the changes released meanwhile run on the log" of the capability `context-skills`.

### Requirement: The tool checks a name and gives its kebab form
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print name` checks a run name and prints its kebab form: the requirement "The name print checks a run name and gives its kebab form" of the capability `context-print`.

### Requirement: A new name is checked against the names taken
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print name --new` checks the names taken: the requirement "A new name is checked against the names taken" of the capability `context-print`.

### Requirement: The run records its thread and its part
**Reason**: The ledger tool `skills/ledger/ledger.py` and `run.yaml` are removed: the context system replaces the question ledger.
**Migration**: The thread and the part of a run are `event` records of the kinds `thread` and `part` in its log: the requirement "The thread and the part of a run are events" of the capability `context-log`.

### Requirement: The tool prints the box of a pull request
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print block` prints the box from the log: the requirement "The block print gives the box of a pull request" of the capability `context-print`.

### Requirement: A multi-choice card is an entry of the ledger
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A card is a `question` of the kind `multi`: the requirement "A multi-choice card is a question of the kind multi" of the capability `context-record`.

### Requirement: A malformed multi-choice card is refused
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-record add question` refuses a malformed card: the requirement "A malformed card is refused" of the capability `context-record`.

### Requirement: A multi-choice card prints a box for none
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print cards` prints the box `None of these` last: the requirement "The cards print gives a card as a multi-choice block" of the capability `context-print`.

### Requirement: The Inbox form of a multi-choice card
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print cards` prints the `:::question-multi` block: the requirement "The cards print gives a card as a multi-choice block" of the capability `context-print`.

### Requirement: The chat form of a multi-choice card
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print cards --chat` prints the card for the chat: the requirement "The chat form of a card" of the capability `context-print`.

### Requirement: A multi-choice card is settled with its picks
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-record answer` takes the picks of a card: the requirement "A card is answered with its picks" of the capability `context-record`.

### Requirement: A pull reads the picks of a multi-choice card
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-inbox read` writes the answer of a ticked card: the requirement "A ticked card becomes an answer with its picks" of the capability `context-inbox`.

### Requirement: A multi-choice card can go to the Inbox
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The card is written with `context-record add question` and sent from the output of `context-print cards`, and the reader writes its status `sent`, as for any question.

### Requirement: A pull leaves an unclear card open
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The reader writes a fault and leaves the card open: the requirement "An unclear card stays open" of the capability `context-inbox`.

### Requirement: The check reads a multi-choice card
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The type file of `question` and `context-record check` hold the form of a card: the requirements "A multi-choice card is a question of the kind multi" and "A malformed card is refused" of the capability `context-record`.

### Requirement: The decisions file shows a multi-choice card
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-print decisions` prints a settled card: the requirement "The decisions print shows a settled card" of the capability `context-print`.

### Requirement: A multi-choice card is asked again with ask
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: A card that replaces a card is a `question` with `replaces`: the scenario "A card asked again" of the capability `context-print`.

### Requirement: A pull writes what an answer led to
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The log holds no `leads_to`: the picks of the answer name the ticked boxes, and the captures in `captures/` of the run folder hold what each tick led to, as The cards in `skills/idea/LEVELS.md` says.

### Requirement: A malformed leads-to of a pull is refused
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: The log holds no `leads_to`, so no call takes one.

### Requirement: A malformed detail or list of letters is refused
**Reason**: The ledger tool `skills/ledger/ledger.py` is removed: the context system replaces the question ledger.
**Migration**: `context-record add question` refuses a malformed card: the requirement "A malformed card is refused" of the capability `context-record`.

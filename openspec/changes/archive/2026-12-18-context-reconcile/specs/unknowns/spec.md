## MODIFIED Requirements

### Requirement: The Idea phase lists the unknowns
The Idea phase SHALL look for the unknowns of the idea before its first question. An unknown is a fact that the work rests on and that the session cannot state with a source yet: each written assumption, and each topic on which the session can state no claim. The first answer of the Idea phase SHALL hold an `Unknowns:` list beside the `Checked claims:` list, also when the session found no unknown, and also for a decided small change whose grill asks no question.

#### Scenario: An idea with a written assumption
- **WHEN** the idea holds the sentence "I assume that the service returns pages of 100"
- **THEN** the `Unknowns:` list of the first answer holds one line for that assumption

#### Scenario: A topic with no claim
- **WHEN** the work rests on how an outside tool behaves, and the session can state no claim on it with a source
- **THEN** the `Unknowns:` list holds one line for that topic

#### Scenario: Nothing is unknown
- **WHEN** the Idea phase finds no unknown
- **THEN** the first answer holds the `Unknowns:` list with the one word `none`

#### Scenario: A decided small change
- **WHEN** the Idea phase runs on a small change that holds no open decision
- **THEN** its first answer holds the `Unknowns:` list, and the log of the run holds each line as a claim

### Requirement: An unknown is written as a guess before its lookup
The session SHALL write each line of the list into the log before it looks the line up, as a `claim` record with the mark `open` that states the guess of the session. After the lookup a later `claim` record that names the guess SHALL hold the mark `true` or `false` and its source. A fact that the session learned by a read, with no guess before it, is no unknown: its claim holds its mark and its source from the start, and the list holds no line for it.

#### Scenario: The guess comes first
- **WHEN** the session does not know whether a released config holds an old key
- **THEN** the log holds the claim "No released config holds the old key" with the mark `open` before any lookup of it

#### Scenario: The lookup settles the guess
- **WHEN** the lookup of that claim finds a released config that holds the old key
- **THEN** a later claim that names it holds the mark `false` and the file and the line that show it

#### Scenario: A fact learned by a read
- **WHEN** the session learns the test command of the repo by reading a file of the repo, and held no guess on it before that read
- **THEN** the log holds that claim with its mark and that file as its source from the start, never with the mark `open`, and the `Unknowns:` list holds no line for it

### Requirement: The write stage settles each unknown that it meets
The write stage SHALL settle each unknown that it meets before it writes the change, as the grill does. It SHALL write the unknown into the log as a claim with the mark `open` before its lookup.

#### Scenario: A new unknown in the write stage
- **WHEN** the write stage meets a fact that the design rests on, that no claim of the log states, and that the session cannot state with a source yet
- **THEN** it writes the fact as a claim with the mark `open`, and settles it before it writes the change

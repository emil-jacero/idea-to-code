# unknowns Specification

## Purpose

Defines the unknowns of a piece of work: what an unknown is, the list that the Idea phase writes, how each line of it is settled, and when the research on one line stops, so that a plan rests on facts with a source and not on guesses.

## Requirements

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
- **THEN** its first answer holds the `Unknowns:` list, and the ledger of the run holds each line as a claim

### Requirement: An unknown is written as a guess before its lookup
The session SHALL write each line of the list into the ledger before it looks the line up, as a claim with the mark `open` that states the guess of the session. After the lookup the claim SHALL hold the mark `true` or `false` and its source. A fact that the session learned by a read, with no guess on it before that read, is not an unknown: its claim SHALL hold its mark and its source from the start, never the mark `open`, and the `Unknowns:` list SHALL hold no line for it.

#### Scenario: The guess comes first
- **WHEN** the session does not know whether a released config holds an old key
- **THEN** the ledger holds the claim "No released config holds the old key" with the mark `open` before any lookup of it

#### Scenario: The lookup settles the guess
- **WHEN** the lookup of that claim finds a released config that holds the old key
- **THEN** the claim holds the mark `false` and the file and the line that show it

#### Scenario: A fact learned by a read
- **WHEN** the session learns the test command of the repo by reading a file of the repo, and held no guess on it before that read
- **THEN** the ledger holds that claim with its mark and that file as its source from the start, never with the mark `open`, and the `Unknowns:` list holds no line for it

### Requirement: Each unknown is settled by a read, a research run or an experiment
The session SHALL settle each unknown. It SHALL read the repo, the tools or the docs where that gives a source. Where reading gives none, it SHALL start a research run. Where an experiment can run and the answer is not clear from reading, it SHALL run the experiment: a prototype or a runnable check. With `repo.side_steps` set to `off`, the session SHALL start no research run and no experiment, and SHALL put each unknown that reading does not settle to the owner as a question.

#### Scenario: Reading settles it
- **WHEN** a file of the repo answers an unknown
- **THEN** its claim holds the mark and that file and line as its source, and no side step starts for it

#### Scenario: Reading does not settle it
- **WHEN** no file of the repo and no doc at hand answers an unknown on an outside service
- **THEN** the session starts a research run for it, in a folder of the run

#### Scenario: An experiment can run
- **WHEN** an unknown is what a library does at run time, and a small program can show it
- **THEN** the session runs a runnable check, and the claim names the folder of that check as its source

#### Scenario: Side steps are off
- **WHEN** `repo.side_steps` is `off` and reading does not settle an unknown
- **THEN** no research run and no prototype starts, and the grill puts the unknown to the owner as a question

### Requirement: The research on one unknown stops at a source
An unknown SHALL count as settled when the session can state its claim with a source. When the sources of a lookup conflict, the session SHALL make one more pass on that unknown. When that pass does not settle it, the claim SHALL keep the mark `open`, the session SHALL start no further pass, and the grill SHALL put the unknown to the owner.

#### Scenario: A source is found
- **WHEN** a research note states the claim of an unknown and cites its source
- **THEN** the claim holds its mark and the folder of the note, and no further research starts on that line

#### Scenario: The sources conflict
- **WHEN** a research note marks the claim of an unknown as not settled, because two sources disagree
- **THEN** the session starts one more research run on that line

#### Scenario: The second pass does not settle it
- **WHEN** the second pass on an unknown ends with no source for its claim
- **THEN** the claim keeps the mark `open`, no third pass starts, and the grill asks the owner

### Requirement: The write stage settles each unknown that it meets
The write stage SHALL settle each unknown that it meets before it writes the change, as the grill does. It SHALL write the unknown into the ledger as a claim with the mark `open` before its lookup.

#### Scenario: A new unknown in the write stage
- **WHEN** the write stage meets a fact that the design rests on, that no claim of the ledger states, and that the session cannot state with a source yet
- **THEN** it writes the fact as a claim with the mark `open`, and settles it before it writes the change

### Requirement: One file holds the rule of the unknowns
One file of the plugin, `skills/grilling/UNKNOWNS.md`, SHALL hold the rule of the unknowns: what an unknown is, the list, how a line is settled, and when the research on a line stops. The Idea skill, its write stage and the grilling skill SHALL each name that file where they settle a fact.

#### Scenario: A text of the flow settles a fact
- **WHEN** `skills/idea/SKILL.md`, `skills/idea/WRITE.md` and `skills/grilling/SKILL.md` are read
- **THEN** each one names `UNKNOWNS.md`, and the rule on when the research on a line stops stands in that file only

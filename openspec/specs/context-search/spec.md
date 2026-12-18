# context-search Specification

## Purpose

The search finds earlier records that may say the same thing as a new text, in this run or in another run of the project. It only suggests: nothing in the system acts on a match.

## Requirements

### Requirement: A search ranks records by keywords

`context-search find` SHALL rank the records of the log by the words they share with the given text, with light stemming, and print one line per hit, best first, as `<id> <run> <type> <score> <summary or first words>`. It MUST read the text from standard input when the argument is left out.

#### Scenario: A repeat in other words is found
- **WHEN** the log holds a `like` that says "use the writing-for-agents skill when writing skills" and the search runs on "invoke writing-for-agents once more and review the skills"
- **THEN** the first line names that `like`

#### Scenario: Words with a shared stem match
- **WHEN** the log holds a record with the word "reviewing" and the search text holds "reviews"
- **THEN** the record is a hit

#### Scenario: The best hit is first
- **WHEN** two records share words with the text and one shares more
- **THEN** the record that shares more is on the first line, with a score at least as high as the second

#### Scenario: The text comes from standard input
- **WHEN** the text is left out of the call and is given on standard input
- **THEN** the hits are those of the same text given as the argument

#### Scenario: No hit
- **WHEN** no record shares a word with the text
- **THEN** the command prints nothing and exits 0

### Requirement: A search reads the words that a record holds

A search SHALL index the quote, the summary, the tags and the text fields that the type file of each record marks as searchable. It MUST keep the owner's original words searchable beside the summary, so that a word that the summary dropped still finds the record.

#### Scenario: A word of the quote that the summary dropped
- **WHEN** a proposal has the quote "always run the writing-for-agents skill" and the summary "analysis of skill structure"
- **THEN** a search on "writing-for-agents" finds the proposal

#### Scenario: A field that the type file marks
- **WHEN** a decision holds a word only in its `reason` field, which its type file marks as searchable
- **THEN** a search on that word finds the decision

#### Scenario: A field that the type file does not mark
- **WHEN** a record holds a word only in a field that its type file does not mark as searchable
- **THEN** a search on that word does not find the record

### Requirement: A search covers this run or every run of the project

`context-search find` SHALL search the log of the run given by `--run`, and with `--all` it MUST search the log of every run folder of the project and print the run of each hit.

#### Scenario: This run only
- **WHEN** an earlier run holds the matching record and the search runs without `--all`
- **THEN** it prints nothing

#### Scenario: Every run
- **WHEN** the same search runs with `--all`
- **THEN** it prints that record with the name of its run

### Requirement: A search can be narrowed by type and by count

`context-search find` SHALL print at most the number of hits given by `--limit`, five when the option is left out, and with `--type` it MUST print only records of the types named, and the option MAY be repeated.

#### Scenario: The default limit
- **WHEN** eight records match and no limit is given
- **THEN** five lines are printed

#### Scenario: A given limit
- **WHEN** the search runs with `--limit 2`
- **THEN** two lines are printed

#### Scenario: A type filter
- **WHEN** a `decision` and a `question` both match and the search runs with `--type decision`
- **THEN** only the decision is printed

### Requirement: A rerank picks the matches among the top hits

With `--rerank`, `context-search find` SHALL send the top 20 keyword hits to the model command in one call, and print only the picks of the model, at most five, each marked `may repeat`.

#### Scenario: The model picks among the hits
- **WHEN** the stub model command picks two of 20 hits
- **THEN** the output holds two lines, each marked `may repeat`

#### Scenario: The model picks none
- **WHEN** the stub model command answers that no hit matches
- **THEN** the command prints nothing and exits 0

#### Scenario: The model gets the text on standard input
- **WHEN** the search text holds shell characters such as a quote and a dollar sign
- **THEN** the stub model command receives the text unchanged on standard input, and no part of it runs as a command

### Requirement: A rerank with no model falls back to keywords

When the model command is off, `context-search find --rerank` MUST print the keyword hits, say in one line that the rerank is off, and exit 0.

#### Scenario: The model is off
- **WHEN** no model command is set and `claude` is not on the path, and the search runs with `--rerank`
- **THEN** the keyword hits are printed, one line says that the rerank is off, and the command exits 0

#### Scenario: The model command fails
- **WHEN** the model command exits with an error
- **THEN** the keyword hits are printed with the same line, and the command exits 0

### Requirement: A search only suggests

`context-search find` MUST write nothing to the log or to any file, and a hit MUST enforce nothing. A call with no run folder SHALL exit 2.

#### Scenario: The log is unchanged
- **WHEN** a search with `--rerank` runs
- **THEN** the log file is byte for byte as before

#### Scenario: Search with no run folder
- **WHEN** the search runs with a `--run` that is no folder
- **THEN** the command exits 2

#### Scenario: An unknown option
- **WHEN** the search runs with an option that it does not have
- **THEN** the command exits 2

### Requirement: The batch card shows a May repeat line

`context-print batch` SHALL search the records of the project for each waiting proposal, and when the search finds an earlier record, the card of that proposal MUST hold a line `May repeat` that says what the earlier record is and in which run it was written. A card with no earlier record holds no such line.

#### Scenario: A proposal that repeats an earlier record
- **WHEN** a waiting proposal has a quote that shares its key words with a `like` of an earlier run
- **THEN** its card holds a `May repeat` line that names that `like` and its run

#### Scenario: A proposal with no earlier record
- **WHEN** a waiting proposal shares no words with any other record
- **THEN** its card holds no `May repeat` line

#### Scenario: A proposal does not repeat itself
- **WHEN** the only record that matches a proposal is the proposal itself
- **THEN** its card holds no `May repeat` line

### Requirement: An earlier record counts when it shares two words

The search of `context-print batch` SHALL call no model. An earlier record SHALL count for a `May repeat` line only when it shares at least two words with the proposal, after the common words of a fixed list (such as `the`, `this` and `and`) are set aside before any word is reduced to its stem. No `proposal` record SHALL count as an earlier record.

#### Scenario: One shared word is no repeat
- **WHEN** a waiting proposal shares only one word with a `like` of an earlier run
- **THEN** its card holds no `May repeat` line

#### Scenario: A common word is not counted
- **WHEN** a waiting proposal "remove this table" and a `like` "keep this table" of an earlier run share only the word `table` and the common word `this`
- **THEN** its card holds no `May repeat` line

#### Scenario: Another proposal is never named
- **WHEN** a waiting proposal shares two words with another waiting proposal and with no other record
- **THEN** its card holds no `May repeat` line

### Requirement: The transcript net looks up recorded choices with the search

`context-propose transcript` SHALL ask the search whether a candidate choice is already recorded, among the `decision` and `question` records of the run, and MUST drop a candidate that the search picks. Code, not the model, decides this, and each other candidate becomes a proposal.

#### Scenario: A choice that is recorded in other words
- **WHEN** the stub model lists a candidate whose words match a `decision` of the run and the stub rerank picks that decision
- **THEN** no proposal is written for the candidate

#### Scenario: A choice that is not recorded
- **WHEN** the search picks no record for a candidate
- **THEN** one proposal of the type `decision`, by `model`, is written for it

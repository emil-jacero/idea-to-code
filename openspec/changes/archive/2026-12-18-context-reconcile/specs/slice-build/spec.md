## MODIFIED Requirements

### Requirement: The entry of a design flaw names its parent
When the build writes the question for a design flaw, it SHALL name in `opened_by` the decision of the plan that the flaw puts in question, or the record of the idea when the flaw names no decision.

#### Scenario: A flaw in a decision of the plan
- **WHEN** a writer hands back a design flaw that puts a decision of the plan in question, and the build writes its entry
- **THEN** the question names that decision in `opened_by`

#### Scenario: A flaw that names no decision
- **WHEN** a writer hands back a design flaw that no decision of the log covers
- **THEN** the question names the record of the idea in `opened_by`

### Requirement: The owner's answers bind the writers
A decision of `decisions.md` that the owner answered SHALL bind the writers. A writer that cannot keep such an answer SHALL stop and hand it back as an owner decision, and the session SHALL ask the owner. An answer that changes the decision SHALL be a `question` record of the log, with the owner's answer, that replaces the earlier record. A choice of the agent SHALL be a default that a writer may depart from.

#### Scenario: An answer that the code cannot keep
- **WHEN** a code writer finds that it cannot keep an answer of the owner in `decisions.md`
- **THEN** it hands back a question in the form of the grilling skill, and writes no code that departs from the answer

#### Scenario: The briefs say which decisions bind
- **WHEN** the two writer briefs are read
- **THEN** each says that the owner's answers bind and that a choice of the agent is a default

### Requirement: A departure from a choice of the agent is recorded
The report of a writer SHALL hold a section `Departures`: for each choice of the agent that it departed from, the decision in the words of `decisions.md`, the new choice and why. For each departure, the session SHALL write a `decision` record with `context-record add decision`, with `--phase build`, `--by agent` and `--replaces` the id of that choice, SHALL print `decisions.md` again with `context-print decisions`, and the code commit of the slice SHALL carry `decisions.md`.

#### Scenario: A writer keeps the runner in another file
- **WHEN** the report of a code writer holds a departure from the choice of the agent on the file of a function
- **THEN** the log of the run holds a new `decision` record of the phase `build` that replaces that choice, `decisions.md` names it under its section of what changed in the build, and the code commit of the slice holds `decisions.md`

#### Scenario: A report with no departure
- **WHEN** the report of a writer holds no departure
- **THEN** the session writes no record for a departure, and its section `Departures` says none

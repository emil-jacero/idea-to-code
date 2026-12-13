## MODIFIED Requirements

### Requirement: A behaviour is critical by one of four criteria
A behaviour SHALL be critical only when it meets one of four criteria: money, lost data, security or a public contract, or a criterion of the project that the test strategy document of the repo names under `## Criteria of a critical behaviour`. The text of the levels SHALL hold one sentence for each of the four criteria, and SHALL say that a repo may add its own criteria in its test strategy document. The session SHALL mark a behaviour for no other reason.

#### Scenario: Money
- **WHEN** a behaviour moves, charges, refunds or computes an amount of money
- **THEN** it is critical by the criterion money

#### Scenario: Lost data
- **WHEN** a fault in a behaviour destroys or corrupts stored data, or loses a write
- **THEN** it is critical by the criterion lost data

#### Scenario: Security
- **WHEN** a behaviour decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path
- **THEN** it is critical by the criterion security

#### Scenario: A public contract
- **WHEN** code or people outside the repo rely on the form of a behaviour, such as a public API, a command with its options and exit codes, a file format or a config key
- **THEN** it is critical by the criterion public contract

#### Scenario: The text names the four criteria
- **WHEN** the text of the levels is read
- **THEN** it holds one sentence for each of the four criteria, says that the test strategy document may add criteria of the project, and says that a behaviour is marked for no other reason

#### Scenario: A criterion of the project
- **WHEN** the test strategy document of a repo names the criterion `destructive operation`, and a change holds a requirement that deletes resources outside the repo
- **THEN** the session may mark that requirement with the criterion `destructive operation`

### Requirement: Program design works through four topics
At the level Program design, the session SHALL work through four topics, each leaving its result in the plan: interfaces, libraries, errors, and layout and names. Each topic SHALL have a switch under `repo.program_design`. When a topic is off, the session SHALL decide each point of it alone and ask the owner nothing on it, except a decision of the owner's five kinds, which SHALL still go to the owner. It SHALL still record each choice in the ledger and leave the topic's result in the plan.

#### Scenario: The text names the four topics and their results
- **WHEN** the text of the levels is read
- **THEN** it names the interface sheet as the result of the topic interfaces, the Libraries section of the design as the result of libraries, the errors on the interface sheet as the result of errors, and choices in the ledger as the result of layout and names

#### Scenario: A topic that is off
- **WHEN** `repo.program_design.layout_and_names` is `off`, and a point of layout has two real options
- **THEN** the session records the point as a choice of its own and asks the owner nothing on it

#### Scenario: A library new to the repo with libraries off
- **WHEN** `repo.program_design.libraries` is `off`, and the change needs a library for dates that the repo does not have
- **THEN** the session asks the owner one question on that library, with its library sheet, as it does with the topic on

#### Scenario: The text names the switches
- **WHEN** the text of the levels is read
- **THEN** it names the switch of each topic under `repo.program_design`, says that a topic that is off is decided by the session alone, and says that a point of the five kinds of decision of the owner still goes to the owner

# Spec Delta

## ADDED Requirements

### Requirement: A question holds its background, its pros and cons and its stakes
Each entry of the ledger that is a question put to the owner SHALL hold a background of one to three sentences, a pro and a con for each option, and, when the question stops the run or holds up work, its stakes and what it stops or holds up. A question block in the Inbox and a question in the chat SHALL be built from these fields. An entry written before these fields existed SHALL stay valid.

#### Scenario: A question with its background
- **WHEN** explore puts a question with two options to the owner
- **THEN** the entry holds the background, and a pro and a con for each of the two options, written before the question was shown

#### Scenario: An entry from before the fields
- **WHEN** the check of the ledger runs on a ledger whose settled entries hold no background
- **THEN** the check passes

# Spec Delta

## ADDED Requirements

### Requirement: The rule of one question per message holds in the chat
The rule of the grilling skill that a message holds one question SHALL name the chat as its scope. For the Inbox, the same sentence SHALL name the round of the inbox skill: the questions of a round that can be asked now go in one Inbox message.

#### Scenario: A grill in the chat
- **WHEN** a grill runs with Plannotator off and three questions can be asked now
- **THEN** the session asks them in three messages, one after the other

#### Scenario: A grill in the Inbox
- **WHEN** a grill runs with Plannotator on and three questions can be asked now
- **THEN** the session sends one Inbox message with three question blocks, and the rule of the grilling skill does not read against it

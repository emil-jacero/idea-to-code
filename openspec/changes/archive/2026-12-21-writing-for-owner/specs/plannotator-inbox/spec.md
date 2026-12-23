# Spec Delta

## ADDED Requirements

### Requirement: The inbox skill points at the skill on writing for how a message is worded
The `inbox` skill SHALL say where each message of a run goes and which command sends it, and SHALL hold the forms that the send command and Plannotator fix. For how a message is worded (its reader, its level, its length and the background of a question) it SHALL point at the skill `writing-for-owner` and SHALL hold no rule of its own.

#### Scenario: The wording of a message stands in the other skill
- **WHEN** the file `skills/inbox/SKILL.md` is read
- **THEN** it says where each message of a run goes and which command sends it, and for the reader, the level, the length and the background of a question it points at the skill `idea-to-code:writing-for-owner`

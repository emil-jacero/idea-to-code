## REMOVED Requirements

### Requirement: Harness-neutral tool names
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenario of a failing check no longer holds.
**Migration**: The rule is added again under the name "Skill text names a harness tool beside its role", with no tree check. Verify's reader reads the skill text against it.

## ADDED Requirements

### Requirement: Skill text names a harness tool beside its role
The skill text SHALL name a harness mechanism by its role: a fresh sub-agent with a clean context, loading a skill, a question dialog. Where the text names a tool, it SHALL name the tool of each supported harness, in parentheses.

#### Scenario: A named tool has its counterpart beside it
- **WHEN** a skill that names `AskUserQuestion`, the Agent tool or the Skill tool is read by verify's reader
- **THEN** the matching `agy` tool stands beside it in parentheses

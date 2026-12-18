# Spec Delta

## ADDED Requirements

### Requirement: The prose words of a body are counted with a command
The pr skill SHALL name a command that counts the prose words of a body, with the box of the run and the code blocks left out. The session SHALL take the count from that command and SHALL NOT count by reading.

#### Scenario: A count before the pull request is created
- **WHEN** the session has written the body of a pull request to a file
- **THEN** it runs the command of the pr skill on that file, and its report names the number that the command printed

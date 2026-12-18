# Spec Delta

## ADDED Requirements

### Requirement: The code review of verify reports no commit title for its length
The reader of the code review SHALL report no commit for the length of its title, in a repo with commit rules of its own and in a repo with none. It SHALL still report each commit message that breaks another commit rule of the repo. The fix round SHALL put no question to the owner on the length of a title.

#### Scenario: A long title
- **WHEN** a pass of verify reads a commit whose title holds 90 characters and breaks no other commit rule
- **THEN** the pass holds no finding on that commit, and the fix round asks the owner nothing about it

#### Scenario: A title with no scope
- **WHEN** a pass of verify reads a commit whose title has no scope, in a repo whose commit rules ask for one
- **THEN** the pass holds a finding on that commit, as before

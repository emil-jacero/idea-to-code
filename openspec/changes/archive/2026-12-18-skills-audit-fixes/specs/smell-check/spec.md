# Spec Delta

## ADDED Requirements

### Requirement: A brief of the code review sets no word limit
The standards brief and the smell brief of the code review SHALL set no limit on the number of words of a reply. The form of the reply SHALL bound it: in verify the ids of the records, and outside verify each item with its place and its one-sentence why.

#### Scenario: A review of a large diff
- **WHEN** the standards brief runs on a diff that breaks one rule in thirty places
- **THEN** the reader lists each of the thirty places, and no sentence of its brief tells it to stop at a number of words

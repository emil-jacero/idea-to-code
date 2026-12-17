# Spec Delta

## ADDED Requirements

### Requirement: The owner kind scope has a definition
The grilling skill SHALL define the owner kind scope in the sentence that lists the five kinds of decision of the owner: a choice of scope is a need to drop, narrow or defer a task or a specified behaviour of the work. A choice that drops, narrows or defers none SHALL be no choice of scope.

#### Scenario: A choice that narrows a behaviour
- **WHEN** a session in a build finds that a specified behaviour can only be delivered for one of its two inputs
- **THEN** it stops and puts the choice to the owner as a choice of scope

#### Scenario: A choice that narrows nothing
- **WHEN** a session picks the file that holds a new helper, and every task and every specified behaviour is delivered in full
- **THEN** it does not stop for the owner on the ground of scope

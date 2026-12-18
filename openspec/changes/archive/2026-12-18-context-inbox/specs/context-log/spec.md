## ADDED Requirements

### Requirement: A field of a type file may be a whole number
A type file MAY give a field the type `integer`. The type check SHALL accept a whole number for such a field, and SHALL refuse any other value: a text, a number with a fraction, and true or false.

#### Scenario: A whole number is accepted
- **WHEN** an `artifact` record of kind `attachment` holds `size` 2048
- **THEN** the type check accepts the record

#### Scenario: A value that is not a whole number is refused
- **WHEN** an `artifact` record holds `size` `"2048"`, 1.5 or true
- **THEN** the type check refuses the record and names the field `size`

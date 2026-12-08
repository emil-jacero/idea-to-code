# Spec Delta

## ADDED Requirements

### Requirement: The checklist of a build holds one step per slice
With Plannotator on, the checklist of the run's thread SHALL hold one step per slice of the build, named `Build: S<n>`. A step SHALL be `doing` from the slice's first tests commit, and `done` at its code commit, with the hash of that commit in its note. The message of a closed slice SHALL carry the progress line of the build.

#### Scenario: A change with four slices
- **WHEN** the build of a change with four slices closes S2 with the code commit `abc1234`
- **THEN** the checklist shows `Build: S1` and `Build: S2` done, `Build: S2` with `abc1234` in its note, and `Build: S3` and `Build: S4` to do
- **AND** the message of the closed slice holds the progress line

### Requirement: A long build falls back to one checklist step
When the steps of the slices and the other steps of the run do not fit in the twelve steps of a checklist, the checklist SHALL hold one step `Build` in place of the steps of the slices, and its note SHALL carry the progress line.

#### Scenario: A change with too many slices
- **WHEN** the steps of the slices and the other steps of the run would pass twelve
- **THEN** the checklist holds one step `Build`, whose note holds the progress line

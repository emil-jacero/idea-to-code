## MODIFIED Requirements

### Requirement: Captures of the Idea phase wait in the run folder
A glossary term or a decision record that the owner ticks on a card of the Idea phase SHALL be written into `<run folder>/captures/`, in the form of its file. A capture of the write stage SHALL wait there too, until the write stage writes the captures. The write stage SHALL write each capture into the repo's own file and remove it from `captures/`. A decision record SHALL get its number at that write.

#### Scenario: A term is captured in the grill
- **WHEN** the owner ticks a term on a glossary card of the Idea phase
- **THEN** the term stands in a file under `<run folder>/captures/`
- **AND** the glossary file of the repo is not changed

#### Scenario: The write stage writes the captures
- **WHEN** the write stage runs for a run whose `captures/` holds a term and a decision record
- **THEN** the glossary file of the repo holds the term
- **AND** the decision record stands in the repo's ADR folder under the next free number
- **AND** `captures/` is empty

#### Scenario: A change is parked before it is built
- **WHEN** the owner parks the change at the plan gate
- **THEN** the write stage has already written the captures into the repo, and `captures/` is empty

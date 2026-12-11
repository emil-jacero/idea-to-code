## ADDED Requirements

### Requirement: The writers build from the seam map and the interface sheet
Where the design of a change holds a seam map, the brief of the test writer SHALL say that the `Seam` line of the slice names one or more rows of the seam map, and that the tests are built from the block of each such row in the interface sheet. The brief of the code writer SHALL say that the names on the sheet are the names of the code. Where the design holds no seam map, the briefs SHALL say neither.

#### Scenario: A change with a seam map
- **WHEN** the session starts a test writer for a slice of a change whose design holds a seam map and an interface sheet
- **THEN** the brief says that the `Seam` line names one or more rows of the seam map, and that the tests are built from the block of each such row in the interface sheet

#### Scenario: The code writer keeps the names of the sheet
- **WHEN** the session starts a code writer for a slice of a change whose design holds an interface sheet
- **THEN** the brief says that the names on the sheet are the names of the code

#### Scenario: A design with no seam map
- **WHEN** the session starts a writer for a slice of a change whose design holds no seam map
- **THEN** the brief names no seam map and no interface sheet, and holds the `Seam` line of the slice as an interface in words

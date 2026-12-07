## ADDED Requirements

### Requirement: Each phase document shows its stage map
Each of the five phase documents SHALL show its stage map, `diagrams/<phase>-stages.svg`, as a Markdown image with alt text, after its stage list and before its heading `## Stage 1`. `<phase>` is the file name of the document without `.md`.

#### Scenario: Each phase document shows its stage map
- **WHEN** the five phase documents under `docs/reference/` are read
- **THEN** each holds, after its stage list and before its heading `## Stage 1`, one image whose target is `../../diagrams/<phase>-stages.svg` and whose alt text is not empty
- **AND** each target file exists

### Requirement: A stage map draws the stages and loops of its phase
Each stage map SHALL be valid XML and use the light and dark colour tokens of the other diagrams. It SHALL hold one stage box per stage section of its document, in the order of the document from top to bottom, each with the name of its stage as its label. A stage whose `Runs` row starts with `Only when` SHALL be drawn dashed, and every other stage solid. Each stage map SHALL draw at least one loop of its phase as a back arrow.

#### Scenario: A stage map names every stage in order
- **WHEN** each stage map is parsed and compared with the stage sections of its document
- **THEN** it holds one stage box per stage section, labelled with the name of that stage, ordered from top to bottom as the sections are ordered

#### Scenario: Only the conditional stages are dashed
- **WHEN** the stage boxes of the five stage maps are read
- **THEN** the boxes of `Side work` of Explore, `Trouble` of Build and `Fix round` of Verify are dashed, and no other box is dashed

#### Scenario: A stage map draws a loop
- **WHEN** each stage map is parsed
- **THEN** it holds at least one loop arrow

#### Scenario: A stage map uses the colour tokens of the diagrams
- **WHEN** each stage map is parsed
- **THEN** it is valid XML, and its light and dark colour tokens are those of the other files of `diagrams/`

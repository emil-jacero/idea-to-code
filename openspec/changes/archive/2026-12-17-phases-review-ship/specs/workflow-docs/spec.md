## ADDED Requirements

### Requirement: The overview and the walkthrough name the Ship command
`docs/reference/README.md` and `workflow.html` SHALL say that Ship has a step command, `/idea-to-code:ship <change>`, and that the plugin has four step commands. Each SHALL name the order of Ship: final review, push, checks, archive, ready. `workflow.html` MAY simplify this order and SHALL NOT state a rule that `docs/reference/ship.md` contradicts.

#### Scenario: The overview names the command and the order
- **WHEN** `docs/reference/README.md` is read by verify's reader
- **THEN** it says that Ship has the command `/idea-to-code:ship <change>`, that the plugin has four step commands, and it names the order final review, push, checks, archive, ready

#### Scenario: The walkthrough names the command and the order
- **WHEN** the screen `ship` of `workflow.html` is read by verify's reader
- **THEN** it says that Ship has a command, and it names the order final review, push, checks, archive, ready

## MODIFIED Requirements

### Requirement: A stage map draws the stages and loops of its phase
Each stage map SHALL be valid XML and use the light and dark colour tokens of the other diagrams. It SHALL hold one stage box per stage section of its document, in the order of the document from top to bottom, each with the name of its stage as its label. A stage whose `Runs` row starts with `Only when` SHALL be drawn dashed, and every other stage solid. Each stage map SHALL draw at least one loop of its phase as a back arrow. The stage map of Ship SHALL draw the way back to verify as its loop.

#### Scenario: A stage map names every stage in order
- **WHEN** each stage map is parsed and compared with the stage sections of its document
- **THEN** it holds one stage box per stage section, labelled with the name of that stage, ordered from top to bottom as the sections are ordered

#### Scenario: Only the conditional stages are dashed
- **WHEN** the stage boxes of the four stage maps are read
- **THEN** the box of `Fix round` of Verify is dashed, and no other box is dashed

#### Scenario: A stage map draws a loop
- **WHEN** each stage map is parsed
- **THEN** it holds at least one loop arrow

#### Scenario: A stage map uses the colour tokens of the diagrams
- **WHEN** each stage map is parsed
- **THEN** it is valid XML, and its light and dark colour tokens are those of the other files of `diagrams/`

#### Scenario: The maps of Verify and Ship hold their stages and the way back
- **WHEN** `diagrams/verify-stages.svg` and `diagrams/ship-stages.svg` are parsed
- **THEN** the map of Verify holds five stage boxes and no box `Result gate and hand-off`, the map of Ship holds the four boxes Final review, Push and checks, Archive and Ready and merge, and the map of Ship draws a loop back to verify

### Requirement: Each phase document holds its stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are read by verify's reader
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order; `build.md` holds Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off; `verify.md` holds Intake, Mechanical checks, Reading checks, Report and verdict, Fix round; `ship.md` holds Final review, Push and checks, Archive, Ready and merge
- **AND** `verify.md` holds no stage `Repo checks`, no stage `Review` and no stage `Result gate and hand-off`

### Requirement: The four parts are named phases
`README.md`, `profiles/TEMPLATE.md`, `workflow.html`, the documents under `docs/reference/` and the files under `diagrams/` SHALL call the four large parts of the flow phases, named Idea, Build, Verify and Ship. The names `step command` and `side step` SHALL stay. The plugin SHALL have four step commands, one for each phase.

#### Scenario: The repo names the four parts as phases
- **WHEN** those files are read by verify's reader
- **THEN** each calls the four large parts phases, and `docs/reference/setup.md` still holds the words `step command`

### Requirement: The Ship document says what Ship does
`docs/reference/ship.md` SHALL describe the command `/idea-to-code:ship <change>` and four stages: Final review, Push and checks, Archive, and Ready and merge. It SHALL say that Ship archives the change after the checks of the pushed branch, then marks the draft pull request ready for review, and that Ship opens no pull request, because the draft was opened after the plan gate. It SHALL say who starts Ship, and what happens after the change is on the default branch.

#### Scenario: The Ship document names the draft and the ready mark
- **WHEN** `docs/reference/ship.md` is read by verify's reader
- **THEN** it names the command, the four stages in order, the order final review, push, checks, archive, ready for review, and says that Ship opens no pull request

#### Scenario: The Ship document says what comes after the merge
- **WHEN** `docs/reference/ship.md` is read by verify's reader
- **THEN** it holds a part on what happens after main, after its four stage sections

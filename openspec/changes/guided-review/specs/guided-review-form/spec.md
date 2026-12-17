## ADDED Requirements

### Requirement: A guided review names its thread and keeps its intent to one line
The title of every guided review that the flow sends SHALL start with the name of the run's thread and a colon, as `<Thread>: <Title>`. A review of a built change SHALL end its title with `, code`, `, tests` or `, documentation`. The intent of a guided review SHALL be one line.

#### Scenario: A title of a code review
- **WHEN** the run's thread is `Debt Skill` and the writer writes the code review of the change
- **THEN** the title starts with `Debt Skill:` and ends with `, code`

### Requirement: The text of a guided review uses only what Plannotator draws
The overview and each chapter text of a guided review SHALL hold no table, no numbered list and no fenced block. A list SHALL be a bullet list.

#### Scenario: A list in a text
- **WHEN** a writer has three open items for the overview
- **THEN** they stand as a bullet list, never as a numbered list or a table

### Requirement: A guided review names a chapter and never numbers it
A text of a guided review SHALL name a chapter by its name in quotes, and SHALL never name it by a number. The list of chapters in an overview SHALL carry no number.

#### Scenario: A pointer to a chapter
- **WHEN** the overview of a code review points the owner to the chapter of slices S5 and S6
- **THEN** it reads `Read chapter "S5 and S6" slowly` and holds no chapter number

### Requirement: The overview of a code review holds four sections
The overview of a code review SHALL hold, in this order and in 200 to 400 words, the sections `## Where the risk is`, `## What differs from the plan`, `## What is open` and `## The chapters`. The counts of verify SHALL stand in the message beside the review, not in the overview.

#### Scenario: Where the owner can stop
- **WHEN** the code review holds six chapters of code, then the plan and the records
- **THEN** the section The chapters lists each title with its added lines, and holds `You can stop here` after the sixth title

### Requirement: Where the risk is names the proof of each critical behaviour
The section Where the risk is SHALL give one bullet per critical behaviour of the change, with what could go wrong, the chapter that holds its code, and its proof: a chapter of the test review, or the words no test. A critical behaviour that no test proves SHALL also get one `> [!WARNING]` line that names its chapter.

#### Scenario: A critical behaviour with no test
- **WHEN** a change holds a critical behaviour that lives in skill text and that no test proves
- **THEN** its bullet says no test proves it, and one WARNING line names its chapter

### Requirement: Each chapter of code and tests draws the shared map
Each chapter of the code review and of the test review that holds a part of the build SHALL draw one map of the code, with the same boxes and arrows in every chapter. In the code review a box SHALL be marked new, changed or critical. In the test review a box SHALL be marked proven, or no test for a critical behaviour that no test reaches.

#### Scenario: The map of a test chapter
- **WHEN** the tests of S1 prove `pick` and no test reaches the skill text that holds the confirm of tidy
- **THEN** the map marks `pick` as proven and the skill text as no test

### Requirement: The map says its marks in words
Each marked box of a map SHALL carry its mark in words in its label, such as `issue [CRITICAL]`. Each map SHALL hold a Legend box. A fill SHALL be dark with a bright border, and an unmarked box SHALL keep the colour of the theme. The chapter text SHALL end with a list headed `How to read the map below`: one bullet per mark naming its boxes and why, and one bullet for the unmarked boxes.

#### Scenario: The map of a slice chapter
- **WHEN** slice S3 adds the command `issue`, which holds a critical behaviour
- **THEN** the map of its chapter labels that box `issue [CRITICAL]`, and the list above the map names `issue` in its bullet of the critical mark

### Requirement: The message beside a review names its kind
The first line of the message beside each guided review of a built change SHALL say in bold whether it is the Code, the Tests or the Docs review, and whether it is the first review, a review after feedback or a review of commits made after an approval.

#### Scenario: The test review after feedback
- **WHEN** the session sends the test review that follows feedback on the review at `H1`
- **THEN** the first line of its message says in bold that it is the Tests review after feedback, since `H1`

### Requirement: The ship tool cuts a built change into its review patches
The command `ship.py review --base <branch> --change <name> --out <folder> [--since <commit>]` SHALL write `code.patch`, `tests.patch` and `docs.patch` into the folder, each only when it holds a file, and `parts.json` with each part, its commits and its files. It SHALL print one line `review: <kind> <n> files` per patch, and exit 0 when it wrote a patch, 1 when nothing is left to review, and 2 on a refusal with one line on standard error that starts with `ship:`.

#### Scenario: Nothing to review
- **WHEN** the tool runs with `--since` the head
- **THEN** it writes no patch and exits 1

#### Scenario: No slice commit
- **WHEN** the branch holds no commit with the trailer `Tests-For: S1` or `Text-Only: S1`
- **THEN** the tool exits 2 with a line that starts with `ship:` and writes nothing

#### Scenario: An out folder inside the repo
- **WHEN** `--out` names a folder inside the repo
- **THEN** the tool exits 2 and writes nothing

#### Scenario: No change folder
- **WHEN** the tool runs with `--change` a name that no folder under `openspec/changes/` holds
- **THEN** the tool exits 2 with a line that starts with `ship:` and writes nothing

#### Scenario: A since that is no ancestor
- **WHEN** the tool runs with `--since` a commit that is no ancestor of the head
- **THEN** the tool exits 2 with a line that starts with `ship:` and writes nothing

### Requirement: The review cut finds the parts of the build
The parts SHALL start after the parent of the first commit with the trailer `Tests-For: S1` or `Text-Only: S1`. A tests commit with `Tests-For: S<n>` and the code commit after it SHALL make the part `S<n>`, a commit with `Text-Only: S<n>` the part `S<n>`, the docs commit after the last slice the part `docs-pass`, and the commits between two report commits after the build report the part `fix-<n>`. A commit that changes only the change folder SHALL join no part.

#### Scenario: A change with slices and a fix round
- **WHEN** a built change holds the slices S1 and S2, a docs pass and one fix round that changed a test and a code file
- **THEN** the tool writes a code patch with the parts `S1/`, `S2/` and `fix-1/` and the change folder, a test patch with the tests of `S1/`, `S2/` and `fix-1/`, a docs patch with the files of `docs-pass/`, and `parts.json` with the four parts and their files

### Requirement: The review cut sorts each file into one patch
Each file of a part SHALL stand under the prefix of its part. A path that matches `repo.commands.test_files` SHALL go to the test patch; a path that the Docs section of `design.md` names in a code span, or that only docs commits changed, to the docs patch; every other path to the code patch. The diff of the change folder SHALL stand in the code patch with no prefix. With `--since`, the parts and that diff SHALL start at the given commit.

#### Scenario: Skill text is code
- **WHEN** a slice changes `skills/debt/SKILL.md`, and the Docs section of `design.md` does not name it
- **THEN** the file stands in the code patch under the prefix of its slice

#### Scenario: Since an approved commit
- **WHEN** the tool runs with `--since H1`, and only one test file changed after `H1`
- **THEN** it writes a test patch with that file and no code or docs patch, and prints one line

### Requirement: The ship tool checks a guide before it is sent
The command `ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name>` SHALL print one line `guide: <fault>` per fault it finds in a guide and its message, and exit 1 on a fault, 0 with none, and 2 when a file cannot be read or the guide is no JSON, with one line on standard error that starts with `ship:`.

#### Scenario: A guide with no fault
- **WHEN** the session runs the check on a guide that places each file of its patch once and follows the form
- **THEN** the check prints nothing and exits 0

#### Scenario: A guide that is no JSON
- **WHEN** the guide file holds no JSON
- **THEN** the check exits 2 with a line that starts with `ship:`

### Requirement: The guide check finds a file out of place
The guide check SHALL find a file of the patch that stands in no chapter or in two, a placed file that the patch lacks, a note outside one hunk of its file, and more than ten chapters.

#### Scenario: A file placed twice
- **WHEN** a guide places `S1/skills/debt/SKILL.md` in two chapters
- **THEN** the check prints a line that names the file and exits 1

#### Scenario: A note outside its hunk
- **WHEN** a note of a guide covers lines that no hunk of its file holds
- **THEN** the check prints a line that names the file and the lines, and exits 1

### Requirement: The guide check finds a break of the form
The guide check SHALL find a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title that does not start with the thread name and a colon, a diagram with no Legend box, and a first line of the message that does not name its kind in bold. At the kind `code` it SHALL also find an overview outside 200 to 400 words or without its four headings.

#### Scenario: A table in the overview
- **WHEN** the overview of a guide holds a Markdown table
- **THEN** the check prints a line that names the table in the overview and exits 1

#### Scenario: A chapter named by its number
- **WHEN** a chapter text says `Chapter 6 shows the fix`
- **THEN** the check prints a line that names the chapter number and exits 1

#### Scenario: A message without its kind
- **WHEN** the first line of the message of a test review does not name the Tests review in bold
- **THEN** the check prints a line on the message and exits 1

#### Scenario: A short overview of a code review
- **WHEN** the overview of a code review holds 150 words
- **THEN** the check prints a line with the count and exits 1

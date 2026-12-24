# guided-review-form Specification

## Purpose

The form of every guided review that the flow sends, the cut of a built change into its review patches, and the check of a guide before it is sent.

## Requirements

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

#### Scenario: Only the gate record changed
- **WHEN** the tool runs with `--since H1`, and the one commit after `H1` changes only the `gates.json` of the change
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

#### Scenario: A base that starts with a dash
- **WHEN** the tool runs with `--base=--output=x`
- **THEN** the tool exits 2 with a line that starts with `ship:`, runs no git command with that value and writes nothing

### Requirement: The review cut finds the parts of the build
The parts SHALL start after the parent of the first commit with the trailer `Tests-For: S1` or `Text-Only: S1`. A tests commit with `Tests-For: S<n>` and the code commit after it SHALL make the part `S<n>`, a commit with `Text-Only: S<n>` the part `S<n>`, the docs commit after the last slice the part `docs-pass`, and the commits between two report commits after the build report the part `fix-<n>`. A commit that changes only the change folder SHALL join no part.

#### Scenario: A change with slices and a fix round
- **WHEN** a built change holds the slices S1 and S2, a docs pass and one fix round that changed a test and a code file
- **THEN** the tool writes a code patch with the parts `S1/`, `S2/` and `fix-1/` and the change folder, a test patch with the tests of `S1/`, `S2/` and `fix-1/`, a docs patch with the files of `docs-pass/`, and `parts.json` with the four parts and their files

### Requirement: The review cut sorts each file into one patch
Each file of a part SHALL stand under the prefix of its part. A path that matches `repo.commands.test_files` SHALL go to the test patch; a path that the Docs section of `design.md` names in a code span, or that only docs commits changed, to the docs patch; every other path to the code patch. The diff of the change folder, without its `gates.json`, SHALL stand in the code patch with no prefix. With `--since`, the parts and that diff SHALL start at the given commit.

#### Scenario: Skill text is code
- **WHEN** a slice changes `skills/debt/SKILL.md`, and the Docs section of `design.md` does not name it
- **THEN** the file stands in the code patch under the prefix of its slice

#### Scenario: Since an approved commit
- **WHEN** the tool runs with `--since H1`, and only one test file changed after `H1`
- **THEN** it writes a test patch with that file and no code or docs patch, and prints one line

### Requirement: The ship tool checks a guide before it is sent
The command `ship.py guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread <name> [--later]` SHALL print one line `guide: <fault>` per fault it finds in a guide and its message, and exit 1 on a fault, 0 with none, and 2 when a file cannot be read or the guide is no JSON, with one line on standard error that starts with `ship:`.

#### Scenario: A guide with no fault
- **WHEN** the session runs the check on a guide that places each file of its patch once and follows the form
- **THEN** the check prints nothing and exits 0

#### Scenario: A guide that is no JSON
- **WHEN** the guide file holds no JSON
- **THEN** the check exits 2 with a line that starts with `ship:`

#### Scenario: A patch that cannot be read
- **WHEN** `--patch` names a file that does not exist
- **THEN** the check exits 2 with a line that starts with `ship:`

### Requirement: The guide check finds a file out of place
The guide check SHALL find a file of the patch that stands in no chapter or in two, a placed file that the patch lacks, a note outside one hunk of its file, and more than ten chapters.

#### Scenario: A file placed twice
- **WHEN** a guide places `S1/skills/debt/SKILL.md` in two chapters
- **THEN** the check prints a line that names the file and exits 1

#### Scenario: A note outside its hunk
- **WHEN** a note of a guide covers lines that no hunk of its file holds
- **THEN** the check prints a line that names the file and the lines, and exits 1

#### Scenario: A file placed in no chapter
- **WHEN** no chapter of a guide holds a file of its patch, or the guide lists it as unplaced
- **THEN** the check prints a line that names the file and exits 1

#### Scenario: A file that the patch lacks
- **WHEN** a chapter places a path that the patch does not hold
- **THEN** the check prints a line that names the path and exits 1

#### Scenario: Eleven chapters
- **WHEN** a guide holds eleven chapters
- **THEN** the check prints a line with the count and exits 1

### Requirement: The guide check finds a break of the form
The guide check SHALL find a table, a numbered list or a fenced block in a text, a chapter named by a number, an intent of more than one line, a title that does not start with the thread name and a colon, a diagram with no Legend box, and a first line of the message that does not name its kind in bold. At the kind `code` it SHALL also find an overview outside 200 to 400 words or without its four headings.

#### Scenario: A table in the overview
- **WHEN** the overview of a guide holds a Markdown table
- **THEN** the check prints a line that names the table in the overview and exits 1

#### Scenario: A chapter named by its number
- **WHEN** a chapter text says `Chapter 6 shows the fix`
- **THEN** the check prints a line that names the chapter number and exits 1

#### Scenario: A numbered list and a fenced block
- **WHEN** one chapter text holds a numbered list and another a fenced block
- **THEN** the check prints one line for each, with the name of its chapter, and exits 1

#### Scenario: A title and an intent out of form
- **WHEN** the title of a guide does not start with the thread name and a colon, and its intent has two lines
- **THEN** the check prints one line on the title and one on the intent, and exits 1

#### Scenario: A map with no Legend
- **WHEN** the diagram of a chapter holds no Legend box
- **THEN** the check prints a line that names the chapter and exits 1

#### Scenario: A message without its kind
- **WHEN** the first line of the message of a test review does not name the Tests review in bold
- **THEN** the check prints a line on the message and exits 1

#### Scenario: A short overview of a code review
- **WHEN** the overview of a code review holds 150 words, and the check runs with no `--later`
- **THEN** the check prints a line with the count and exits 1

### Requirement: The overview of a code review gives the reasons and the comments first
The section Where the risk is SHALL open with one bullet for each criterion of the result gate that held, and the section What is open SHALL list each open lead of the change. In a review after feedback, a section `## Your comments` SHALL stand before the four sections and SHALL NOT count for the words. A review of what changed since an earlier review MAY hold fewer than 200 words and leave out a section with nothing to say.

#### Scenario: A fix round and an open lead
- **WHEN** verify needed a fix round for the change, and the change has one open lead
- **THEN** the section Where the risk is opens with a bullet that says a fix round ran, and the section What is open lists the lead with its entry in the debt log

#### Scenario: A code review after feedback
- **WHEN** the owner sent feedback with two comments on the code review, and the fix changed code for both
- **THEN** the overview of the next code review opens with `## Your comments`, which names both comments and the change made for each

### Requirement: The review cut loses no change and shows no change of another branch
A commit that no trailer and no report commit places, and that changes a file outside the change folder, SHALL join the part before it, so that no changed file is missing from the patches. What a merge of the default branch brought SHALL stand in no patch. What was changed by hand in such a merge SHALL make a part `merge-<n>`.

#### Scenario: A clean merge of the default branch
- **WHEN** the branch took in the default branch between S1 and S2 with no conflict, and the merge brought the file `other.py`
- **THEN** no patch holds `other.py`, and `parts.json` holds no part for the merge

#### Scenario: A merge with a conflict solved by hand
- **WHEN** a merge of the default branch had a conflict in `skills/debt/debt.py` that was solved by hand
- **THEN** the code patch holds the part `merge-1/` with what was changed by hand in that file, and nothing else that the merge brought

#### Scenario: A commit with no trailer
- **WHEN** a commit after slice S2 changes `skills/debt/debt.py` and carries no trailer
- **THEN** the change stands in the code patch under `S2/`

### Requirement: The guide check finds a missing item
The guide check SHALL find a message that does not hold one action item whose first line names the kind of its review: the plan, the code review, the test review or the docs review.

#### Scenario: A message without its item
- **WHEN** the message of a docs review holds no action item, or one whose first line names the code review
- **THEN** the check prints a line on the item and exits 1

### Requirement: The guide check knows a later review
The guide check SHALL take a section `## Your comments` before the four headings as no fault and count none of its words. With the option `--later`, for a review of what changed since an earlier one, it SHALL take an overview under 200 words and a missing heading as no fault.

#### Scenario: A short review of a fix
- **WHEN** the check runs with `--later` on a code review whose overview holds `## Your comments` and 60 more words
- **THEN** the check prints nothing and exits 0

### Requirement: The guide check finds a guide that is badly built
The guide check SHALL take a guide that is JSON and badly built as a guide with a fault: it SHALL print a line `guide: <fault>` and exit 1. Badly built is a guide that is no JSON object, that holds no `sections` or no text of its overview, a list of the guide that is no list or holds an entry of the wrong type, a diff that names no file, a note with no whole `lineStart` and `lineEnd` or with an unknown side, a chapter text that is no text, and a diagram with no source.

#### Scenario: A guide that is no object
- **WHEN** the guide file holds a JSON list
- **THEN** the check prints a line that says that the guide is no JSON object, and exits 1

#### Scenario: A guide with no chapters
- **WHEN** a guide holds no `sections`
- **THEN** the check prints a line that names `sections` and exits 1

#### Scenario: A part of the wrong type
- **WHEN** `sections` of a guide is a text, or a chapter holds a number among its `diffs`
- **THEN** the check prints a line that names the part and exits 1

#### Scenario: A diff, a note and a diagram with a missing field
- **WHEN** a diff of a chapter names no file, a note holds no `lineEnd`, and the diagram of a chapter holds no source
- **THEN** the check prints a line for each of the three and exits 1

#### Scenario: A text that is missing
- **WHEN** a guide holds no overview text, or the text of a chapter is a number
- **THEN** the check prints a line that names the overview or the chapter, and exits 1

### Requirement: The review cut works with no test-file patterns in the config
In a repo whose `i2c.yaml` states no `repo.commands.test_files`, the session SHALL give the patterns of the repo's language and test runner to the review cut, one `--test-files <pattern>` for each, and the cut SHALL sort the files as if the key held them. The patterns of the config SHALL win: the tool SHALL refuse the option, with exit 2, where the key is stated. With neither, it SHALL exit 2 with a line that names both the key and the option.

#### Scenario: A repo with no patterns in its config
- **WHEN** `i2c.yaml` states no `repo.commands.test_files`, and `review` runs with `--test-files 'test_*.py' --test-files '**/*_test.go'`
- **THEN** each file of the build that matches one of the two patterns stands in the test patch, and the patches are the same as with the two patterns under the key

#### Scenario: Patterns in the config and on the command line
- **WHEN** `i2c.yaml` states `repo.commands.test_files`, and `review` runs with `--test-files`
- **THEN** the tool exits 2 with a line that starts with `ship:` and writes nothing

#### Scenario: No patterns at all
- **WHEN** `i2c.yaml` states no `repo.commands.test_files`, and `review` runs with no `--test-files`
- **THEN** the tool exits 2 with a line that names `repo.commands.test_files` and `--test-files`, and writes nothing

# Tasks

## 1. The summary of a finished slice goes out

- [x] 1.1 Add tests in `maintainer/test_context_send.py` for the scenarios The second of four slices is finished, A second run posts no second message, The print mode sends nothing, A summary with Plannotator off, No summary file, A name that is no slice of the change, A slice with an open task, A name that has not the form of a slice, A shell that names no session, and Plannotator refuses the message of a slice
- [x] 1.2 Add the module `skills/context/context_slices.py` and move the read of the slices of a change into it, so that the checklist of `context-send.py` and the new word share one read
- [x] 1.3 Add the word `slice` to `context-send.py`: it takes `S<n>` and `--run`, reads `slices/S<n>.md` of the change folder of the run, and refuses a missing file, a name that is no slice of the change and a slice with an open task, each with exit 1 and nothing sent
- [x] 1.4 Build the message of a finished slice: the first line in bold that names the slice, the text of the summary and the progress line, sent to the thread of the run with a key made from the name of the run, the slice and the text of the summary; print the word `slice` and the message id
- [x] 1.5 Print the body and send nothing with `--print`, in a shell that names no session and with `global.plannotator` off
- [x] 1.6 Describe the word `slice` in the docstring of `context-send.py` and in the section of the send command of `skills/context/REFERENCE.md`: what a caller types, what the message holds, what comes back and each exit code

## 2. The limits of a summary

- [x] 2.1 Add tests in `maintainer/test_context_send.py` for the scenarios A summary of 251 words of prose, A diagram and a snippet are not counted, Two diagrams, Two snippets, A snippet of 16 lines, No line on departures, and Two causes at once
- [x] 2.2 Add the checks of a summary to `skills/context/context_slices.py`: the words of prose, the count of diagrams, the count of snippets, the lines of the snippet and the line that starts with `Departures:`
- [x] 2.3 Make the word `slice` refuse a summary that breaks a limit, with one line for each cause on standard error with its count, exit 1 and nothing sent, also with `--print`
- [x] 2.4 Add the limits and the lines of a refusal to the section of the send command of `skills/context/REFERENCE.md`

## 3. The slice diagram

- [x] 3.1 Add tests in `maintainer/test_context_send.py` for the scenarios The second of three slices is finished, A change with no Slices section, The build opens, A build that resumes opens, and The build of a change with no Slices section opens
- [x] 3.2 Draw the slice diagram in `skills/context/context_slices.py`: one Mermaid flowchart from left to right with one box for each slice, its number and its name, in the form and the colours of the diagram of the stages
- [x] 3.3 Put the slice diagram into the message of a finished slice, after its first line, with the finished slices marked as done and the slice of the message marked as current
- [x] 3.4 Make the opener of a build draw the slice diagram in place of the six stages, and keep the six stages for a change whose design holds no `## Slices` section
- [x] 3.5 Describe the slice diagram and the opener of a build in the docstring of `context-send.py` and in `skills/context/REFERENCE.md`

## 4. The quiet build

- [ ] 4.1 Load the `writing-for-agents` skill before any edit of this section
- [ ] 4.2 In `skills/slice-build/SKILL.md`, replace the one-line message of a closed slice: after the code commit the session starts the drafter in the foreground, then runs `context-send slice S<n>`; say that a tests commit and the start of a writer send nothing, and that the thread of a build gets only the opener, the message of each finished slice, a question and the hand-over
- [ ] 4.3 In `skills/slice-build/SKILL.md`, say that the next commit of the build carries the summary file of the slice before it, and name that file among the files that a tests commit may carry
- [ ] 4.4 Add the brief of the drafter as a new section of `skills/slice-build/BRIEFS.md`: what it reads (the commits of the slice, its block of the design and its lines of the build record), the file that it writes, the limits of a summary, the line on departures, and the check of its own file with `context-send slice S<n> --print` before it reports
- [ ] 4.5 In `skills/slice-build/FAILURES.md`, add the case of a summary that the send command refuses: a fresh drafter once with the lines of the refusal, then one question to the owner
- [ ] 4.6 In `skills/slice-build/NO-SPECS.md`, say that a slice of text only gets its summary after its one commit
- [ ] 4.7 In `skills/slice-build/AFTER-LAST-SLICE.md`, say that the docs commit or the commit of the build report carries the last summary file, that the build report names the summary file of each slice, and that the build ends with the hand-over of three lines, sent with `context-send say` and `build-report.md` attached
- [ ] 4.8 Add the drafter of a slice summary to the row Write to a plan of the table in `skills/grilling/MODELS.md`
- [ ] 4.9 Add the form of the hand-over of a build to `skills/writing-for-owner/MESSAGES.md`, and say in the Build row of `skills/writing-for-owner/SKILL.md` that the send command checks the limits of a summary
- [ ] 4.10 In the list of the messages of a run of `skills/inbox/SKILL.md`, replace the line on a closed slice by the message of a finished slice with its summary, its slice diagram and its progress line, and name the word `slice` beside the three words of the send command
- [ ] 4.11 In `skills/idea/WRITE.md`, add the line that the write stage writes into the `## Slices` section of a design: the summary of each slice stands in `slices/S<n>.md` of the change folder after its build

## 5. The plain explanation of a finding

- [ ] 5.1 Add tests in `maintainer/test_finding_records.py` for the scenarios A finding with a plain explanation, A plain explanation from a file, A finding with no plain explanation, A plain explanation that repeats the why, Both options at once, A file that cannot be read, A lead with no plain explanation, A finding of Ship with no plain explanation, A finding of the change, The report of an older file, and An older record gets its outcome
- [ ] 5.2 Add the options `--plain <text>` and `--plain-file <path>` to `findings.py add`, and keep the text as the field `plain` of the record
- [ ] 5.3 Refuse, with exit 2 and nothing written: a finding with no plain explanation, an empty one, one equal to its why, both options at once, and a file that cannot be read
- [ ] 5.4 Give a plain explanation in each existing test that writes a finding, in `maintainer/test_findings.py`, `maintainer/test_finding_records.py`, `maintainer/test_finding_routes.py`, `maintainer/test_ship_tool.py` and `maintainer/test_docs_checks.py`
- [ ] 5.5 Describe the two options, the field and the refusals in the docstring of `findings.py`

## 6. The explained file of a pass

- [ ] 6.1 Add tests in `maintainer/test_finding_records.py` for the scenarios A pass with two findings, The code lines of a place, A place of many lines, Code lines that hold a fence, The checks with no finding stand in one line, A finding with a route, An open finding of an earlier pass is explained, A lead with a plain explanation, An unknown pass, The explained file of an older file, A place that leaves the repo, A place with an absolute path, A file that the commit does not hold, and A line past the end of the file
- [ ] 6.2 Add the command `explain --change <name> --pass <n>` to `findings.py`: the three first lines of the report, then each finding under a heading with its id and its check in plain words, its plain explanation, a plain sentence on its route or its outcome, and the line of the record as `report` prints it
- [ ] 6.3 Read the code lines of a place from the commit that the pass of the record ended at: the cited lines with three lines before and after, each with its number, at most forty with a note that the rest is left out, in a fence longer than any fence in the lines
- [ ] 6.4 Print one sentence and no line of any file for a place whose path is absolute, leaves the repo, names no file of that commit or names a line that the file does not hold
- [ ] 6.5 Print, after the findings, the line of the checks with no finding, the open findings of earlier passes, the leads, the items outside the change, the answered items and the notes, each record with its plain explanation where it holds one, and the one-sentence why of a record that holds none
- [ ] 6.6 Describe the command `explain` and the form of the explained file in the docstring of `findings.py`

## 7. The explained verify

- [ ] 7.1 Load the `writing-for-agents` skill before any edit of this section
- [ ] 7.2 In the part that every brief shares of `skills/slice-build/READERS.md`, add `--plain` to the command line of a record and the rule of the plain explanation in three lines: who reads it, what it holds and how long it is
- [ ] 7.3 In `skills/verify/SKILL.md`, replace the show of the report: the session prints the explained file of the pass with `findings.py explain`, keeps the print in the run folder and attaches it to one short message of `context-send say` that names the count of findings and what comes next; with Plannotator off it shows the explained file as text
- [ ] 7.4 In `skills/slice-build/FIX-ROUND.md`, add the short message at the end of a round with `build-report.md` attached, and the plain explanation of a finding of the check `result_gate`
- [ ] 7.5 Add the form of the message at the end of a fix round to `skills/writing-for-owner/MESSAGES.md`
- [ ] 7.6 In `skills/ship/FAILURES.md`, add `--plain` to the two commands that record a finding of the check `merge` and of the check `host_check`
- [ ] 7.7 In `skills/ship/SKILL.md`, show the explained file of the last pass in place of the report before the final review, with the summary file of each slice attached beside it
- [ ] 7.8 In `skills/owner-gate/RESULT-GATE.md`, name the explained file as the file whose show starts the result gate

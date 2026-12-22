## Why

The owner follows a build and a verify run in the thread of the run, and reviews the result at the end.

- A build says too little that helps. A slice closes with one line, so the owner learns what was built only from the diff at the end.
- The skill on how to write to the owner already promises a short summary of each finished slice and a quiet build. The build skill does not do either yet.
- A verify pass reports its findings in the words of a reader that knows the code: a check name, a place and one sentence. The owner approves fixes without a plain picture of what was wrong.
- No message shows how far a build is.

This is change 3 of 3 of the run Improve reporting, after the changes `message-tool` and `writing-for-owner`.

## What Changes

- A build is quiet. The thread gets the opener, one message for each finished slice, a question when one is the owner's, and the hand-over. A tests commit and the start of a writer send nothing.
- The message of a finished slice holds a diagram of the slices with the finished ones marked, the summary of the slice and the progress line of today. The same diagram opens the build, in place of the diagram of its six stages.
- The send command, `context-send`, gains the word `slice`. It reads the summary of a slice from its file, checks it, draws the slices and sends the message.
- A summary holds at most 250 words of prose, at most one diagram and one snippet of at most 15 lines, and one line that names each departure from the plan or says that there is none. The send command refuses a summary that breaks a limit.
- A fresh sub-agent, the drafter, writes the summary after the code commit of a slice, from the commits of the slice, its block of the design and its lines of the build record. The summary is one file for each slice, `slices/S<n>.md` in the change folder, and the next commit of the build carries it.
- The build ends with a hand-over of three lines: what was built, the docs and the tests, and what comes next. The build report is attached.
- Each finding of verify holds a plain explanation: what is wrong and why it matters, for a junior developer who has not seen the code. The findings tool, `findings.py`, refuses a finding without one, whoever writes it: a sub-agent of a pass, Ship, or the session for a comment of the owner at the final review.
- The findings tool prints the explained file of a pass: each finding with its plain explanation and the code lines of its place, read from the last commit of the pass.
- A verify pass sends one short message with the explained file attached, in place of the report. Ship shows the same file before the final review, with the summary of each slice attached beside it.
- A fix round ends with one short message, with the build report attached.
- A findings file from before the change still prints.

Out of scope: the tool that sends the messages and the stage of a run (the change `message-tool`), the context of a question (the change `writing-for-owner`), a time estimate in any message, a message when a writer starts, a word of the send command for a verify pass or for the hand-over, a check of how good a summary or an explanation is, and a change to the writer of the review guide.

## User stories

- As the owner, I want a quiet build with a summary of each finished slice, so that I can follow it and review it well at the end.
- As the owner, I want a diagram of the slices with the finished ones marked, so that I see the progress at a glance.
- As the owner, I want each finding of verify explained in plain words, so that I understand what I approve.
- As the owner, I want the summaries kept in the change folder and attached at the final review, so that I can read them again there.
- As a sub-agent of verify, I want one rule on how to explain a finding, so that my record serves the owner as it is.

## Capabilities

### New Capabilities

none

### Modified Capabilities

- `context-send`: the word `slice`, the limits of a summary, the slice diagram, and the opener of a build.
- `finding-records`: the plain explanation of a record, its refusals, the explained file of a pass, and a record from before the change.
- `slice-build`: the drafter, the summary file on the next commit, the quiet build, a refused summary, the hand-over, and the message of a closed slice.
- `verify-passes`: the explained file after each pass, and the plain explanation from each caller.
- `fix-rounds`: the message at the end of a round.
- `ship-phase`: the file whose show starts the result gate, with the summaries of the slices.
- `plannotator-inbox`: the message of a closed slice among the messages of a run.
- `sub-agent-models`: the size of the drafter.
- `writing-for-owner`: the forms of the hand-over of a build and of the message at the end of a fix round.
- `idea-phase`: the line of a new design that points to the summaries of its slices.

## Impact

- Code: `skills/context/context-send.py`, a new module `skills/context/context_slices.py`, and `skills/slice-build/findings.py`, each with its tests under `maintainer/`.
- Skill text: the skills of the build (`slice-build`), of verify, of Ship and of the result gate, the shared brief of the sub-agents of verify, the table of model sizes, the forms of the skill on writing, the list of messages of the inbox skill, and the write stage of the Idea phase.
- Docs: the reference of the build, of verify and of the context commands, and the glossary, which gains five terms.
- The change adds no library and no config key, and changes no key of `i2c.yaml`, so it raises no version of the config.
- A caller of `findings.py add` that writes a finding with no plain explanation is refused after this change. Every such caller in the plugin is changed with it.
- The owner's own Inbox rule for the Build phase asks for messages during a build. It pulls against the quiet build, and only the owner can change it.

# Forms of a message

Read this before you write a message whose words you write yourself. Each form opens with one line in bold that says what the message is and whether it asks something. When it asks nothing, the line ends with "Nothing to answer here." Each form stays within the length that `SKILL.md` gives: near 300 words, and a longer explanation goes into an attached file that the message names. The command that sends each form is in the `idea-to-code:inbox` skill.

## The words of a stage opener

The command draws the diagram of the stages and, at Architecture design, Program design, and Slices and tests, lists what the level before settled. You write the words under it: what this stage does and what the owner will be asked.

```text
**Opening Architecture design. Nothing to answer here.**
This stage decides how the change is put together: which parts exist and how they talk.
You will be asked about the parts whose split costs a lot to change later.
```

## A report with its attached file

```text
**Report of verify, pass 1. Nothing to answer here.**
Verify found two gaps in the change and no failing test. In short: the refusal of an
empty file name is built, and its message does not yet name the field.
The full report is attached as verify-report.md.
```

The message after a pass of verify names the pass, the count of its findings and what comes next, with the explained file of the pass attached:

```text
**Verify, pass 1: two findings. Nothing to answer here.**
The explained file of the pass is attached as pass-1.md.
Next: the fix round starts.
```

## The words before a round

They stand before the cards of one round and say what the round decides together.

```text
**Three questions about error text. These ask you something.**
The change refuses an empty file name. These cards decide what the uploader reads
and where the text lives. Each card says what it is about.
```

## An answer to a question of the owner

Answer in the words of the owner's question, before anything else, where the owner asked. The `idea-to-code:inbox` skill says where each message goes.

```text
**Answer to your question about the retry count. Nothing to answer here.**
Today the upload retries three times, and the number is fixed in the code. The change
moves it to a key in the config, so that it changes with no release.
```

## The hand-over of a build

It ends a build, once, after the build report. It asks nothing; the next command is named in its last line. Send it with `build-report.md` attached.

```text
**Build of the uploader change is done. Nothing to answer here.**
Built: four slices, the refusal of an empty file name and its message included.
Docs and tests: one docs commit, the whole suite and the check command pass; the report is attached as build-report.md.
Next: run /idea-to-code:verify uploader-errors in a fresh session.
```

## The end of a fix round

It ends a fix round, once, after the commit of the report. It asks nothing. Send it with `build-report.md` attached, whose `## Fix round` section holds the full report of the round.

```text
**Fix round 1 of uploader-errors is done. Nothing to answer here.**
Fixed: two findings, the message of the refusal now names the field and the test for it asserts the text.
Open: none.
Next: the next pass of verify follows. The full report of the round is attached as build-report.md.
```

## A message that says what the run waits for

A park or a stop. It carries the `:::action` block and the `Stopped:` line that the `idea-to-code:inbox` skill gives.

```text
**The run waits for your verdict on the plan. It asks you for one thing.**
The plan of the change is written and its pull request is a draft. Build starts when you approve.

:::action
Give your verdict on the plan of <change>
<What the review shows, and what the run does when the verdict arrives.> I close this item when your verdict arrives.

Stopped: the run waits at the plan gate
Watching: your verdict on the review; I close this item when it arrives
:::
```

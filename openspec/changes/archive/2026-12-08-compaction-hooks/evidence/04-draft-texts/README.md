# The draft of the two texts, and its test

PROTOTYPE, throwaway. Evidence of the explore run `compaction-hooks`. No file here is product code.

## Hypothesis

With the two texts of `compact-hooks.sh` (the modes `pre` and `start`), the summary of a real compaction keeps the facts that a session of the flow needs: its thread id, its Board card id, an instruction that the owner typed, and its next action.

## Setup

`compact-hooks.sh` is the draft that the owner reviewed in the Inbox thread: bash with `jq`, written for the user settings of one computer. `settings-hooks.json` holds its three hook entries. The test loaded both in a headless session of Claude Code 2.1.337 on the small model, seeded the session with a name, a thread id, a card id, one typed instruction and a next action, and ran `/compact`.

## Run

The draft is kept for its two texts. To run it again, load `settings-hooks.json` with `--settings` in a headless session, with the path of the script in place of the `<home>` path, and run `/compact`.

## Outcome

`summary-of-the-test.md` is the summary that the compaction wrote; `<tmp>` stands for the temporary folder. Its first section is headed "Session state" and holds the seeded session name, thread id, card id, typed instruction and next action. After the compaction the session quoted the first line of the `start` text from its context.

A first wording, "Each instruction of the owner that still applies", also pulled the standing rules of the instruction files into the summary. The draft holds the fixed wording: "Each instruction that the owner typed in this conversation and that still applies."

Hypothesis held. The summary kept each seeded fact under "Session state", and the text of the `start` mode reached the context.

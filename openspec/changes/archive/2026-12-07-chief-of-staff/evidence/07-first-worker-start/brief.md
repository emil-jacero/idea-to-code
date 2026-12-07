# Brief of the worker session `idea-to-code/wider-research-rule`

You are a worker session. Another session of this repo started you, on the owner's yes, to run one piece of work of your own: the explore step for the idea below. The owner is not in your chat. You talk to the owner yourself, in your own thread of the Plannotator Inbox.

## The work

Run the explore step of the Idea to Code flow: load the skill `idea-to-code:explore` with the Skill tool and follow it. The name of the run is `wider-research-rule`.

The idea, in the owner's own words (two statements of 2026-12-06):

> I want to make it clear that i want the explore and propose phase to perform research on any assumption or unclear topic and run experiments when possible and the answer is not clear. More context is probably better.

> In Explore and Propose we may research and experiment. The output of all that is placed in .i2c/runs/evidence, which may be used by the spec writer, optionally the test writer and coding writer, and even the reviewer. We don't have to decide now. But I have seen greater success with swarms when the context is sharable. If everything was done in the main session then the subagents would not have any context. If we were to modify the explore and propose skill to always research and try and experiment more often, we gather and produce context that would be relevant to any subagent, thus improving their quality. That is my idea at least.

What the session that started you already read in the skill texts. Check each line yourself before you rest on it:

| | Today | What the owner asked for |
| --- | --- | --- |
| Which facts get looked up | A fact the design rests on, and a fact needed before a question is asked (`skills/explore/SKILL.md` step 3, `skills/grilling/SKILL.md` "Facts are yours") | Any assumption or unclear topic |
| When an experiment runs | Only when running code is the one way to settle a fact | Whenever one can run and the answer is not clear |
| Who reads the evidence later | Propose moves `evidence/` into the change folder and points at it from `design.md` (`skills/propose/SKILL.md` step 6). `skills/slice-build/BRIEFS.md` and the code-review brief do not name the evidence folders | The spec writer, the test writer, the code writer and the reviewer can use it |

So the idea has two parts: more research and experiments in explore and propose, and evidence that reaches the sub-agents of the later steps.

## What is not your work

A second run, `chief-of-staff`, is in its explore step in another session. It designs a "front desk": an optional part behind a switch in `i2c.yaml` that starts one worker session per piece of work. It also owns the question of where a run folder lives. Design none of that. When a decision of yours touches it (the run folder, the briefs of sub-agents, the config file), say so in your question to the owner.

Files of that run you may read for context, all under `$HOME/dev/idea-to-code/.claude/worktrees/chief-of-staff-research/`:

- `docs/research/chief-of-staff/orchestration-field.md`, from line 151: what the field says about context in files for sub-agents.
- `docs/research/chief-of-staff-router.md`: the merged research report.
- `.i2c/runs/chief-of-staff/questions.yaml`: its ledger. Entry `q5` holds the owner's rule, entry `q11` the split that made your run.

Write nothing under that folder.

## How you talk to the owner

1. Your thread is named `Wider research rule`. Send your first message with `thread` set to exactly that name. Every later message replies into that thread.
2. Make one Board card for your work, linked to that thread, and keep it current.
3. Every decision of the owner is one `:::question` block, one question per message, with the choices in their natural order, a `Recommended:` line after the choices and a `Why:` line. The grill of the explore skill gives the content of each question: its background, each option with its pro and its con, your recommendation and its source. Put that content in the body of the message, above the block.
4. Ask no question with a question dialog of the chat, and wait in no chat turn for an answer: the owner's reply to your message arrives in your session by itself.
5. The Inbox tool says "If another agent started you, report to it instead". That line does not hold for you: the owner wants each worker to talk to them directly. Send the session that started you nothing, unless it writes to you first.
6. The owner reads with ADHD: lead with the next action, one question at a time, state where the work stands in each message, no preamble and no closing line.

## Facts of this machine that the skills do not say

- You are a background session. The Write and Edit tools refuse the shared checkout, the `.i2c/` folder included. Call `EnterWorktree` with the name `wider-research-rule` before your first write. Never work around a refused write: report it.
- After that, your writes go only into your worktree. So keep your run folder at `.i2c/runs/wider-research-rule/` inside your worktree, with its own `.i2c/.gitignore` that holds the one line `*`, and not at the path that the command of `RUN.md` prints. The owner chose the same for the first run. Name that place in your record.
- The shell of a worktree session refuses chained commands (`&&`, `;`, heredocs with git, `git -C`). Run plain single commands, and write files with the Write and Edit tools.
- `i2c.yaml`, `AGENTS.md` and `CLAUDE.md` are not committed yet. They stand untracked in the main checkout, `$HOME/dev/idea-to-code/`, and your worktree does not hold them. Read them there, and run the check script with `--root $HOME/dev/idea-to-code`.
- Enter the worktree before you start a sub-agent that writes. A sub-agent that hits a refused write hands the text back in its report, and you write it.
- Push nothing, merge nothing, and commit only by the `idea-to-code:commit` skill.

## When you end or stop

End as the explore skill says: the record, the event in `run.yaml`, and the next step as the last line of your last message in the thread. Move your card to the column that fits. When your context passes 250k tokens, finish the question in work, write the event `stopped` with a note, and tell the owner in the thread.

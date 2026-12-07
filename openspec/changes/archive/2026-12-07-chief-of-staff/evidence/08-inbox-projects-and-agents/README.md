# What Projects and Agents are in the Plannotator Inbox, and what each add button does

Date: 2026-12-06. Plannotator 0.29.17, installed.

## The question

The owner asked what the Projects and the Agents sections of the Inbox sidebar are, and whether a plus button starts a new agent or writes to one that runs.

## Sources

- `plannotator inbox --help`, the guide for agents (the section on cleaning up projects).
- The release notes of backnotprop/plannotator, read with `gh release view`: v0.28.53 (the plus on a project row), v0.28.58 (Agents in the sidebar), v0.28.59 (a quieter Agents section), v0.29.2 (an Agents view for the list), v0.29.6 (New message to an agent from the sidebar).
- The window code inside the installed program, searched for the labels of the buttons.

Plannotator has no page for the person that describes the sidebar. The release notes are the only text that does.

## Findings

**A project is one repository or folder.** Help: "The Inbox makes one project per repository or folder, so one piece of work can show as two: a repository cloned twice, a folder left by an old worktree". A project groups threads and Board cards. It is a place, and it runs nothing.

**An agent is one running session.** v0.28.58: "It lists the agents that are running, each with its mark and its name. An agent that has ended is not listed. Click an agent to open its thread. A running agent with no thread opens New message to it." It is not a kind of agent: two Claude Code sessions are two agents.

**The three ways to write something new:**

| Button | What opens | What Send does | Source |
| --- | --- | --- | --- |
| The plus on a project row, tip "New session in <project>" | New message with To filled: "New Claude Code session in <project>". "The agent is the one you started last" | Starts a new session in that folder, with a new thread | v0.28.53; the tip text is in the installed code |
| The plus on the Agents heading, "Add agent" | "New message with a new session already chosen in To" | Starts a new session | v0.28.58; the label "Add agent" is in the installed code |
| The menu of one agent (right-click, or its "⋯"): "New message…" | "the usual New message dialog with that agent already in To" | "sending starts a new thread with that agent": the session that runs, and no new one | v0.29.6 |

The installed code holds one plus button in the Agents section, on the heading. No plus on a single agent row was found.

The item "New message…" shows only for "a live session with a project, not a launch you stopped" (v0.29.6).

## What follows for the chief of staff

- The owner hands work to the chief of staff with the menu of its agent row, "New message…". That is a new thread to the session that runs, which is the entry of the wiring that the owner picked.
- The plus on a project row starts a session with no chief of staff in between.
- An agent cannot press either button: no call of the Inbox tool starts a session (`../02-session-start-and-thread-routing/README.md`). So the chief of staff starts a worker from its own shell.
- A session that the Inbox starts gets the name of its thread as its session name. A session that the chief of staff starts is named by the chief of staff. The Inbox shows the thread name in both cases (`../06-worker-thread-and-card/README.md`).

## Can a session that the Inbox starts be started with a skill?

The owner asked whether Plannotator can include skills, so that a new agent started from a project launches the chief of staff.

- **Plannotator holds no skills of other plugins, and it does not need to.** A skill comes with a Claude Code plugin, and a Claude Code session that the Inbox starts loads the plugins of the user like any other session. The session of this run is the proof: the owner started it from the Inbox with the words "I want to start a new idea-to-code explore session", and it loaded `idea-to-code:explore`.
- **The first message is not a typed command.** The Inbox starts the session and hands it the first message as a message of the Inbox, headed `Plannotator Inbox: <subject> (<id>)` (the function that builds that text is in the installed program). So a leading `/idea-to-code:...` is not run by the harness as a slash command. The session reads the words and loads the skill itself.
- **The dialog has no field for a skill.** The search of the window code found no skill picker in New message. The fields of a start are the agent, the place, the model and the effort (`../02-session-start-and-thread-routing/README.md`).
- **A routine is a saved prompt that the Inbox can start.** `plannotator routine --help`: "A routine is a saved prompt that an agent on this computer runs on a schedule. The Plannotator Inbox starts each run and keeps every run in the routine's own thread". `plannotator routine create --help`: with no `--cron` and no `--at`, "it runs only when someone runs it". A routine carries a name, a prompt, a folder, an agent, a model, an effort and files. So a routine with no schedule is a saved start line. Routines are off on this machine (`plannotator inbox capability`: "routines off"), so none of this was run.

Not settled: whether each run of a routine is a new session, what the session of a run is named, and whether a run can stand as a long-lived session that later threads are addressed to.

## Open issues upstream that touch this, by title only

Read from the list of issues that the installed program carries, not opened:

- "Inbox: unclear how to start independent work with Oh My Pi; Add agent shows existing sessions" (backnotprop/plannotator#3443)
- "Inbox: let threads be renamed after creation (by the person, and by agents through the Inbox tool)" (backnotprop/plannotator#3297)
- "[Feature Request] Board: assign a card to another agent even when its current agent is active" (backnotprop/plannotator#3529)

Whether each is still open was not checked.

## Not settled

- Whether the installed version shows a plus on a single agent row. The code search found none; the owner's screen is the check.
- Whether a session that the Inbox starts can have Remote Control on. The Inbox has a config key for a settings file of the sessions it starts (`inboxLaunch.settingsFile`, named in note 02), and Claude Code has the user setting `remoteControlAtStartup`. The two together were not tried.

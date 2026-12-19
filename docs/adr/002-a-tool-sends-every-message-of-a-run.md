# ADR-002: A tool sends every message of a run to the owner

Status: Accepted
Date: 2026-12-18

In the context of how a run of the flow talks to its owner through the Plannotator Inbox, facing the cost in tokens of messages that an agent types by hand and rules of form that fade over a long session, we decided for one command that builds, sends and records every message of a run, and neglected a command that only prints and a command that sends only the fixed kinds of message, to achieve a low cost for each message and one form for each kind, accepting that the flow now rests on the script command of Plannotator and that a message of a kind that the command does not build, apart from the agent's own words that go from a text file, needs a change of the command.

## Context and Problem Statement

A session sends each message of a run with the Inbox tool of its harness. It types the whole body: the question blocks, the diagrams, the checklist. In one run, three messages held about 13 KB of typed text, of which about 3 KB was thinking that only an agent could write. The skills that write to the owner (the Idea phase, the build, verify, ship, the owner gate, the worker) each hold rules on the form of a message, and a session forgets them as its context grows. The log of the run and the Inbox reader stand beside this: a question is written to the log, printed, sent by hand and read back. Who builds and sends a message of a run?

## Decision Drivers

* Cost: the tokens that a session spends on a message, in every run.
* Uniform form: the owner reads each kind of message in one form, in every phase.
* One record: what the owner was sent stands in the log of the run, with no step that a session can skip.
* The size of the tool, and how much the flow rests on a tool it does not control.

## Considered Options

* A command that builds, sends and records every message of a run; the agent gives each fact once, and a message of its own words goes from a text file
* A command that prints each fixed kind of message, and the session sends it
* A command that sends only the fixed kinds of message, and a message of the agent's own words is sent by hand

## Decision Outcome

Chosen option: "A command that builds, sends and records every message of a run", because only it removes the typed send from every message and makes the record a part of the send. A print still leaves the send to the session, with the body in its context twice. Sending only the fixed kinds leaves a second road beside the tool, and the rules of that road stay in skill text.

### Consequences

* Good, because a session gives each fact once and gets one line back, so the body of a message that the command sends never enters its context; only a body that the command prints does.
* Good, because the form of each kind of message stands in one place, the command, and a test holds it.
* Good, because the send and its record are one call: the command writes each question before it sends it, and writes the `sent` status of each question that the answer of Plannotator names; where that answer names no card for a question, the question is sent and not recorded as sent, and the command says so on standard error and exits 1.
* Bad, because the flow rests on the script command of Plannotator and on the form of its answer, which the project does not control.
* Bad, because the command sends only where the shell names the session; elsewhere, with `--print` and with Plannotator off it prints, so two paths stay to test, and a printed body enters the context of the session, which sends it by hand only where its shell names no session.
* Bad, because the review of a gate and the first message that starts a thread stay outside the command, so "every message" has two named exceptions.

### Confirmation

The tests of the command call its command line with a stand-in program for Plannotator and read the body it was given, the records in the log and the exit code. A review checks that no skill tells a session to send a message of a run with the Inbox tool, apart from the review of a gate, the first message that starts a thread, and a harness whose shell names no session.

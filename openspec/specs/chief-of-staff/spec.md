# chief-of-staff Specification

## Purpose

The chief of staff is an optional session that the owner talks to in Claude Code. It names the kind of each request, answers short and state questions itself, and starts one named worker session for each other piece of work. A worker runs the flow up to each owner gate and talks to the owner in its own Inbox thread.

## Requirements

### Requirement: One session is the chief of staff
The chief of staff SHALL be one session that the owner starts and asks, in words, to be the chief of staff of the project. The skill SHALL hold no step that starts its own session. The owner hands it work in its chat or in a new thread of the Inbox addressed to it.

#### Scenario: The owner asks a session to be the chief of staff
- **WHEN** the owner starts a session in the project and asks it to be the chief of staff
- **THEN** the session loads the chief of staff skill and says that it is ready, with the count of live worker sessions of the project

### Requirement: The chief of staff names the kind of each request
For each request, the chief of staff SHALL judge whether it is a run of the flow or plain work, and SHALL name the kind it chose in the first line of its answer. A run of the flow is work that changes the repo through the four step commands. Plain work is a question, a research or any other work with no run. The owner corrects the kind with a reply, and the chief of staff SHALL follow the correction.

#### Scenario: A request to change the repo
- **WHEN** the owner asks for a new behaviour of the repo
- **THEN** the first line of the answer says that this is a run of the flow, and names the run

#### Scenario: A loose research
- **WHEN** the owner asks for a research that changes no file of the repo
- **THEN** the first line of the answer says that this is plain work

### Requirement: The chief of staff answers small things and hands out the rest
The chief of staff SHALL answer a request itself only when it is a question on the state of its workers, or a short question that it can answer by reading, with no write to the repo. It SHALL start one worker session for every other request. It SHALL NOT edit a file of the repo.

#### Scenario: The owner asks where the work stands
- **WHEN** the owner asks the chief of staff where its workers stand
- **THEN** the chief of staff answers itself, and starts no worker session

#### Scenario: The owner asks for a change
- **WHEN** the owner asks for work that writes to the repo
- **THEN** the chief of staff starts a worker session for it, and edits no file of the repo

### Requirement: A worker session is started by the start script
The chief of staff SHALL start a worker session only through the start script of the plugin. The script SHALL build one start line that gives the session its name first, turns Remote Control on under the same name, names the model and the effort, and hands the session the path of its brief. With its print flag, the script SHALL print the start line and SHALL start no session.

#### Scenario: The print flag
- **WHEN** the start script runs with the print flag, the name `Feat example`, a model, an effort and the path of a brief
- **THEN** it prints one start line that holds the name as the session name and as the name of Remote Control, the model, the effort and the path of the brief
- **AND** no session is started

#### Scenario: The flag of Remote Control does not take the prompt
- **WHEN** the start script prints a start line
- **THEN** the word after the flag of Remote Control is the name of the session, and the prompt is the last word of the line

### Requirement: The start script records the session id
When the start script starts a session, it SHALL read the session id from the output of `claude`. It SHALL write the id, the name and the folder of the session into one session file beside the brief, and SHALL print the id and the command that opens the session in a terminal. When the output holds no id, the script SHALL exit with a status other than 0 and SHALL name `claude agents` as the place to find the session.

#### Scenario: The start records the session id
- **WHEN** the start script starts a session and `claude` prints the line `claude attach 0a1c3855` among its output
- **THEN** the script prints the id `0a1c3855` and the command `claude attach 0a1c3855`
- **AND** the folder of the brief holds a session file with the id, the name and the folder of the session

#### Scenario: The output holds no id
- **WHEN** the start script starts a session and the output of `claude` holds no `claude attach` line
- **THEN** the script exits with a status other than 0 and names `claude agents`

### Requirement: The chief of staff gives the owner the way into each worker
After each start of a worker session, the chief of staff SHALL reply in the thread of the request with the name of the session, its id, the command `claude attach <id>` that opens it in a terminal while it runs, and the command that resumes it after it ended, from the folder it started in.

#### Scenario: The owner opens a worker in a terminal
- **WHEN** the chief of staff has started a worker session for a request of the owner
- **THEN** its reply in the thread of that request names the session, its id, `claude attach <id>` and `claude --resume <name>` with the folder to run it in

### Requirement: The name of a worker session has one form
The name of a worker session SHALL be a run name: a short title of at most 3 words and 24 characters, as `context-print name` counts them. The chief of staff SHALL pick the name by that standard. The start script SHALL check the name with `context-print name`, without `--new`, SHALL refuse a name that the check refuses, and SHALL then start no session.

#### Scenario: The name has the wrong form
- **WHEN** the start script runs with the name `Upload retries with backoff`
- **THEN** it exits with a status other than 0, names the limit of 3 words, and starts no session

#### Scenario: A short title
- **WHEN** the start script runs with the print flag and the name `Feat example`
- **THEN** it prints the start line and exits 0

### Requirement: The brief of a worker
The chief of staff SHALL write one brief file for each worker session before it starts the session. The brief SHALL hold the owner's request in the owner's own words, marked as a quote, the kind of the work, the name of the session, and what the worker must not do because another worker owns it. The chief of staff SHALL add no requirement of its own to the owner's words, and SHALL mark each line that it adds as its own.

#### Scenario: The owner's words reach the worker unchanged
- **WHEN** the chief of staff starts a worker for a request
- **THEN** the brief of that worker holds the request word for word, as a quote

### Requirement: A worker opens its thread first
A worker session SHALL load the worker skill as its first act. Before it reads any other file of the work, it SHALL send one message to the Inbox in a thread named exactly like its session, and SHALL make one Board card linked to that thread. When the owner started the thread, the worker SHALL join that thread by its name and SHALL make no second thread.

#### Scenario: A worker starts
- **WHEN** a worker session with the name `Feat example` starts
- **THEN** an Inbox thread with the name `Feat example` holds its first message before it has read a file of the repo
- **AND** a Board card of that thread exists

### Requirement: A worker talks to the owner itself
A worker session SHALL put each question for the owner into its own thread, and SHALL keep its Board card current as the work moves. The chief of staff SHALL NOT answer a question of a worker for the owner, and SHALL NOT pass an answer of the owner on to a worker. A follow-up of the owner on the work of a worker SHALL go to that worker.

#### Scenario: The owner answers a worker
- **WHEN** the owner answers a question in the thread of a worker
- **THEN** the worker gets the answer, and the chief of staff sends the worker nothing about it

### Requirement: A worker tells its starter when it stops or ends
When its work ends, or stops to wait for the owner at a gate, a worker session SHALL send one session message to the session that started it. The message SHALL name the worker, its thread and its state in one line. A worker SHALL send no other message to its starter, unless the starter writes to it first.

#### Scenario: A worker reaches the plan gate
- **WHEN** a worker stops at the plan gate
- **THEN** the chief of staff gets one session message that names the worker, its thread and the plan gate

### Requirement: The chief of staff keeps no record of its own
The chief of staff SHALL keep no file of its own on its workers, apart from the brief and the session file of each worker. To say where the work stands, it SHALL read the Board cards of the project, the list of sessions of Claude Code and the resume print of each run (`context-print resume`). It SHALL NOT wait for a worker inside a turn, and SHALL NOT poll a worker.

#### Scenario: A fresh chief of staff session
- **WHEN** a new session becomes the chief of staff while worker sessions of the project are live
- **THEN** it lists each live worker with its thread and its state, from the three records alone

#### Scenario: A run with a log
- **WHEN** a worker is at work on a run whose log the converter or a step command wrote
- **THEN** the chief of staff states where that run stands from the resume print of its log, and reads no `run.yaml` and no `questions.yaml`

### Requirement: The chief of staff names the count of live workers
Each time it starts a worker session, the chief of staff SHALL name the count of live worker sessions of the project in its answer. It SHALL hold no cap of its own.

#### Scenario: A third worker starts
- **WHEN** the chief of staff starts a worker while two worker sessions of the project are live
- **THEN** its answer says that three worker sessions are live

### Requirement: The autonomy gates the chief of staff
The chief of staff skill SHALL read `global.autonomy` of `i2c.yaml` before any other act, where a value of the workspace file wins. When the value is not `chief`, or the repo has no `i2c.yaml`, it SHALL start no worker session, and SHALL answer with one line that names `global.autonomy` and `/idea-to-code:setup`. When the value is `chief` and Plannotator is off, it SHALL start no worker session, and SHALL answer with one line that says that `chief` acts as `run` while Plannotator is off.

#### Scenario: The autonomy is not chief
- **WHEN** a session loads the chief of staff skill in a repo with `global.autonomy: run`
- **THEN** it starts no worker session
- **AND** its answer names `global.autonomy` and `/idea-to-code:setup`

#### Scenario: Plannotator is off for the chief
- **WHEN** a session loads the chief of staff skill in a repo with `global.autonomy: chief` and `global.plannotator: off`
- **THEN** it starts no worker session, and its answer says that `chief` acts as `run` while Plannotator is off

### Requirement: A worker runs the run at run
A worker session SHALL follow the autonomy of its run and hold no rule of its own on which step it starts. Its run SHALL be at `run` unless the owner named another value for it. A worker SHALL run the Idea phase up to the plan gate, and SHALL then build, unless the owner parked the change. The chief of staff SHALL pass the owner's words on a value in the brief of the worker. A worker SHALL NOT pass a gate for the owner.

#### Scenario: The Idea phase ends in a worker
- **WHEN** the grill of the Idea phase ends in a worker session whose run is at `run`
- **THEN** the worker goes on to the write stage with no word of the owner
- **AND** it stops at the plan gate

#### Scenario: A worker after the plan gate
- **WHEN** the plan gate of a worker's run at `run` has its outcome, and the owner did not park the change
- **THEN** the worker starts the build with no word of the owner, and goes on through verify to Ship, which stops at the final review for the owner and then marks the draft pull request ready

#### Scenario: A worker whose change is parked
- **WHEN** the owner answers the plan gate of a worker's run with approve and park
- **THEN** the worker starts no build, and the change stays committed on its pushed branch with its draft pull request

#### Scenario: The owner names step to the chief of staff
- **WHEN** the owner asks the chief of staff for a change "step by step"
- **THEN** the brief of the worker holds those words
- **AND** the run file of the worker's run holds `step`

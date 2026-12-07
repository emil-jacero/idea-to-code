# Tasks

Each task that edits a file under `skills/` names the `writing-for-agents` skill in its own line, because the task list of the build drops this line. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`.

## 1. The switch

- [x] 1.1 In `maintainer/test_check_config.py`, add tests that run the check script as a command on a temporary repo folder, for the scenarios The switch of the chief of staff is missing and The switch of the chief of staff has a value, and a test that `examples/i2c.yaml` passes with the new key
- [x] 1.2 In `skills/setup/check_config.py`, add `chief_of_staff` to the required switches of the `parts` block
- [x] 1.3 Add `chief_of_staff: off` to `examples/i2c.yaml`, and the key with its kind of value and its reader to `skills/setup/CONFIG.md` (with the `writing-for-agents` skill)
- [x] 1.4 In `skills/setup/SKILL.md`, add the chief of staff to the parts that setup asks, with one sentence on what the part is and that it needs Claude Code, and add a text test for the scenario Setup mends a file from before the switch (with the `writing-for-agents` skill)
- [x] 1.5 Verify `python3 -m unittest` passes

## 2. The run folder in the home folder

- [x] 2.1 In `maintainer/test_check_config.py`, change the tests of the lines that find the run folder: they run the lines in a temporary repo with a temporary home folder, for the scenarios Explore starts a run, Session in a linked worktree, Two checkouts with one folder name, The run folder is outside the checkout, A research run with no run, A run from before the update and Both places hold the run. Keep the submodule and the separate git folder cases, with the new place
- [x] 2.2 In `skills/grilling/RUN.md`, change the lines of Find the run folder: the project part is the full path of the main checkout with each `/` turned into `-`, the place is under the home folder, and an old run folder is moved, or copied when the main checkout cannot be written. Remove the line that writes `.i2c/.gitignore`. Change The layout and the text around it (with the `writing-for-agents` skill)
- [x] 2.3 Change each skill text and each reference page that names `.i2c/runs/` or `.i2c/research/` under the checkout as a place: `skills/grilling/LEDGER.md`, `skills/ledger/SKILL.md`, `skills/research/SKILL.md`, `skills/prototype/SKILL.md`, the four step command skills, `README.md` and `docs/reference/` (with the `writing-for-agents` skill)
- [x] 2.4 Add a text test that no file under `skills/` names `.i2c/runs/` under the checkout as the place of a run
- [x] 2.5 Verify `python3 -m unittest` and the tree check pass

## 3. The start script

- [x] 3.1 Add `maintainer/test_start_worker.py`: tests that run `skills/chief-of-staff/start_worker.py` by its path with the print flag and read the exit status and the printed line, for the scenarios The print flag, The name has the wrong form and The flag of Remote Control does not take the prompt
- [x] 3.2 Write `skills/chief-of-staff/start_worker.py`: it takes the name, the model, the effort, the path of the brief and the folder to start in, checks the form of the name, builds the start line with the name first, Remote Control under the same name and the prompt last, prints it under the print flag, and starts the session otherwise. It needs only `python3`
- [x] 3.3 Verify `python3 -m unittest` passes

## 4. The worker skill

- [x] 4.1 Add `maintainer/test_worker_skill.py`: text tests that find, in `skills/worker/SKILL.md`, the rule of each of the scenarios A worker starts, The owner answers a worker, Explore ends in a worker and A worker reaches the plan gate, and that find the go-on rule in each of the four step command skills for the scenario A session that is no worker
- [x] 4.2 Write `skills/worker/SKILL.md`: Claude Code only, with the stop for another harness; the thread first, under the name of the session, or the owner's thread by its name; the Board card; each question to the owner in the thread; the go-on rule up to each owner gate; the one session message to the starter at a stop or an end; the worktree before the first write; the run folder in the home folder (with the `writing-for-agents` skill)
- [x] 4.3 In `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md`, add one sentence to the last step: a session that loaded the worker skill starts the next step command as that skill says, and every other session names the next step and stops (with the `writing-for-agents` skill)
- [x] 4.4 Verify `python3 -m unittest` and the tree check pass

## 5. The chief of staff skill

- [x] 5.1 Add `maintainer/test_chief_of_staff_skill.py`: text tests that find, in `skills/chief-of-staff/SKILL.md`, the rule of each of the scenarios The switch is off, The owner asks a session to be the chief of staff, A request to change the repo, A loose research, The owner asks where the work stands, The owner asks for a change, The owner's words reach the worker unchanged, A fresh chief of staff session, A third worker starts and The chief of staff skill is loaded in agy, and a test that the switch is read before any other act
- [x] 5.2 Write `skills/chief-of-staff/SKILL.md`: Claude Code only, with the stop for another harness; the switch first; the kind of each request in the first line; what it answers itself and that it edits no file of the repo; the brief file with the owner's words as a quote; the start through `start_worker.py`; the count of live workers at each start; the three records it reads for the state; no wait and no poll; no answer for the owner and no relay (with the `writing-for-agents` skill)
- [x] 5.3 Add the two skills and the new place of the run folder to `README.md` and to the pages under `docs/reference/` that list the skills and the config keys, and to both plugin manifests where they list skills
- [x] 5.4 Verify `python3 -m unittest` and the tree check pass
- [ ] 5.5 At verify, by hand: run The live check of `design.md` once, and write its result into the verify report

## 6. The way into a worker

- [ ] 6.1 In `maintainer/test_start_worker.py`, add tests that run `skills/chief-of-staff/start_worker.py` without the print flag, with a fake `claude` first on PATH and a temporary HOME, for the scenarios The start records the session id and The output holds no id
- [ ] 6.2 In `skills/chief-of-staff/start_worker.py`, read the id from the `claude attach <id>` line of the output of `claude`, write the id, the name and the folder into a session file beside the brief, and print the id and `claude attach <id>`; with no such line, exit other than 0 and name `claude agents`
- [ ] 6.3 In `maintainer/test_chief_of_staff_skill.py`, add a text test for the scenario The owner opens a worker in a terminal
- [ ] 6.4 In `skills/chief-of-staff/SKILL.md`, add the reply in the thread of the request after each start: the name, the id, `claude attach <id>`, and `claude --resume <name>` with the folder to run it in (with the `writing-for-agents` skill)
- [ ] 6.5 Verify `python3 -m unittest` and the tree check pass

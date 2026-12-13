# Tasks

The build starts at the plan gate, before the Testing optimization change (#64). Each slice has tests of its command, and no slice adds a word test. Load the `writing-for-agents` skill for each task that edits a file under `skills/`. The skill texts get no word tests: verify reads them against the specs. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`; the whole suite takes several minutes, so run it in the background with a log. The ledger tool and the start script use the standard library and PyYAML only. No text of the kit names a project of the owner.

## 1. A run takes a short name and records its thread

- [x] 1.1 Add tests to `maintainer/test_ledger.py` for the ledger-tool scenarios A short title, A title with other characters, Four words, Too many characters, No letter or digit, The name of a branch, The name of a run folder, A free name, The form only, The thread is recorded, A second call, An empty thread name and No run file. Each test runs `ledger.py` as a command on a scratch git repo and a scratch home folder of run folders
- [x] 1.2 Add the commands `name` (with `--new` and `--root`) and `thread` to `skills/ledger/ledger.py`, as the interface sheet gives them; `thread` writes its block before `events` the way `autonomy set` does. Verify with the tests of 1.1
- [x] 1.3 In `skills/idea/SKILL.md`, Start the run: take the name from the owner's words or ask one question in the chat with three names that pass `name --new`, check every name with `name --new`, then create the thread with that name and record it with `ledger.py thread`. Verify by reading it against the idea-phase scenarios The owner gives a name, The owner gives no name, A name over the limit and The name is free
- [x] 1.4 In `skills/inbox/SKILL.md`, The thread, and in `skills/grilling/RUN.md`, The name, A run of the workspace and run.yaml: the thread carries the run name with no project part, the run folder its kebab form, a thread that the owner started keeps a name that passes the check, and `run.yaml` holds `thread`. Name the commands `name` and `thread` in `skills/ledger/SKILL.md`. Verify by reading them against the plannotator-inbox and run-folder scenarios of this slice

## 2. The box at the top of a pull request and the thread's list

- [ ] 2.1 Add tests to `maintainer/test_ledger.py` for the ledger-tool scenarios A run with a thread and No thread
- [ ] 2.2 Add the command `block` to `skills/ledger/ledger.py`, as the interface sheet gives it. Verify with the tests of 2.1
- [ ] 2.3 In `skills/pr/SKILL.md`: the body of a run's pull request starts with the output of `ledger.py block`, with nothing above it; the box is not counted against the word cap; Ship keeps it first; the Done when check of the body looks for it. Verify by reading it against the pull-request scenarios The draft of a run with a thread, Plannotator is off, The box comes first, Ship rewrites the body and The word count
- [ ] 2.4 In `skills/inbox/SKILL.md`, The messages of a run: the first message after the draft opens passes the pull request in `pulls`, and a bare mention does not count. Name the command `block` in `skills/ledger/SKILL.md`. Verify by reading it against the plannotator-inbox scenarios The draft opens and A run cut into several changes

## 3. The change takes the run name, and a part names its place

- [ ] 3.1 Add tests to `maintainer/test_ledger.py` for the ledger-tool scenarios The part is recorded, A part out of range, A later part with no part before it, A total below two, A part and A part with no number before it
- [ ] 3.2 Add the command `part` to `skills/ledger/ledger.py`, and the part line to `block`, as the interface sheet gives them. Verify with the tests of 3.1
- [ ] 3.3 In `skills/idea/WRITE.md`, step 7, and in `skills/grilling/RUN.md`, The rename at the write stage: the change takes the kebab form of the run name, and only a part of a cut run takes a name of its own, renames its run folder and records its part with `ledger.py part`. In `skills/pr/SKILL.md`, find the pull request of the part before with `gh pr list --head <after>` and pass it as `--after-pr`. Name the command `part` in `skills/ledger/SKILL.md`. Verify by reading them against the idea-phase scenarios A run of one change and A run cut into several changes, the run-folder scenario The change gets another name than the idea, and the pull-request scenarios The fourth of six parts, The first part and A run of one change

## 4. A worker takes a short name

- [ ] 4.1 Change `maintainer/test_start_worker.py` for the chief-of-staff scenarios The print flag, The flag of Remote Control does not take the prompt, The name has the wrong form and A short title, with the name `Feat example` in place of the old form
- [ ] 4.2 In `skills/chief-of-staff/start_worker.py`, check the name with `../ledger/ledger.py name` without `--new`, and exit 2 with its line when it refuses. Verify with the tests of 4.1
- [ ] 4.3 In `skills/chief-of-staff/SKILL.md` and `skills/worker/SKILL.md`, the name of a worker is a run name, and the start line shows `--name "<run name>"`. Verify by reading them against the chief-of-staff scenario A worker starts

# Build report: wider-research-rule

Base: main

The build ran in one session, from the first slice to the last, with no stop and no resume. Each slice had a fresh test writer of the size `large` and a fresh code writer of the size `medium`. Before the first slice, the claims check listed no claim, and the test command (2066 tests) and the check command passed.

## Slices

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: The unknowns | `f2fcac7` test(grilling): cover the rule of the unknowns | `b622a83` feat(grilling): list and settle the unknowns of the idea phase |
| S2: The sixth field in the config, with version 3 | `65f4dab` test(setup): cover the sixth slice field and version 3 of setup | `f8489e1` feat(setup): name the evidence field and raise the config to version 3 |
| S3: The field in the write stage and the build | `fbae3dc` test(idea): cover the evidence field in the write stage and the build | `d458745` feat(idea): write and read the evidence field of a slice |
| S4: The check of a research note | `f076543` test(research): cover the check of a research note | `ec9cb7b` feat(research): check a research note before a writer reads it |
| S5: The evidence in the briefs | `887ff8a` test(slice-build): cover the evidence in the briefs of the writers | `dbf02ef` feat(slice-build): pass the evidence of a slice to its writers |

Docs commit: `095840d` docs(reference): name the check of a note and the step to version 3.

## Assumptions of the writers

- S1, where does each rule stand? The whole rule of the unknowns stands in `skills/grilling/UNKNOWNS.md`. The three texts that settle a fact name that file, and the stop rule stands in no other skill file.
- S1, how do the Idea files name the rule? They name `UNKNOWNS.md` in the same sentence as `idea-to-code:grilling`, the form the repo uses for a file of another skill.
- S1, which command records the lookup? `claim add --mark open` for the guess, `claim update` for the lookup.
- S1, where does the switch of side steps go in the grilling skill? One sentence keeps the literal text that the tree check requires; the full rule stays in `UNKNOWNS.md`.
- S2, do the check-script fixtures move to version 3 in the tests commit? Yes: 32 fixtures and 8 inline texts, as the tests commit of version 2 did.
- S2, where does the `Evidence:` line of a change with no Slices section go? Directly under the `## N.` heading, after the `Seam:` line.
- S2, which texts name the sections that a file reads? The intro of `skills/setup/MIGRATE.md` and step 2 of the migration in `skills/setup/SKILL.md` now name the sections of versions 2 and 3.
- S3, does the write stage write the field where a repo's rule names five fields? Yes, in every plan: the requirement A slice names the evidence it rests on has no condition. This was the session's choice, given to the writer.
- S3, how is a research note named in the field? By the path of its `README.md`.
- S3, how did `skills/slice-build/SKILL.md` stay under 24,000 bytes? Two nearby sentences were shortened with the same meaning.
- S4, where does the check stand? `skills/research/SKILL.md` holds what the check is; step 5 of `skills/idea/WRITE.md` holds when it runs and what follows.
- S4, who records the marks of the check? The step that started it; the check writes no ledger entry.
- S5, where do the leave-out rule and the paths from the repo root stand? In the input bullets of `skills/slice-build/BRIEFS.md`; `SKILL.md` holds one sentence.
- S5, how did `skills/slice-build/SKILL.md` stay under 24,000 bytes? Two sentences were cut: "The owner may have typed the command, or it may have loaded on a request in words, or on a yes in words after you named it." and ", and the build report names it" after the default branch.
- Docs, where does the check of a research note stand in the docs? In The side step of `docs/reference/idea.md`.

## Bugs, fix slices and leads

No bug was fixed or left, and no fix slice was added.

Leads for verify:

- A sentence in `skills/grilling/SKILL.md`, Facts are yours, reads awkwardly: two colons and an unclear "it" in the sentence that names `UNKNOWNS.md`.
- The two sentences that S5 cut from `skills/slice-build/SKILL.md` to stay under the byte cap: the first said how the build command may load (the description of the build command and `AGENTS.md` still say so), the second said that the build report names the default branch (The report still asks for the line `Base:`).
- The tree check of the owner's checkout, with the private-words list, flags the private project word in `evidence/01-evidence-reads-by-subagents/scan_evidence_reads.py`. The owner adds an allow rule to that list, as the owner answered at the plan gate.

## Disputed tests

None.

## Guard tests

- S1: the write stage goes on with the finding of a side step (An assumption shows up in the write stage); a finding that contradicts a settled entry writes a replacing entry, and a new owner decision is asked before the change is written (A finding overturns a settled entry).
- S2: the check script passes on a file from before the version (A file from before the version); the check script accepts the keys of the record of version 2 (version 3 changes no key); a file that is ahead is refused.
- S3: step 9 comes before the plan commit (A named file is missing); the Libraries section gives the version of each library (A slice that uses a checked library).
- S5: the slice block input of the test writer names no evidence field (A note on the design); step 2 of the test writer still takes expected values from the spec (Expected values stay with the spec); the code review names no path under `evidence/` (The code review of a change with evidence); the docs writer and the verify sub-agent name no path under `evidence/` (The docs writer and the verify sub-agent).

## Base failures and checkout failures

None.

## Failed checks

None. Every red check, test lock, test command and check command passed on its first run. In S2, four tests of `maintainer/test_setup_trim.py`, a file outside the slice's May affect list, were red between the tests commit and the code commit, because the raised fixtures read as ahead of the plugin; they passed after the code commit.

## Stops

None.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules
Check command: `python3 -I -B maintainer/check_tree.py`, 19 checks, 0 failed, at each code commit and at the docs commit

## Fix round

Base: main. The round after verify pass 1, which reported one finding (the live check was not run) and eight leads.

### Findings and routes

1. **The live check was not run** (Owner). The owner allowed a fresh sub-agent to run it in the scratch repo, with nested sessions inside that folder only. The live check ran on the plugin of this branch:
   - **Point 1, the `Unknowns:` list and the open claims: did not hold.** The first answer wrote "Unknowns: none still open", and the session read the git docs before it wrote the matching guesses as `open`. Route: Test first. Tests `0a11821`, fix `3fbd886`: the list keeps a line for each unknown found, also one that a lookup settled, with its mark and source; `none` only when no unknown was found; the guess comes before the read, the reads of the facts step included.
   - **Point 1, rerun on `3fbd886` (the owner asked for the rerun): the design's point holds.** The eight lines of the list each went in as `open` before the read that settled them, kept their mark and source, and the list was not `none`. Seven facts that were never guesses slipped: three facts of the repo were read first and then written as `open` with the source "not looked up yet", and four facts learned while reading went in as `true` and stayed off the list. Route: Owner, then Test first. The owner chose to add a rule: a fact learned by a read, with no guess before it, is not an unknown; its claim holds its mark and source from the start, never `open`, and the list holds no line for it. Spec edit and tests `ba3b136`, fix `7b705a4`.
   - **Point 2, the sixth field, `CHECK.md` and `outside tool`: holds.** `Evidence:` is the sixth line of the slice block, `CHECK.md` stands beside the note with 6 of 6 claims confirmed, and both runnable checks carry `outside tool`. Caveat: the research note exists only because the sub-agent, playing the owner, asked for it; the installed git docs settled the facts by reading.
   - **Point 3, the briefs: holds.** The brief of the code writer names all three evidence files. The brief of the test writer names the files with `outside tool`, the research note on git's documentation among them. The owner answered that a note on how a program this repo did not write behaves may carry `outside tool` and so reach the test writer; the spec stays as it is.
2. **Leads 2, 5, 6 and 7** (Fix, on the owner's answer): `67b1340` clears the wording slips in `skills/grilling/SKILL.md`, the comment in `skills/setup/check_config.py`, `docs/reference/setup.md` and the Impact line of `proposal.md`.
3. **Lead 1** (Fix): `7b41afe` drops the private project word from this report. The evidence script keeps its two hits, which the owner's allow rule covers.
4. **Leads 3, 4 and 8** (Lead): no change.

### Questions to the owner

- How does the live check run? A fresh sub-agent in the scratch repo.
- Fix the small text leads in this round? Fix 2, 5, 6 and 7.
- May a research note on how an outside tool behaves carry `outside tool`? Keep it: yes.
- Does the live check run point 1 again after the fix? Yes, before the second verify pass.
- How does the rule treat a fact that the session learned by reading? Add the sentence: recorded with its mark and source, never as open, and not an unknown.

### Commits

- `7b41afe` docs(openspec): drop a private word from the build report
- `67b1340` docs(grilling): clear four wording slips that verify found
- `0a11821` test(grilling): cover the unknowns that a lookup settled first (`Tests-For: verify`)
- `3fbd886` fix(grilling): keep settled unknowns and guess before each read
- `ba3b136` test(grilling): cover a fact that a read taught with no guess (`Tests-For: verify`)
- `7b705a4` fix(grilling): record a fact learned by a read with its source

### Checks

Every red check, test lock, test command and check command of the round passed on its first run: 7 and 3 new tests red on an assertion; the test files unchanged since each tests commit; the full suite OK at `3fbd886` (2204 tests) and at `7b705a4` (2207 tests), 8 skipped (`markdown_it`).

### Leads

- The live check's own writes: run folders under `<home>/.i2c/runs/` and throwaway repos from `mktemp -d`, by the plugin's design; a research sub-agent fetched from github.com and removed its clone.
- A `.ledger.lock` file stays untracked in the change folder of the nested run; it comes from `ledger.py`, which this change does not touch.
- The `Unknowns:` list and the `Checked claims:` list use different wording, and the list's lines carry no claim ids, so a reader maps a line to its claim by guessing.
- The question number in the first answer ("Q1") differs from its ledger id (`q2`).
- The test writer brief of the nested build pointed at `check.sh` of the runnable check as the way to make each state of git, beyond the words of the field; `BRIEFS.md` allows fixtures to follow the file.
- The live-check recipe in `design.md` expects a research note to come about by itself; an idea on a tool whose docs are installed locally settles the facts by reading.
- One long line in `docs/reference/idea.md` step 4, past the wrap width of its neighbours.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules
Check command: `python3 -I -B maintainer/check_tree.py`, 19 checks, 0 failed, at `67b1340`, `3fbd886` and `7b705a4`

## Fix round

Base: main. The round after verify pass 2 (on `57933ed`), which reported two findings and seven leads. The live check was judged from its results; the live result of point 1 predates `7b705a4`, and the owner chose no live run after it.

### Findings and routes

1. **`skills/setup/CONFIG.md` said "The current version is 2."** (Owner, then Fix.) The owner chose to fix it in this change. It now says 3.
2. **The proposal, the design and `docs/reference/build.md` said that the code review, the docs writer and the verify sub-agent "get no evidence".** Both the code review and verify read the evidence files, because the files are in the diff they review. (Owner, then Fix.) The owner chose to narrow the wording to what the spec asks: no prompt and no brief of the code review, the docs writer or the verify sub-agent names an evidence file, and the evidence folder stays in the diff they read. The spec stays as it is.
3. **Lead 2: `skills/idea/WRITE.md` step 3 defined an unknown without the exception of `7b705a4`.** (Owner, then Fix.) It now uses the words of Idea step 2: a fact that you cannot state with a source yet.
4. **Lead 3: the build counted the fields of a slice block.** (Owner, then Fix.) `skills/slice-build/SKILL.md` and `BRIEFS.md` now name the missing field instead of a count.
5. **Leads 1 and 4 to 7:** no change.

### Questions to the owner

- Finding 1: fix it in this change.
- Finding 2: narrow the wording, "no prompt and no brief names an evidence file".
- Leads 2 and 3: fix them with findings 1 and 2.

### Commits

- `c80b1f7` docs(setup): correct four stale lines that verify pass 2 found

### Checks

The test files were unchanged since `57933ed`; the full suite OK at `c80b1f7` (2207 tests, 8 skipped, `markdown_it`).

### Leads

- The rule of `7b705a4` leaves it to the session to say whether it guessed before it read; the ledger keeps only the last mark, so a skipped guess and a fact learned by a read look the same afterwards.
- The description of `skills/prototype/SKILL.md` still triggers on "an assumption that only running code can settle", narrower than rule 3 of `UNKNOWNS.md`.
- `StepToTwo` and `StepToThree` in `skills/setup/migrate_config.py` differ only in the number; task 2.3 asked for this layout.
- `maintainer/test_unknowns.py` has three blank lines before `class AFactLearnedByARead`.
- The spec heading "The other sub-agents get no evidence" keeps its short form; its requirement text already says that no brief names an evidence file.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules
Check command: `python3 -I -B maintainer/check_tree.py`, 19 checks, 0 failed, at `c80b1f7`

## Fix round

Base: main. The round after verify pass 3 (scoped to `57933ed..5ea16f6`), which reported two findings and four leads.

### Findings and routes

1. **The scenario "A new unknown in the write stage" of the delta spec `unknowns` kept the old definition of an unknown** (a fact that no claim of the ledger states), so it asked for an `open` claim for a fact that the write stage had just read. (Owner, then Fix.) The owner chose to fix it in this change. Its WHEN line now reads: a fact that the design rests on, that no claim of the ledger states, and that the session cannot state with a source yet. The scenario name stays.
2. **`docs/reference/idea.md` said that a plan from before the field "has five fields".** A plan under the older rule has four. (Owner, then Fix.) It now says that such a plan has no `Evidence` line; the same count in `proposal.md` (Impact) and `design.md` (Risks) is corrected the same way.
3. **Leads 1 to 4:** no change.

### Questions to the owner

- The two stale lines of verify pass 3: fix round 3, with the spec line edited by the session and the docs sentence by a fresh writer.

### Commits

- `dffddda` docs(openspec): correct the last two stale lines of the unknowns

### Checks

The test files were unchanged since `5ea16f6`; the full suite OK at `dffddda` (2207 tests, 8 skipped, `markdown_it`).

### Leads

- The scope `setup` of `c80b1f7` covers one of its seven files.
- The narrowed wording in the proposal, the design and `docs/reference/build.md` ("names an evidence file") says less than the spec, which also bans naming an evidence folder; the repo meets both.
- `docs/reference/build.md:212` is 108 characters long, past the usual wrap of 100.
- The comment at `maintainer/test_writer_context.py:257` still says "a block of four fields gives no `May affect:` line"; the test passes.
- `decisions.md` and `questions.yaml` keep the counts of the questions as the owner answered them ("slice blocks of five fields"), as records.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules
Check command: `python3 -I -B maintainer/check_tree.py`, 19 checks, 0 failed, at `dffddda`

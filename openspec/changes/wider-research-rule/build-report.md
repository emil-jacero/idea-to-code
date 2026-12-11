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

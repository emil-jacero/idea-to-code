# Do the sub-agents of build and verify open the evidence of a change?

## Question

In real builds and verify runs of this flow on this machine, do the test writers, the code writers and the code-review sub-agents open the files in `openspec/changes/<change>/evidence/`? The briefs in `skills/slice-build/BRIEFS.md` name the change folder but never `evidence/`. The design question behind it: must the briefs name the evidence for it to be read, or is it read already through the link in `design.md`?

## Answer

The link in `design.md` does not get the evidence read: of 219 sub-agents whose change folder held evidence, 34 read a file in it, and 31 of those 34 had the evidence named in their brief by the build session; where the brief named nothing, 3 of 167 read a file.

Read on 2026-12-06. All numbers are from `raw-output.txt`, written by `scan_evidence_reads.py`, unless a line says "by reading".

## 1. Sub-agents identified

5,609 sub-agent transcripts scanned, first records from 2026-11-04 to 2026-12-06.

| Role | Identified | idea-to-code | Other repos (4, and runs whose repo folder is gone) | Scratch trial repos |
|---|---|---|---|---|
| Test writer | 174 | 54 | 91 | 29 |
| Code writer | 157 | 39 | 86 | 32 |
| Code review | 89 | 21 | 42 | 26 |
| Total | 420 | 114 | 219 | 87 |

- A scratch trial repo is a throw-away repo under `<home>/.cache`, made to try the flow out (29 folders).
- 24 of the 420 were started by a workflow script (8 per role).
- 9 of the 89 code-review prompts are older than the first commit of this plugin (2026-11-24). They hold the same smell list, so they come from the skill this one was made from. None of them is counted below.
- Not counted: 43 prompts that hold a review marker but no pasted smell list. By reading their first lines: research briefs that quote the markers (the brief of this scan is one), reviewers of another axis, and runners of trials.

## 2. Of those, the change folder held `evidence/` when they ran

| Role | Counted | Not counted: evidence came later | No evidence folder | Not known |
|---|---|---|---|---|
| Test writer | 94 | 20 | 32 | 28 |
| Code writer | 87 | 7 | 32 | 31 |
| Code review | 38 | 1 | 15 | 35 |
| Total | 219 | 28 | 79 | 94 |

- All 219 are shown at the time of the run, by one or more of: a commit of an evidence file before the sub-agent's first record (192), the parent session naming a file in the folder before that record (114), the sub-agent's own successful call on the folder (55). None rests on "the folder is there today" alone.
- The 219 come from 15 changes: 6 of idea-to-code (84 sub-agents), 6 of another repo (116), 2 of another repo (18), 1 of a scratch trial repo (1).
- "Evidence came later": the folder is on disk today, but its first commit is after the sub-agent started and no transcript shows it earlier.
- "Not known": 85 of the 94 ran in scratch trial repos that are gone; 9 are code reviews in other repos.
- Kinds of file in the 15 evidence folders today: notes (README, findings and other Markdown), check or prototype code, data and output files. A change with check code stands behind 152 of the 219.

## 3. Of those, calls on a path inside the change's evidence folder

| Role | Counted | Read a file | Searched its text only | Listed the folder only | No call |
|---|---|---|---|---|---|
| Test writer | 94 | 15 | 3 | 7 | 69 |
| Code writer | 87 | 18 | 2 | 3 | 64 |
| Code review | 38 | 1 | 6 | 0 | 31 |
| Total | 219 | 34 | 11 | 10 | 164 |

- "Read a file" is a Read tool call, or a shell command that prints or copies a file of the folder. All 34 have a successful call.
- "Searched only" is `grep`, `git grep` or the Grep tool over the text of its files, and no read.
- "Listed only" is `ls`, `find`, a Glob, or a `git diff --stat` on the folder.
- idea-to-code alone: test writers 4 read, 3 searched, 4 listed, 25 no call (of 36); code writers 7, 1, 1, 21 (of 30); code review 1, 0, 0, 17 (of 18). The other repos show the same pattern (`raw-output.txt`, section 3).
- Of the 164 with no call, 66 still saw the name of the folder in tool output (a listing of the change folder in most cases); for 6 of them the output held the path of a file inside it.
- No code-review sub-agent got evidence text through its diff output (0 of 38). 4 of them left the evidence out of their diff commands with an exclude pathspec or `grep -v`.
- 2 sub-agents read the evidence of another, archived change. The script sees 3 code writers write into the evidence folder (a trial record, screenshots with a note, a lint fix); a read of an item after the sub-agent's own write to it is not counted as a read (2 sub-agents).

## 4. What led them there, and what they read

The build session already names the evidence in the brief in 52 of the 219 cases, though `BRIEFS.md` does not ask for it: in the line of the change folder input in 33, and only elsewhere in 19 (the slice block, the tasks text, a finding, an added paragraph).

| What the sub-agent had | Sub-agents | Read a file | Searched only | Listed only | No call |
|---|---|---|---|---|---|
| Brief names a file or an item of the evidence | 39 | 28 | 5 | 0 | 6 |
| Brief names the folder `evidence/` only | 13 | 3 | 5 | 3 | 2 |
| Brief names nothing; it read `design.md`, and the text it got names an item | 33 | 1 | 0 | 4 | 28 |
| Brief names nothing; it read `design.md`, and the text it got names none | 46 | 1 | 1 | 2 | 42 |
| Brief names nothing; it did not read `design.md` | 88 | 1 | 0 | 1 | 86 |

- Writers only, with a file or an item named in the brief: 28 of 32 read a file, 3 searched, 1 made no call (by reading: its brief said that the trial recorded in that item was not its job).
- `design.md` first: 10 of the 34 readers read `design.md` before their first evidence call, and for 7 of them that text names an evidence item. For 6 of those 7 the brief named the evidence too. `design.md` was the only pointer for 1 reader (a test writer). 2 readers had no pointer that the scan can see: a code writer that listed the change folder first, and a code-review sub-agent that read a note which a code writer of the same build had added to the folder.
- The link is there: the `design.md` on disk today names an item of the evidence in 14 of the 15 changes. With that as the measure, 143 sub-agents had a `design.md` that links the evidence and a brief that names nothing: 3 read a file, 1 searched, 5 listed, 134 made no call.
- Many never open `design.md`: 58 of 94 test writers, 49 of 87 code writers and 4 of 38 code-review sub-agents read it.
- Kind of file, test writers that read (15): a note 14, check or prototype code 8, both 7.
- Kind of file, code writers that read (18): a note 13, check or prototype code 10, both 5.
- The 1 code-review reader read a README note. No sub-agent ran a check. 1 code writer copied evidence files out, into a scratch folder.
- Code review: 11 of the 38 prompts name the evidence. 9 of the 11 tell the reviewer to skip it, to skim it or to treat it as a throw-away prototype (by a word match, and the same 9 by reading); the other 2 name it as a reason why the diff is large.

## 5. What a writer did with what it read

Counts by script, for the 34 readers:

| Signal | Test writers (15) | Code writers (18) | Code review (1) |
|---|---|---|---|
| Text it wrote afterwards shares 1 or more long lines with evidence text it got | 3 | 11 | 0 |
| The same, 5 or more lines | 0 | 4 | 0 |
| Text it wrote names a path into the evidence | 7 | 3 | 0 |
| Its last message names a path into the evidence | 4 | 6 | 0 |

By reading the readers' own messages (each line with the word evidence, prototype or pilot):

- Test writers, 5 of 15 say that a test value, a fixture or the shape of a stand-in came from the evidence. 1 put two evidence files into its tests as constants and checked them against the files byte for byte; the slice block in its brief named the file. 1 pinned an expected prompt text to the form a check script uses. 2 took record and answer shapes from a check script, a data check and a research note. 1 built an error value in the shape that the check program shows a library returns. The brief named the evidence in all 5.
- Code writers, 8 of 18 say or show that code or a value came from the evidence. 1 copied a prompt text word for word from a check script. 1 reused lines of an HTML prototype in the page it wrote. 1 took dependency hashes from an evidence file, as its task said. 1 took pinned action hashes and one left-out setting from two README notes. 1 quoted a sentence of a research note into a README. 1 took a container image from a prototype. 1 modelled a throw-away smoke check on a check script (26 shared lines, in a scratch file, not in the repo). 1 copied evidence files to a scratch folder to drive a smoke run.
- 3 more code writers read a trial note for the method of a trial, ran the trial and wrote the result back into the note, as their tasks said. 1 edited two evidence files to clear a lint finding.
- The other 10 test writers and 6 code writers: `not settled`. Their messages do not say what the evidence was used for, and 3 shared lines or fewer prove nothing.
- Whether a sub-agent that did not read the evidence needed it: `not settled`. A transcript does not show what a writer missed.

## Method

- Layout. This machine keeps each sub-agent in its own file: `<home>/.claude/projects/<project>/<session>/subagents/agent-*.jsonl` (826 files) and `.../subagents/workflows/<wf id>/agent-*.jsonl` (4,783 files). The 383 parent transcripts hold no sidechain record (`layout-output.txt`). The scan used the separate files, in all project folders.
- Role. The first user message is the brief. A test writer starts with "You write the tests for", a code writer with "You write the production code for"; a fixed note that a workflow script puts in front is skipped. A code-review prompt holds "baseline smell" or "documented standard" and 3 or more smell names of the pasted baseline.
- Change. Writers: the name after "OpenSpec change" in the brief. Code review: a change path in the prompt (29), else the change path named most in its own tool calls and results (51), else the one the parent session named most in its last 400 records (2); 7 not found.
- Repo. The `cwd` of the transcript, the root that the brief names, and the git work trees of that repo. The plugin moved once, so its own runs are matched by the folder name `idea-to-code`. When the folder is gone, the change is looked up by name in every repo a transcript worked in.
- Evidence at the time. `git log --all` for the first commit with a file under the change's `evidence/` (live or archived path); a search of the parent transcript, up to the sub-agent's first record, for a path into the folder; the sub-agent's own successful call.
- Evidence call. A Read, Grep or Glob call with a path that has the component `evidence` under `openspec/changes/<change>/` or its archived folder. A Bash call is split into its simple commands with quotes, heredocs and `$(...)` honoured; `cd`, variables and `for` loops are followed inside the one call. The verb gives the kind: `cat`, `head`, `sed`, `git diff` and the like read; `grep` searches; `ls`, `find`, `wc`, `git diff --stat` list; `cp` out of the folder copies. The pattern of a `grep`, an exclude pathspec and a redirect target are no reads. A path only counts when it resolves into the change folder; test fixtures with a folder named `evidence` do not.
- Pointers. The brief "names an item" when it holds a path to a thing inside this change's evidence folder; "the folder only" when one line holds the change folder and `evidence/`. For `design.md`, the same test runs on the tool result of each read of it.
- Shared lines. Lines of 30 characters or more that stand in evidence text the sub-agent got and in text it wrote later outside the evidence folder (Write, Edit, a heredoc).
- Run again: `python3 -I scan_evidence_reads.py --out raw-output.txt`, and `python3 -I layout_probe.py --out layout-output.txt`. The scan runs three read-only git commands (`rev-parse`, `worktree list`, `log`) in each repo it finds.

## Limits

- No experiment. The session names the evidence in a brief when it judges that the slice needs it. So the high read rate with a named path and the low rate without one also reflect which slices needed the evidence. What the numbers do show: a link in `design.md` alone led to a read in 1 of 33 cases where the sub-agent got that link, and a path in the brief was followed in 28 of 32 writer cases.
- A small base: 15 changes, 3 repos and 1 trial repo, one owner, 12 days (2026-11-25 to 2026-12-06). Two repos give 200 of the 219.
- Old transcripts may be gone: the oldest record is from 2026-11-04. A code review that the session did itself, without a sub-agent, is not seen.
- The time test is for the folder, not for each item. An item that was added during the build counts as there for every sub-agent after the folder's first commit.
- The shell parser is a heuristic, not a shell. I read the commands of every sub-agent with an evidence call in the debug output and changed the rules until they agreed with my reading; after the last rule changes I read the result lines again, not every command. A read that names no evidence path (a recursive `grep` over the change folder) is not counted as a read: the 6 cases above are the only trace of it.
- "Searched only" can still show evidence lines to the sub-agent. It is kept apart from "read" because the searches seen here look for one word or for leaked keys.
- Shared lines include throw-away scripts and can hold a generic line (an import). Read the 1-line cases as weak.
- The part "by reading" in section 5 rests on the sub-agents' own messages. It is a floor, not a full count.
- The scan also read its own running session; a later run gives slightly different totals.

## Files

- `scan_evidence_reads.py`: the scan. `--debug` prints local detail (names of other repos, paths, transcript text) and is not for keeping.
- `raw-output.txt`: its output. Other repos are numbered, their changes are numbered, and the home folder is `<home>`.
- `layout_probe.py`, `layout-output.txt`: the layout of the transcript folders and the shapes of the records.

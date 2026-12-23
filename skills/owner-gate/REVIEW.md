# The guided review

The form of every guided review that the flow sends, at both gates, and the brief of its writer. The writer makes two files, the guide (JSON) and the message beside it (Markdown), and runs the check on them. The session sends them.

The guide brief of Plannotator (`get_guide_brief` of the Inbox tool) gives the schema of a guide and a method of its own. Where the two differ, on the order of the chapters, the intent or what a text may hold, this file holds.

## The guide

- **Keys:** `title`, `intent`, `overview.text`, `unplacedFiles`, and `sections`, the chapters, each with `title`, `overview`, `diffs` (each with `file`, `summary` and `notes`) and `diagram` (`kind: "mermaid"` and `source`). A note holds `lineStart`, `lineEnd`, `side` (`new` or `old`) and `text`.
- **Title:** `<Thread>: <Title>`, where `<Thread>` is the name of the run's thread, as in `Upload retries: Retry a failed upload, code`. A review of a built change ends its title with `, code`, `, tests` or `, documentation`.
- **Intent:** one short line. Plannotator shows it as a heading.
- **Files:** each file of the patch stands in exactly one chapter, its path copied from the patch with its prefix, and `unplacedFiles` is empty.
- **Chapters:** ten at most. With more to show, neighbouring parts share a chapter.
- **Notes on lines:** put each on a decision, a risk or an assumption of a writer of the build. A note stands inside one hunk of its file.

## The texts

- The overview and each chapter text use headings, bullet lists, bold, code spans and the `> [!WARNING]` callout, which Plannotator draws. A list is a bullet list, and what would be a table is a bullet list too. They hold no table, no numbered list and no fenced block, a Mermaid block included: a diagram goes in the `diagram` of a chapter.
- Name a chapter by its name in quotes, as in `Read chapter "S5 and S6" slowly`. No chapter has a number, in a text or in the list of chapters.
- Short sentences and plain words, with at most two code names in a sentence.
- State facts, with no verdict words, no em dash and no at sign.
- Finding ids and debt ids may stand in a text. Ids of the run's log stay out.
- State only what you checked against the patch and the records.

## The overview of a code review

Four sections under these headings, in this order, 200 to 400 words together:

- `## Where the risk is`: first one bullet for each criterion of the result gate that held. Then one bullet for each critical behaviour of the change: what could go wrong, the chapter that holds its code, and its proof, which is a chapter of the test review or the words `no test`. Each critical behaviour with no test also gets one `> [!WARNING]` line that names its chapter.
- `## What differs from the plan`: each departure, and each decision that the build replaced, the old one and the new one.
- `## What is open`: each open lead of the change with its entry in the debt log.
- `## The chapters`: a bullet for each chapter title with its added lines, and the line `You can stop here` after the last chapter of code, before the plan and the records.

A section with nothing to report says so in one line. Verify's counts stand in the message, not here.

## The overview of a test or docs review

Keep it short and end with a bullet list of the chapter titles. A test review says how the tests run and gives the risk as the tests see it. A docs review says what a reader now finds in the documents and which chapters to skim.

## Reviews of what changed since an earlier one

At the result gate, a review after feedback, and a review of commits made after an approval, hold what changed since the reviews before. At the plan gate, a review after feedback holds the whole diff of the plan commits again.

- After feedback, the overview of each review that holds a change made for a comment holds `## Your comments`: one bullet for each such comment and the change made for it. Its words do not count. At the result gate it stands before every other section. At the plan gate, step 3 of [PLAN-GATE.md](PLAN-GATE.md) gives its place.
- A code review of this kind may hold fewer than 200 words and leave out a section with nothing to say.

## The chapters

### Code review

In this order:

- One chapter for each slice, in the order of the build. Slices that hold only skill text may share one. The title of a chapter with a critical behaviour says so, as in `S2: Upload retries (critical: lost data)`.
- One chapter for each other part with a prefix that is no fix round: `docs-pass/` and `merge-<n>/`.
- `What verify changed`: the parts `fix-<n>/`.
- `The plan`: the files of the change folder that have no prefix and that the Idea phase wrote.
- `The records`: the other files of the change folder.

Each slice chapter says:

- what the slice makes true;
- its tests commit and its code commit;
- the part to read slowly;
- where its tests stand, by the test review and the name of the chapter;
- which later fix round changed the same lines.

### Test review

One chapter for each part of the build that added or changed tests, in build order. Its title is `S<n>: <name>` for a slice and the `name` of any other part, with the names of `parts.json`: the code review is written at the same time and points to these titles. With more than ten parts, the latest ones share a chapter, titled with both names. A chapter opens with two or three sentences. Then comes one bullet for each scenario of the spec that its tests prove, grouped under the name of its requirement, with the test class and the count of its tests, and `(critical)` where the scenario covers a critical behaviour. A note on a test says which scenario it proves and the break that makes it fail, from the test's `Fails when:` line.

### Docs review

The docs pass first, split by meaning: the content that a reader needs first, then the counts and lists, in a chapter whose title holds `skim`. Then one chapter for each other part that holds a document, each fix round on its own.

## The map

Each chapter of the code and test reviews that holds a part of the build draws one map of the code as its `diagram`. The boxes and arrows are the same in every one of these chapters, so a reader learns one picture: copy them from the map file of your brief, and add only marks and the Legend.

A chapter of the docs review maps the documents that a reader opens and the links between them, marked `NEW` and `CHANGED`.

- **Marks of a code review,** for what this chapter's part did: `NEW`, `CHANGED` and `CRITICAL`. A box that holds a critical behaviour takes `CRITICAL` over the other two.
- **Marks of a test review:** `PROVEN`, for a box that the tests of this part prove, and `NO TEST`, for a critical behaviour that no test reaches.
- **Words:** each marked box carries its mark in its label, such as `issue["issue [CRITICAL]"]`, so the meaning does not rest on colour.
- **Colours:** a dark fill with a bright border, for the dark theme of Plannotator. An unmarked box gets no style and keeps the colour of the theme.

  ```text
  classDef new fill:#14361f,stroke:#4ade80,color:#ffffff
  classDef changed fill:#3d2e0a,stroke:#fbbf24,color:#ffffff
  classDef critical fill:#451515,stroke:#f87171,color:#ffffff
  classDef proven fill:#14361f,stroke:#4ade80,color:#ffffff
  classDef notest fill:#451515,stroke:#f87171,color:#ffffff,stroke-dasharray:6 4
  ```

- **Legend:** each map holds a `subgraph Legend` with one box for each mark that it uses, in that mark's colour and words.
- **The list:** the chapter text ends with `### How to read the map below`, since Plannotator puts the text above the diagram. It holds one bullet for each mark, naming the boxes that the mark is on in this chapter and why, and one bullet for the unmarked boxes.

## The message

- **First line:** in bold, `Code review`, `Tests review` or `Docs review`, and whether it is the first review, a review after feedback or a review of commits made after an approval. After feedback or an approval, the bold words end with `since <start>`. The same line names the commits that the review covers, as those after `<start>` up to `<head>`, and the earlier review that it replaces, or says that it replaces none. Example: `**Tests review after feedback, since 1a2b3c4** covers the commits after 1a2b3c4 up to 5d6e7f8 and replaces the first tests review.` At the plan gate the bold words hold `plan`.
- **Verify's counts,** beside a review of a built change.
- **The action item:** exactly one `:::action` block, copied from your brief (at the plan gate, written as [PLAN-GATE.md](PLAN-GATE.md) says). Its first line names the review of its kind: `the code review of`, `the test review of`, `the docs review of` or `the plan of`, then the name of the change.

## The check

```bash
python3 <folder of the slice-build skill>/ship.py guide-check --patch <patch> --guide <guide> --body <message> --kind code|tests|docs|plan --thread "<Thread>"
```

Add `--later` when the review shows what changed since an earlier one (its patch was cut with `--since`). The check counts the words of headings and leaves out the marks of Markdown.

Exit 1: mend what each `guide:` line names and run the check again. Exit 2: a file cannot be read or the guide is no JSON, as the `ship:` line says. Exit 0: the check found no fault in what it reads, which is the placement and part of the form.

The rules below have no line in the check. After exit 0, hold your two files against each of them, then hand them over:

- **Keys:** a chapter's `title`, `overview` and `diffs`, each `summary`, the text of each note and `kind: "mermaid"`.
- **Title and intent:** what follows `<Thread>:`, the ending `, code`, `, tests` or `, documentation` included; a short intent.
- **Files and notes:** an `unplacedFiles` entry that the patch lacks; what a note is put on.
- **Texts:** chapters called by their quoted names, and no chapter number in any other form than `chapter 5`, the list of chapters included; short sentences, plain words and two code names at most; no verdict word, em dash, at sign or id of the log; the truth of each statement.
- **Overviews:** what each section and list says, the order of the headings, `## Your comments` and its place, the `> [!WARNING]` lines, `You can stop here`, and the whole overview of a test or docs review.
- **Chapters:** which there are, their order, titles and contents.
- **Maps:** which chapters draw one; the same boxes and arrows; marks, their words and colours; a `subgraph Legend` with a box for each mark (the check only looks for the word `legend`); the list `### How to read the map below`.
- **Message:** all of the first line but the name of the kind (which review, `since <start>`, the commits, the review replaced); Verify's counts; in the action item, the name of the change and the rest of its words.

## The brief of the writer

One fresh sub-agent writes one review of a built change. Before it starts the writers of the code and test reviews, the session writes the map file once: a `flowchart LR` of the parts of the code that `design.md` names, as boxes and arrows, with no mark, no style and no Legend. Then it sends each writer the text below as its whole prompt, with every `<placeholder>` filled and each line that does not fit left out. Two of them bound the review: `<head>` is the last commit that it covers, and `<start>` is the commit just before the first one, which it does not cover. For a patch cut with `--since <commit>`, `<start>` is that commit, the head that the earlier review showed. For a first review, and for any patch cut with no `--since`, it is the parent of the first slice commit.

---

You write the `<code | tests | docs>` review of the OpenSpec change `<change>`, a guided review that the owner reads and gives a verdict on. Read `<path of this file>` in full and follow it: it holds the form of your guide and your message. Load the skill `idea-to-code:writing-for-owner` before you write. You send nothing: the session sends your two files.

This review:

- The thread of the run: `<Thread>`.
- What it is: `<first review | review after feedback | review of commits after an approval>`, of the commits after `<start>` up to `<head>`. It replaces `<the earlier review | none>`.
- Cut with `--since`: `<yes, so the check takes --later | no>`.
- The criteria of the result gate that held, and why: `<criteria | none>`. Why: they open the section on risk.
- The owner's comments on the reviews before, each with the change made for it: `<comments>`. Why: they open the overview.
- The words of your action item: `<the whole :::action block>`. Why: the Inbox shows it until the verdict arrives.

Inputs:

- `<review folder>/<kind>.patch`. Why: the files that you place, and the lines that your notes and your texts rest on.
- `<review folder>/parts.json`. Why: the parts of the build in their order, with their names, commits, files and added lines.
- `git log --first-parent <first>^..<last>`, where `<first>` and `<last>` are the `from` and `to` of a part in `parts.json`, both commits of that part. Why: the tests commit and the code commit of a slice.
- The test files of the patch, read in the repo. Why: the test classes, their counts and their `Fails when:` lines.
- `<review folder>/map.mmd`, the map file. Why: every chapter draws the same boxes and arrows.
- `openspec/changes/<change>/slices/S<n>.md`, the slice summaries. Why: what each slice makes true, in plain words.
- `openspec/changes/<change>/design.md`. Why: the slices, the seam map and the interfaces.
- `openspec/changes/<change>/specs/`. Why: the requirements and scenarios that a test chapter lists.
- `openspec/changes/<change>/decisions.md`. Why: the critical behaviours (`### Critical behaviours`), what no test proves and what the build changed (`## Changed in the build`).
- `openspec/changes/<change>/build-report.md`. Why: departures, disputed tests, assumptions of the writers and the fix rounds.
- `openspec/changes/<change>/findings.yaml`, and the verify report that `python3 <folder of the slice-build skill>/findings.py report --change <change> --pass <n>` prints, where `<n>` is `<the pass that passed>`. Why: what each fix round was asked to mend, and the counts for your message.
- `python3 <folder of the slice-build skill>/debt.py list --change <change>`. Why: the open leads with their entries.

Write `<review folder>/<kind>-guide.json` and `<review folder>/<kind>-message.md`, and nothing in the repo. Run the check that `<path of this file>` gives, with `--kind <kind>`. Report the two paths only when the check exits 0. When you cannot get it there, report the lines that it prints and why you cannot mend them.

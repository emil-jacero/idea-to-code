# The form of a final review, as settled in rounds 1 to 7

The owner shaped this form over seven rounds of mock reviews of the debt skill change, in the Inbox thread "Guided Review", on 2026-12-17. They approved round 7 in three parts: code, tests and docs. The working files of each round are in the folders `round-1/` to `round-7/` beside this file. Round 7 is the reference.

## Three reviews, not one

A final review is three Plannotator guided reviews, each with its own patch and its own verdict. They are sent in this order, each as a reply to the one before it:

- **Code:** the code and skill text of each slice, then what verify changed, then the plan, then the records.
- **Tests:** every test file, one chapter for each part of the build.
- **Docs:** the reference documents and other prose outside `skills/`, one chapter for each part.

The gate passes only when all three are approved. A comment on any of them takes the road that a comment takes today.

## The patch

- Each part of the build (each slice, the docs pass, each fix round) gets its own diff under a path prefix: `S1/`, `fix-2/`, `docs-pass/`. A prefix must not be a folder name that Plannotator reads as a kind (`docs`, `test`, `tests`, `spec`, `fixtures` and the like).
- The change folder since the plan gate goes in the code review with no prefix.
- The files are split between the three reviews by kind: test files go to the test review, reference documents to the docs review, and everything else to the code review. A skill text counts as code.

## Title and intent

- Title: `<Thread>: <Title>`, where `<Thread>` is the name of the run's thread. Each of the three reviews adds `, code`, `, tests` or `, documentation` at the end.
- Intent: one short line. Plannotator shows it as a heading.

## The overview

- **The code review:** four sections, 200 to 400 words:
  - Where the risk is: one bullet per critical behaviour, saying what could go wrong, the chapter that holds its code, and its proof (a test in the test review, or "no test"). Add one `> [!WARNING]` line for the critical behaviour that no test proves.
  - What differs from the plan.
  - What is open.
  - The chapters: a bullet list of the chapter titles with their added lines, and a "You can stop here" line after the last code chapter.
- **The test and docs reviews:** a short overview. Say how the tests run, give the risk as the tests see it, and list the chapters.
- **Markdown that Plannotator draws in an overview or a chapter text:** headings, bullet lists, bold, code spans, and a `> [!WARNING]` callout. It does NOT draw tables or numbered lists, and it draws no Mermaid in the overview. Use none of those three there.
- Verify's counts go in the message beside the review, not in the overview.

## Chapters

- **Slice chapters in the order of the build:** S1, S2 and so on. Put the critical mark in the title, for example `(critical: lost data)`.
- **Name a chapter, never number it:** Read chapter "S5 and S6" slowly. The chapter list in the overview has no numbers either.
- **Code review:** one chapter per slice (slices with only skill text may share one), then "What verify changed", then the plan, then the records.
- **Test review:** one chapter per part that added or changed tests, in build order.
- **Docs review:** the docs pass split by meaning (the real content first, the counts and lists last, marked "skim"), then one chapter per fix round.
- **Each slice chapter:** what the slice makes true, its tests commit and code commit, the part to read slowly, where its tests stand (named by the test review and the chapter name), and which later fix round changed the same lines.
- **Each test chapter:** an opening of two or three sentences, then one bullet per scenario of the spec, grouped by requirement, with its test class and count, marked `(critical)` where it applies.
- **Notes on lines:** put each on a decision, a risk or a writer's assumption. In a test chapter, a note says which scenario the test proves and the break that makes it fail, from the test's `Fails when:` line.

## The diagram of a chapter

- **One shared map of the code,** the same in every chapter of the code and test reviews, so a reader learns one picture.
- **Code review colours:** NEW is green, CHANGED amber, CRITICAL red, and an untouched box keeps the theme's own colour.
- **Test review colours:** PROVEN is green. NO TEST is red with a dashed border, for a critical behaviour that no test reaches.
- **Docs review:** a map of the documents a reader opens and their links, coloured NEW and CHANGED.
- **Each marked box carries its tag in words in its label,** for example `issue [CRITICAL]`, so the meaning does not rest on colour.
- **Each map has a Legend box.**
- **Fills are dark with a bright border,** for Plannotator's dark theme. A light fill reads as marked.
- **The chapter text ends with "How to read the map below":** one bullet per colour, naming the boxes it marks in this chapter and why, plus one bullet for the boxes with no colour. Plannotator puts the chapter text above the diagram.

## Writing rules carried over

- Short sentences, plain words, at most two code names per sentence.
- No verdict words, no em dash, and no at-sign.
- No ledger ids. Finding ids and debt ids are allowed.
- State only what was checked against the patch and the records.

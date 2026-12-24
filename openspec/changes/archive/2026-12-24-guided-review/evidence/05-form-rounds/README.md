# Seven rounds of the form, on the debt skill change

The owner asked on 2026-12-17 for rounds of mock guided reviews before any plan ("We iterate until i think it is good enough"). Each round was a real guided review of the merged debt skill change (#71), sent to the thread "Guided Review". The working files of each round are in `../../round-1/` to `../../round-7/`.

## Outcome

The settled form is `the-form.md` in this folder. The owner approved round 7 in its three parts (code, tests, docs) on 2026-12-17.

What the rounds showed about Plannotator 0.29.30:

- In the overview text and in a chapter text, Plannotator draws headings, bullet lists, bold, code spans and a `> [!WARNING]` callout. It draws a Markdown table as raw pipes and runs a numbered list into one paragraph (the owner's screenshot of round 3, kept in the run folder: the risk table and the chapter table showed as raw pipes, and the numbered list of What is open ran into one paragraph).
- A Mermaid block in the overview text is not drawn (owner, round 1 feedback).
- In a chapter, the chapter text stands above the diagram, and the first file's summary below it. Plannotator uses a dark theme, and a light fill in a diagram reads as a marked box (the owner's screenshot of round 4, kept in the run folder: the light grey boxes meant as untouched were drawn brighter than the theme's own boxes).
- A comment that the owner writes on the whole review comes back under "Global comments".
- `intent` shows as a heading, so it must be one short line (owner, round 1 feedback).

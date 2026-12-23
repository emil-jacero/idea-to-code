# The unknowns

An unknown is a fact that the work rests on and that the session cannot state with a source yet: each written assumption of the idea, and each topic on which the session can state no claim. Look for the unknowns before the first question, in the Idea phase and again in its write stage.

## The list

- Write the `Unknowns:` list in the first answer of the Idea phase, beside the `Checked claims:` list, before the first question.
- The `Unknowns:` list holds one line for each unknown found, also for an unknown that a lookup settled before the first answer. Each line of the list holds its mark and its source.
- The list is not a list of what is still open: a settled line keeps its place with the mark `true` or `false`.
- The list holds the one word `none` only when the session found no unknown. A session that found unknowns and settled them all writes their lines, never `none`.
- A decided small change also gets the list, although its grill asks no question.

## The guess comes first

- Write each line as a guess, a `claim` record with the mark `open`, before its lookup, written as Claims in `LEDGER.md` says.
- Write the guess the moment the unknown is found, before the file, doc or tool that settles it is read. This holds for the lookups of the facts step (step 2 of the Idea skill) too: the guess comes first, then the read.
- After the lookup, write a later `claim` that names the guess with `--about`, with the mark `true` or `false` and its source.
- A fact that the session learned by a read, with no guess on it before that read, is not an unknown: record its claim with its mark and its source from the start, never with the mark `open`, and put no line for it on the `Unknowns:` list. The guess comes first only for an unknown that the session found before it read.

## Three ways to settle a line

1. Read the repo, the tools and the docs first, and name the file and the line as the source. A line that reading settles starts no side step.
2. Where reading gives no source, start a research run with the `idea-to-code:research` skill, in a folder of the run, as `RUN.md` says.
3. Where an experiment can run and reading is not clear, run the experiment: a prototype with the `idea-to-code:prototype` skill, or a runnable check.

The folder of the side step is the source of the claim that it settles.

With `repo.side_steps` set to `off`, start no research run and no experiment, and the grill asks the owner each unknown that reading does not settle, as a question.

## The write stage

The write stage settles each unknown that it meets before it writes the change, and writes it as a claim with the mark `open` before its lookup.

## When the research stops

- A line is settled when its claim has a source, and the research on it stops there.
- When the sources of a lookup conflict, make one more pass on the line.
- When that pass does not settle the line, the claim keeps the mark `open`.
- Start no further pass after it.
- After that pass, the grill puts the line to the owner as a question.

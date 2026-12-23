# The cut

The **cut** divides a change into slices. A slice is one piece of the build that makes at least one scenario of the change true and leaves the tests green. The Slices and tests stage of the `idea-to-code:idea` command makes the cut and records it as one record of the scope `slices`. It asks no seam: each slice takes its seam from the seam map that Architecture design settled, and names the rows of the map that its tests go through. A slice with no row, that is, a slice whose tests no row of the map can hold, is settled at Architecture design before the cut is recorded: the session goes back there, settles the seam for that slice, and then records the cut.

Start from the layers that the change touches: list each layer that the change reaches, from the caller's side to the data or the file at the far end.

## Slice 1 is the tracer bullet

- The first slice (slice 1, S1) is the tracer bullet: it crosses every layer that the change touches.
- The first slice is one scenario with the least behaviour that still runs through all those layers.
- It runs on real code, in each layer that it crosses.
- The first slice depends on no slice: its `Depends on:` line says `none`.

## Each later slice

- Each later slice adds one capability to the code that the slices before it left.
- Each later slice names a scenario that no earlier slice made true, and its `Delivers:` line lists that scenario.
- A slice depends on the slices whose code it builds on, and on no slice that comes after it.

## Three kinds of change with no tracer bullet

These three kinds of change have no tracer bullet, and the rule of the cut does not apply to them:

- A change of one slice: it is not cut, and its one slice is its only slice.
- A change of slices that only add tests for behaviour that exists: each such slice starts its `Delivers:` line with `Tests only:`.
- A refactor, which changes no behaviour and so makes no new scenario true.

## A cut of more than eight slices

A cut of eight slices or fewer asks the owner nothing on parts: the session goes on to the write stage. A cut of nine slices or more is one change that is hard to build and to review as a whole, so the session proposes **parts**, each a change with its own pull request. Put one question to the owner before the write stage, in the form of the `idea-to-code:grilling` skill and the forms of `idea-to-code:writing-for-owner`: it names the slices of each part, in the order that their `Depends on:` lines allow, and its options are the parts and one change with all its slices. Write no change folder before the answer.

- The parts: the write stage writes one change per part, as `RUN.md` says (The rename at the write stage).
- One change with all its slices: write the plan with those slices and ask no second time.

## Done when

The cut is done when each slice names the scenarios that it makes true, each scenario of the change belongs to one slice, slice 1 crosses every layer that the change touches (unless the change is one of the three kinds above), a cut of more than eight slices has the answer of the owner on parts, and you have recorded the cut as one `decision` of the scope `slices` in the log.

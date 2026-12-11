# Other roads

Three kinds of work change the path. Tracks that need an enhancement store or a tracker issue are
in [`optional-parts.md`](optional-parts.md).

## A small change

A *small change* is a change in one repo with at most two task sections by default. It goes
through the Idea phase like any other change, and leaving out `## Slices` changes the write stage,
build and verify.

### The fast path

A small change that is decided has no road of its own. The owner starts the idea command,
`/idea-to-code:idea` ([Stage 1: Intake of idea](idea.md#stage-1-intake)), and its grill asks no
question: the facts and the claims are still looked up and written, and each seam with a real
alternative is still asked ([The seam map](idea.md#the-seam-map)). The write stage then follows
in the same session, and an open assumption is settled in a side step
([The side step](idea.md#the-side-step)).

### No Slices section

A small change needs no `## Slices` section or `design.md`. `slice-build` treats
each task section as a slice in order (with no `Done when` line), each depending on the section
before it by default. The write stage writes the seam, as it was settled at Architecture design,
on a `Seam:` line directly under `## N.`
([The task sections](idea.md#the-task-sections)); where it is absent, the test writer picks the
seam closest to the public interface and logs it as an assumption. A fix slice in a small change
writes its four fields at the top of its new task section. Check scripts and verify must handle a
change without `## Slices`.

## A bug

Where a bug is found decides its road:

- During a build: [A bug found during the build](build.md#a-bug-found-during-the-build).
- In the fix round: [The fix round](verify.md#the-fix-round).
- A reported bug: `diagnosing-bugs`
  ([`skills/diagnosing-bugs/SKILL.md`](../../skills/diagnosing-bugs/SKILL.md)).

For a reported bug, `diagnosing-bugs` runs a diagnosis loop: redact secrets first, build a red
feedback loop, minimise the repro, rank hypotheses, tag debug logs, write a regression test at a
real seam (or report its absence) before the fix, and verify the cleanup. It writes code, so
it runs outside read-only phases. As a last resort,
the agent writes a capture script for the owner to run. A
bug fix may be [work outside a change](#work-outside-a-change).

> [!IMPORTANT]
> **Owner:** When no loop can be built, the agent asks one question with three options: access to
> a reproducing environment, a redacted captured artifact, or temporary production instrumentation
> (named as a security trade-off). It forms no hypothesis without a loop, and asks one question if
> redacted output lacks the needed signal.

## Work outside a change

Some work (a bug fix or a chore) never becomes a change and uses none of the four phases. One
agent may write the test and the fix; the two-writer split and the test lock apply in a change only. `tdd` ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) governs test-first cycles
(one seam, one red test, one minimal fix). Refactoring outside a change belongs to `code-review`
([`skills/code-review/SKILL.md`](../../skills/code-review/SKILL.md)). The commit rules
([The rules of every phase](README.md#the-rules-of-every-phase)) still hold, and a push needs the
owner's ask ([Stage 2: Pull request](ship.md#stage-2-pull-request)).

> [!IMPORTANT]
> **Owner:** The agent proposes the seams and asks one question per seam, stating what each option
> catches and misses.

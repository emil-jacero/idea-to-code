# Other roads

Three kinds of work change the path. Each road says which phases it changes. Tracks that need an
enhancement store or a tracker issue are in [`optional-parts.md`](optional-parts.md).

## A small change

A *small change* is a change in one repo with at most two task sections by default. It may take
two shortcuts: the fast path skips explore, and leaving out `## Slices` changes propose, build and
verify.

### The fast path

The owner starts directly at propose with `/idea-to-code:propose`
([Stage 1: Intake of propose](propose.md#stage-1-intake)). Before it writes anything, propose runs
four read-only checks:

- the outcome and the done-test each fit in one sentence;
- no owner decision is open;
- at most two task sections;
- no assumption is open.

When one of the first three checks fails, propose writes nothing and points to
`/idea-to-code:explore`. An open assumption stops nothing: propose settles it in a side step
([The side step](explore.md#the-side-step)) and goes on. When the four checks pass, propose asks
one question per distinct seam before it writes
([Stage 2: Test design of propose](propose.md#stage-2-test-design)); an open seam does not fail
the four checks.

### No Slices section

A small change needs no `## Slices` section and may leave out `design.md`. `slice-build` treats
each task section as a slice in order (with no `Done when` line), each depending on the section
before it by default. Propose writes the agreed seam on a `Seam:` line directly under `## N.`
([The task sections](propose.md#the-task-sections)); where it is absent, the test writer picks the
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
feedback loop, minimise the repro, rank hypotheses, tag debug logs for one-search cleanup, write a
regression test at a real seam (or report its absence) before the fix, and verify the cleanup.
Because it writes loop code, it runs outside read-only phases such as explore. As a last resort,
when a person must act, the agent writes a capture script for the owner to run and paste back. A
bug fix may be [work outside a change](#work-outside-a-change).

> [!IMPORTANT]
> **Owner:** When no loop can be built, the agent asks one question with three options: access to
> a reproducing environment, a redacted captured artifact, or temporary production instrumentation
> (named as a security trade-off). It forms no hypothesis without a loop, and asks one question if
> redacted output lacks the needed signal.

## Work outside a change

Some work (a bug fix or a chore) never becomes a change and uses none of the five phases. One
agent may write both the test and the fix; the two-writer split and the test lock apply inside a
change only. `tdd` ([`skills/tdd/SKILL.md`](../../skills/tdd/SKILL.md)) governs test-first cycles
(one seam, one red test, one minimal fix). Refactoring outside a change belongs to `code-review`
([`skills/code-review/SKILL.md`](../../skills/code-review/SKILL.md)). The commit rules
([The rules of every phase](README.md#the-rules-of-every-phase)) still hold, and a push needs the
owner's ask ([Stage 2: Pull request](pull-request-and-archive.md#stage-2-pull-request)).

> [!IMPORTANT]
> **Owner:** The agent proposes the seams and asks one question per seam, stating what each option
> catches and misses.

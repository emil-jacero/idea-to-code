# Other roads

Three kinds of work change the path. Tracks that need an enhancement store or a tracking item are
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
owner's ask ([Stage 2: Push and checks](ship.md#stage-2-push-and-checks)).

> [!IMPORTANT]
> **Owner:** The agent proposes the seams and asks one question per seam, stating what each option
> catches and misses.

## The debt log

The debt log holds the debt that the flow found and did not fix
([Passes, finding records and the debt log](verify.md#passes-finding-records-and-the-debt-log)). The debt skill, `idea-to-code:debt`
([`skills/debt/SKILL.md`](../../skills/debt/SKILL.md)), works on it, and only when the owner invokes it, with
`/idea-to-code:debt` or in words. No session starts it and no hook runs it. With Plannotator on, each run of the skill asks
for a thread name first, as the Idea phase does (a name that an open thread of the project holds counts as taken, besides the names that the name check refuses), and sends every proposal and report to that thread; with it off, the
skill asks in the chat.

- **Tidy:** tidy fetches every remote, and one reader sub-agent (more than one with a long log, each with whole files) reads every open entry and its place on the fetched remote ref of the default branch, and proposes to close an
  entry that repeats an older one (as `dropped`), an entry whose file is gone (as `dropped`) and an entry whose problem
  no longer stands (as `fixed`; the reader quotes each value from an entry in single quotes, and the why of a close that the reader proposes names the commit of the default ref that it read; the why of a close that the skill adds is the link of the pull request). The skill adds the picked entries whose branch merged (`fixed`) or whose pull request was closed unmerged (`release`, whatever refs the repo still holds). A picked branch with no pull request is kept while a local branch or a remote-tracking branch of any remote stands, a remote whose name holds a `/` included, and gets `release` when none does. The owner confirms the closes in one answer with one box per close, and an unticked box changes nothing.
- **Sort:** the skill prints the open entries in groups, security first and then one group per file, and writes
  nothing to the log.
- **Pick up:** the owner chooses entries from the sorted list. The skill proposes one road by the size of the work, and
  shows the whole text of each chosen entry first and picks nothing before the owner's yes. With Plannotator on, one run of the skill makes at most one pick-up, under the name of its thread, and a title that the name check refuses ends the run with every entry open; with Plannotator off, a refused title asks the owner for another, and a run may make more than one pick-up. With Plannotator on, the pick-up passes the thread of its run (`--thread-id` and `--thread-name`, the name as the Inbox holds the title, with its case), and the picked entry names it. The pick is small when its entries stand in at most two files and its fix
  changes no spec, no command or file format and no reference doc. A small pick is a fix outside a change: a new branch
  from the fresh default branch, the test first for code, a commit, a push and a draft pull request, with no verify and
  no merge. Any other pick is the idea of a new run, which starts the Idea phase with the picked entries as the idea. The
  entries stay `picked`, with the branch and the thread of the run (`picked: { at, branch, thread_id, thread_name }`, each of the two `null` with no thread), until a ticked proposal of tidy closes them or puts them back to open.
- **Issue:** on the owner's word for one entry, the skill opens a GitHub issue from it and writes the link into the
  entry, which stays in the log.

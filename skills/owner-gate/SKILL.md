---
name: owner-gate
description: "Apply an owner gate to an OpenSpec change: the owner reviews the plan or the verified result. Use when the Idea phase has committed a change folder as the plan commit, before the first slice of a build, at the stage Final review of Ship, and before each push of a change."
---

# Owner gate

An **owner gate** is a point where you decide, by the criteria below, whether the owner looks at the work before it goes on. It is soft: no hook and no script applies it. You apply it, and you record what you did. You never approve for the owner. While a review is open, the work on that change waits.

## The two gates

| Gate | When | The owner reviews | The owner looks when |
| --- | --- | --- | --- |
| **Plan gate** | The write stage has validated the change folder and committed it as the plan commit. Nothing is pushed while the gate waits. | The diff of the plan commits from the default branch. | `assumption`: the plan rests on an assumption. `contract`: the change touches a public contract or is breaking. |
| **Result gate** | The stage Final review of Ship applies it, after a passed verify. Only the plan commits are pushed. | The diff of the working branch. | Always, for every change while the gate is on. The criteria decide what the overview puts first: `fix-round`: verify needed a fix round. `report`: the build report, `build-report.md` in the change folder, names a disputed test, a bug or a stop. `open-finding`: a lead or an Owner finding is still in a report. `changed-decision`: the log of the run holds a record of the phase `build` or `verify` that replaces a record of the scope `product` or `architecture`. |

- **Assumption:** a choice in the change folder that no answer of the owner and no checked fact settles. A checked fact comes from the repo, a tool, a doc, a research note or a prototype. A choice the owner delegated ("you decide") is settled.
- **Public contract:** an interface that another repo or a user consumes: a published schema or module, a CLI command or flag, an API, a CRD, a config key, a file format.
- **Breaking:** the pull request title will carry `!`.
- **Plan commits:** the commit of the change folder, each further commit made at the plan gate or in a refine, and the commit of the plan record.

A change with no change folder (work outside a change) has no owner gate.

## The plan gate and the autonomy

Read the autonomy of the run with `context-print autonomy --run <run folder>`, as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says. `<run folder>` in every call of this skill is the full path that the `Run folder:` line of `RUN.md` of that skill prints.

- At `run`, a plan gate that is on shows the plan also when none of its criteria holds (step 2 of Apply a gate), and its record holds the outcome `reviewed` and the source `autonomy`, with no criterion.
- At `step`, the plan gate has the outcome `passed` when none of its criteria holds, except the plan gate of a refine from the final review (the next item).
- **A refine from the final review:** while the plan gate is on, the plan gate of a refine that a requirement of the final review started shows the changed plan at every value of the autonomy, also when none of its criteria holds. The sign of that refine is the `Last event:` line of `context-print resume --run <run folder>`: `stopped`, step `ship`, with a note that holds `requirement`. With no criterion at `step`, go to step 3: the record holds the outcome `reviewed` and the source `owner`, with no criterion, and never `passed`. At `run`, the rule above stands (the source `autonomy`). A plan gate that is off stays off, and the owner's word "skip the plan gate" still gives `skipped`.
- A plan gate that is off stays off at `run`: its outcome is `off`, and the session starts the build after Push and draft.
- **Park:** at `run`, the plan gate carries one question beside its review: approve and build, or approve and park. Approve and build lets the session start the build. Approve and park starts no build, at every value of the autonomy, and its record holds the result `approve`. An unanswered question counts as approve and build. A plan gate that the owner parks in words at `step` is parked the same way.

## Apply a gate

The `idea-to-code:inbox` skill says where a gate goes and in what form. The review of a gate is a guided review that the session submits with the Inbox tool, and each other message of a gate that the session writes itself, a park with its action item included, goes with `context-send say`.

1. **Is the gate on?** Read the gate in `i2c.yaml` at the root of the repo: `repo.gates.plan` for the plan gate, `repo.gates.result` for the result gate. Each key is `on` or `off` (the YAML values true and false mean the same). A gate whose key is `off` has the outcome `off`, and the source is `i2c.yaml`. A gate whose key is `on` or absent is on. The owner's word for this change wins over `repo.gates`: "skip the plan gate" gives `skipped`, source `owner`; "show me the plan" or "show me the result" goes straight to step 3, source `owner`. For `off` and `skipped`, go to step 5.
2. **Check every criterion of the gate** against the files and the answers and reports of this conversation, never from memory of another session: the change folder at the plan gate; the build report, the verify report and the fix-round report at the result gate. At the result gate, start only when the verify report of the pass that passed (its `Verify rules:` line and its `Base:` line first) is written as text in this conversation. Then judge the `fix-round`, `open-finding` and `changed-decision` criteria first. Read `changed-decision` from the section `## Changed in the build` of `decisions.md` in the change folder, which `context-print decisions` printed from the log: each item that it lists and that stands in the section `## Product design` or `## Architecture design` of the same file. The `fix-round` criterion holds when `build-report.md` in the change folder holds a `## Fix round` section, or when this session ran a fix round. When one of the first two holds and that file is missing or holds only a `## Fix round` section, ask no question on the `report` criterion: the owner reviews the result anyway. Write in the record's `reason` that the `report` criterion was not checked, because no build report was found. Otherwise: Read the build report, `build-report.md` in the change folder, for the `report` criterion. When that file does not exist, do not judge the `report` criterion from memory. Put it to the owner as one question in the form of the `idea-to-code:grilling` skill, unless the repo guide says what holds then. The repo guide is `AGENTS.md`, else `CLAUDE.md`. The question asks whether the build's final report named a disputed test, a bug or a stop. A file that holds only a `## Fix round` section holds no build report: ask as for a missing file. When none holds at the result gate, the owner still sees the review, at every value of the autonomy: the outcome is `reviewed` and the source is `always`, with no criterion: go to step 3. When none holds at the plan gate at `step`, the outcome is `passed`: go to step 5, except for a refine from the final review, which goes to step 3 (The plan gate and the autonomy). When none holds at the plan gate at `run`, the plan gate shows the plan anyway: go to step 3.
3. **Show the work.** State first which criteria held, and why, in one to three sentences. At the result gate, also list each answer of the owner in the build report (the `### Answers` list under `## Fix round`): each test-lock offence and each finding about a past commit, with its commit and its answer, so that the owner sees what the test lock and the flow let stand.
   Read the switch of Plannotator as the `idea-to-code:inbox` skill says, and name the file it came from in the summary or the guide. The switch is `global.plannotator`, and the rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins.
   - With the switch `on` and an Inbox tool in the session, the plan gate is a guided review with a verdict of the git diff of the plan commits from the default branch, which adds the change folder, and the session writes the guide. At `run`, the guided review also carries the question approve and build or approve and park, and the answer to the build-or-park question goes with the verdict.
   - With the switch `on` and an Inbox tool in the session, the result gate is a guided review with a verdict of the diff of the working branch from the `Base:` branch of the verify report (the default branch that the build and verify found), or, when Ship asks for the review of the commits after an approved commit, of the patch that `ship.py unseen` prints for them, and a fresh sub-agent writes the guide and sends it to the Inbox.
   - The sub-agent that writes the guide runs at the size `medium`; [MODELS.md](../grilling/MODELS.md) holds the model of that size, and the session names no model.
   - When the fresh sub-agent that writes the guide has no Inbox tool, it hands the guide and the patch to the session, and the session sends them.
   - The review of each gate carries the item of the section A gate that waits of the `idea-to-code:inbox` skill. The brief of the sub-agent that writes the guide of the result gate holds the words of the item, with the id of the open item of a review that the new review replaces, and asks for the id of the message of the review in its report. This holds for each review of the result gate.
   - While a gate waits, the card of the run stands in In review with a "You:" line that names the gate, as the `idea-to-code:inbox` skill says, then end your turn and wait for the verdict.
   - With the switch `off`, or with no Inbox in the session, show the summary and ask the one question below in the chat.

   At the plan gate, the overview of the guide opens with the section `## Least confident` of `decisions.md` in the change folder, before any other part of the plan. At the plan gate, the summary in the chat opens with the section `## Least confident` of `decisions.md`, before it says what the change does. A change folder with no `decisions.md` has no such section. The file is the print of `context-print decisions`: read it as it stands in the change folder, and never rebuild a section of it from the log.

   Right after `## Least confident`, the overview and the summary show each critical behaviour with its criterion (`## Critical behaviours`, from the block `### Critical behaviours` of `decisions.md`), then each behaviour that the plan records as not proven by a test (`## Not proven by a test`): each row of `## Seam map` in `design.md` whose cell `Its tests go through` says `Not proven by a test`, and each question of the log whose answer says that the behaviour is not proven by a test, before they say what the change does. When the owner says that a marked behaviour is not critical, run `context-record add status --run <run folder> --about <id of the mark> --state dropped --by owner --why "<the owner's reason>"` (the `critical` record of that behaviour in `log.jsonl` holds the id); when the owner marks one, run `context-record add critical --run <run folder> --by owner` with its `--behaviour` (the name of a requirement of the change), `--criterion` and `--why`. Then run `context-print decisions --run <run folder> --out openspec/changes/<change>/decisions.md` in the same step, so that the plan commit that follows the correction holds the file printed from the corrected log, and `context-record check --run <run folder> --change openspec/changes/<change>` passes.

   At the result gate, the overview and the summary list each open lead of the change with its entry in the debt log (`python3 <folder of the slice-build skill>/debt.py list --change <change>`), and ask no question about a lead. A lead stays in the debt log. When the owner names a listed lead in a comment or a reply and asks to have it fixed before the change ships, write one finding of the check `result_gate` at the place of the lead, as The rounds of After verify of the `idea-to-code:slice-build` skill says, and the change goes back to verify.

   At the result gate, when `changed-decision` holds, the summary and the guide show each replaced decision to the owner, the old decision and the new one, as `## Changed in the build` of `decisions.md` holds them. An entry of the phase `build` or `verify` that replaces an entry of the scope `program-design` is no criterion: the summary lists the changed choice, with its old and its new decision, and the gate keeps the outcome that the other criteria give.

   The summary says what the change does, the criteria that held and where the files are. The one question has the form of the `idea-to-code:grilling` skill, with the three answers of step 4 as its options.
4. **Follow the owner's answer,** the verdict of the guided review, or the choice in the chat:
   - **Approve:** the result is `approve`.
   - **Approve with line comments** (the verdict holds line comments and a word to go on): the result is `approve-with-changes`. At the plan gate, make a change for each comment, then go on. At the result gate, each comment takes its road, below, and the approval covers the commit that the review showed and no more.
   - **Send feedback** (comments with no word to go on): at the plan gate, make each change, then run step 3 again and send a new guided review. At the result gate, each comment takes its road, below, and the review after feedback is the one that Review after feedback, below, describes.

   At the plan gate, you make each change in the change folder and validate the change again as the write stage did. Each change is a further commit on the change's own branch, made with the `idea-to-code:commit` skill, and the next review shows the diff of the plan commits from the default branch. A comment that needs a decision is one question in the form of the `idea-to-code:grilling` skill.

   **The roads of a comment at the result gate.** Each comment takes one of three roads, and the session makes no change to code, a test or a doc by itself:
   - **A change to code, a test or a doc:** write one record of the check `result_gate`, as The rounds of After verify of the `idea-to-code:slice-build` skill says, with the line of the comment as its place. Fresh writers make the change in a fix round, and the next pass of verify runs. Only after a passed verdict does the owner get the review of the new commits, so a change to code, a test or a doc never goes on with no second review.
   - **A new requirement, or a changed one:** behaviour that no requirement of the change holds. The change goes back to the Idea phase as a refine of the built change: `A written change` of the `idea-to-code:idea` skill says how. Ship appends the event `stopped`, as its stage Final review says.
   - **A requirement that the owner puts off** with the word "later": with the switch `on` and an Inbox tool in the session, create a card on the Board in To do with a link to the thread of the run, as the `idea-to-code:inbox` skill says. With the switch `off`, write one line for it in the last report of Ship. The change ships without the requirement.

   **Approval with comments.** The `commit` of the record is the head that the approved review showed. A commit made for a comment is after it and is not covered: Ship pushes only after the owner has approved the review of the new commits.

   **The item of the gate.** When the verdict arrives, the session closes what the gate left open in the thread, as the section A gate that waits of the `idea-to-code:inbox` skill says.

   **Review after feedback.** The review that follows feedback on the review at the head `<H1>` shows the patch of `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --since <H1> --patch`. Its overview opens with each comment of the owner and the change made for it, before any other part. When the owner asks for the whole diff, the review shows the diff of the working branch from the `Base:` branch instead.
5. **Record the outcome** (The record), and name it in your report to the owner: the gate, the outcome and each criterion that held. At the result gate, a `reviewed` record holds the `commit` that the approved review showed. At the result gate, the report also lists each replaced choice of Program design (each entry of the phase `build` or `verify` with a `replaces` whose old entry has the scope `program-design`, read as step 2 reads `changed-decision`), with its old and its new decision, also when no criterion held. At the plan gate, then go on with Push and draft.

Done when `gates.json` holds an outcome for the gate and, at the plan gate, Push and draft has opened the draft pull request, or, on a refine of a part-built change, the draft of the first plan gate stands.

## Push and draft

When the plan gate has its outcome, at every outcome (`off` and `skipped` included), the session pushes the branch and opens a draft pull request:

1. Commit `gates.json` with the `idea-to-code:commit` skill, on the change's own branch. The plan record is a plan commit too, made before the push so that the pushed branch carries the record.
2. Push the branch as the `idea-to-code:pr` skill says, and open the draft pull request with that skill: it holds what the draft carries and how it is titled.
3. On a refine of a part-built change (a change with a tests commit or a code commit on its branch), item 2 of this list does not apply: the session pushes nothing and opens no second pull request. The draft of the first plan gate stays, the build resumes at the first open slice, and Ship pushes the branch after the result gate. A refine of a requirement from the final review is such a refine: it pushes nothing either.
4. Then hand on as the After the plan gate and At run sections of the `AUTONOMY.md` of the `idea-to-code:grilling` skill say: a park ends the walk at every value; at `step` the Idea phase names `/idea-to-code:build <change>`.

## The record

Write `gates.json` in the change folder, `openspec/changes/<change>/`, only when a gate ends. It is one of the change's files: it reaches the default branch in the change's pull request, and it is archived with the change. After the archive, read it in the change's folder under `openspec/changes/archive/`.

```json
{
  "plan": {
    "outcome": "reviewed",
    "source": "criteria",
    "criteria": ["assumption"],
    "reason": "The plan stores the error text in a new messages file. No answer of the grill covers where the text lives.",
    "result": "approve-with-changes",
    "comments": [
      {
        "comment": "Put the text in the handler, no new file.",
        "change": "design.md: the messages file is removed; S1 names the handler."
      }
    ],
    "datetime": "2026-11-23T08:14:00Z"
  },
  "result": {
    "outcome": "reviewed",
    "source": "always",
    "criteria": [],
    "reason": "No criterion of the result gate holds for the change.",
    "result": "approve",
    "comments": [],
    "commit": "9f2c1d7a4b6e08135cd2f4a7b9e0c3d5a1f68b24",
    "datetime": "2026-11-23T10:02:00Z"
  }
}
```

- `outcome`: `off`, `skipped`, `passed` (the plan gate only) or `reviewed`.
- `source`: what set the outcome: `i2c.yaml`, `owner` (the owner's word, or the plan gate of a refine from the final review that no criterion held for), `criteria`, `autonomy` or `always` (a review that ran with no criterion).
- `criteria`: the keys of the criteria that held; empty for `passed`, and for `reviewed` with the source `autonomy` or `always`, or `owner` for a refine from the final review. Only with `passed` and `reviewed`.
- `reason`: your reasoning, in one to three sentences. For `passed`, why no criterion held. Never a transcript. For `skipped`, the owner's word, in one sentence. Only with `passed`, `reviewed` and `skipped`.
- `result`: the owner's last answer, `approve` or `approve-with-changes`. Only with `reviewed`.
- `comments`: each comment of the owner, with the change you made for it. Only with `reviewed`.
- `commit`: the full hash of the head that the last approved review showed (`git rev-parse HEAD` when the review is sent). Only with `reviewed` at the result gate. A second approval after a fix holds the commit of the new review. A record with no `commit` still counts as an outcome.
- `datetime`: when the gate ended, in UTC, as ISO 8601 with `Z` (`date -u +%Y-%m-%dT%H:%M:%SZ`). Only with `passed`, `reviewed` and `skipped`.

A record with the outcome `off` holds `outcome` and `source`, and no other field, for example `{ "outcome": "off", "source": "i2c.yaml" }`. A record with the outcome `skipped` holds `outcome`, `source`, `reason` and `datetime`. Neither holds a `commit`.

After the result gate, load the `idea-to-code:commit` skill and commit `gates.json` on the working branch. That commit holds only `gates.json`. It is a commit of this skill and not of the build. The commit ships nothing, and its type follows the repo's commit rules.

## The build check

Before the first slice of a build, read `gates.json`. When the plan gate has no outcome there, apply the plan gate now. The build starts only when the plan gate has an outcome.

## The push check

Before each push of a change, read `gates.json`. The one exception is the archive commit of Ship: the archive moves the change folder that this check reads, and that commit needs no new review, so the merge test and `ship.py unseen --change`, which Ship runs before the archive, stand in its place. When the plan gate has no outcome there, apply it now. When the push carries a commit that is not a plan commit and the result gate has no outcome there, stop: nothing but the plan commits is pushed before the result gate has its outcome, and Ship applies the gate at its stage Final review. When the result gate has an outcome, run `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --change <change>`. On exit 1, a commit of code follows the approved commit: Ship shows the owner a review of the paths it prints before the push. On exit 2, the gate has no outcome there: stop.

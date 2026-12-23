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


`<run folder>` in every call of this skill is the full path that the `Run folder:` line of `RUN.md` of the `idea-to-code:grilling` skill prints.

## Is the gate on?

Read the gate in `i2c.yaml` at the root of the repo: `repo.gates.plan` for the plan gate, `repo.gates.result` for the result gate. Each key is `on` or `off` (the YAML values true and false mean the same). A gate whose key is `off` has the outcome `off`, and the source is `i2c.yaml`. A gate whose key is `on` or absent is on. The owner's word for this change wins over `repo.gates`: "skip the plan gate" gives `skipped`, source `owner`; "show me the plan" or "show me the result" goes straight to the step Show the work of the file of the gate, source `owner`. For `off` and `skipped`, go to the step Record the outcome of that file.

## The file of each gate

- **The plan gate:** read [PLAN-GATE.md](PLAN-GATE.md) when you apply the plan gate or push the plan: the plan gate and the autonomy, the steps of the gate, and Push and draft.
- **The result gate:** read [RESULT-GATE.md](RESULT-GATE.md) when you apply the result gate: the steps of the gate, the roads of a comment, the send of the reviews, the later reviews and the commit of the record.
- **A guided review:** at either gate, read [REVIEW.md](REVIEW.md) before you write or check a guide, or brief a sub-agent that writes one: the form of the guide and of the message beside it, the check before the send, and the brief of the writer. That sub-agent reads the whole file too.

The file of a gate holds the whole procedure of that gate. The build check and the push check below need none of these files until they say to apply a gate.

## While a gate shows the work and waits

The `idea-to-code:inbox` skill says where a gate goes and in what form. The review of a gate is a guided review that the session sends as The tool of that skill says, and each other message of a gate that the session writes itself, a park with its action item included, goes with `context-send say`.

Read the switch of Plannotator as the `idea-to-code:inbox` skill says, and name the file it came from in the summary or the guide. The switch is `global.plannotator`, and the rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins.

- With the switch `on` and an Inbox tool in the session, the gate is a guided review with a verdict, at the result gate up to three, and the file of the gate says what each shows and who writes it.
- Each review of a gate carries the item of the section A gate that waits of the `idea-to-code:inbox` skill.
- While a gate waits, the card of the run stands in In review with a "You:" line that names the gate, as the `idea-to-code:inbox` skill says, then end your turn and wait for each verdict.
- With the switch `off`, or with no Inbox in the session, show the summary and ask the one question of the file of the gate in the chat.
- When the verdict arrives, the session closes what the gate left open in the thread, as the section A gate that waits of the `idea-to-code:inbox` skill says.

## The record

Write `gates.json` in the change folder, `openspec/changes/<change>/`, when a gate ends, and at the result gate also while it waits (below). It is one of the change's files: it reaches the default branch in the change's pull request, and it is archived with the change. After the archive, read it in the change's folder under `openspec/changes/archive/`.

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
    "approved": ["code", "tests", "docs"],
    "commit": "9f2c1d7a4b6e08135cd2f4a7b9e0c3d5a1f68b24",
    "datetime": "2026-11-23T10:02:00Z"
  }
}
```

- `outcome`: `off`, `skipped`, `passed` (the plan gate only) or `reviewed`.
- `source`: what set the outcome: `i2c.yaml`, `owner` (the owner's word, or the plan gate of a refine from the final review that no criterion held for), `criteria`, `autonomy` or `always` (a review that ran with no criterion).
- `criteria`: the keys of the criteria that held; empty for `passed`, and for `reviewed` with the source `autonomy` or `always`, or `owner` for a refine from the final review. With `passed` and `reviewed`.
- `reason`: your reasoning, in one to three sentences. For `passed`, why no criterion held. Never a transcript. For `skipped`, the owner's word, in one sentence. With `passed`, `reviewed` and `skipped`.
- `result`: the owner's last answer, `approve` or `approve-with-changes`. Only with `reviewed`.
- `comments`: each comment of the owner, from every verdict of the gate, with the change you made for it. With `reviewed`.
- `approved`: the kinds (`code`, `tests`, `docs`) whose newest guided review the owner approved. Only at the result gate, with guided reviews.
- `commit`: the full hash of the head that the newest reviews showed (`git rev-parse HEAD` before they are cut), also where an approved kind was last shown at an older head. With `reviewed` at the result gate. A second approval after a fix holds the commit of the new reviews. A record with no `commit` still counts as an outcome.
- `datetime`: when the gate ended, in UTC, as ISO 8601 with `Z` (`date -u +%Y-%m-%dT%H:%M:%SZ`). Only with `passed`, `reviewed` and `skipped`.

A record with the outcome `off` holds `outcome` and `source`, and no other field, for example `{ "outcome": "off", "source": "i2c.yaml" }`. A record with the outcome `skipped` holds `outcome`, `source`, `reason` and `datetime`. Neither holds a `commit`.

### While the result gate waits

With guided reviews, the result record holds the approvals before the gate has an outcome. These fields apply to it, and they are the exception to "With `reviewed`" above:

- **When the reviews are sent:** write `source`, `criteria`, `reason` and `approved`. A kind that gets a new review leaves `approved`; every other kind stays. No kind approved yet is `"approved": []`.
- **At each verdict:** add its comments to `comments` (the `change` follows when it is made), and on an approval add its kind to `approved`.
- **When every kind that was sent is on `approved` and no review waits for a verdict:** write `outcome` `reviewed`, `result` (the owner's last answer), `commit` and `datetime`. Before that moment the record gets none of the four.
- **With an outcome that stands already,** from an earlier approval, its `outcome`, `result`, `commit` and `datetime` stay until the new reviews are all approved, and are written over then. Nothing is pushed meanwhile: the push check finds the new commits unseen since the old `commit`.

## The build check

Before the first slice of a build, read `gates.json`. When the plan gate has no outcome there, apply the plan gate now. The build starts only when the plan gate has an outcome.

## The push check

Before each push of a change, read `gates.json`. The one exception is the archive commit of Ship: the archive moves the change folder that this check reads, and that commit needs no new review, so the merge test and `ship.py unseen --change`, which Ship runs before the archive, stand in its place. When the plan gate has no outcome there, apply it now. When the push carries a commit that is not a plan commit and the result gate has no outcome there, stop: nothing but the plan commits is pushed before the result gate has its outcome, and Ship applies the gate at its stage Final review. When the result gate has an outcome, run `python3 <folder of the slice-build skill>/ship.py unseen --base <Base> --change <change>`. On exit 1, a commit of code follows the approved commit: Ship shows the owner a review of the paths it prints before the push. On exit 2, the gate has no outcome there: stop.

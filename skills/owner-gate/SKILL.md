---
name: owner-gate
description: "Apply an owner gate to an OpenSpec change: the owner reviews the plan or the verified result. Use when propose has written a change folder, before the first slice of a build, after a passed verify, and before the first push of a change."
---

# Owner gate

An **owner gate** is a point where you decide, by the criteria below, whether the owner looks at the work before it goes on. It is soft: no hook and no script applies it. You apply it, and you record what you did. You never approve for the owner. While a review is open, the work on that change waits.

## The two gates

| Gate | When | The owner reviews | The owner looks when |
| --- | --- | --- | --- |
| **Plan gate** | Propose has written and validated the change folder. | The change folder. | `assumption`: the plan rests on an assumption. `contract`: the change touches a public contract or is breaking. |
| **Result gate** | Verify has passed. Nothing is pushed yet. | The diff of the working branch. | `fix-round`: verify needed a fix round. `report`: the build report, `build-report.md` in the change folder, names a disputed test, a bug or a stop. `open-finding`: a lead or an Owner finding is still in a report. |

- **Assumption:** a choice in the change folder that no answer of the owner and no checked fact settles. A checked fact comes from the repo, a tool, a doc, a research note or a prototype. A choice the owner delegated ("you decide") is settled.
- **Public contract:** an interface that another repo or a user consumes: a published schema or module, a CLI command or flag, an API, a CRD, a config key, a file format.
- **Breaking:** the pull request title will carry `!`.

A change with no change folder (work outside a change) has no owner gate.

## The plan gate at `run`

Read the autonomy of the run with `ledger.py autonomy show`, as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says.

- At `run`, a plan gate that is on shows the plan also when none of its criteria holds: go to step 3 of Apply a gate.
- At `run`, the record of that plan gate holds the outcome `reviewed` and the source `autonomy`, with no criterion.
- At `step`, the plan gate has the outcome `passed` when none of its criteria holds, as before.
- A plan gate that is off stays off at `run`: its outcome is `off`, and the session starts the build.

## Apply a gate

The `idea-to-code:inbox` skill says where a gate goes and in what form.

1. **Is the gate on?** Read the gate in the `gates` block of `i2c.yaml` at the root of the repo: `gates.plan` for the plan gate, `gates.result` for the result gate. Each key is `on` or `off` (the YAML values true and false mean the same). A gate whose key is `off` has the outcome `off`, and the source is `i2c.yaml`. A gate whose key is `on` or absent is on. The owner's word for this change wins over the `gates` block: "skip the plan gate" gives `skipped`, source `owner`; "show me the plan" or "show me the result" goes straight to step 3, source `owner`. For `off` and `skipped`, go to step 5.
2. **Check every criterion of the gate** against the files and the answers and reports of this conversation, never from memory of another session: the change folder at the plan gate; the build report, the verify report and the fix-round report at the result gate. At the result gate, start only when the verify report of the pass that passed (its `Verify rules:` line and its `Base:` line first) is written as text in this conversation. Then judge the `fix-round` and `open-finding` criteria first. The `fix-round` criterion holds when `build-report.md` in the change folder holds a `## Fix round` section, or when this session ran a fix round. When one of them holds and that file is missing or holds only a `## Fix round` section, ask no question on the `report` criterion: the owner reviews the result anyway. Write in the record's `reason` that the `report` criterion was not checked, because no build report was found. Otherwise: Read the build report, `build-report.md` in the change folder, for the `report` criterion. When that file does not exist, do not judge the `report` criterion from memory. Put it to the owner as one question in the form of the `idea-to-code:grilling` skill, unless the repo guide says what holds then. The repo guide is `AGENTS.md`, else `CLAUDE.md`. The question asks whether the build's final report named a disputed test, a bug or a stop. A file that holds only a `## Fix round` section holds no build report: ask as for a missing file. When none holds at the result gate, the outcome is `passed` at every value of the autonomy: go to step 5. When none holds at the plan gate at `step`, the outcome is `passed`: go to step 5. When none holds at the plan gate at `run`, the plan gate shows the plan anyway: go to step 3.
3. **Show the work.** State first which criteria held, and why, in one to three sentences. At the result gate, also list each answer of the owner in the build report (the `### Answers` list under `## Fix round`): each test-lock offence and each finding about a past commit, with its commit and its answer, so that the owner sees what the test lock and the flow let stand.
   Read the switch of Plannotator as the `idea-to-code:inbox` skill says, and name the file it came from in the summary or the guide.
   - With the switch `on` and an Inbox tool in the session, the plan gate is a guided review with a verdict of the git diff that adds the change folder, and the session writes the guide.
   - With the switch `on` and an Inbox tool in the session, the result gate is a guided review with a verdict of the diff of the working branch from the `Base:` branch of the verify report (the default branch that the build and verify found), and a fresh sub-agent writes the guide and sends it to the Inbox.
   - The sub-agent that writes the guide runs at the size `medium`; [MODELS.md](../grilling/MODELS.md) holds the model of that size, and the session names no model.
   - When the fresh sub-agent that writes the guide has no Inbox tool, it hands the guide and the patch to the session, and the session sends them.
   - While a gate waits, the card of the run stands in In review with a "You:" line that names the gate, as the `idea-to-code:inbox` skill says, then end your turn and wait for the verdict.
   - With the switch `off`, or with no Inbox in the session, show the summary and ask the one question below in the chat.

   The summary says what the change does, the criteria that held and where the files are. The one question has the form of the `idea-to-code:grilling` skill, with the three answers of step 4 as its options.
4. **Follow the owner's answer,** the verdict of the guided review, or the choice in the chat:
   - **Approve:** the result is `approve`.
   - **Approve with line comments** (the verdict holds line comments and a word to go on): make a change for each comment, then go on; the result is `approve-with-changes`.
   - **Send feedback** (comments with no word to go on): make each change, then run step 3 again and send a new guided review.

   At the plan gate, you make each change in the change folder, and validate the change again as propose did. At the result gate, a change to code or tests is a finding: run it through After verify of the `idea-to-code:slice-build` skill, where fresh writers make it and verify runs once more, and the session applies the verdict of the result gate. A comment that needs a decision is one question in the form of the `idea-to-code:grilling` skill.
5. **Record the outcome** (The record), and name it in your report to the owner: the gate, the outcome and each criterion that held.

Done when `gates.json` holds an outcome for the gate.

## The record

Write `gates.json` in the change folder, `openspec/changes/<change>/`, only when a gate ends. It is one of the change's files: it reaches the default branch in the change's pull request, and it is archived with the change. After the archive, read it in the change's folder under `openspec/changes/archive/`.

```json
{
  "plan": {
    "outcome": "reviewed",
    "source": "criteria",
    "criteria": ["assumption"],
    "reason": "The plan stores the error text in a new messages file. No explore answer covers where the text lives.",
    "result": "approve-with-changes",
    "comments": [
      {
        "comment": "Put the text in the handler, no new file.",
        "change": "design.md: the messages file is removed; S1 names the handler."
      }
    ],
    "datetime": "2026-11-23T08:14:00Z"
  },
  "result": { "outcome": "off", "source": "i2c.yaml" }
}
```

- `outcome`: `off`, `skipped`, `passed` or `reviewed`.
- `source`: what set the outcome: `i2c.yaml`, `owner`, `criteria` or `autonomy`.
- `criteria`: the keys of the criteria that held; empty for `passed`, and for `reviewed` with the source `autonomy`. Only with `passed` and `reviewed`.
- `reason`: your reasoning, in one to three sentences. For `passed`, why no criterion held. Never a transcript. For `skipped`, the owner's word, in one sentence. Only with `passed`, `reviewed` and `skipped`.
- `result`: the owner's last answer, `approve` or `approve-with-changes`. Only with `reviewed`.
- `comments`: each comment of the owner, with the change you made for it. Only with `reviewed`.
- `datetime`: when the gate ended, in UTC, as ISO 8601 with `Z` (`date -u +%Y-%m-%dT%H:%M:%SZ`). Only with `passed`, `reviewed` and `skipped`.

A record with the outcome `off` holds `outcome` and `source`, and no other field, as the `result` record of the example shows. A record with the outcome `skipped` holds `outcome`, `source`, `reason` and `datetime`.

Do not commit the plan record yourself. The build commits it with the other files of the change folder: the `idea-to-code:slice-build` skill says which commit carries them. After the result gate, load the `idea-to-code:commit` skill and commit `gates.json` on the working branch. That commit holds only `gates.json`. It is a commit of this skill and not of the build, so the rule of the `idea-to-code:slice-build` skill on the first commit does not cover it. The commit ships nothing, and its type follows the repo's commit rules.

## The build check

Before the first slice of a build, read `gates.json`. When the plan gate has no outcome there, apply the plan gate now. The build starts only when the plan gate has an outcome.

## The push check

Before the first push of a change, read `gates.json`. When the result gate has no outcome there, apply the result gate now. Nothing is pushed before the result gate has an outcome.

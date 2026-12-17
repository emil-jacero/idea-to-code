# The ledger

A **ledger** is one YAML file that holds every question put to the owner and every choice you make yourself, for one piece of work. Read this file when the calling command or skill names a ledger. The ledger is then the record of decisions: the list at the end of the grill is written from it, and nothing is recorded in the chat alone.

The `ledger.py` tool of the `idea-to-code:ledger` skill writes the file. Load that skill, and write every change through its commands. This file holds the form and the meaning. No one edits the file by hand.

## Where it lives

A ledger starts in the run folder, at `<run folder>/questions.yaml`, outside the repo, under the home folder of the person. The `RUN.md` beside this file gives the command that finds the run folder. No commit carries the file there. The write stage moves it into the change folder, as `openspec/changes/<change>/questions.yaml`, and it is archived with the change. Work with no OpenSpec folder has no ledger.

## The form

```yaml
idea: "Upload retries are configurable"     # the idea, in its current wording
idea_history: []                            # earlier wordings, oldest first
claims:
  - claim: "The retry count is a constant in the upload job"
    mark: true                    # true | false | open
    source: "upload/job.py:42"    # a file and a line, or the folder of a side step
    read_at: "3f2a9c1"            # the commit of the checkout at the read
critical:                       # the behaviours of the change that are critical; absent in a ledger from before
  - behaviour: "Who may read a stored file"   # the name of a requirement of the change
    criterion: security         # money | lost-data | security | public-contract, or a criterion of the project, then with criterion_from: <path of the test strategy document>
    why: "A wrong check shows a private file to a stranger."
    by: agent                   # agent | owner
    at: 2026-11-27T09:50:00Z
    dropped_by: null            # null while the mark stands
    dropped_why: null
    dropped_at: null
entries:
  - id: q3
    phase: idea                 # idea | build | verify | ship
    scope: program-design       # product | architecture | program-design | flow | slices
    kind: question              # question (put to the owner) | choice (your own) | multi (a card of several boxes)
    status: settled             # open | settled | dropped | replaced
    opened_by: q1               # the entry whose answer opened this one, or the word idea; null only in an entry from before
    replaces: null              # the entry that this one replaces, or null
    asked: 2026-11-27T09:58:00Z
    question: "Where does the retry count of the upload job live?"
    background: "The upload job retries a failed call. Today the count is fixed in the job."
    options:
      a: "A key in the service config, `upload.retries`"
      b: "A constant in the code"
    pros:                       # a pro and a con for each option
      a: "The count changes with no new release"
      b: "One place less to read"
    cons:                       # for a choice of the agent: a con for each option not picked
      a: "A new key that every deploy must set"
      b: "Each change of the count is a release"
    recommended: a
    reason: "The count is expected to change. My judgement, not researched."
    stakes: null                # what hangs on the question, or null
    stopped: null               # what it stops, or null; needs stakes
    holds_up: null              # what it holds up, or null; needs stakes
    predicted_answer: a         # kind: question; a card holds a list of letters
    predicted_outcome: "One slice, and no change to the public config schema"
    answer:
      choice: b                 # a letter, or other
      text: null                # the owner's words, when the answer is not a plain letter
      by: owner                 # owner | delegated | agent | rule
      rule: null                # for by: rule, the file that holds the rule
      at: 2026-11-27T10:00:00Z
    thoughts: "The owner wants no new config key before the service has users."
    evidence: "evidence/01-retry-backoff"   # the folder of the side step that settled it, or null
    leads_to: none              # adr | glossary | guide | idea | rule | none
    doubt: null                 # only a choice of the agent: what could make it wrong, or null
    second_look: null           # the id of the entry whose other answer replaced this entry's parent; absent or null: no mark
    kept: null                  # after keep: a list with one record for each keep, oldest first: after (the id of that entry), why and at
    observed: null              # leave null: a later review of the change fills it
```

`critical add` writes a mark to `critical` and creates the list when it is missing. `init` writes an empty list. Each mark holds one requirement of the change, one criterion and one sentence why, with `by: agent`, or `by: owner` when the call passes `--by owner`. `critical drop --behaviour <name> --why <text> [--by agent|owner]` sets `dropped_by`, `dropped_why` and `dropped_at` on the mark that stands, and the record stays: the owner's correction of a mark at the plan gate is a drop or an add with `--by owner`. A ledger with no list prints no block of marks, and a dropped mark has no row in the block. `lint` lists each mark that stands on a name that is no requirement of the change folder.

An entry of the kind `multi` is a card: a question that the owner answers by ticking none, one or several boxes. `ask --multi` writes it as an open entry with the fields of a question, with these differences:

- `options` holds the boxes, `letter: label`, in the order to show. No option holds the label `None of these`: the tool prints that box last on every card.
- `details` maps each letter to the one-line detail of its box, or to `null`.
- `recommended` and `predicted_answer` are lists of letters, empty when no box is recommended or predicted.
- The entry holds no `pros` and no `cons`.
- `answer.choice` is a list of the picked letters, empty for none, or the word `other` with `text`. `answer.why` is the note of the owner, or `null`: an owner answer on a card needs no why. Only `by: owner` and `by: delegated` settle a card.

```yaml
    kind: multi
    options: {a: "Retries live in the config", b: "One queue per tenant", c: "Uploads go through the gateway"}
    details: {a: "passes all five tests", b: null, c: null}
    recommended: [a, c]
    predicted_answer: [a, c]
    answer: {choice: [a, c], text: null, why: null, by: owner, rule: null, at: 2026-11-27T10:00:00Z}
```

`ask` writes `background`, `pros`, `cons`, `stakes`, `stopped` and `holds_up` from `--background`, `--pro`, `--con`, `--stakes`, `--stopped` and `--holds-up`, and refuses a question with no background or an option with no pro or no con. An entry from before these fields holds none of them. The tool takes each time from its clock, quotes each text value, and parses the file after each write. It writes `type: decision` on each entry, and `why` in each answer: the reason that the answer was given. `answer`, `choice` and `replace` write `thoughts`, `evidence` and `leads_to` from `--thoughts`, `--evidence` and `--leads-to`; with none of them the entry holds `null`, `null` and `none`. `--evidence` takes a path relative to the folder that holds the ledger. The tool leaves `observed` at `null`. It writes `questions.yaml.sha256` beside the ledger, and `check` fails when the ledger no longer matches it. The write stage moves the two files together.

## Claims

A claim is a fact that the design rests on, with the mark that a lookup gave it. Each line of the `Unknowns:` list is a claim with the mark `open`, worded as a guess. The Idea phase writes each claim of its `Checked claims:` list with `claim add` before the first question, and each later fact that the design rests on when it looks the fact up. `source` is the file and the line that you read, or the folder of the side step that settled the claim. `read_at` is the commit of the checkout at the read: the tool writes it.

The folder of the side step that settled an entry is named relative to the folder that holds the ledger. Write it in the `--evidence` of the entry that it settles, or in the `--source` of the claim. The path stays true after the write stage moves the ledger and the evidence into the change folder together.

### Check the claims again

The calling step says when to check. Run `claims check`. For each file that git tracks, it runs `git diff --quiet <read_at> -- <file>` and lists the claim when the file changed since `read_at`. It lists a claim whose `read_at` the repo does not hold. Where git does not track the file, git cannot show that it is unchanged, so the claim is looked up again at every check. A claim whose source is the folder of a side step keeps its mark.

To look a claim up again, read the file as it is now and compare the new mark with the old one in `questions.yaml`; then run `claim update` with the new mark and the new source, as the calling step says. Report each claim whose mark changed, with its old and its new mark: `claim update` prints both. The calling step says what a changed mark does. Done when `claims check` lists no claim, or each claim it listed was looked up again in this check.

## The scopes

- `product`: what the work does for its user, and how anyone can tell that it works. No technical detail.
- `architecture`: the parts and how they talk: a service, a flow, an endpoint, a stored format, a public contract, a dependency, and the seam of each part.
- `program-design`: how the code is laid out: the file or package that holds a part, a type and its fields, a function signature, the call path.
- `flow`: a question about the work itself, such as a track question, a capture offer or a gate.
- `slices`: how the work is cut into slices. A seam entry from before keeps this scope.

## A question

1. Check the facts of the entry first (SKILL.md, Facts are yours, decisions are the owner's): each fact that an option, the reason or a prediction rests on has a source that you read. Then run `ask`, with the `--background`, the options with a `--pro` and a `--con` for each, `--recommended`, `--reason` and both predictions. It writes the entry with `status: open` and then prints the question. A prediction counts only when it is written before the answer, so `ask` refuses a call without both.
2. Show the question that `ask` printed, in the form of The question (SKILL.md): the same options in the same order, and the same recommendation. The entry and the question never differ.
3. After the owner answers, run `answer`. It sets `status: settled`. "You decide" gives `--by delegated`, with your choice. An answer in words that picks no letter gives `--choice other`, with the owner's words in `--text`. An owner answer needs a why: the `idea-to-code:ledger` skill says how to get it.
4. Run `ask` with `--opened-by <id>` for each question that the answer opens, and `--opened-by idea` for a question that the idea itself opens. Run `drop` on each open entry that the answer makes pointless.

- `predicted_answer` is the letter you expect the owner to pick. It may differ from `recommended`.
- `predicted_outcome` is what the choice you recommend causes, as something that a test, a check, the verify step or a later change can see: "one slice", "no spec delta", "the upload test passes with no network". When no such thing exists, write `none`. Never write a hope, such as "easier to maintain".
- `thoughts` is what the answer taught you that the options did not say, in one or two sentences, not a transcript. Pass it as `--thoughts`.
- `leads_to` names the document that an offer of the `idea-to-code:domain-modeling` skill wrote for this answer: `adr` or `glossary`; pass it as `--leads-to` (`--leads-to <id>=<value>` for an entry that `pull` settles). An answer that the owner kept as a rule of the repo gives `--leads-to rule`, as `KEEP.md` says. An answer that changes the idea gives `--leads-to idea`, and you run the `idea` command (`ledger.py idea --run <run folder> --text "<new wording>"`): it moves the old wording to `idea_history` and writes the new one.

## Your own choice

A choice that you make yourself gets an entry when the files of the change will state it: a choice that the owner would meet as an assumption, or a point of program design.

- Run `choice`, with the options you weighed, your pick as `--pick`, a `--con` for each option you did not pick (why it lost), and `--predicted-outcome` as for a question. It writes `kind: choice`, `by: agent`, the reasons in `cons` and no `predicted_answer`. A call with a missing `--con` exits 1.
- Run `doubt --id <id> --text <text>` on a choice of the agent to write what could make the choice wrong, in one sentence, to `doubt`. A choice with no doubt holds `doubt: null`. `doubt` exits 1 for an answer of the owner, a choice by a rule and any entry that is not a settled choice of the agent.
- When a written rule settles the choice (a rules file of the repo, a decision record, the glossary, a spec), run it with `--by rule --rule <file>`, the file that holds the rule. One option is then enough, and it needs no `--con`.
- A choice rests on facts as a question does: look them up before you write the entry (A question, step 1). When a fact has no source, the choice is an assumption: say so in `reason`, with what settles it.

## The decisions file

`decisions --run <folder>` prints `decisions.md` beside the ledger, from the settled entries of the scopes `product`, `architecture`, `program-design` and `slices`, in the order of the ledger. It prints no `flow` entry, no entry that is open, dropped or replaced, and no entry that a settled entry replaces, and it names no id. The first lines say that the tool printed the file from the ledger. No one edits it. When a `decisions.md` stands beside the ledger, each command that writes the ledger prints it again in the same call, with no refusal for a missing doubt: when the agent made choices and none holds a doubt, `## Least confident` says that no choice holds a doubt. A ledger with no `decisions.md` gets none from a write. `check` fails when the file differs from the print of the ledger, so a hand edit fails it, and `lint` reads `decisions.md` as it reads the change files.

The sections stand in this order: `## Least confident`, `## Changed in the build`, `## Product design`, `## Architecture design`, `## Program design`, `## Slices and tests`.

- `## Least confident`: each choice of the agent that holds a `doubt`, with its question, what was decided and the doubt. A ledger with no choice of the agent says that the agent made no choice of its own. The command `decisions` exits 1 and writes nothing when the agent made choices at the four scopes and none holds a doubt.
- `## Changed in the build`: stands only when a settled entry of the phase `build` or `verify` replaces an entry. It names the question, the decision before, the decision now and who decided.
- A level section opens with the table `| Decision | Decided | By |`, one row for each decision, and holds a line that says so when the level has no decision. Below the table each decision stands under a `###` title of its question, with `---` between two decisions:

```markdown
### Where does the retry count of the upload job live?

> A constant in the code

**Why:** No new config key before the service has users.

**Not chosen:**

- A key in the service config, `upload.retries`: A new key that every deploy must set
```

For a ledger that holds the list `critical`, `## Product design` ends with the block `### Critical behaviours`: the table `| Behaviour | Criterion | Why | Marked by |`, one row for each mark that stands, or the line `No behaviour of this change is marked as critical.` when none stands.

The `**Why:**` line holds the why of the answer, or the reason of a choice of the agent. A decision kept after a second look holds a `**Kept:**` line with the reason of the newest keep.

A settled multi-choice card stands as a decision too. The cell Decided holds the picked labels with a semicolon between two, or `None of these`. The quoted line holds the same labels. The `**Why:**` line holds the note of the owner, or says that the owner gave no note. A `**Not picked:**` list takes the place of `**Not chosen:**` and holds each box that was not picked, with no con:

```markdown
> Retries live in the config; Uploads go through the gateway

**Why:** The queue is an operations choice, not a record.

**Not picked:**

- One queue per tenant
```

A card is asked again with `ask --multi --replaces <id>`: the old card stays in the ledger and `decisions.md` shows the new card alone. `replace` refuses a card.

## Nothing is deleted

No entry is deleted, and no answer is overwritten. When an answer replaces an earlier one, run `replace`: it writes a new entry with `replaces`, and sets `status: replaced` on the old entry. A question that is asked again with a new option is a new entry too. Every new entry of `ask` and `choice` names its parent with `--opened-by`: the id of the entry whose answer opened it, or the word `idea`, which stands for an entry that the idea itself opened. An entry written before `--opened-by` was needed holds none (`null`), and `check` accepts it. `drop` retires an open entry.

## A second look

When an entry that replaces another entry is settled with another answer than the old one held (another letter, the same letter with another text of the option, or `other` with other words), the tool writes the id of the replacing entry to `second_look` on each settled entry whose `opened_by` is the old entry, or an entry that the old entry replaced, back through every earlier replacement of the decision. The call that settles the replacing entry writes it: `replace` with an answer, `answer` or `pull`. The status and the answer of a marked entry stay. The same answer marks nothing, and `replace` with no answer marks nothing yet. A mark reaches only the entries that the decision opened, not those below them.

- `settled` lists a marked entry as waiting for a second look, and exits 1 until each one is kept or replaced.
- `keep --id <id> --why <text>` takes the mark off and adds a record to the list `kept`, after the older records: the id of the replacing entry (`after`), the reason (`why`) and the time (`at`). The answer stays. A new mark leaves the list as it is, so each keep stays on record. A marked choice of the agent, of a rule or a delegated one is kept this way, or replaced.
- An answer of the owner is not kept by the agent: `keep` on an entry whose answer is `by: owner` exits 1, because the owner answers it again. Ask the question again with `replace`, with the same options and the owner's earlier answer as the recommendation.
- An entry that replaces an answer of the owner is settled only with `by: owner` or `by: delegated`. `replace` with an answer, and `answer`, exit 1 for `by: agent` and `by: rule` there.

## After the plan

The build writes to the ledger in three cases: `claim update` at the claim check of Before the first slice, a departure of a writer from a choice of the agent (`replace` with `--by agent`), and an answer of the owner in the build or the fix round that changes what an entry settled. In the last case the owner picks another option than the entry holds, or overrules a choice of yours. An answer that makes you edit the spec, the design or the tasks of the change is the sign: read the ledger then, at `openspec/changes/<change>/questions.yaml`. A change with no ledger gets none.

Run `replace`, as Nothing is deleted says, with `--phase build` or `--phase verify`, the question as you asked it, its options, your recommendation, and the owner's answer. Both predictions stay `null`, because neither was written before the answer. Put what the earlier entry rested on, and what proved it wrong, in `--thoughts`. An entry that replaces a decision takes the parent of that entry when no `--opened-by` is given. The commit that carries the edit of the change's files carries the ledger and `decisions.md` too, which the tool prints again at the write. Every other answer of the build and of the fix round stays in `build-report.md`.

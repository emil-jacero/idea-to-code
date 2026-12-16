# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### What does Ship do when the host reports no check, or the checks do not finish?

> With no check, Ship says so and goes on to the archive. With checks that still run after about 30 minutes, Ship stops and tells the owner, and the command goes on from there when the owner starts it again. No key of i2c.yaml holds the wait

**Doubt:** A repo whose checks take longer than half an hour stops in every Ship, and has no key to change it.

### What does an approval with comments cover at the final review?

> The commit that the review showed. Each comment that asks for a change takes its road (a finding for verify, or an addition for the Idea phase), and the commits that follow bring a review of the new commits only

**Doubt:** The owner may want a small change made on a word to go on, with no second review of it.

### What does a review show after the owner sent feedback?

> Only what changed since the commit of the review before, with each comment and the change made for it first in the overview. The owner's word brings the whole diff again

**Doubt:** A review of only the new commits may hide how a fix fits the whole change.

### Who merges the default branch in when the branch has a conflict, and what may the writer change?

> The session starts the merge, a fresh writer resolves the conflicted files and changes no other file, and the session checks that, runs the whole suite and commits one merge commit. It is a round of its own, outside the three rounds of a verify run

**Doubt:** The test lock reads no merge commit, so a wrong resolution inside a test file is caught only by a reader or by the owner.

### How does the ship tool read the checks of the host?

> It asks gh pr view for the head of the pull request, its merge state and the count of its checks, and gh pr checks with JSON for the bucket of each check. It asks every 15 seconds, leaves at the first failed check, counts a cancelled check as still running, and says none when the host lists no check for 120 seconds

**Doubt:** A host that lists its checks later than 120 seconds after a push reads as having none, and Ship archives before they ran.

### What does ship.py checks answer when the wait is over before the settle time and the host has listed no check?

> It says checks: running and exits 3 when the wait is over; checks: none comes only after the whole settle time

**Doubt:** A caller that passes a --wait under --settle on a host with no check never gets checks: none and reads running where nothing runs.

### From when does the settle time of ship.py checks count while the host still shows another head for the pull request?

> From the first ask at which the host shows the head of the local branch

**Doubt:** With a settle time that starts late, a host that shows the pushed head near the end of the wait gives checks: running, and Ship spends one of its four waits on it.

### What does Ship do when ship.py checks says that the branch is not pushed?

> It shows the line of the tool, appends stopped with a note and stops

**Doubt:** A host that is only slow for longer than the wait stops Ship though the push arrived, and the owner must start Ship again.

## Changed in the build

### A hint for later that comes from a red check on GitHub or from a merge conflict: must it name a file and a line?

- **Before:** How does the record tool take a finding of Ship?: Two new checks in a group of their own, host_check and merge: a record of one of them needs no place, and still needs its why and what it cites (the name and the link of the check, or the commit of the default branch)
- **Now:** Only a finding of these two kinds goes without a file and line; a hint still needs one (the tool stays as it is, one sentence of the spec changes)
- **Decided by:** owner

### After the archive, GitHub says that the pull request no longer merges with main. What does Ship do?

- **Before:** Does Ship wait for the checks again after it pushed the archive commit?: Yes: Ship marks the draft ready only when the checks of the archive push are green, and a red one stops for the owner
- **Now:** Keep the stop: Ship marks nothing ready and tells you, and you decide (written into the spec)
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the owner review the result of a change? | In Ship, as its first stage, with no gate in Verify | owner |
| For which changes does the owner see the final review? | For every change | owner |
| Does Ship get a command and a skill of its own? | A command, /idea-to-code:ship, and a skill that holds its stages | owner |
| In what order does Ship push, archive and mark the pull request ready? | Push, wait for the checks of the host, archive, mark ready | owner |
| What does an approval of the final review cover? | One commit: a later commit brings a review of the new commits only | owner |
| Where does a comment of the final review go that changes what the product should do? | Back to the Idea phase, as a small addition to the plan | owner |
| How is the text of the pull request made at Ship? | Written apart from the review, by the template of the pull request skill; the 250 words are an indicator | owner |
| What decides what the overview of the final review puts first? | The criteria of the result gate: what held comes first in the overview | owner |
| Where does a comment of the final review go that asks for a change to code, a test or a doc? | Back to Verify, as a finding | owner |
| What does a red check of the host do to a change in Ship? | It sends the change back to Verify | owner |
| Can a repo still switch the final review off? | Yes: repo.gates.result stays the switch, on by default, and the owner's word still skips it for one change | agent |
| What becomes of the name result gate? | The result gate keeps its name and moves to Ship: the final review is the stage of Ship that applies it, and the guided review is its form | agent |
| What does Ship do with a change whose result gate already has an outcome? | It shows no final review and goes on to the push, the checks and the archive | agent |
| What does the final review look like with Plannotator off, or in a session with no Inbox tool? | The session shows the report of the overview in the chat and asks the one question of the gate there, as the result gate does today | agent |
| Which checks of the host does Ship wait for? | Every check that the host reports for the pull request | agent |
| Who starts Ship? | At run the session starts Ship by itself after a passed verify. At step verify ends by naming /idea-to-code:ship <change> | agent |
| When does a run end? | When the draft pull request is marked ready for review, as today | agent |
| Does a requirement that you add in the final review pass the plan gate again? | The plan gate, as for every plan: you approve the new requirement, its scenario and its slice before the build starts | owner |
| What does Ship do when main has moved and the branch no longer merges cleanly? | Back to Verify, like a red check: Ship tests before the push and before the archive whether the branch merges cleanly. A conflict becomes a finding: a writer merges main in and resolves it, a verify pass checks the merge, and you review only the resolution. A branch that is only behind needs nothing, because GitHub tests it merged with main | owner |
| How does the final review show the full diff of one slice? | The Ship change settles nothing here: the Guided Review change decides how a slice shows its diff | owner |
| What does the final review show of the OpenSpec change? | As the result gate does today: the diff of the working branch, which holds the change folder. The Guided Review change decides whether the plan stands apart | owner |
| What form does the final review take in the Ship change? | A guided review in Plannotator with a verdict, written as the guide of the result gate is written today: a fresh sub-agent writes it, with no rule for its chapters. The Guided Review change gives it its structure later | owner |
| What does the final review do with the open leads of a change? | List them, and they stay in the debt log: the overview lists each open lead with its entry in the debt log and asks nothing. To have one fixed before the change ships, you name it in a comment or a reply, and it goes back to verify as a finding | owner |
| What does the Ship change still build of the form of the final review? | Ship goes on without the form: the Ship change builds the command, the four stages, the approval of one commit, the ways back, the wait for the checks and the merge test. Its final review is a guided review written as the result gate is written today, and the Guided Review work gives it its form later, as a change of its own | owner |
| What does Ship do when the host reports no check, or the checks do not finish? | With no check, Ship says so and goes on to the archive. With checks that still run after about 30 minutes, Ship stops and tells the owner, and the command goes on from there when the owner starts it again. No key of i2c.yaml holds the wait | agent |
| What does an approval with comments cover at the final review? | The commit that the review showed. Each comment that asks for a change takes its road (a finding for verify, or an addition for the Idea phase), and the commits that follow bring a review of the new commits only | agent |
| What does a review show after the owner sent feedback? | Only what changed since the commit of the review before, with each comment and the change made for it first in the overview. The owner's word brings the whole diff again | agent |
| Which commits after an approved commit need no new review? | The record of the gate, the archive commit, and a merge of the default branch that git made with no conflict. Every other commit brings a review | agent |
| Who merges the default branch in when the branch has a conflict, and what may the writer change? | The session starts the merge, a fresh writer resolves the conflicted files and changes no other file, and the session checks that, runs the whole suite and commits one merge commit. It is a round of its own, outside the three rounds of a verify run | agent |
| How does a red check of the host, or a conflict, reach verify? | As a finding record of the change that Ship writes, with the name and the link of the check, or with the conflicted files. Ship then starts the fix round and the next pass, and after a passed verdict it starts again at the final review | agent |
| What becomes of a requirement that the owner puts off with the word later? | With Plannotator on, a card on the Board in To do with a link to the thread; with Plannotator off, a line in the last report of Ship. The change ships without it | agent |
| How does a requirement of the final review get into the plan? | Ship stops, and the Idea phase runs a refine on the built change: it keeps each closed slice, adds the requirement with its scenario and a slice at the next free number, and the plan gate shows the changed plan. Then the build builds that slice, verify runs and Ship starts again | agent |
| Who writes the text of the pull request at Ship, and from what? | The session, by the template of the pull request skill, from the built diff, the build report and the verify report. Over the number, it says so with the count in its report and goes on | agent |
| What does Ship do in a repo whose host it cannot ask for the checks? | Ship says so and asks the owner one question: whether the checks of the pull request are green | agent |
| How does verify end, with the result gate gone? | At the verdict: a passed verify records itself, writes its last event and names Ship, and at run the session starts Ship. Verify has five stages | agent |
| What does Ship ask of a change before the final review? | That verify passed on what the branch holds: the last pass has no open finding, and no commit after it changes a file outside the change folder. Else Ship names the verify command and stops | agent |
| What does Ship do when ship.py checks says that the branch is not pushed? | It shows the line of the tool, appends stopped with a note and stops | agent |
| After the archive, GitHub says that the pull request no longer merges with main. What does Ship do? | Keep the stop: Ship marks nothing ready and tells you, and you decide (written into the spec) | owner |
| Does Ship still wait for the checks of the archive push before it marks the draft ready? | Yes, as q22 settled: Ship marks the draft ready only when the checks of the archive push are green or absent; a red check and a conflict that the host reports stop for the owner | agent |

### Where does the owner review the result of a change?

> In Ship, as its first stage, with no gate in Verify

**Why:** The owner's words: "Does Ship now own the creation of the final review? I think it should."

**Not chosen:**

- At the end of Verify, as today: Verify keeps a stop for the owner that is no check, and Ship stays a few lines in other skills

---

### For which changes does the owner see the final review?

> For every change

**Why:** The owner's answer: always. The criteria of the gate held for every past change that reached it.

**Not chosen:**

- Only when a criterion of the result gate holds, as today: The criteria held for every change so far, so the rule decides nothing

---

### Does Ship get a command and a skill of its own?

> A command, /idea-to-code:ship, and a skill that holds its stages

**Why:** The owner's answer: a command and a skill.

**Not chosen:**

- No command: the session ships after verify, as today: A session that did not run verify has no way to ship a change

---

### In what order does Ship push, archive and mark the pull request ready?

> Push, wait for the checks of the host, archive, mark ready

**Why:** The owner's answer: push, checks, archive, ready. The archive comes after the checks of the host, so that a red check meets a change that is still active.

**Not chosen:**

- Archive, push, mark ready, as today: A red check meets an archived change that verify cannot read

---

### What does an approval of the final review cover?

> One commit: a later commit brings a review of the new commits only

**Why:** The owner's answer: one commit, and a later commit brings a review of the new commits only.

**Not chosen:**

- The branch: later commits ride on the approval: A fix after the verdict is merged unseen

---

### Where does a comment of the final review go that changes what the product should do?

> Back to the Idea phase, as a small addition to the plan

**Why:** The owner's answer: back to the Idea phase, as a small addition to the plan. The owner can say "later", and it becomes a card.

**Not chosen:**

- Into a fix round of verify, as a finding: A requirement with no scenario and no decision on record
- Into a new change, later: The owner waits for a second change

---

### How is the text of the pull request made at Ship?

> Written apart from the review, by the template of the pull request skill; the 250 words are an indicator

**Why:** The owner's words: "The 250 word rule should not be a hard rule, it should be an indicator. And it should not include any code snippets, if that is included in the body. I still think it should be written apart from the review because we could include a special SKILL template for it to follow if we want."

**Not chosen:**

- Cut from the report of the review by a fixed rule: The body inherits the length and the form of the review

---

### What decides what the overview of the final review puts first?

> The criteria of the result gate: what held comes first in the overview

**Why:** The owner's answer: the old criteria of the gate, with a changed decision of Product design or Architecture design added, decide what the review puts first.

**Not chosen:**

- The order of the build: A changed decision can stand far down in the text

---

### Where does a comment of the final review go that asks for a change to code, a test or a doc?

> Back to Verify, as a finding

**Why:** The owner's answer: a comment on a doc, on code or on a test goes back to verify.

**Not chosen:**

- The session that ships makes the change itself: Code that no reader of verify saw reaches main

---

### What does a red check of the host do to a change in Ship?

> It sends the change back to Verify

**Why:** The owner's answer: a red check on the host sends the change back to Verify.

**Not chosen:**

- Ship stops and asks the owner what to do: A stop for the owner for a fault that the flow can fix

---

### Can a repo still switch the final review off?

> Yes: repo.gates.result stays the switch, on by default, and the owner's word still skips it for one change

**Why:** The owner's answer was about the criteria, which no longer decide whether the review is shown. A repo that sets the switch to off said so itself, and the key keeps its name and its meaning.

**Not chosen:**

- No: the key goes, and every change of every repo is reviewed: It removes a switch that other repos hold in their config, which needs a new config version and a migration that nobody asked for

---

### What becomes of the name result gate?

> The result gate keeps its name and moves to Ship: the final review is the stage of Ship that applies it, and the guided review is its form

**Why:** The owner gates stay two, the plan gate and the result gate, and every archived gates.json and every config file stays true.

**Not chosen:**

- The name result gate is retired for final review, in the glossary, the config key and gates.json: A rename of a config key and of a record that fifteen archived changes hold, for no change of behaviour

---

### What does Ship do with a change whose result gate already has an outcome?

> It shows no final review and goes on to the push, the checks and the archive

**Why:** The owner reviewed that result once, and the record says so.

**Not chosen:**

- It shows the final review again: The owner reviews the same result twice

---

### What does the final review look like with Plannotator off, or in a session with no Inbox tool?

> The session shows the report of the overview in the chat and asks the one question of the gate there, as the result gate does today

**Why:** The owner gates work in the chat today, and the report is the part of the review that needs no diff view.

**Kept:** The chat form shows a summary and asks one question, and it does not depend on how the chapters of a guided review are cut.

**Not chosen:**

- Ship refuses to run without Plannotator: A repo with Plannotator off could never ship through the flow

---

### Which checks of the host does Ship wait for?

> Every check that the host reports for the pull request

**Why:** A repo with no branch protection marks no check as required, and a red check that is not required is still a fault of the change.

**Not chosen:**

- Only the checks that the repo marks as required: In a repo with no required check, Ship would wait for nothing

---

### Who starts Ship?

> At run the session starts Ship by itself after a passed verify. At step verify ends by naming /idea-to-code:ship <change>

**Why:** It is how the session goes from the plan gate into the build and from the build into verify.

**Not chosen:**

- The owner starts Ship at every autonomy: A run at run would stop after verify with nothing for the owner to decide

---

### When does a run end?

> When the draft pull request is marked ready for review, as today

**Why:** The merge rule decides who merges, and by default that is the owner. The last stage of Ship applies the rule and merges only where it lets the agent.

**Not chosen:**

- When the pull request is merged: A run would wait on a merge that only the owner makes

---

### Does a requirement that you add in the final review pass the plan gate again?

> The plan gate, as for every plan: you approve the new requirement, its scenario and its slice before the build starts

**Why:** Because i want to see the changed plan, read it and approve or comment on it

**Not chosen:**

- No plan gate, build it and show it: the session writes the addition into the plan, builds and verifies it, and the review of the new commits shows the plan change beside the code. A decision that is yours (scope, a public contract, a breaking change, security, a new dependency) is still asked before anything is written: When the session reads your comment wrong, you see it only after the slice is built
- The plan gate only when the addition rests on an assumption or touches a public contract: the criteria of the plan gate decide, also in a run that walks by itself: The session judges its own plan, and the flow has two roads to keep

---

### What does Ship do when main has moved and the branch no longer merges cleanly?

> Back to Verify, like a red check: Ship tests before the push and before the archive whether the branch merges cleanly. A conflict becomes a finding: a writer merges main in and resolves it, a verify pass checks the merge, and you review only the resolution. A branch that is only behind needs nothing, because GitHub tests it merged with main

**Why:** recommendation: An approval that covers one commit means little when a merge with a resolution made by hand can follow it unseen. Seven draft pull requests wait behind this release, so main will move under them. Source: the commits of pull requests 67 and 68, and the documentation of GitHub Actions.

**Not chosen:**

- Stop and ask you: Ship makes the same test, stops on a conflict, and asks you what to do: A stop each time main moves under a waiting change, and the resolution still has no rule
- Leave it out of this change: Ship makes no test, a conflict shows on GitHub, and the session improvises as today: The wait for the checks hangs on a conflict, and a merge after your approval reaches main unreviewed

---

### How does the final review show the full diff of one slice?

> The Ship change settles nothing here: the Guided Review change decides how a slice shows its diff

**Why:** The owner's answer on 16 December: Ship goes on without the form. Its final review is a guided review written as the result gate is written today, and the Guided Review work gives it its form later, as a change of its own.

**Not chosen:**

- In the chapter of the slice, from a patch with one diff for each part of the build, built by the Ship change: The Ship change would build a form that is open again

---

### What does the final review show of the OpenSpec change?

> As the result gate does today: the diff of the working branch, which holds the change folder. The Guided Review change decides whether the plan stands apart

**Why:** The owner's answer on 16 December: Ship goes on without the form. Its final review is a guided review written as the result gate is written today, and the Guided Review work gives it its form later, as a change of its own.

**Not chosen:**

- Only what changed in the change folder since the owner approved the plan, as its own last chapter, built by the Ship change: The Ship change would build one part of a form that is open again

---

### What form does the final review take in the Ship change?

> A guided review in Plannotator with a verdict, written as the guide of the result gate is written today: a fresh sub-agent writes it, with no rule for its chapters. The Guided Review change gives it its structure later

**Why:** The owner's answer on 16 December: Ship goes on without the form. Its final review is a guided review written as the result gate is written today, and the Guided Review work gives it its form later, as a change of its own.

**Not chosen:**

- A guided review with an overview, a chapter for each slice in the order of the build, the documentation, and the plan apart, built by the Ship change: The owner reopened the order of the chapters and the place of the tests on 16 December

---

### What does the final review do with the open leads of a change?

> List them, and they stay in the debt log: the overview lists each open lead with its entry in the debt log and asks nothing. To have one fixed before the change ships, you name it in a comment or a reply, and it goes back to verify as a finding

**Why:** recommendation: The debt log now does what the Board was meant to do, and the comments on past results show that you speak up on a lead when you want one fixed. My judgement, from the record of the past result gates.

**Not chosen:**

- One choice for each lead, as decided: fix it now, keep it in the debt log, or close it: A change with eight leads asks eight choices, after the report of each verify pass has listed them already
- One question for all leads: one question with several picks beside the review asks which leads to fix now, and what you do not pick stays in the debt log: A question on every change that has a lead, also when none is worth a fix

---

### What does the Ship change still build of the form of the final review?

> Ship goes on without the form: the Ship change builds the command, the four stages, the approval of one commit, the ways back, the wait for the checks and the merge test. Its final review is a guided review written as the result gate is written today, and the Guided Review work gives it its form later, as a change of its own

**Why:** recommendation: The form is the one part of Ship that is open again, and the rest does not depend on it. My judgement, not researched.

**Not chosen:**

- Ship waits for the Guided Review thread: one change holds both, and its plan is written when the form is settled: Everything that waits for Ship waits for the new thread too
- Ship builds the form as decided on 10 December, a chapter for each slice in the order of the build, and the Guided Review work changes it later: Two slices are built on a form that you just questioned, and built again later

---

### What does Ship do when the host reports no check, or the checks do not finish?

> With no check, Ship says so and goes on to the archive. With checks that still run after about 30 minutes, Ship stops and tells the owner, and the command goes on from there when the owner starts it again. No key of i2c.yaml holds the wait

**Why:** A stop that tells the owner is safe, and a key can come later when a repo needs it.

**Not chosen:**

- The same, with the wait as a key of i2c.yaml that a repo can set: The version of the config rises for a number that no repo has asked for

---

### What does an approval with comments cover at the final review?

> The commit that the review showed. Each comment that asks for a change takes its road (a finding for verify, or an addition for the Idea phase), and the commits that follow bring a review of the new commits only

**Why:** It follows from the owner's answers on the one commit and on where a comment goes.

**Not chosen:**

- The commit and the changes for its comments, as at the result gate today: the session makes each change and goes on with no second look: A commit that the owner never saw is marked ready

---

### What does a review show after the owner sent feedback?

> Only what changed since the commit of the review before, with each comment and the change made for it first in the overview. The owner's word brings the whole diff again

**Why:** The owner has read the commit of the review before, so the same rule holds as after an approval.

**Not chosen:**

- The whole diff of the working branch again, as the result gate does today: The owner reads the whole diff twice

---

### Which commits after an approved commit need no new review?

> The record of the gate, the archive commit, and a merge of the default branch that git made with no conflict. Every other commit brings a review

**Why:** The record and the archive hold nothing that the owner has not approved, and a merge with no conflict brings only what the default branch holds.

**Not chosen:**

- No commit: every commit after the approved one brings a review: The owner approves the record of the owner's own approval

---

### Who merges the default branch in when the branch has a conflict, and what may the writer change?

> The session starts the merge, a fresh writer resolves the conflicted files and changes no other file, and the session checks that, runs the whole suite and commits one merge commit. It is a round of its own, outside the three rounds of a verify run

**Why:** The test-file check of a normal round would fail on the test files that the default branch brought.

**Not chosen:**

- The code writer of a normal fix round merges and resolves, under the test-file check of the round: Every merge with a test change of the default branch fails the round

---

### How does a red check of the host, or a conflict, reach verify?

> As a finding record of the change that Ship writes, with the name and the link of the check, or with the conflicted files. Ship then starts the fix round and the next pass, and after a passed verdict it starts again at the final review

**Why:** A pass over commits that did not change starts about ten sub-agents for nothing, and the record is what the fix round reads.

**Not chosen:**

- Ship starts the verify command from its start, with a whole pass before the round: A whole pass for nothing

---

### What becomes of a requirement that the owner puts off with the word later?

> With Plannotator on, a card on the Board in To do with a link to the thread; with Plannotator off, a line in the last report of Ship. The change ships without it

**Why:** The owner named a card, and the debt log holds debts of the code and no wish for the product.

**Not chosen:**

- An entry of the debt log: A wish stands among debts

---

### How does a requirement of the final review get into the plan?

> Ship stops, and the Idea phase runs a refine on the built change: it keeps each closed slice, adds the requirement with its scenario and a slice at the next free number, and the plan gate shows the changed plan. Then the build builds that slice, verify runs and Ship starts again

**Why:** It is what the owner's two answers say, and the refine of a part-built change already keeps its closed slices.

**Not chosen:**

- A change of its own, after this one ships: The owner asked for the requirement in this change

---

### Who writes the text of the pull request at Ship, and from what?

> The session, by the template of the pull request skill, from the built diff, the build report and the verify report. Over the number, it says so with the count in its report and goes on

**Why:** The pull request skill holds the template and its checks, and the session runs that skill at Ship today.

**Not chosen:**

- The writer of the guide, as a second text: One sub-agent with two outputs, and no check of the text

---

### What does Ship do in a repo whose host it cannot ask for the checks?

> Ship says so and asks the owner one question: whether the checks of the pull request are green

**Why:** Going on unseen could mark a red change ready.

**Not chosen:**

- Ship goes on as with no check: A red change can be marked ready

---

### How does verify end, with the result gate gone?

> At the verdict: a passed verify records itself, writes its last event and names Ship, and at run the session starts Ship. Verify has five stages

**Why:** A hand-off is two sentences and no stage.

**Not chosen:**

- Verify keeps a sixth stage for the hand-off: A stage with nothing to do

---

### What does Ship ask of a change before the final review?

> That verify passed on what the branch holds: the last pass has no open finding, and no commit after it changes a file outside the change folder. Else Ship names the verify command and stops

**Why:** Code that no pass read would reach the owner as verified.

**Not chosen:**

- Nothing: the owner sees the change in the review: A commit after verify ships unread

---

### What does Ship do when ship.py checks says that the branch is not pushed?

> It shows the line of the tool, appends stopped with a note and stops

**Why:** The pull request does not hold the commit that the owner approved, so no answer about its checks counts.

**Not chosen:**

- It asks the owner whether the checks are green, as for a host that it cannot ask: The checks that the owner could see are those of another head than the one that Ship pushed
- It pushes again and asks the tool once more: The push ran with no error, so a second push hides what went wrong

---

### After the archive, GitHub says that the pull request no longer merges with main. What does Ship do?

> Keep the stop: Ship marks nothing ready and tells you, and you decide (written into the spec)

**Why:** recommendation: The case can only come up in the minutes between the last merge test and the archive push, and reading archived changes is a change to the record tool of its own.

**Not chosen:**

- Ship must resolve it by itself after the archive too (the record tool then has to read an archived change; a wider change): The record tool and the merge round would have to read an archived change

---

### Does Ship still wait for the checks of the archive push before it marks the draft ready?

> Yes, as q22 settled: Ship marks the draft ready only when the checks of the archive push are green or absent; a red check and a conflict that the host reports stop for the owner

**Why:** The owner's answer on F41 widened the stop and left the wait for the checks of the archive push as it was.

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| An approval of the final review covers one commit | security | It decides whether the session may push, archive and mark ready on the owner's approval. | agent |
| The ship tool refuses a name that git or gh could read as an option | security | The tool passes a change name, a branch, a commit and a pull request from outside to git and to gh. | agent |
| The record of the result gate names the approved commit | public-contract | gates.json is a file of the change that later sessions and the tool read, and that is archived with the change. | agent |
| The ship tool answers by its exit code | public-contract | The ship skill and the briefs of verify call its commands and act on its exit codes. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Which parts does the change have? | Eight parts: the ship command (a skill text), the ship tool (new, beside the record tool of verify), the record tool (two new checks), the runner (the stages of Ship), the ledger tool (the step ship), the tree check (a fourth step command), the skill texts that change, and the documents and diagrams | agent |
| What does the ship tool rest on? | The standard library, git and the gh program; the tool asks the host only through gh, with no shell | agent |
| Where does the diff of a scoped pass of verify come from? | From the ship tool: a scoped pass reads what is unseen since its first commit, which is the plain diff of its commits when no merge of the default branch lies among them | agent |
| Where does Ship keep the commit of a review that waits for the owner? | In the note of the event that Ship writes to run.yaml when it stops for the review | agent |
| Test seam of the ship tool: where do its tests go? | Its command line, run as a process on temporary repos with a bare repo as the remote, and with a stand-in program named gh first on the path | agent |
| Test seam of the record tool: where do its tests go? | Its command line, on a change folder in a temporary repo, as the tests of the finding records do now | agent |
| Test seam of the runner: where do its tests go? | Its command line, as today, with commands written into a temporary i2c.yaml | agent |
| Test seam of the ledger tool: where do its tests go? | Its command line, on a temporary run folder, as the tests of the ledger do now | agent |
| Test seam of the tree check: where do its tests go? | The tree check run on a copy of the tree, as the tests of the step commands do now | agent |
| Test seam of the skill texts: where do its tests go? | Not proven by a test: the ship command and the changed skills are text that an agent reads, and the suite holds no test of their words; the readers of verify check each rule against its requirement | rule |
| Test seam of the documents and diagrams: where do its tests go? | The tree check, the page check and the tests of the diagrams and of the stage maps, on the real tree | agent |
| Gap: which critical behaviours and answers of the owner does no seam catch? | Not proven by a test: that Ship asks the tool before each push, before the archive and before the mark ready, and follows its answer; the order push, checks, archive, ready; the final review for every change; the roads of a comment back to verify and to the Idea phase; the plan gate for an added requirement; the leads in the overview; the merge round; the text of the pull request. Each is a rule of a skill text. The answers of the tool itself are caught at its seam | agent |

### Which parts does the change have?

> Eight parts: the ship command (a skill text), the ship tool (new, beside the record tool of verify), the record tool (two new checks), the runner (the stages of Ship), the ledger tool (the step ship), the tree check (a fourth step command), the skill texts that change, and the documents and diagrams

**Why:** Four answers of Ship rest on plumbing of git and on the answers of gh, which a tool holds in one place and a test can prove.

**Not chosen:**

- No tool: the ship skill gives the commands of git and gh as text: Each session works out the merge tree and the state of the checks by hand

---

### What does the ship tool rest on?

> The standard library, git and the gh program; the tool asks the host only through gh, with no shell

**Why:** It is what the kit has, and it adds no library.

**Not chosen:**

- The REST API of the host through a library: A new library and a token to handle

---

### Where does the diff of a scoped pass of verify come from?

> From the ship tool: a scoped pass reads what is unseen since its first commit, which is the plain diff of its commits when no merge of the default branch lies among them

**Why:** One rule for every scoped pass is simpler for a reader than a rule with a case.

**Not chosen:**

- From the plain diff, with a second rule in the brief for a pass after a merge: A reader must tell the two cases apart

---

### Where does Ship keep the commit of a review that waits for the owner?

> In the note of the event that Ship writes to run.yaml when it stops for the review

**Why:** The event is written at that moment already, and a session that resumes reads run.yaml first.

**Not chosen:**

- In a new file of the run folder: One more file with one line

---

### Test seam of the ship tool: where do its tests go?

> Its command line, run as a process on temporary repos with a bare repo as the remote, and with a stand-in program named gh first on the path

**Why:** Catches: each of the four answers with its exit code (whether verify passed on the head; what is unseen, in the five cases of the evidence; a clean, a behind and a conflicting merge; green, red, no, running and conflicting checks), and each refusal. Misses: what the real host answers, and when it lists a check after a push; the stand-in answers in the form of a recorded answer of gh.

---

### Test seam of the record tool: where do its tests go?

> Its command line, on a change folder in a temporary repo, as the tests of the finding records do now

**Why:** Catches: that a record of the two new checks is taken with no place and shown in the report, and that every other check still needs a place. Misses: when Ship writes such a record, which the skill text says.

---

### Test seam of the runner: where do its tests go?

> Its command line, as today, with commands written into a temporary i2c.yaml

**Why:** Catches: that each stage of Ship is taken and logged, and that the old sixth stage of verify is refused. Misses: which stage a skill names.

---

### Test seam of the ledger tool: where do its tests go?

> Its command line, on a temporary run folder, as the tests of the ledger do now

**Why:** Catches: that an event and an entry of the step ship are written, and that an unknown step is still refused. Misses: when a skill writes the event.

---

### Test seam of the tree check: where do its tests go?

> The tree check run on a copy of the tree, as the tests of the step commands do now

**Why:** Catches: that the tree needs the folder of the ship command with its SKILL.md alone, and fails without it. Misses: what the skill says.

---

### Test seam of the skill texts: where do its tests go?

> Not proven by a test: the ship command and the changed skills are text that an agent reads, and the suite holds no test of their words; the readers of verify check each rule against its requirement

**Why:** Catches: nothing. Misses: the order of the stages, the roads back, the gate and its record, the merge round, the text of the pull request.

---

### Test seam of the documents and diagrams: where do its tests go?

> The tree check, the page check and the tests of the diagrams and of the stage maps, on the real tree

**Why:** Catches: a link to a heading that is gone, a stage map that is missing, a colour outside the tokens, a page over its word limit. Misses: a stale sentence, which the docs reader of verify judges.

---

### Gap: which critical behaviours and answers of the owner does no seam catch?

> Not proven by a test: that Ship asks the tool before each push, before the archive and before the mark ready, and follows its answer; the order push, checks, archive, ready; the final review for every change; the roads of a comment back to verify and to the Idea phase; the plan gate for an added requirement; the leads in the overview; the merge round; the text of the pull request. Each is a rule of a skill text. The answers of the tool itself are caught at its seam

**Why:** The suite holds no test of the words of a skill, and a test that greps a sentence proves no behaviour. The readers of verify check each rule against its requirement, and the owner reads the texts at the gate.

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| Which commands does the ship tool have? | Four, one for each question of Ship: verified (did verify pass on what the branch holds), unseen (what has the owner or a reader not seen since a commit), merge (does the branch merge with the default branch) and checks (what do the checks of the host say) | agent |
| How does the ship tool give an answer, a refusal and a failure? | By its exit code: 0 for yes (verified, nothing unseen, a clean merge, green or no checks), 1 for no (not verified, something unseen, a conflict, a red check), 2 for a refusal or a failure of git or gh, with one line on stderr that starts with ship:, and 3 for checks that still run | agent |
| What does the command unseen print? | The name of each file that holds something unseen, one on a line; with the option --patch, the patch itself in the form of git diff | agent |
| Which commit of the default branch does unseen merge the seen commit with? | The merge base of the head with the default branch, taken with the local branch and with its remote-tracking branch, whichever of the two merge bases is newer | agent |
| How does the ship tool read the checks of the host? | It asks gh pr view for the head of the pull request, its merge state and the count of its checks, and gh pr checks with JSON for the bucket of each check. It asks every 15 seconds, leaves at the first failed check, counts a cancelled check as still running, and says none when the host lists no check for 120 seconds | agent |
| Which libraries does the change add? | None: the ship tool uses the standard library and PyYAML, which the kit has, and calls git and gh as programs | agent |
| What does the record of the result gate hold after the change? | One more field, commit: the head that the last approved review showed. The source gains the value always, for a review that ran with no criterion. A record with the outcome off or skipped holds no commit, and a record from before the change with no commit still counts as an outcome | agent |
| Where do the new files live, and what are the new names? | The command in skills/ship/SKILL.md, alone in its folder; the tool in skills/slice-build/ship.py, beside the record tool that it reads; its tests in maintainer/test_ship_tool.py. The stages are Final review, Push and checks, Archive, and Ready and merge. The round for a conflict is the route merge of the fix round | agent |
| Which skill holds which rule of Ship? | The ship skill holds the four stages, their order and what sends a change back. The rules of the gate and its record stay in the owner-gate skill, the push, the text of the pull request and the merge stay in the pull request skill, and the rounds stay in the fix round of the slice-build skill. The ship skill points to each | agent |
| What does ship.py checks answer when the wait is over before the settle time and the host has listed no check? | It says checks: running and exits 3 when the wait is over; checks: none comes only after the whole settle time | agent |
| From when does the settle time of ship.py checks count while the host still shows another head for the pull request? | From the first ask at which the host shows the head of the local branch | agent |
| A hint for later that comes from a red check on GitHub or from a merge conflict: must it name a file and a line? | Only a finding of these two kinds goes without a file and line; a hint still needs one (the tool stays as it is, one sentence of the spec changes) | owner |

### Which commands does the ship tool have?

> Four, one for each question of Ship: verified (did verify pass on what the branch holds), unseen (what has the owner or a reader not seen since a commit), merge (does the branch merge with the default branch) and checks (what do the checks of the host say)

**Why:** A skill asks one question at a time and acts on one exit code; a state of many lines would be read and judged by the session.

**Not chosen:**

- One command that prints the whole state of a change for Ship: The session judges a report of many lines, and no exit code says what to do

---

### How does the ship tool give an answer, a refusal and a failure?

> By its exit code: 0 for yes (verified, nothing unseen, a clean merge, green or no checks), 1 for no (not verified, something unseen, a conflict, a red check), 2 for a refusal or a failure of git or gh, with one line on stderr that starts with ship:, and 3 for checks that still run

**Why:** The tools of the kit answer by exit code, and a skill can say what follows each code.

**Not chosen:**

- Always 0, with the answer as a word on the last line: A session that reads a word can misread it

---

### What does the command unseen print?

> The name of each file that holds something unseen, one on a line; with the option --patch, the patch itself in the form of git diff

**Why:** The session asks only whether something is unseen, and a patch of a whole change would fill its context; the writer of a guide and a reader of verify ask for the patch.

**Not chosen:**

- Always the patch: The session reads a patch that it does not need

---

### Which commit of the default branch does unseen merge the seen commit with?

> The merge base of the head with the default branch, taken with the local branch and with its remote-tracking branch, whichever of the two merge bases is newer

**Why:** With an old local branch, the commits that the round merged from the remote would count as unseen.

**Not chosen:**

- The merge base with the local branch only: A stale local branch shows the commits of other changes as unseen

---

### How does the ship tool read the checks of the host?

> It asks gh pr view for the head of the pull request, its merge state and the count of its checks, and gh pr checks with JSON for the bucket of each check. It asks every 15 seconds, leaves at the first failed check, counts a cancelled check as still running, and says none when the host lists no check for 120 seconds

**Why:** Only the count tells no check from a red one, and --watch has no time limit.

**Not chosen:**

- It runs gh pr checks with --watch and reads its exit code: No check reads as a red check, and a hanging check holds the session with no end

---

### Which libraries does the change add?

> None: the ship tool uses the standard library and PyYAML, which the kit has, and calls git and gh as programs

**Why:** The language and the kit give what the tool needs.

---

### What does the record of the result gate hold after the change?

> One more field, commit: the head that the last approved review showed. The source gains the value always, for a review that ran with no criterion. A record with the outcome off or skipped holds no commit, and a record from before the change with no commit still counts as an outcome

**Why:** The tool needs the last approved commit only, and the history of the file holds the earlier ones.

**Not chosen:**

- A list of every approved commit: A list that no reader uses

---

### Where do the new files live, and what are the new names?

> The command in skills/ship/SKILL.md, alone in its folder; the tool in skills/slice-build/ship.py, beside the record tool that it reads; its tests in maintainer/test_ship_tool.py. The stages are Final review, Push and checks, Archive, and Ready and merge. The round for a conflict is the route merge of the fix round

**Why:** The tree check lets the folder of a step command hold its SKILL.md and no program, and the tool reads findings.yaml through the record tool beside it.

**Not chosen:**

- The tool in the folder of the ship command: The tree check fails on a program in the folder of a step command

---

### Which skill holds which rule of Ship?

> The ship skill holds the four stages, their order and what sends a change back. The rules of the gate and its record stay in the owner-gate skill, the push, the text of the pull request and the merge stay in the pull request skill, and the rounds stay in the fix round of the slice-build skill. The ship skill points to each

**Why:** A rule that stands in one home is changed in one place; the plan gate and the draft use the same skills.

**Not chosen:**

- The ship skill holds every rule of Ship, moved out of the other skills: The rules of the plan gate and of the draft would be split from the rules of the result gate and of the push

---

### What does ship.py checks answer when the wait is over before the settle time and the host has listed no check?

> It says checks: running and exits 3 when the wait is over; checks: none comes only after the whole settle time

**Why:** The wait stays a hard bound and no sentence of the spec turns false: running means no last answer within the wait, and Ship asks again on exit 3.

**Not chosen:**

- It keeps asking until the settle time is over, also past the wait, and then says checks: none: The tool would run longer than --wait, against the sentence that it asks for at most --wait seconds
- It refuses a --wait under --settle with exit 2: A --wait under --settle works when the host lists checks, so a refusal forbids a call that can answer

---

### From when does the settle time of ship.py checks count while the host still shows another head for the pull request?

> From the first ask at which the host shows the head of the local branch

**Why:** The settle time exists so that the host has time to list the checks of the pushed head.

**Not chosen:**

- From the start of the call: A host that shows the old head for longer than the settle time gives checks: none at the first ask that shows the pushed head, before it had time to list a check of it, and Ship would archive with no check waited for

---

### A hint for later that comes from a red check on GitHub or from a merge conflict: must it name a file and a line?

> Only a finding of these two kinds goes without a file and line; a hint still needs one (the tool stays as it is, one sentence of the spec changes)

**Why:** recommendation: Ship never writes such a hint, so nothing is lost, and the debt log keeps its rule.

**Not chosen:**

- Such a hint is taken and gets no entry in the debt log (it is lost when the change is archived): It breaks the rule that every hint gets a debt entry, and the hint is lost after the archive
- The debt log takes an entry with no file and line (a wider change to the debt log): The sorted list, the issues and the duplicate check of the debt log all rest on the place

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the change cut into slices? | Six slices. S1, the tracer bullet: the ship command takes in a verified change (the command folder, the tree check, the step ship of the ledger, and the command verified of the tool). S2: the final review at Ship and its record (the command unseen, the stages of the runner, the gate in the owner-gate skill, verify in five stages, the autonomy). S3: the roads back from the final review (a finding for verify, a refine for a requirement, a card for later, a review of the new commits after feedback), text only. S4: push and the checks of the host (the command checks, the check host_check, the text of the pull request). S5: a conflict with the default branch (the command merge, the check merge, the merge round, the diff of a scoped pass). S6: archive, ready and merge, text only | agent |
| What do the four lists of the Docs section hold? | New: the phase Ship with its command and four stages in docs/reference/ship.md, its stage map, the ship tool, the two checks of Ship and the field commit of the gate record. Changed: verify in five stages and its stage map, the result gate at Ship, the order push, checks, archive, ready, four step commands in place of three, the word number as an indicator, the end of a run. Retired: Result gate and hand-off, the old stage names of Ship, and the words that no step command starts Ship. Removed: the section of stage 6 in the reference of verify, and the three old stage sections of the reference of Ship | agent |

### How is the change cut into slices?

> Six slices. S1, the tracer bullet: the ship command takes in a verified change (the command folder, the tree check, the step ship of the ledger, and the command verified of the tool). S2: the final review at Ship and its record (the command unseen, the stages of the runner, the gate in the owner-gate skill, verify in five stages, the autonomy). S3: the roads back from the final review (a finding for verify, a refine for a requirement, a card for later, a review of the new commits after feedback), text only. S4: push and the checks of the host (the command checks, the check host_check, the text of the pull request). S5: a conflict with the default branch (the command merge, the check merge, the merge round, the diff of a scoped pass). S6: archive, ready and merge, text only

**Why:** Each slice makes scenarios of one capability true and leaves the suite green, and a cut by part would leave the command with no behaviour until the last slice.

**Not chosen:**

- By part: every change of the tools first, then every skill text: No slice before the last delivers a behaviour of Ship

---

### What do the four lists of the Docs section hold?

> New: the phase Ship with its command and four stages in docs/reference/ship.md, its stage map, the ship tool, the two checks of Ship and the field commit of the gate record. Changed: verify in five stages and its stage map, the result gate at Ship, the order push, checks, archive, ready, four step commands in place of three, the word number as an indicator, the end of a run. Retired: Result gate and hand-off, the old stage names of Ship, and the words that no step command starts Ship. Removed: the section of stage 6 in the reference of verify, and the three old stage sections of the reference of Ship

**Why:** The form of the section asks for what a reader must learn and for the words to search for, and the evidence holds the files.

**Not chosen:**

- A list of files to edit: A list of files goes stale with the first edit

# Decisions

Decisions of this repo that a future maintainer needs, each with its reason. The newest decision stands last. A decision that changes an earlier one is a new entry, and the earlier entry names it.

## The Plannotator Inbox is the one way to the owner, and the old review page is not used

Status: Accepted
Date: 2026-12-07

In the context of how the flow reaches the owner (its questions, its two owner gates and its reports), facing skills that held several forms for one gate and review pages that the owner could not reach from another device, we decided for the Plannotator Inbox as the one way to the owner when Plannotator is on, and neglected to keep Plannotator's older review page as a fallback, to achieve simpler skills and one place where the owner answers, accepting that a user who has Plannotator without its Inbox gets each question and each gate in the chat.

### Context and Problem Statement

The flow stops for the owner at questions and at two owner gates: the plan gate and the result gate. Plannotator offers two ways to show work to a person. The older one opens one review page per call on a local port, and the agent waits for one answer. The newer one, the Inbox, is one window with a thread per piece of work: question cards, files that the person comments on, and a guided review of a code change with a verdict.

Until this decision the owner-gate skill named the older review page for both gates, and no skill named the Inbox. In the sessions of 5 and 6 December 2026, agents opened the old review page 13 times at a gate while the Inbox was on. None of these reviews returned a comment, 5 were closed unused, and one approval never reached its session. The owner often answers from another device, where a page on a local port does not open.

The decision binds every step command of the flow, the owner-gate skill, the grilling skill and the project config.

### Decision Drivers

* The skills stay simple: one form for a gate, not two.
* The owner can answer from any device, in one place.
* A rule of the flow reaches the sessions through the skills, not through notes beside them.

### Considered Options

* Use the Inbox when it is on, and keep the old review page as the fallback when it is off.
* Use the Inbox only, and remove the old review page from every skill.

### Decision Outcome

Chosen option: "Use the Inbox only, and remove the old review page from every skill", because one form is simpler to write, to test and to follow, and because the old page failed the owner in practice. The owner's words: "I want to force only Plannotator from now on, to make things less complex."

### Consequences

* Good, because each gate and each question has one form, and the owner finds all of them in one window.
* Good, because the setting becomes a plain switch: Plannotator is on or off for the whole flow.
* Bad, because a user who has Plannotator without its Inbox loses the review page: the question and the gate go to the chat.
* Bad, because the flow now rests on the Inbox, a tool whose behaviour this project does not control and whose guide changed twice within two days.
* Bad, because the switch replaces an older key, so every repo that uses the plugin runs setup once more.

### Confirmation

Unit tests read the skill text and fail when a skill names an action of the old review page. The check script of the project config refuses the old key and names the new switch. At verify, one live trial applies a plan gate against a scratch Inbox and finds no call of the old review page.

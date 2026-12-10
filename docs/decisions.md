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

## A config file says by its block that its folder is a repo or a workspace

Status: Accepted
Date: 2026-12-10

In the context of the config file `i2c.yaml`, which a repo holds and which the folder above its checkouts may hold, facing a `parts` block of ten unrelated switches and a workspace that one switch told apart from a repo, we decided for a file that holds the block `global` and exactly one of the blocks `repo` and `workspace`, where a key that names a place is its own switch, and neglected to keep the six flat blocks or to keep each switch under a new name, to achieve a file whose kind and whose parts a reader sees from its keys, accepting that every repo that is set up is migrated once and that a repo can no longer keep a value beside a switch that is off.

### Context and Problem Statement

Until this decision `i2c.yaml` held six top-level blocks. The block `parts` held ten switches with no shared subject, from the OpenSpec store to Plannotator. The switch `parts.many_repos` said that the folder was a workspace, and the file in the folder above the checkouts held a `workspace` block with one key. Two switches said a second time what a value said already: with the switch of the check scripts on and no command named, the build checked by hand, as it did with the switch off.

The owner wanted a workspace that holds only what belongs to a workspace, and a repo that holds what belongs to one repo. How does a file say which of the two its folder is, and where does each key stand?

The decision binds every `i2c.yaml`, the check script, the ledger tool, the compaction hook, and each skill that reads a key: about 680 mentions of a key in 57 files of the kit.

### Decision Drivers

* A reader sees from the keys alone what kind of folder a file configures, and which parts are on.
* A setting that means the same in a workspace and in a repo is said once, and the workspace wins.
* A repo that is set up breaks once, and not once for each later change to the form.

### Considered Options

* Keep the six blocks and the switch `parts.many_repos`, and add the keys of a workspace to the `workspace` block.
* Move each key under `global`, `repo` or `workspace`, and keep each switch of `parts` as a switch under its subject.
* Move each key under `global`, `repo` or `workspace`, and let a key that names a file, a folder, a command or a store be its own switch.

### Decision Outcome

Chosen option: "Move each key under `global`, `repo` or `workspace`, and let a key that names a file, a folder, a command or a store be its own switch", because only this option makes the kind of the file and the parts of the project readable from the keys, and leaves the file of a repo final. The owner's words: "Then it should be natural for the repo config to be in the repo key. And another for global", and "Parts is a weird name for it".

### Consequences

* Good, because a file that holds both `repo` and `workspace`, or neither, is refused, so no folder is a repo and a workspace by accident.
* Good, because the keys `glossary`, `adr_folder`, `openspec_store` and `tracker` leave room for the same keys in a workspace file, which the workspace change that follows adds.
* Good, because five switches go, and no switch says a second time what a value says.
* Bad, because every repo that is set up is migrated once, and each step command stops there until setup has run.
* Bad, because a repo can no longer keep a command or a rule in the file and turn its part off: the owner removes the key or turns it into a comment.
* Bad, because a repo that names a glossary gets the offers to write a term, with no switch to turn them off.

### Confirmation

The check script fails on a file that holds both `repo` and `workspace`, on a file that holds neither, and on a `parts` block. The tree check of the kit fails when a file of the kit names a key of the old form, apart from the migration program, its guide and its tests.

## The setup of a repo has a version: a whole number of its own

Status: Accepted
Date: 2026-12-10

In the context of repos that are set up and then meet a newer plugin, facing new choices that a second run of setup could not see and copied files that went stale, we decided for a whole number of its own on the first line of `i2c.yaml`, raised by each change to what setup writes, and neglected the release number of the plugin and a Kubernetes-style name such as `v1alpha1`, to achieve a second run of setup that knows what is left to do and that changes nothing in a current repo, accepting one more number beside the release number, a file that does not say that its form may still change, and a duty on each later change that touches what setup writes.

### Context and Problem Statement

Setup wrote `i2c.yaml` and copied an example OpenSpec config and the verify rules into a repo. Nothing said which setup a repo held. An absent key kept its default, so a second run of setup could not tell a choice that the owner never saw from a choice left at its default. Release 0.7.0 changed two lines of the example OpenSpec config, and two repos that were set up before it still held the old lines.

The owner wanted to run setup again at any time, for example after a plugin update, and get a repo that is configured correctly. Which number says what a repo holds?

The decision binds every `i2c.yaml`, the check script, the migration program and its guide, setup, and the start of each step command.

### Decision Drivers

* A second run of setup brings a repo to what the installed plugin expects, and changes nothing in a repo that is there already.
* The change that needs a new version can name that version, in the program, the guide and the tests, while it is written.
* The number says only what is true of the repo.

### Considered Options

* A whole number of its own, raised by each change to what setup writes.
* The release number of the plugin at the last run of setup.
* A Kubernetes-style name in place of the number, such as `v1alpha1`.
* A Kubernetes-style name for the form of the file, and a whole number for what setup wrote.

### Decision Outcome

Chosen option: "A whole number of its own, raised by each change to what setup writes", because the release tool sets the release number only when a release is cut, so no change can name it, and because a Kubernetes-style name is the version of a schema: there a new optional field keeps the name, while this number also moves for one changed line in a copied file. The number starts at 1, and a file with no number is the form from before.

### Consequences

* Good, because setup reads the number, runs the steps that are left, and asks only what those steps need.
* Good, because a file that is behind and still works gives one line of news, and a file that no longer works stops the step command and names setup.
* Bad, because each later change that touches a key or a file that setup writes owes a step of the migration program, a section of the migration guide and a new number.
* Bad, because the file itself does not say that its form may still change: the reference says it.
* Bad, because the number says nothing about which release of the plugin set the repo up.

### Confirmation

The tree check of the kit fails when the number of the check script, the last step of the migration program, the last section of the migration guide and the example file differ. A test compares the keys that the check script accepts, and each example file that setup copies, with a stored record for the current version, and fails when one changed while the number stayed.

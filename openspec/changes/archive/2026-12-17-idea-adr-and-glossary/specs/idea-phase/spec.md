## ADDED Requirements

### Requirement: The ADR card closes Architecture design
At the end of Architecture design, after the seams are settled and before Program design, the session SHALL put one multi-choice card to the owner, the ADR card. It SHALL list as a box each answer that the owner gave at that level in this run and that no later answer replaced, the answer on a test seam included. A level with no answer of the owner SHALL send no ADR card.

#### Scenario: Two answers at Architecture design
- **WHEN** the owner gave two answers at Architecture design, one of them on a test seam
- **THEN** the session sends one ADR card with two boxes after the seams are settled, and asks no point of Program design before it

#### Scenario: No answer of the owner at Architecture design
- **WHEN** the session settled every decision of Architecture design by itself
- **THEN** the session sends no ADR card

### Requirement: The tests of a decision record give the recommendation of the ADR card
The ADR card SHALL recommend the boxes that pass the tests of a decision record in the domain-modeling skill, and only those. The session SHALL leave no answer of the owner off the card because it fails a test, and the detail of each box SHALL say which test it passes or fails.

#### Scenario: One of two answers passes the tests
- **WHEN** the owner gave two answers at Architecture design, and one of them passes the tests of a decision record
- **THEN** the `Recommended:` line of the ADR card names the box of that answer, and not the other box

#### Scenario: An answer that fails the tests stands on the card
- **WHEN** the one answer of the owner at Architecture design fails the test of a named quality attribute
- **THEN** the ADR card holds a box for it, the detail of the box names the failed test, and the card recommends `None of these`

### Requirement: A decision of several repos gets no box
A decision that binds more than one repo SHALL get no box on the ADR card, and the message of the card SHALL name it as an open next step.

#### Scenario: A decision of several repos
- **WHEN** an answer of the owner at Architecture design binds this repo and another repo
- **THEN** the ADR card holds no box for it, and the message of the card names it as an open next step

### Requirement: The glossary card closes a level that brought a new term
At the end of each of the four levels of the design, the session SHALL put one multi-choice card to the owner, the glossary card, when the level brought a new term. Each box SHALL hold the term as its label and its definition as its detail, with the words to avoid. The card SHALL recommend the terms that fit the rules of the glossary format. A level that brought no new term SHALL send no glossary card.

#### Scenario: A level with two new terms
- **WHEN** Product design settled two terms that the glossary does not hold
- **THEN** the session sends one glossary card with two boxes at the end of Product design, each with the term and its definition

#### Scenario: A level with no new term
- **WHEN** Program design brought no new term
- **THEN** the session sends no glossary card at the end of Program design

### Requirement: A new term is listed once
A new term SHALL be a term of the project that the level settled or coined, that the glossary of the repo does not hold, and that no earlier card of the run listed.

#### Scenario: A term that the owner declined
- **WHEN** the owner left the box of a term unticked on the glossary card of Product design
- **THEN** no later glossary card of the run lists that term

#### Scenario: A term that the glossary holds
- **WHEN** a level uses a term that the glossary of the repo defines
- **THEN** the glossary card of that level holds no box for it

### Requirement: A question on what a word means stays a single question
A question on what a word means, such as a clash with the glossary or a word with two meanings, SHALL stay a single question that the session asks when it comes up.

#### Scenario: A word with two meanings
- **WHEN** the owner uses a word that the glossary defines in another way
- **THEN** the session asks which meaning holds as a single question at once, and waits for no card

### Requirement: A card is an open decision of its level
The session SHALL write each card to the ledger with `ask --multi` before it shows the card, with the scope of its level. A card SHALL count as an open decision of its level: the session SHALL NOT start the next level, and SHALL NOT start the write stage, while a card is open. The session SHALL send no card that would hold no box.

#### Scenario: A card is written to the ledger first
- **WHEN** the session sends the glossary card of Architecture design
- **THEN** the ledger holds an open entry of the kind `multi` with the scope `architecture`, written before the send

#### Scenario: The next level waits for a card
- **WHEN** the ADR card is sent and the owner has not answered it
- **THEN** the session asks no point of Program design

### Requirement: A ticked box waits as a capture
For each box that the owner ticked, the session SHALL write one capture in the run folder, in the form that the domain-modeling skill gives: the entry of a term for the glossary, or a decision record in the template of the repo. A box that the owner left unticked SHALL leave no capture.

#### Scenario: A ticked decision
- **WHEN** the owner ticked one box of the ADR card
- **THEN** the run folder holds one capture with the decision record of that box, in the template of the repo, and the checkout is not changed

#### Scenario: A box left unticked
- **WHEN** the owner ticked one of two boxes of a card
- **THEN** the run folder holds one capture, and none for the box that was left unticked

### Requirement: A note of the owner changes the capture
A note of the owner on a card that changes a word or a definition SHALL change the capture, and the session SHALL use the changed word from then on.

#### Scenario: A ticked term with a changed word
- **WHEN** the owner ticked a term and wrote another word for it in the note
- **THEN** the capture holds the term under the word of the owner, and the later questions of the run use that word

### Requirement: The grill of the Idea phase offers a write only on a card
In the grill of the Idea phase, the session SHALL offer the write of a term or of a decision record only on a card, and never as a single question.

#### Scenario: No single offer in the grill
- **WHEN** the owner answers an architecture question of the grill with a decision that passes the tests of a decision record
- **THEN** the session asks no capture question after the answer, and the decision stands on the ADR card at the end of the level

### Requirement: The cards follow the places
The session SHALL send the glossary card only in a repo that names `repo.glossary`. It SHALL send the ADR card only in a repo that names `repo.adr_folder` or the rule `repo.rules.decision_records.decision_home`. In a repo that names a decision home and no ADR folder, a ticked decision SHALL be captured for the decision home, in the form of that place.

#### Scenario: A repo with no glossary
- **WHEN** a level brings a new term in a repo whose `i2c.yaml` holds no `repo.glossary`
- **THEN** the session sends no glossary card

#### Scenario: A decision home takes a ticked decision
- **WHEN** the owner ticks a box of the ADR card in a repo that names a decision home and no `repo.adr_folder`
- **THEN** the capture of that decision names the decision home as its target

#### Scenario: A repo with no place for a decision
- **WHEN** the owner answers at Architecture design in a repo that names neither `repo.adr_folder` nor a decision home
- **THEN** the session sends no ADR card

### Requirement: A replaced decision goes on a new ADR card
When a later answer replaces an answer of the owner that an ADR card listed, the session SHALL delete the capture of the replaced decision, when it holds one, and SHALL send a new ADR card that lists only the replacing answer.

#### Scenario: A ticked decision is replaced
- **WHEN** Program design replaces an answer of Architecture design whose box the owner had ticked
- **THEN** the run folder holds no capture of the replaced decision, and the owner gets an ADR card with one box, for the replacing answer

### Requirement: A refine lists only what it settles again
On a refine, a card SHALL list only the answers and the terms of the levels that the refine settles again, and SHALL list nothing that a card of the run listed before.

#### Scenario: A refine at Program design
- **WHEN** a refine goes on at Program design and brings one new term
- **THEN** the session sends one glossary card with that term, and sends no ADR card

### Requirement: With Plannotator off a card is one chat question
With `global.plannotator` off, the session SHALL put a card to the owner as one question in the chat, in the chat form that the ledger tool prints: each box with a letter, and an answer of letters or of none.

#### Scenario: A card in the chat
- **WHEN** a level ends with two new terms in a repo with Plannotator off
- **THEN** the chat holds one question that lists both terms with the letters A and B, and the owner answers with letters or with none

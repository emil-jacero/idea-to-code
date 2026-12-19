# Spec Delta

## ADDED Requirements

### Requirement: The cards print gives an explained question as a section
`context-print cards` SHALL print a question that holds at least one yes among its four tests as a section: a heading with the first line of the question, then one part for each yes in the order `new`, `shape`, `weight`, `fork`, then the block of the question. The parts SHALL be, in that order: what the question is about, the fenced block of `shows`, what a wrong pick costs, and one line for each choice on what it leads to.

#### Scenario: The cards print gives the section of an explained question
- **WHEN** the run holds one open question with `new` and `fork` as `yes`, an `about` text and a `leads` text on each of its two choices
- **THEN** the output holds a heading with the first line of the question, a paragraph that opens with the bold words `What this is about.`, a list under the bold line `What each choice leads to.` with two lines, and then the `:::question` block, in that order
- **AND** the output holds no paragraph on what a wrong pick costs and no other fenced block

#### Scenario: Quick questions stand together under one heading
- **WHEN** the run holds three open questions, the second with a yes and the two others with four answers of `no`
- **THEN** the output holds the section of the second question first, then the heading `Quick questions`, then the blocks of the first and the third question in the order of the log

#### Scenario: A round of quick questions alone has no heading
- **WHEN** every open question of the run holds four answers of `no`, or no answer of a test
- **THEN** the output holds the blocks of the questions as it did before, with no heading `Quick questions` and no section

#### Scenario: The chat form of an explained question
- **WHEN** `context-print cards --chat` runs on a run with one open question with `shape` as `yes`
- **THEN** the output holds the heading with the first line of the question, the fenced block, and then the question in the lettered chat form

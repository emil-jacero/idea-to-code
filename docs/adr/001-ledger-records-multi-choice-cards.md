# ADR-001: The ledger records a multi-choice card as an entry of its own

Status: Accepted
Date: 2026-12-17

In the context of the question ledger of a run, facing cards with several picks that the ledger tool could not record, we decided for a multi-choice entry in the ledger and neglected to leave those cards out of the ledger, to achieve a complete record of what the owner was asked, picked and left unticked, accepting a larger ledger tool and a new kind of entry in the ledger file.

## Context and Problem Statement

A run writes every question to the owner into its ledger before the question is asked, and the ledger tool reads the answer back from the Plannotator Inbox. The tool, the ledger file, the record of decisions that is printed from it and the sessions that resume a run all rest on that one record. The tool knew one kind of question: a card with one pick. The Idea phase now asks two cards that take several picks, the ADR card and the glossary card. How does a run record a card with several picks?

## Decision Drivers

* Traceability: a later session, and a reader of the record of decisions, can tell what the owner was asked and what the owner declined, so that a resumed run offers no declined term or decision a second time.
* One way to the record: every question to the owner goes through the ledger tool, with no second form beside it.
* The size of the ledger tool and of its file format.

## Considered Options

* The ledger tool learns a multi-choice entry
* The cards get no ledger entry, and the files written from the picks are the only record

## Decision Outcome

Chosen option: "The ledger tool learns a multi-choice entry", because a box that the owner left unticked is a decision too, and only the ledger carries it to a later session. With no entry, the picked terms and records would be on file and the declined ones nowhere.

### Consequences

* Good, because the record of decisions shows each card with its picks and its unticked boxes, so verify's review of a decision record can see that the owner picked it.
* Good, because a session that resumes a run reads the declined boxes and does not offer them again.
* Bad, because the ledger file gains a third kind of entry, beside `question` and `choice`, which every command that reads an entry must know: the print of a card, the answer, the read from the Inbox, the check and the record of decisions.
* Bad, because the tool now rests on the form in which the Inbox returns several picks, which the project does not control.

### Confirmation

The tests of the ledger tool call its command line with a multi-choice card and read the entry, the printed block and the record of decisions. A review checks that no skill sends a card with several picks outside the ledger tool, apart from the tidy question of the debt skill, which belongs to no run.

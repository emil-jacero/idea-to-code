## 1. S1: A settled reaction becomes a record

- [ ] 1.1 Write the type file `skills/context/context_core/types/interaction.yaml`: name, version, fields, required fields, allowed values, `about` and states.
- [ ] 1.2 Add the fixture copies of Plannotator's JSONL under `maintainer/fixtures/context/inbox/` (field names only, made-up text): `project.json`, one thread, one settled reaction, one reaction of an unlinked thread.
- [ ] 1.3 Add tests in `maintainer/test_context_inbox.py` for the scenarios "The project is found by its root", "A line of a thread that no event links is ignored", "A settled reaction is recorded", "The cursor file records the read", "A second read writes nothing", "A read leaves the Plannotator files as they were", "An interaction with a kind and an of is accepted", "An interaction without an of is refused", "An interaction of an unknown kind is refused", "Each line of a linked thread is copied raw" and "A line of an unlinked thread is not copied".
- [ ] 1.4 Write `skills/context/context-inbox.py` with `read`: find the project by its root, read the three files, keep the linked threads, compare snapshots, append each raw line of a linked thread to `inbox/<thread id>.jsonl`, write the `interaction` record, print the output lines, and write `inbox-cursor.json`.

## 2. S2: The reader stops on an unknown format

- [ ] 2.1 Add fixtures: a line of `v` 2, a line of an unknown kind, a question without `prompt`, and a line with an extra field.
- [ ] 2.2 Add tests for the scenarios "A line of version 2 stops the read", "An unknown kind in a file it reads stops the read", "A known record without a field the reader relies on stops the read", "A field the reader does not know is ignored" and "A line that stops the read is still copied".
- [ ] 2.3 Add the format check to the reader: it runs before any record is written, exits 1 with the `seq`, kind and field, and keeps the cursor.

## 3. S3: A card is matched to an open question

- [ ] 3.1 Add fixtures: a card whose first line differs from an `ask` in case, emphasis, spacing and closing punctuation.
- [ ] 3.2 Add tests for the scenarios "A card matches the question with the same first line", "Case, emphasis marks, spacing and closing punctuation are set aside" and "A card seen again gets no second status".
- [ ] 3.3 Add the normalization and the match to the reader, and the `status` `sent` with `<message id>/<key>` in `ref`.

## 4. S4: A sent answer becomes an answer record

- [ ] 4.1 Add fixtures: a question with three snapshots, a pick in the owner's own words, a saved pick, a skipped question and a pick of another label with no note.
- [ ] 4.2 Add tests for the scenarios "A sent pick becomes an owner answer", "A sent answer in the owner's own words becomes an other answer", "A pick that is saved and not sent is not recorded", "A skipped question stays open", "A pick of another label with no note is written" and "Each change of a record is written once".
- [ ] 4.3 Add the answer mapping to the reader, with the note as `why` and `quote` and the `source.ref` of the message, key and `seq`.

## 5. S5: An unmatched answered card is a fault

- [ ] 5.1 Add a fixture with an answered card that matches no question of the run, after a reaction and a matched answer.
- [ ] 5.2 Add tests for the scenarios "An unmatched answered card writes a fault and exits 1", "Records before the unmatched card stay" and "A fault is recorded once".
- [ ] 5.3 Add the fault to the reader: the `status` fault with part `inbox`, the card on standard error, exit 1, and the cursor moved past the line of the card.

## 6. S6: Comments, annotations and verdicts become interaction records

- [ ] 6.1 Add fixtures: annotation lines for a message target, an attachment target and a guide target; a removed one and an unsent one; a review verdict; an attachment verdict; an undone reaction.
- [ ] 6.2 Add tests for the scenarios "A sent comment on message text becomes a comment", "A sent comment on a file of an attachment becomes an annotation", "A comment on a file of a guided review becomes an annotation", "A review verdict on a reply becomes a verdict", "A verdict on an attachment becomes a verdict", "A removed or unsent comment is not recorded" and "A reaction that was undone is not recorded".
- [ ] 6.3 Add the comment, annotation and verdict mappings to the reader.

## 7. S7: An attachment becomes an artifact record

- [ ] 7.1 Write the type file `skills/context/context_core/types/artifact.yaml`, with `candidates` as a list, `repo`, the states of `state` and an `about` that names an earlier `artifact`.
- [ ] 7.2 Add fixtures: a message by an agent and a reply of the owner, each with an attachment; one path under the home folder.
- [ ] 7.3 Add tests for the scenarios "An attachment of an agent is recorded", "An attachment of the owner is recorded", "An artifact record holds no content and no home path", "An artifact with its required fields is accepted", "An artifact of an unknown kind is refused" and "A later artifact record stamps an earlier one".
- [ ] 7.4 Add the attachment mapping to the reader.

## 8. S8: A deleted thread is not read twice

- [ ] 8.1 Add a fixture pair: an Inbox, and the same Inbox rewritten without one thread's lines, with a lower `seq.json`.
- [ ] 8.2 Add tests for the scenarios "A smaller file is read from the start", "A seq file below the cursor is read from the start", "A read cut short writes no record twice" and "A read stops at its budget".
- [ ] 8.3 Add the file-size and floor check to the reader, the read from the start, and the skip, on every read, of lines that a record's source already names.
- [ ] 8.4 Add `--budget`: past it, read no further line, write the cursor for the lines consumed, and exit 0.

## 9. S9: No Inbox, no thread and wrong calls

- [ ] 9.1 Add tests for the scenarios "A read before a thread is linked writes nothing", "No data folder writes one off note", "A data-dir that does not exist exits 2" and "A missing run folder exits 2".
- [ ] 9.2 Add to the reader the read with no linked thread, the `status` `off` once per run, and the exit 2 cases.

## 10. S10: A real Inbox is read

- [ ] 10.1 Add a test for the scenario "A real Inbox in a scratch data folder is read": it writes a message and a reaction through Plannotator into a scratch data folder, and is skipped where Plannotator is not installed.

## 11. S11: A card answered after its question was settled

- [ ] 11.1 Add the value `late-answer` and the field `pick` to `interaction.yaml`, with a question allowed in `about`.
- [ ] 11.2 Add fixtures: a card answered with the label of the chat answer, a card answered with another label, and a card of a dropped question.
- [ ] 11.3 Add tests for the scenarios "A late answer with the same pick", "A late answer with another pick" and "A late answer on a dropped question".
- [ ] 11.4 Match cards against every question of the run, the open one first, and add the late answer to the reader: the `interaction`, the `status` fault that names both answers when the pick differs or no answer exists, exit 1, and the cursor past the line.

## 12. S12: The resume print shows what the Inbox brought

- [ ] 12.1 Add tests in `maintainer/test_context_print.py` for the scenarios "The Inbox brought an answer and a reaction" and "The Inbox was not read", with a fixture run folder that holds a log and an `inbox-cursor.json`.
- [ ] 12.2 Add to `resume` the records of source kind `inbox` written after the run's newest event, and the last `seq` of the cursor file.

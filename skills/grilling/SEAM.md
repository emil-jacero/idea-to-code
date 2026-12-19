# The seam map

A **seam** is the public interface where the tests of a part of the work go. The **seam map** has one row for each part of the change.

## A row of the map

Write one row for each part that Architecture design settled. A row names the part and the interface that its tests go through, and says what those tests catch and what they miss.

A row also says what stands in for each outside system that its tests reach: the real thing, a fake or a contract test. Where the repo has a test strategy document, the row takes its kinds of test and its stand-ins from that document, and a row that differs from the document says why in its record, as `LEVELS.md` says.

A part that is reached only through another part is a part inside another part: it has no seam of its own, and its row names the row through which it is proven.

Each row is a record of the log with the scope `architecture`, and it takes the record whose answer opened it as its parent (`opened_by`), as `LEVELS.md` says.

- A row with a real alternative is an item of the file of `context-send ask --run <run folder> --file <JSON file>`, which writes, sends and records the round; an item holds the fields of a `question` record, and the next section says how.
- Every other row has one sensible option, so it is written with `context-record add decision`, and the owner is asked nothing for it. A kind of part that the repo tests at one seam only gets that seam.
- A seam that the owner gave with the idea is the owner's answer: record it as the grill records any requirement that the owner states outright, and ask no second time.

## A row with a real alternative

A real alternative is two or more seams that could each hold the tests of the part, where each catches what the other misses. The row is one question to the owner, in the form of the `idea-to-code:grilling` skill, and each option says what its tests catch and what they miss.

- Start the name in its heading with `Test seam`.
- Say in its background that the build writes the tests there before the code, and then locks them. Name the parts of the work whose tests go there.
- Each option keeps the form of the grill: its example line, then `Catches:` as its pro and `Misses:` as its con, in place of `Pro:` and `Con:`. The recommended option shows its `Misses:` line too.
- "You decide" is an answer: pick the seam, and record it as delegated.

Example:

```text
### Test seam of the refusal, Q4 of about 4: Where do the tests of the refusal go?

**Background:** An upload with an empty file name is refused. The build writes the
tests at this seam before the code, and then locks them. The tests of the refusal
and of the name of only spaces go there.

**Options:**

**A. The upload API (recommended)**
- A request to `POST /files` with an empty `filename`.
- Catches: the 400 answer, and that no file is stored.
- Misses: which check inside the handler refused.

**B. The name check inside the handler**
- A call of the check with `""` and with `"  "`.
- Catches: every form of an empty name, in a fast test.
- Misses: that the API answers 400 and stores nothing.

**Recommendation: A.** Only the API shows the answer that the uploader gets.
My judgement, not researched.

Next: answer A or B.
```

## The gap check

After the rows are settled, hold each critical behaviour against the rows: does a seam catch it? Hold the same way each answer of the owner at Product design and Architecture design that says what the code must do or hold.

Each behaviour or answer that no row catches is a gap, and each gap is one record of the log, a `question` or a `decision`. Close a gap with a new row, with a new scenario, or with the words that the behaviour is not proven by a test, and give the reason for those words.

When a seam catches each behaviour and each answer, there is no gap, and the session writes no record for one.

Example: the owner answered that only the hash of a secret is stored, and no row shows what the store holds. That is a gap. Its record says that the behaviour is not proven by a test, because no seam reaches the store, or it adds a row that does.

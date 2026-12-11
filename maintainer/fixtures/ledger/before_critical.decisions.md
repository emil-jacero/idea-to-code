# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

The agent made no choice of its own.

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| Who may read a stored file? | Only its owner and the people it is shared with | owner |

### Who may read a stored file?

> Only its owner and the people it is shared with

**Why:** Files hold private data.

**Not chosen:**

- Any holder of the link: A leaked link shows the file

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where is the list of readers kept? | In the record of the file | owner |

### Where is the list of readers kept?

> In the record of the file

**Why:** The record travels with the file.

**Not chosen:**

- In a table of its own: A join on each check

## Program design

This level holds no decision.

## Slices and tests

This level holds no decision.

# Test strategy

Replace each line in angle brackets with the text of this repo, and delete each sentence that tells you what to write.

## Kinds of test

Write one row for each kind of test that this repo runs. Put the path of its tests in `Where`, and name in `Catches` and `Misses` what a failure of that kind shows and what it cannot show.

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| <name of the kind> | <the code and the outside systems it touches> | <folder or file of its tests> | <the faults it finds> | <the faults it cannot find> | <seconds to run, and the upkeep> |

## Outside systems

Write one row for each system outside this repo that its code calls. Name its stand-in in the tests, from the first choice to the last: the real system, a fake, then a stub or a check of the calls.

| System | Stand-in |
| --- | --- |
| <name of the outside system> | <what the tests use in its place, and where it lives> |

## Not tested

List what the tests of this repo leave out, one line for each, with the reason.

- <what is not tested>: <why no test reaches it>

## Criteria of a critical behaviour

A behaviour of this repo is critical by one of four criteria that the kit holds: `money`, `lost-data`, `security` and `public-contract`. Write one line, `- <name>: <one sentence>`, for each criterion that is the repo's own. A repo lists only the candidates below that fit it, and may add a criterion that is none of them.

- destructive operation: an irreversible or destructive operation, such as a delete that a later step cannot undo.
- availability: a service that people depend on stays up.
- safety: a fault that harms people or property.
- privacy: personal data stays with the people it belongs to.
- accessibility: a user interface that every user can use, for a repo that has a user interface.

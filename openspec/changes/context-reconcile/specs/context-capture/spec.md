## MODIFIED Requirements

### Requirement: Each capture hook has a timeout and appends whole records
Each waiting capture hook entry SHALL hold a `timeout` in seconds: `prompt` 5, `stop` 10, `compact` 10 and `end` 2. Each event SHALL keep its own budget below its timeout (`end` 1.5 seconds), counted from the start of its process, pass what is left of it to each call that takes a budget, and start no new call past it, so that it writes nothing partial: each record is appended whole or not at all, and a read cut short goes on at the next event.

#### Scenario: Each hook entry has its timeout
- **WHEN** the plugin hook config is read
- **THEN** the entries of `prompt`, `stop`, `compact` and `end` hold the timeouts 5, 10, 10 and 2

#### Scenario: A hook stops at its budget and writes nothing partial
- **WHEN** the `end` event runs while the Inbox reader is slowed past the budget by a fixture with many new lines
- **THEN** the hook exits 0, the log holds fewer records of those lines than the fixture holds, every line of the log parses as a whole record, and the next `stop` event writes the records that were left

#### Scenario: A slow gh at the stop event
- **WHEN** the `stop` event runs on a run with three pending pull request mentions and a stub `gh` that takes 4.5 seconds per call
- **THEN** the hook exits 0, every line of the log parses as a whole record, at least one mention is still pending, and the next `stop` event stamps the mentions left

## ADDED Requirements

### Requirement: A test widens the budgets of the capture hooks
Each capture event SHALL multiply its budget by the number in the environment variable `CONTEXT_BUDGET_FACTOR` when that number is above 1, so that a test that is not about the budget does not fail on a busy machine. A variable that is unset, empty, not a number, or not above 1 SHALL change no budget. The hook config SHALL set no such variable, and its timeouts SHALL stay 5, 10, 10 and 2.

#### Scenario: A widened budget reads every message
- **GIVEN** the Inbox of the run holds 30 new messages, each of which the reader hands to the extractor, more than the budget of `end` lets it read
- **WHEN** the `end` event runs with `CONTEXT_BUDGET_FACTOR` set to 10
- **THEN** the hook exits 0, and the log holds one artifact record for each of the 30 messages

#### Scenario: With no factor the budget is the real one
- **WHEN** the `end` event runs on the same Inbox with `CONTEXT_BUDGET_FACTOR` unset
- **THEN** the hook exits 0, the reader has run, the log holds fewer than 30 of those artifact records, each whole, and the next `stop` event, run with `CONTEXT_BUDGET_FACTOR` set to 10, writes the records that were left, once each

#### Scenario: A factor that is not a number
- **WHEN** the `end` event runs on the same Inbox with `CONTEXT_BUDGET_FACTOR` set to `fast`
- **THEN** the hook exits 0, the reader has run, the log holds fewer than 30 of those artifact records, each whole, and the next `stop` event, run with `CONTEXT_BUDGET_FACTOR` set to 10, writes the records that were left, once each

#### Scenario: The timeouts stay
- **WHEN** the plugin hook config is read
- **THEN** the entries of `prompt`, `stop`, `compact` and `end` hold the timeouts 5, 10, 10 and 2, and no entry names `CONTEXT_BUDGET_FACTOR`

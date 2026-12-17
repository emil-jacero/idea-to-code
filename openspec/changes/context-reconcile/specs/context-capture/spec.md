## ADDED Requirements

### Requirement: A test widens the budgets of the capture hooks
Each capture event SHALL multiply its budget by the number in the environment variable `CONTEXT_BUDGET_FACTOR` when that number is above 1, so that a test that is not about the budget does not fail on a busy machine. A variable that is unset, empty, not a number, or not above 1 SHALL change no budget. The hook config SHALL set no such variable, and its timeouts SHALL stay 5, 10, 10 and 2.

#### Scenario: A widened budget reads every message
- **GIVEN** the Inbox of the run holds 30 new messages, each of which the reader hands to the extractor, more than the budget of `end` lets it read
- **WHEN** the `end` event runs with `CONTEXT_BUDGET_FACTOR` set to 10
- **THEN** the hook exits 0, and the log holds one artifact record for each of the 30 messages

#### Scenario: With no factor the budget is the real one
- **WHEN** the `end` event runs on the same Inbox with `CONTEXT_BUDGET_FACTOR` unset
- **THEN** the hook exits 0 within 2 seconds, the reader has run, and the log holds fewer than 30 of those artifact records

#### Scenario: A factor that is not a number
- **WHEN** the `end` event runs on the same Inbox with `CONTEXT_BUDGET_FACTOR` set to `fast`
- **THEN** the hook exits 0 within 2 seconds, the reader has run, and the log holds fewer than 30 of those artifact records

#### Scenario: The timeouts stay
- **WHEN** the plugin hook config is read
- **THEN** the entries of `prompt`, `stop`, `compact` and `end` hold the timeouts 5, 10, 10 and 2, and no entry names `CONTEXT_BUDGET_FACTOR`

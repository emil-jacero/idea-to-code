## REMOVED Requirements

### Requirement: An issue text is printed for an open lead
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, and `debt.py issue` already turns a debt entry into a tracker issue.
**Migration**: Run `debt.py issue` on the debt entry that the note of the lead names in `debt`.

### Requirement: An issue text is refused for a lead that is not open
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, and `debt.py issue` already turns a debt entry into a tracker issue.
**Migration**: Run `debt.py issue` on the debt entry that the note of the lead names in `debt`.

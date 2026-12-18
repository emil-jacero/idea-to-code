## MODIFIED Requirements

### Requirement: A pull request of a run names its thread at the top
The body of each pull request of a run SHALL start with a GitHub note box: a quote whose first line is `[!NOTE]`. Nothing SHALL stand above the box. The box SHALL name the thread of the run as `**Thread:** <thread name>`. With Plannotator off, the run has no thread, and the box SHALL name the run as `**Run:** <run name>` instead. The session SHALL take the box from `context-print block`, and SHALL NOT write it by hand.

#### Scenario: The draft of a run with a thread
- **WHEN** the session opens the draft pull request of a run whose thread is `PR Rewrite`
- **THEN** the body starts with `> [!NOTE]` and the next line is `> **Thread:** PR Rewrite`

#### Scenario: Plannotator is off
- **WHEN** the session opens the draft pull request of the run `upload-retries` in a repo with `global.plannotator: off`
- **THEN** the body starts with the note box, and the box reads `**Run:** upload-retries`

#### Scenario: The box comes first
- **WHEN** a body of a run's pull request holds a Summary section
- **THEN** the note box stands above the Summary section, and no line stands above the box

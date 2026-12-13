# Check of the note

## Claim 1

Text: "Flyway's docs name a check that migrations deploy against a clean or baseline environment, and no source read names a test of a rollback."

### Part A: Flyway names a check that migrations deploy against a clean or baseline environment

- https://documentation.red-gate.com/flyway/flyway-concepts/migrations
  - The "Migration validation" list holds the bullet "Validate migration deployment - note that this requires a build environment in a baseline state". This is the baseline half. On this page "clean" names only the clean command, not an environment.
- https://documentation.red-gate.com/flyway/flyway-concepts/environments/shadow-and-build-environments
  - Under "Uses for a build environment include:" the page lists "Validating that your migrations can be deployed against a clean environment or an environment which matches production". It also says a build environment shows "what a database would look like, if we ran all the migrations on an empty database from V0 up to latest". This is the clean half.

Both quotes in the note match the pages word for word.

### Part B: no source read names a test of a rollback

I opened all four sources that the note cites. The fetched text reached the footer of each page, so none was cut off.

- https://documentation.red-gate.com/flyway/flyway-concepts/migrations
  - Covers undo and rollback, but not as a test. Quotes: "Undo migrations are the opposite of regular versioned migrations", "Undo migrations are executed via the undo command", and on an error Flyway "marks the migration as failed and automatically rolls it back if possible". The word "test" does not appear on the page.
- https://documentation.red-gate.com/flyway/flyway-concepts/environments/shadow-and-build-environments
  - No sentence mentions undo, rollback, revert or downgrade. "test" appears only inside "latest".
- https://alembic.sqlalchemy.org/en/latest/cookbook.html
  - The page has downgrades but no test of one. The closest passage shows a downgrade as an illustration: "If we downgrade back to the old version, we see the old version of these recreated again". The two sentences with "test" are about whether a database is up to date ("May be useful for test or installation suites to determine if the target database is up to date") and about test environments in multi-tenancy. Neither is about rollback.
- https://docs.djangoproject.com/en/stable/topics/migrations/
  - The page treats reversal as a command, not a test: "Migrations can be reversed with migrate by passing the number of the previous migration", and "You can pass a second callable to RunPython to run whatever logic you want executed when migrating backwards". The words "test", "tests", "testing" and "TestCase" never appear (the only match is inside "latest").

Limit: Part B says that something is absent from four pages. I checked it by searching the full text of each page. It holds for these pages only, not for the docs of each tool as a whole.

### Mark

confirmed. Both Flyway pages state the check (baseline on the migrations page, clean on the shadow and build environments page). None of the four cited pages names a test of a rollback, undo or downgrade.

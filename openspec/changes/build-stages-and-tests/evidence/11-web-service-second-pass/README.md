# Second pass on migration tests

## Short answer

settled: the Flyway docs state that migrations are validated by deploying them to a clean or baseline build environment; they say nothing about testing a rollback.

## Claim

"A web service with a database tests its schema migrations: it applies them to a clean or baseline database to check that they deploy."

## Sources

### 1. Flyway, Migrations (primary, official docs)

- URL: https://documentation.red-gate.com/flyway/flyway-concepts/migrations
- Quote: "Validate migration deployment - note that this requires a build environment in a baseline state"
- Mark: settled (for the "baseline database, check that they deploy" part)

### 2. Flyway, Shadow and build environments (primary, official docs)

- URL: https://documentation.red-gate.com/flyway/flyway-concepts/environments/shadow-and-build-environments
- Quote: "Validating that your migrations can be deployed against a clean environment or an environment which matches production"
- Mark: settled (for the "clean database, check that they deploy" part)

### 3. Alembic, Cookbook (primary, official docs): not a source for the claim

- URL: https://alembic.sqlalchemy.org/en/latest/cookbook.html
- Quote: "Test current database revision is at head(s)" is a recipe that "may be useful for test or installation suites to determine if the target database is up to date."
- Finding: the recipe checks the revision state of an existing database. It does not apply migrations to a clean or baseline database. It does not support the claim on its own.

### 4. Django, Migrations (primary, official docs): no statement found

- URL: https://docs.djangoproject.com/en/stable/topics/migrations/
- Searched: the page for any statement that migrations are tested, applied in tests, or checked against an empty or clean database. None found. The page covers reversing migrations as an operational command only.
- Mark: not settled as a source for this claim (the page says nothing about it; Flyway is the source that states it).

## Rollback

The sources say something about rollback, but not about testing it: Flyway's migrations page describes undo migrations and automatic rollback on failure, and Alembic's cookbook includes a downgrade only to illustrate output. None of the four pages states that a rollback should be tested.

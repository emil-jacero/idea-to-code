# Check of the note

Checked on 2026-12-12. Every source below was opened for this check. The verbatim quotes were checked against the page text.

## Claim 1

Claim: A web service commonly has unit tests, integration tests against a real database and broker in containers, migration tests, consumer and provider contract tests with Pact, API schema checks, a few end-to-end tests and load tests.

Note lines: "Short answer", first bullet, and the table in section 1 "Kinds of test".

Each kind and its source:

- Unit tests.
  - https://martinfowler.com/articles/practical-test-pyramid.html has a "Unit tests" section: "Unit tests have the narrowest scope of all the tests in your test suite."
  - https://abseil.io/resources/swe-book/html/ch11.html: "Small tests, regardless of the scope, are almost always faster and more deterministic". It also gives a mix of "around 80% of our tests being narrow-scoped unit tests".
  - Stated.
- Integration tests against a real database and broker in containers.
  - https://testcontainers.com/: "Testcontainers is an open source library for providing throwaway, lightweight instances of databases, message brokers, web browsers, or just about anything that can run in a Docker container." Its use cases include "Data access layer integration tests" and "Application integration tests" that run with "dependencies, such as databases, message queues or web servers".
  - https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/tests/integration/README.md runs `make test-pgsql` and `make test-mysql`, with steps such as "Setup a pgsql database inside docker".
  - Stated.
- Migration tests.
  - https://alembic.sqlalchemy.org/en/latest/tutorial.html shows `alembic upgrade head` and `alembic downgrade base`. It says nothing about testing migrations.
  - https://alembic.sqlalchemy.org/en/latest/cookbook.html has the recipe "Test current database revision is at head(s)". The recipe checks only that a database is up to date: it "May be useful for test or installation suites to determine if the target database is up to date." It does not apply the migrations as a test.
  - https://documentation.red-gate.com/flyway/flyway-concepts/migrations has a "Migration validation" section. One item reads: "Validate migration deployment - note that this requires a build environment in a baseline state". Nothing on the page says that a service should have migration tests.
  - **Not stated.** The note marks this row as "Judgement".
  - The note also says "Neither tool's docs discuss testing migrations (checked on both pages)". The Flyway item above contradicts that sentence.
  - The Flyway page links to https://documentation.red-gate.com/flyway/flyway-concepts/environments/shadow-and-build-environments, which the note does not cite. That page lists "Validating that your migrations can be deployed against a clean environment or an environment which matches production." That is the closest statement found, and it could support a reworded row.
- Contract tests with Pact, consumer and provider.
  - https://docs.pact.io/getting_started/how_pact_works, consumer side: "The consumer test code fires a real request to a mock provider (created by the Pact framework)."
  - Same page, provider side: "In provider verification, each request is sent to the provider, and the actual response it generates is compared with the minimal expected response described in the consumer test."
  - Fowler's pyramid page uses Pact for both sides: "The providing team gets the pact file and runs it against their providing service."
  - Stated.
- API schema checks.
  - https://schemathesis.readthedocs.io/en/stable/: "Schemathesis automatically generates property-based tests from OpenAPI and GraphQL schemas or gRPC service descriptors". It "Catches server errors, schema violations, and validation gaps that hand-written tests miss."
  - Stated.
- A few end-to-end tests.
  - Fowler: "Due to their high maintenance cost you should aim to reduce the number of end-to-end tests to a bare minimum."
  - Google ch11 gives "5% end-to-end tests that validate the entire system".
  - Stated.
- Load tests.
  - https://grafana.com/docs/k6/latest/testing-guides/test-types/ lists smoke, average-load, stress, soak, spike and breakpoint tests. It says "teams use load testing" to prepare for performance risks.
  - https://abseil.io/resources/swe-book/html/ch14.html: "performance, load, and stress testing often require sending large volumes of traffic to a given binary."
  - Stated.

Mark: **not confirmed**. The migration tests part failed. No cited source states migration tests as a kind of test that a web service has, and the note gives that row as judgement. All the other kinds are stated by their sources. Fowler and Google are the only sources that say a kind is common, and they cover only unit, integration and end-to-end tests. Every other kind is backed only by a tool's own docs.

## Claim 2

Claim: Software Engineering at Google says automated tests should generally not call real third-party APIs, and Pact says contract tests should not test behaviour beyond the contract.

Note lines: "Short answer", third bullet. Section 2, row "Third-party HTTP API". Section 3, the second and fifth bullets.

- https://abseil.io/resources/swe-book/html/ch14.html: "Third-party systems might not have a public shared environment for testing, and in some cases, there is a cost with sending traffic to a third party. Therefore, it is not recommended to have automated tests use a real third-party API, and that dependency is an important seam at which to split tests."
  - The note says its quote came from a summary and is not verbatim. The verbatim text above backs it.
- https://docs.pact.io/getting_started/how_pact_works: "Contract tests should focus on the messages (requests and responses) rather than the behaviour. It can be tempting to use contract tests to write general functional tests for the provider. Experience shows this to leads to painful experiences with brittle tests."

Mark: **confirmed**. Both sources state their part.

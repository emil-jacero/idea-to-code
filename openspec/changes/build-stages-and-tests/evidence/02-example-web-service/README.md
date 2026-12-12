# Test strategy example: web service with a database and outside APIs

## Short answer

- A web service's tests split into: unit, real-database integration, migration, contract (Pact), API schema checks (Schemathesis), a few end-to-end, and load (k6).
- Use real dependencies first (a real database and broker in containers). Use a fake or a recorded stand-in for third-party APIs.
- Google says automated tests should not call real third-party APIs. Pact's own docs say contract tests should not test behaviour beyond the contract.
- Costs (money, flakiness, setup time) are only partly stated by the sources. Those gaps are marked `not settled`.

Section references: "01" means `evidence/01-test-strategy-templates/README.md`, sections 2 and 3.

## 1 Kinds of test

Common kinds for this repo type. Each row cites its source for the claims in it.

| Kind | Runs against | Where and command | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Unit | Code alone, with no network or disk | Test folder beside the code. Command: the language's test runner (judgement; no source names a folder) | Logic errors fast. Google calls small tests "almost always faster and more deterministic" (https://abseil.io/resources/swe-book/html/ch11.html, read in 01, section 2) | Interaction failures with the database, queue and APIs (Fowler, https://martinfowler.com/articles/practical-test-pyramid.html) | Cheap. Thousands run in minutes (Fowler, same page) |
| Integration with real database and broker | The service, a real PostgreSQL or similar, and a real broker in containers | Example: Forgejo runs `make test-sqlite`, `make test-mysql`, `make test-pgsql` (https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/tests/integration/README.md). Folder: `tests/integration` in that project | Reads and writes at the real boundary, and SQL that differs by database engine | Behaviour under load. Diagnosis is slower than unit (Google ch14, https://abseil.io/resources/swe-book/html/ch14.html) | Needs Docker. Testcontainers gives throwaway containers and needs only Docker (https://testcontainers.com/). Startup time and cost are `not settled` |
| Migration | An empty database, then the migration tool | Judgement: a job that runs all migrations up on an empty database, then down. Alembic's docs show `alembic upgrade head` and `alembic downgrade base` (https://alembic.sqlalchemy.org/en/latest/tutorial.html). Flyway's `migrate` applies only the missing versions (https://documentation.red-gate.com/flyway/flyway-concepts/migrations) | Migrations that do not apply, and downgrades that fail | Data volume and locks at production size. Neither tool's docs discuss testing migrations (checked on both pages) | Not settled. Judgement: runs fast on small data |
| Contract (consumer side) | The consumer's code, with a mock provider made by Pact | Pact consumer test in the consumer's test folder (judgement on folder) | That the consumer sends and reads the agreed messages (https://docs.pact.io/getting_started/how_pact_works) | Whether the real provider behaves so (Pact, same page) | Pact says contract tests run without starting both services (same page). Cost `not settled` |
| Contract (provider side) | The real provider, replaying the pact file | Pact provider verification in the provider's test folder (judgement) | Breaking changes in the provider's messages (Pact, same page) | Behaviour outside the contract. Pact warns against using contract tests as general functional tests (same page) | Needs a broker or pact file shared between teams (judgement) |
| API schema checks | Running server, driven by its OpenAPI or GraphQL schema | Schemathesis run against the server (the docs read name no CLI or plugin form; `not settled`) (https://schemathesis.readthedocs.io/en/stable/) | Server errors, schema violations, validation gaps. Each finding ships with a curl reproducer (same page) | Business logic. Schemathesis docs do not list what it does not check (same page) | Low setup from the schema. Time not stated |
| End-to-end | Whole service, real database, real or staged neighbours | Judgement: a few scripted journeys in a separate folder | Whole-system failure (Fowler, practical pyramid) | Edge cases. Slowest and most flaky (Fowler, same page) | Highest. Keep few (Fowler, same page) |
| Load | Staging-like environment at set traffic | k6 scripts. Test types: smoke, average load, stress, soak, spike, breakpoint (https://grafana.com/docs/k6/latest/testing-guides/test-types/) | Performance at high volume. Google says these issues "appear only at high traffic volumes" (ch14) | Normal correctness. The k6 page does not say which environment to use (same page) | Extra servers and time. k6 says load that rises and falls "will waste resources" (same page). Money `not settled` |

## 2 Outside systems

Order of preference: the real thing, a fake, a stub, a mock (Google, ch13, https://abseil.io/resources/swe-book/html/ch13.html).

| System | Stand-in |
|---|---|
| Relational database | The real database in a container (Testcontainers, https://testcontainers.com/; Forgejo uses real PostgreSQL and MySQL in Docker, see section 1). Source: Google ch14 favours real dependencies with fidelity |
| Message broker | The real broker in a container (Testcontainers, same page, lists message brokers). Pact states it does not test queue internals (https://docs.pact.io/getting_started/how_pact_works) |
| Object storage (S3-like) | The real storage in a container. Forgejo runs MinIO this way (Forgejo README, see section 1) |
| Third-party HTTP API | A fake or a recorded stand-in. Google says automated tests should generally not call real third-party APIs (ch14; the quote is from a WebFetch summary, not verbatim). Record and replay proxies are the chapter's suggested method (ch14). Pact consumer test with a mock provider is the stand-in for contract checks (Pact, see above) |
| Internal service owned by another team | Pact contract, verified on the provider side. Google says fakes written by the owning team reduce unfaithful doubles (ch14) |
| Clock, random, and mail sending | Not settled from the sources read. Judgement: an injected fake |

## 3 Not tested

- Load and performance at real traffic. Google ch14 says these appear only at high volume, so normal tests miss them. Reason: needs a shared environment and time. Source: ch14 and k6 page (section 1).
- Real third-party API behaviour and its rate limits. Reason: Google says automated tests should not call real third-party APIs, because of cost and lack of test environments (ch14).
- Production configuration. Reason: Google ch14 says configuration changes are "the number one reason for our major outages" and unit tests cannot verify them. The source gives no fix; this row is a gap to cover with a deploy check (judgement).
- Migrations on production-sized data and their lock time. Reason: small test data hides them. Source: none of the migration docs read covers it (judgement).
- Behaviour beyond the pact. Reason: Pact says contract tests should not carry it (https://docs.pact.io/getting_started/how_pact_works).
- Provider's own internal queue behaviour. Reason: Pact does not test queue technology (same page).

## 4 Criteria

Beyond the four that always hold (money, lost data, security, public contract):

- availability: the service keeps answering its public endpoints. Example behaviour: a request during a database failover returns an error, not a hang. Source: ISO/IEC 25010:2023 Reliability, availability sub-characteristic, via the secondary summary in 01, section 5 (https://www.sonarsource.com/resources/library/iso-iec-25010-explained/).
- irreversible operation: an operation that cannot be undone once it runs. Example behaviour: a migration that drops a column with data is blocked unless a backup is taken first. Source: judgement. Alembic has `downgrade` (https://alembic.sqlalchemy.org/en/latest/tutorial.html) and Flyway has undo migrations (https://documentation.red-gate.com/flyway/flyway-concepts/migrations). Neither page says whether lost data can come back.
- privacy: personal data is removed on account deletion. Example behaviour: deleting a user removes their email from all tables and logs. Source: not settled. ISO 25010 has no privacy characteristic in the summary read (01, section 5).

## 5 Published guides

- Forgejo integration tests README (https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/tests/integration/README.md). Sections: "How to run the tests?" (with "Run tests via local forgejo runner", "Run sqlite integration tests", "Run MySQL integration tests", "Run pgsql integration tests", "Running individual tests"), "Setting timeouts for declaring long-tests and long-flushes", "Tips and tricks". The main page with the same text is a bot-check page (see Gaps).
- Mastodon development setup (https://docs.joinmastodon.org/dev/setup/). Sections: "Preparing to run tests" (`RAILS_ENV=test bin/rails db:setup`), "Useful commands for testing" (`RAILS_ENV=test bin/rspec` for the Ruby suite, `yarn run test` for the JavaScript suite). This is a setup page, not a full testing guide. It does not classify test types.

## 6 Draft of the worked example

```
## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Unit | Code alone | beside the code | logic errors | interaction failures | cheap (Fowler, practical pyramid) |
| Integration | service + real DB and broker in containers | integration folder | real boundary reads and writes (Google ch14) | load | needs Docker (Testcontainers) |
| Migration | empty DB, all migrations up then down | migration folder | migrations that do not apply (judgement) | production data size (judgement) | judgement |
| Contract, consumer | consumer code + mock provider | consumer tests | agreed messages (Pact) | real provider behaviour (Pact) | not settled |
| Contract, provider | real provider + pact file | provider verify tests | breaking message changes (Pact) | behaviour beyond contract (Pact) | not settled |
| API schema | running server + OpenAPI | schema test command | server errors, schema violations (Schemathesis) | business logic (judgement) | not settled |
| End-to-end | whole service | e2e folder | whole-system failure (Fowler) | edge cases (Fowler) | highest (Fowler) |
| Load | staging-like env | load folder | high-volume failures (Google ch14) | normal correctness (judgement) | not settled |

## Outside systems

| System | Stand-in |
|---|---|
| Relational database | real DB in container (Testcontainers) |
| Message broker | real broker in container (Testcontainers) |
| Object storage | real storage in container (judgement) |
| Third-party API | fake or recorded replay (Google ch14) |
| Other team's service | Pact contract, verified on provider (Pact) |
| Clock, random, mail | injected fake (judgement) |
```

Section 6 check: the four sections are present. Each row has its source or `judgement`.

## Gaps

- Forgejo's main README page returned a bot-check. The raw file was read on the second try. The main page was not read again.
- Testcontainers homepage: no cost or startup-time statement. Marked `not settled`.
- Testcontainers PostgreSQL module page: no startup time or reuse statement. Per-language docs not read.
- Flyway: the migrations page does not cover checksum validation. The testing section and the repeatable-migrations reference were not read.
- Alembic: the tutorial has no testing section. The cookbook's "Test current database revision is at head(s)" recipe was read and is not a full testing guide.
- Schemathesis: no list of what it does not check. Time cost not stated.
- k6: the environment and cost questions are not answered by the test-types page. Not settled.
- Pact: the "how it works" page is thin on limits. Pact broker and can-i-deploy not read.
- Mastodon: a setup page, not a testing guide. Test types are not classified.
- Google ch11 (test size) is read in the 01 note, not here.
- Search for other TESTING.md files gave leads only; none was opened as a primary source.

## Sources

- Google, Software Engineering at Google, ch. 13 "Test Doubles": https://abseil.io/resources/swe-book/html/ch13.html
- Google, Software Engineering at Google, ch. 14 "Larger Testing": https://abseil.io/resources/swe-book/html/ch14.html
- Google, ch. 11 (read in 01 note): https://abseil.io/resources/swe-book/html/ch11.html
- Martin Fowler, Practical Test Pyramid: https://martinfowler.com/articles/practical-test-pyramid.html
- Testcontainers: https://testcontainers.com/
- Testcontainers Java, PostgreSQL module: https://java.testcontainers.org/modules/databases/postgres/
- Pact, How Pact works: https://docs.pact.io/getting_started/how_pact_works
- Flyway, Migrations: https://documentation.red-gate.com/flyway/flyway-concepts/migrations
- Flyway, product overview: https://documentation.red-gate.com/flyway
- Alembic, Tutorial: https://alembic.sqlalchemy.org/en/latest/tutorial.html
- Alembic, Cookbook: https://alembic.sqlalchemy.org/en/latest/cookbook.html
- Schemathesis: https://schemathesis.readthedocs.io/en/stable/
- k6, Test types: https://grafana.com/docs/k6/latest/testing-guides/test-types/
- k6, Testing guides index: https://grafana.com/docs/k6/latest/testing-guides/
- Forgejo, integration tests README (raw): https://codeberg.org/forgejo/forgejo/raw/branch/forgejo/tests/integration/README.md
- Mastodon, development setup: https://docs.joinmastodon.org/dev/setup/
- ISO/IEC 25010:2023 (secondary summary, read in 01 note): https://www.sonarsource.com/resources/library/iso-iec-25010-explained/
</content>

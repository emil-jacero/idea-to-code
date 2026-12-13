# Test strategy: web service with a database and outside APIs

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Unit | Code alone, with no network or disk | The language's test runner | Logic errors, fast: small tests are almost always faster and more deterministic | Interaction failures with the database, the broker and the APIs | Cheap; thousands run in minutes |
| Integration | The service with a real database and broker in containers | A make target for each database, such as `make test-pgsql` | Reads and writes at the real boundary | Behaviour under load | Needs Docker; start-up time not settled |
| Migration | An empty or baseline database, then the migration tool | A job that deploys the migrations to a clean or baseline build environment | Migrations that do not deploy | Data volume and locks at production size | Not settled |
| Contract, consumer side | The consumer's code with a mock provider made by Pact | The consumer's tests | That the consumer sends and reads the agreed messages | Whether the real provider behaves so | Runs without starting both services; not settled |
| Contract, provider side | The real provider, replaying the pact file | The provider's verification tests | A provider response that breaks the agreed messages | Behaviour beyond the contract, which contract tests should not carry | Not settled |
| API schema check | The running server, driven by its OpenAPI or GraphQL schema | Schemathesis run against the server | Server errors, schema violations and validation gaps | Business logic | Time not settled |
| End-to-end | The whole service | A few scripted journeys | Whole-system failure | Edge cases | Highest and most flaky; keep few |
| Load | A staging-like environment at set traffic | k6 scripts: smoke, average-load, stress, soak, spike and breakpoint tests | Failures that appear only at high traffic volumes | Normal correctness | Extra servers and time; money not settled |

## Outside systems

| System | Stand-in |
| --- | --- |
| Relational database | The real database in a container, started by Testcontainers |
| Message broker | The real broker in a container, started by Testcontainers |
| Object storage | The real storage in a container |
| Third-party HTTP API | A fake or a recorded stand-in; automated tests should not call a real third-party API |
| Internal service of another team | A Pact contract, verified on the provider side |
| Clock, random and mail sending | Not settled |

## Not tested

- Load and performance at real traffic: these appear only at high volume, and a load test needs a shared environment and time.
- Real third-party API behaviour and its rate limits: a real call costs money and the third party may have no test environment.
- Production configuration: configuration changes are a major cause of outages and unit tests cannot verify them; no fix is settled.
- Migrations on production-sized data and their lock time: small test data hides them.
- Behaviour beyond the pact: contract tests should not test it.
- The internals of the broker's queue: Pact does not test queue technology.

## Criteria of a critical behaviour

- availability: the service keeps answering its public endpoints, and a request during a database failover returns an error, not a hang.
- destructive operation: an operation that cannot be undone once it runs, such as a migration that drops a column that holds data.
- privacy: personal data is removed when an account is deleted.

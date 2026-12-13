# Test strategy example: data pipeline

## Short answer

- A pipeline repo mostly tests SQL models and transforms. Data tests, unit tests on fixture rows, contracts, freshness and DAG load tests are the common kinds.
- The warehouse is the main outside system. dbt runs unit tests against it by default, so the real warehouse in dev or CI is the first stand-in.
- Not tested: production volume, late data, and whether real data matches the assumptions in the fixtures.
- Critical behaviour beyond the four fixed ones: destructive rebuilds, availability of loads, and personal data in shared tables. Only the first two have a source-backed example, and the third is judgement.

## 1 Kinds of test

Section 2 of the general note (evidence 01) gives the models for kinds of test. Section 3 there gives the data pipeline row, which cites the dbt data tests page. Those are reused here, not read again.

| Kind | Runs against | Where and command | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Data test on a model | Built model in the warehouse | Model YAML or `tests/`; `dbt test` (dbt data tests page, cited in 01) | Duplicate keys, nulls, bad values, broken relations | Logic errors that still give valid values | Warehouse scan per test; the cost is not stated in the source (`not settled`) |
| Unit test of a transform | Fixture rows as inputs to each `ref()` or `source()` | YAML under `models/`; `dbt test --select test_type:unit` (https://docs.getdbt.com/docs/build/unit-tests) | Wrong SQL logic on known rows | Real data shape; incremental merge; warehouse functions | Warehouse compute per test; dbt advises dev and CI only (same page) |
| Model contract | Model output at build time | `contract: enforced: true` in YAML; runs during the build (https://docs.getdbt.com/docs/mesh/govern/model-contracts) | Changed column names, types, some constraints | Data content | Little extra; the source gives no figure (`not settled`) |
| Source freshness | Max load timestamp per source table | `freshness` block in sources YAML; `dbt freshness --resource-type source` (https://docs.getdbt.com/docs/build/sources) | Loads that stopped or are late | Whether the rows are right or complete | One query per table; a filter may be needed on big tables to avoid a full scan (same page) |
| DAG load and wiring test | Each DAG file and its object | Test module; DagBag import check and task dependency check (https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) | Import errors, missing dependencies, wrong task wiring | What tasks do at run time | Cheap; no run needed (same page) |
| Transform unit test in code | One asset, op or function on fixture data | Test module run with `pytest` or `unittest` (https://dagster.io/docs/guides/test/unit-testing-assets-and-ops; https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html) | Logic errors in Python or Spark code | Warehouse and cluster behaviour | Cheap; the Airflow page says database reads and writes add overhead |
| End-to-end run on a small sample | Whole DAG on sample data with its metadata database | CI job; `dag.test()` (https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) | Wiring and config across tasks | Diagnosis; production volume | Slow; needs a metadata database; the source says it is not a substitute for unit tests |

## 2 Outside systems

Order: real thing, then fake, then stub, then mock (Google, SWE at Google, ch. 13: https://abseil.io/resources/swe-book/html/ch13.html).

| System | Stand-in |
|---|---|
| Warehouse | The real warehouse in dev or CI; `dbt run --empty` builds empty parents first (https://docs.getdbt.com/docs/build/unit-tests). A local engine is experimental, so `not settled` for use |
| Source database or API | Fixture rows replace `source()` inputs (https://docs.getdbt.com/docs/build/unit-tests). In Python, a mock I/O manager returns test data by asset key (https://dagster.io/docs/guides/test/unit-testing-assets-and-ops). The class of stand-in is judgement |
| Scheduler and connections | Mock variables and connections with `AIRFLOW_VAR_*` and `AIRFLOW_CONN_*` environment variables (https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html) |
| Object storage | Local folder of sample files: `judgement`, no source read |

## 3 Not tested

- Production data volume: unit and sample runs use small data by design. dbt calls unit tests a "small set of static inputs" (https://docs.getdbt.com/docs/build/unit-tests).
- Whether real data matches the fixtures: dbt says unit tests do not check this; data tests do (https://docs.getdbt.com/docs/build/unit-tests).
- How incremental models merge rows: dbt says there is no way to unit test this (https://docs.getdbt.com/docs/build/unit-tests).
- Warehouse functions such as `min()`: dbt says the warehouse tests these (https://docs.getdbt.com/docs/build/unit-tests).
- Correctness of fresh data: freshness measures only the load time (https://docs.getdbt.com/docs/build/sources).
- Late or out-of-order data at scale: `not settled`; no source read.

## 4 Criteria

- Money: a join that repeats rows and double-counts revenue in a finance model (judgement; a unique data test catches the repeat, per the dbt data tests page cited in 01).
- Lost data: a full rebuild that drops a table before the new one is ready (judgement; `not settled` whether dbt's full refresh drops the table).
- Security: credentials written into a DAG file or a model (judgement; `not settled`).
- Public contract: removing or retyping a column that a consumer reads (https://docs.getdbt.com/docs/mesh/govern/model-contracts lists this as a breaking change).
- Irreversible or destructive operation: a rebuild or delete that the next run cannot undo (judgement, same case as lost data).
- Availability: a load that stops, so a dashboard shows stale numbers (freshness check, https://docs.getdbt.com/docs/build/sources).
- Privacy: personal data reaches a shared table (judgement; no primary source read, `not settled`).
- Safety to people: does not fit a data pipeline (judgement).

## 5 Published guides

- Apache Airflow, contributing testing guide (https://github.com/apache/airflow/blob/main/contributing-docs/09_testing.rst). Sections: Airflow Test Infrastructure, with unit tests (no extra services), integration tests (extra services such as Postgres), Kubernetes tests, Docker Compose and Helm tests, and system tests (external cloud services). Rule: a PR should include a unit test unless the change needs none.
- Dagster, testing guide (https://dagster.io/docs/guides/test). Sections in its sidebar: Asset checks, Running a subset of asset checks, Unit testing assets and ops, Testing partitioned config and jobs, Data contracts with asset checks.
- Apache Spark, Testing PySpark (https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html). Sections: Build a PySpark Application, Testing your application (built-in utilities), Option 1 built-in only, Option 2 unittest, Option 3 pytest, Putting it all together.

## 6 Draft of the worked example

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Data test on each model `[dbt data tests, cited in 01]` | Built model in the warehouse | `dbt test` | Duplicate keys, nulls, bad values | Wrong logic with valid values | Warehouse scan |
| Unit test of SQL `[dbt unit tests]` | Fixture rows | `dbt test --select test_type:unit` | Wrong logic on known rows | Real data shape, merges | Warehouse compute; dev and CI only |
| Model contract `[dbt model contracts]` | Output at build time | `contract: enforced` | Changed columns and types | Data content | Little |
| Source freshness `[dbt sources]` | Max load timestamp | `dbt freshness` | Stopped or late loads | Correct rows | One query per table |
| DAG load and wiring `[Airflow best practices]` | DAG files | Test module with `pytest` | Import errors, wrong wiring | Run-time work | Cheap |
| Code unit test `[Dagster; PySpark]` | One function on fixtures | Test module | Logic errors | Warehouse behaviour | Cheap |
| Sample end-to-end run `[Airflow testing guide]` | Whole DAG, sample data | CI job | Config across tasks | Scale, diagnosis | Slow |

## Outside systems

| System | Stand-in |
|---|---|
| Warehouse | Real, in dev or CI, with empty parents `[dbt unit tests]` |
| Source database or API | Fixture rows `[dbt unit tests]`; mock I/O `[Dagster]` |
| Scheduler and connections | Env-var mocks `[Airflow best practices]` |
| Object storage | Local sample files `judgement` |

## Not tested

- Production volume: small fixtures by design `[dbt unit tests]`.
- Real-data match: data tests cover it, not unit tests `[dbt unit tests]`.
- Incremental merges: no unit test `[dbt unit tests]`.

## Criteria of a critical behaviour

- Money: a join that double-counts revenue `judgement`.
- Lost data: a rebuild that drops a table `judgement`.
- Public contract: a removed or retyped column `[dbt model contracts]`.
- Availability: a load that stops `[dbt sources]`.
- Privacy: personal data in a shared table `not settled`.

## Gaps

- Soda: docs.soda.io pages for SodaCL returned 404 on two tries; the sitemap was not read. Not settled.
- Great Expectations: the GX Core intro and the expectations page do not say where or how expectations run, or what they cost. Not settled.
- Dagster: the first guide page on testing gave only a sidebar; the unit testing page was read, the partitioned-config page was not.
- The dbt-core CONTRIBUTING page returned Rust tooling (cargo nextest), not dbt testing guidance. Whether this is the right file is `not settled`; it is not used as a source.
- Costs of dbt data tests, model contracts and source freshness beyond the cited notes: `not settled`.
- Late data, full-refresh behaviour and privacy criteria: no primary source read.
- Airflow Kubernetes, Docker Compose and Helm test costs: not settled.

## Sources

- dbt, Unit tests: https://docs.getdbt.com/docs/build/unit-tests
- dbt, Model contracts: https://docs.getdbt.com/docs/mesh/govern/model-contracts
- dbt, Sources and source freshness: https://docs.getdbt.com/docs/build/sources
- dbt, Data tests (read in evidence 01 only): https://docs.getdbt.com/docs/build/data-tests
- Apache Airflow, Best practices: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- Apache Airflow, Testing infrastructure: https://github.com/apache/airflow/blob/main/contributing-docs/09_testing.rst
- Dagster, Testing (redirected from docs.dagster.io): https://dagster.io/docs/guides/test
- Dagster, Unit testing assets and ops (redirected from docs.dagster.io): https://dagster.io/docs/guides/test/unit-testing-assets-and-ops
- Apache Spark, Testing PySpark: https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html
- Great Expectations, GX Core intro: https://docs.greatexpectations.io/docs/core/introduction/
- Great Expectations, Create an Expectation: https://docs.greatexpectations.io/docs/core/define_expectations/create_an_expectation
- dbt-core CONTRIBUTING (not used as a source; see Gaps): https://github.com/dbt-labs/dbt-core/blob/main/CONTRIBUTING.md
- Google, Software Engineering at Google, ch. 13 (via evidence 01): https://abseil.io/resources/swe-book/html/ch13.html
- Martin Fowler, Practical Test Pyramid (via evidence 01): https://martinfowler.com/articles/practical-test-pyramid.html

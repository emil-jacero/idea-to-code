# Test strategy: data pipeline

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Data test on a model | The built model in the warehouse | Model YAML or a `tests/` folder, run by `dbt test` | Duplicate keys, nulls, bad values and broken relations | Logic errors that still give valid values | A scan of the warehouse for each test; the figure is not settled |
| Unit test of a transform | Fixture rows as inputs to each `ref()` or `source()` | YAML under `models/`, run by `dbt test --select test_type:unit` | Wrong SQL logic on known rows | The shape of real data, incremental merges and warehouse functions | Warehouse compute for each test; dbt advises dev and CI only |
| Model contract | The output of a model at build time | `contract: enforced: true` in the model YAML | Changed column names and types, and some constraints | Data content | Little; no figure settled |
| Source freshness | The latest load timestamp of each source table | A `freshness` block in the sources YAML, run by `dbt freshness --resource-type source` | Loads that stopped or are late | Whether the rows are right or complete | One query for each table; a filter may be needed on big tables to avoid a full scan |
| DAG load and wiring test | Each DAG file and its objects | A test module with a DagBag import check and a check of task dependencies | Import errors, missing dependencies and wrong task wiring | What the tasks do at run time | Cheap; no run needed |
| Transform unit test in code | One asset, op or function on fixture data | A test module run with `pytest` or `unittest` | Logic errors in Python or Spark code | Warehouse and cluster behaviour | Cheap; database reads and writes add overhead |
| End-to-end run on a sample | The whole DAG on sample data, with its metadata database | A CI job that calls `dag.test()` | Wiring and configuration across tasks | Production volume; diagnosis | Slow; needs a metadata database; no substitute for unit tests |

## Outside systems

| System | Stand-in |
| --- | --- |
| Warehouse | The real warehouse in dev or CI, with empty parents built by `dbt run --empty`; the local engine of dbt is experimental, so not settled |
| Source database or API | Fixture rows in place of the `source()` inputs; in Python, a mock I/O manager that returns test data by asset key |
| Scheduler and connections | Mock variables and connections through `AIRFLOW_VAR_*` and `AIRFLOW_CONN_*` environment variables |
| Object storage | Not settled |

## Not tested

- Production data volume: unit tests and sample runs use small data by design.
- Whether real data matches the fixtures: unit tests do not check it, and data tests do.
- How incremental models merge rows: dbt says there is no way to unit test it.
- Warehouse functions such as `min()`: the warehouse tests them.
- Correctness of fresh data: freshness measures only the time of the last load.
- Late or out-of-order data at scale: not settled.

## Criteria of a critical behaviour

- money: a join that repeats rows and double-counts revenue in a finance model.
- destructive operation: a rebuild or a delete that the next run cannot undo.
- public contract: removing or retyping a column that a consumer reads is a breaking change.
- availability: a load that stops, so that a dashboard shows stale numbers.
- privacy: personal data reaches a shared table.

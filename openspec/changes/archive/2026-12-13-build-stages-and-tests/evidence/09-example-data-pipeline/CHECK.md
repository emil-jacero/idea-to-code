# Check of the note

Checked on 2026-12-12 against the live dbt docs pages that the note cites.

## Claim 1

Claim: dbt has data tests (unique, not_null, accepted_values, relationships and singular SQL tests) and unit tests on fixture rows, and runs its unit tests against the warehouse.

Lines of the note: Short answer (line 6), section 1 table (lines 16 and 17), section 2 table (line 30). They cite the dbt data tests page (through evidence 01) and the dbt unit tests page.

Sources opened:

- https://docs.getdbt.com/docs/build/data-tests: "Out of the box, dbt ships with four generic data tests already defined: `unique`, `not_null`, `accepted_values`, and `relationships`." Singular tests are "the exact SQL that will return failing records", "defined in `.sql` files, typically in your `tests` directory", and run with `dbt test`.
- https://docs.getdbt.com/docs/build/unit-tests: unit tests "validate your SQL modeling logic on a small set of static inputs", using "static fixtures instead of real data", with each `ref` or `source` given as an `input`. On where they run: "By default, each unit test sends a query to your data platform and waits for the result", and the direct parents "need to exist in the warehouse before you can execute the unit test".

Mark: `confirmed`

Note on the mark: running against the warehouse is the default, not the only mode. The same page documents `compute: local`, which runs a unit test in DuckDB with no warehouse compute; it is "currently an experimental feature", works only for Snowflake or BigQuery, and still needs the parent models to exist in the data platform. The note says "by default" (line 6) and calls the local engine experimental (line 30), so it matches the source.

## Claim 2

Claim: dbt checks the freshness of a source from a freshness block in its sources file, and the check measures only the time of the last load.

Lines of the note: section 1 table (line 19), section 3 (line 41), section 4 (line 51). They cite the dbt sources page.

Sources opened:

- https://docs.getdbt.com/docs/build/sources: "To configure source freshness information, add a `freshness` block to your source and `loaded_at_field` to your table declaration", shown in a sources YAML file with `warn_after` and `error_after`, and checked with `dbt freshness --resource-type source`. The check is a query of `max(_etl_loaded_at) as max_loaded_at` and the current timestamp, and "The results of this query are used to determine whether the source is fresh or not"; the command "measures how recently data was loaded".

Mark: `confirmed`

Note on the mark: the page has no sentence that says freshness does not check the content or correctness of rows. The word "only" rests on the query the page shows, whose two output columns (the latest load timestamp and the current time) are the whole input to the pass, warn or error result. Where `loaded_at_field` is absent, dbt can use warehouse metadata instead, which is also a time of the last change, not a check of content.

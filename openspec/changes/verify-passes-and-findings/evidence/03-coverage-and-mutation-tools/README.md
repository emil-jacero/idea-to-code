# Coverage of changed lines and mutation testing, by language

Research note for the verify step. Question: which tools can limit their report to the lines that a diff from a base commit changed, and what config key form fits them.

Every claim cites a primary source. A claim with no source is marked `not settled`.

## Summary

- Almost no line-coverage tool reads a git base itself. The usual route is a companion tool, `diff-cover`, which reads a coverage report and a diff.
- Mutation tools differ. Some take a git base or a diff file (gremlins, cargo-mutants). Most do not (mutmut, Stryker, PIT in its free form).
- Most tools exit non-zero only when a threshold is set. Coverage tools and mutation tools mostly exit 0 by default.

## 1. Coverage of changed lines

### diff-cover (companion tool, covers changed lines)

- Reads Cobertura XML, Clover XML, JaCoCo XML, LCOV, and coverage.py XML. It does not list Go cover profiles. Source: https://github.com/Bachmann1234/diff-cover
- Base: `diff-cover coverage.xml --compare-branch=origin/main` (default is `origin/main`). A diff file also works: `git diff A..feature > diff.txt` then `diff-cover coverage.xml --diff-file=diff.txt`. Source: https://github.com/Bachmann1234/diff-cover
- Whether `--compare-branch` takes a bare commit hash is `not settled`. The docs use branch names.
- Output: console (default), `--format html:report.html`, `--format json:report.json`, `--format markdown:report.md`. Source: https://github.com/Bachmann1234/diff-cover
- Exit code: non-zero when `--fail-under=N` is passed and the score is below N. The exact exit value is `not settled`. Source: https://github.com/Bachmann1234/diff-cover

### Per language

| Language | Coverage tool and report | Changed-lines option | Report formats | Exit non-zero on low coverage |
|---|---|---|---|---|
| Python | coverage.py. Reports: text, XML, JSON, LCOV, HTML. Source: https://coverage.readthedocs.io/en/latest/commands/index.html | None in coverage.py. Use diff-cover on `coverage.xml`. | text, XML, JSON, LCOV, HTML | `--fail-under` exists in coverage.py; the reporting page was not reachable, so the exit code is `not settled` |
| Go | `go test -coverprofile=profile.txt ./pkg`, then `go tool cover -func=profile.txt`. Source: https://go.dev/doc/build-cover | None. The docs name no diff option. diff-cover does not list the Go profile, so a converter is needed (`not settled`) | text (`-func`), HTML (`-html`), legacy profile | `go test -cover` has no threshold flag in the docs. Source: https://go.dev/doc/build-cover |
| JavaScript and TypeScript | Jest: `coverageReporters` defaults to `clover`, `json`, `lcov`, `text`; any istanbul reporter can be used. Whether Cobertura is a named reporter is `not settled` in the fetched page. Source: https://jestjs.io/docs/configuration | None for coverage. `--changedSince=<branch or sha>` runs only the tests related to changes; it does not filter the coverage report. Source: https://jestjs.io/docs/cli | Yes, through `coverageThreshold`: "If thresholds aren't met, jest will fail." Source: https://jestjs.io/docs/configuration |
| Rust | cargo-llvm-cov. Formats: `--json`, `--lcov`, `--cobertura`, `--text`, `--html`. Source: https://github.com/taiki-e/cargo-llvm-cov | None. Use diff-cover on LCOV or Cobertura output. | JSON, LCOV, Cobertura, text, HTML | Yes: `--fail-under-lines <MIN>` "Exit with a status of 1 if the total line coverage is less than MIN percent." Source: https://github.com/taiki-e/cargo-llvm-cov |
| Java | JaCoCo (`report.xml`). Check goal: `haltOnFailure` defaults to `true`, "Halt the build if any of the checks fail." Source: https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html | None in JaCoCo. Use diff-cover on JaCoCo XML or Cobertura XML. | XML, HTML, CSV (report.xml format `not settled` from the fetched page) | Yes, through the check goal (default `haltOnFailure` is true) |

## 2. Mutation testing

### Per language

| Language | Tool | Limit to changed lines or files | Command form | Output | Run time notes |
|---|---|---|---|---|---|
| Python | mutmut. Source: https://mutmut.readthedocs.io/en/latest/ | No CLI option for a git base or a diff. Limit by name pattern (`mutmut run "my_module*"`) or by config (`only_mutate`, `do_not_mutate`, `mutate_only_covered_lines`). Changed lines are not a documented option. | `mutmut run` | `mutmut browse` (terminal UI), `mutmut apply`, `mutmut tests-for-mutant`. A text list per mutant with file and line is `not settled`. | Between runs, mutmut re-tests only mutants in functions whose source changed. Results are stored in `mutants/`. Source: https://mutmut.readthedocs.io/en/latest/ |
| Go | gremlins. Source: https://github.com/go-gremlins/gremlins | Yes: `--diff <ref>` "limits a run to the code a change touched", for a branch, a commit, or a merge base (examples: `--diff "origin/main"`, `--diff "b62af323"`). | `gremlins unleash --diff origin/main --output=output.json` | Console text (status, type, location, mutant ID). JSON via `--output` (not pretty-printed; includes the function, the line before and after, and the tests that reached it). Source: https://gremlins.dev/latest/usage/commands/unleash/ | Not a run-time figure in the docs. |
| JavaScript and TypeScript | Stryker. Source: https://stryker-mutator.io/docs/stryker-js/command-line/ | No git-base option found in the docs. `mutate` selects files or line ranges (`"src/app.js:1-11"`). `incremental` reuses earlier results. A `--since` option for Stryker JS was not found; the `--since` option that the search showed belongs to Stryker.NET (`not settled` for JS). Source: https://stryker-mutator.io/docs/stryker-js/configuration/ | Command: `stryker run` (wrapper needed for a diff). | Reporters: clear-text, progress, html (default); json, dots, dashboard also listed. JSON default path `reports/mutation/mutation.json`. Source: https://stryker-mutator.io/docs/stryker-js/configuration/ | Not settled. |
| Rust | cargo-mutants. Source: https://mutants.rs/in-diff.html | Yes: `--in-diff DIFF_FILE` "tests only mutants that overlap with regions changed in the diff." The diff is a `git diff` output file. Non-Rust files are ignored. | `git diff <base> > diff.txt` then `cargo mutants --in-diff diff.txt`. The flag form is from the docs' description; the exact example line is `not settled`. | `mutants.out/`: `outcomes.json`, `mutants.json`, `caught.txt`, `missed.txt`, `timeout.txt`, `unviable.txt`, `diff/`, `logs/`. Sources: https://mutants.rs/mutants-out.html | Not settled. |
| Java | PIT (pitest). Source: https://pitest.org/quickstart/maven/ | The old `scmMutationCoverage` Maven goal was removed. The git option is in the paid ArcMutate plugin (`pitest-git-plugin`, `from[...]`). Free PIT: not settled for changed-lines. Source for removal: https://groups.google.com/g/pitusers/c/PJ8kqod_8Q8 | `mvn -Ppitest test` (plus `-DextraFeatures` for the git plugin) | Formats: HTML (default), XML, CSV. Source: https://pitest.org/quickstart/maven/ | Not settled. |

### Mutation tools and exit codes

| Tool | Exit non-zero when mutants survive by default? | Exit codes documented |
|---|---|---|
| gremlins | No. `--threshold-efficacy` defaults to 0, "Gremlins never exits with an error." | 0 pass; 1 could not run; 10 efficacy below threshold; 11 mutator coverage below threshold; 12 a status in `--fail-on`; 19 all mutants timed out, errored or not viable; 20 `--diff` changed Go files but none is walked. Source: https://gremlins.dev/latest/usage/commands/unleash/ |
| cargo-mutants | Yes, for missed mutants. | 0 all viable mutants caught; 2 some mutants missed; 3 timeouts; 4 baseline failing; 5 and 6 bad diff; 70 internal error. Source: https://mutants.rs/exit-codes.html |
| Stryker JS | No, unless `thresholds.break` is set. | Default `null` means the build never fails. When set, exit 1 if the overall score is below `break`. Score-based, not per mutant. Source: https://stryker-mutator.io/docs/stryker-js/configuration/ |
| PIT | Threshold only | `mutationThreshold`: "Mutation score threshold at which to fail the build." Source: https://pitest.org/quickstart/maven/ |
| mutmut | not settled | not documented in the fetched pages |

## 3. Exit codes for coverage

| Tool | Non-zero on low coverage? |
|---|---|
| diff-cover | Only with `--fail-under`. Source: https://github.com/Bachmann1234/diff-cover |
| coverage.py | `--fail-under` exists; exit value `not settled` (reporting page unreachable) |
| go test / go tool cover | No threshold flag in the docs. Source: https://go.dev/doc/build-cover |
| Jest | Yes, with `coverageThreshold`. Source: https://jestjs.io/docs/configuration |
| cargo-llvm-cov | Yes, exit 1 with `--fail-under-lines`. Source: https://github.com/taiki-e/cargo-llvm-cov |
| JaCoCo | Yes, with the check goal (`haltOnFailure` default true). Source: https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html |

## 4. What the trial did (`mutate.py`, 2026-12-09)

Source files: `<home>/.i2c/research/idea-to-code/phases-review/evidence-2026-12-09/mutate.py`, `ledger.json`, `check_config.json`, `check_tree.json`.

- The script read the lines that `git diff -U0 HEAD~1 HEAD` marked as added in one Python file, with `HEAD` at commit `456779d`.
- It made one small change per mutant on those lines only: flip a comparison, swap `and` and `or`, flip `True` and `False`, drop a `not`, change a number, negate an `if` or `while` test, or replace a simple statement with `pass`.
- It ran a fixed list of `unittest` modules per file. Exit non-zero counts as killed. Exit 0 counts as survived.
- The unchanged file had to pass first.

Results:

| Target | Added lines | Mutants | Killed | Survived | Run time |
|---|---|---|---|---|---|
| `skills/ledger/ledger.py` | 17 | 17 | 16 | 1 | about 11 min total (baseline 176 s) |
| `skills/setup/check_config.py` | 30 | 9 | 9 | 0 | about 2 min total |
| `maintainer/check_tree.py` | 147 | 77 | 63 | 14 | about 50 min total (baseline 184 s) |

Survivors show where tests are weak. Examples: an `or` to `and` change on a print line in `ledger.py` (line 920 at commit `456779d`); a `0` to `1` change in a `run.fail` call in `check_tree.py` (line 1525 at commit `456779d`); several `if` and `or` changes in the glossary check around lines 2226 to 2231 of `check_tree.py` at commit `456779d`.

Cost: the full run for one large file took about 50 minutes on the test suite as it stood. The mutation step is therefore slow. Any config key that runs it on every verify needs a way to limit it to changed lines and to run in parallel.

## 5. Common form for a config key

A form that fits both kinds of lead:

- a command with a `{base}` placeholder (the base commit);
- the command prints one lead per line as `file:line: message`, or writes a JSON file that the plugin reads.

This is a design option, not a settled fact. Which tools fit directly:

| Tool | Fits directly? | How |
|---|---|---|
| diff-cover (coverage) | Yes, with a diff file | `diff-cover coverage.xml --diff-file=<(git diff {base}...HEAD)`; the console shows uncovered lines with `--show-uncovered`. Source: https://github.com/Bachmann1234/diff-cover |
| gremlins (Go mutation) | Yes | `gremlins unleash --diff {base}`; JSON with `--output`. Source: https://gremlins.dev/latest/usage/commands/unleash/ |
| cargo-mutants (Rust mutation) | Needs a wrapper | Write `git diff {base}...HEAD > file` first, then `--in-diff file`. Source: https://mutants.rs/in-diff.html |
| cargo-llvm-cov, Jest, JaCoCo, coverage.py | Coverage: needs diff-cover | Each writes a report file; diff-cover reads it. Jest `--changedSince` selects tests, not lines. Sources: https://github.com/taiki-e/cargo-llvm-cov, https://jestjs.io/docs/cli, https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html |
| mutmut, Stryker JS, PIT (free) | Needs a wrapper or not possible | No documented git-base option. A wrapper must map changed lines to files or ranges. Stryker `mutate` accepts `file:start-end` ranges. Sources: https://mutmut.readthedocs.io/en/latest/, https://stryker-mutator.io/docs/stryker-js/configuration/ |

Plugin side: the plugin needs one exit-code rule for each kind. Plan a rule that does not depend on the tool's exit code (a tool exits 0 by default). Read the report file instead, and fail only on the threshold the repo sets.

## Gaps

- Go coverage to a diff: no tool named in the docs. Converter tools are `not settled`.
- coverage.py exit code and report details: the reporting page was not reachable.
- mutmut output format and exit codes: not in the fetched pages.
- Stryker JS changed-only option: not found in primary docs.
- PIT changed-only mode: only in the paid ArcMutate plugin per the sources read.
- cargo-mutants: the exact `--in-diff` example line and the `missed.txt` line format were not in the fetched pages.

## One-line answer

Yes for some: diff-cover limits coverage reports to changed lines from a base (using a diff file), gremlins has `--diff <ref>`, and cargo-mutants has `--in-diff <file>`; the rest need a wrapper that writes the diff first, so a config key of the form "command with `{base}`, printing `file:line` per lead" fits most of the tools once a wrapper is added for the mutation tools that lack a diff option.

## Sources

- https://github.com/Bachmann1234/diff-cover
- https://go.dev/doc/build-cover
- https://coverage.readthedocs.io/en/latest/commands/index.html
- https://jestjs.io/docs/configuration
- https://jestjs.io/docs/cli
- https://github.com/taiki-e/cargo-llvm-cov
- https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html
- https://mutmut.readthedocs.io/en/latest/
- https://gremlins.dev/latest/usage/commands/unleash/
- https://mutants.rs/in-diff.html
- https://mutants.rs/exit-codes.html
- https://mutants.rs/mutants-out.html
- https://stryker-mutator.io/docs/stryker-js/configuration/
- https://stryker-mutator.io/docs/stryker-js/command-line/
- https://pitest.org/quickstart/maven/
- https://groups.google.com/g/pitusers/c/PJ8kqod_8Q8

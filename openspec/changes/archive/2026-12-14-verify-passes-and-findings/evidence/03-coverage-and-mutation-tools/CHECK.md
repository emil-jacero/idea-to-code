# Check of the note on coverage of changed lines and mutation tools

Date: 2026-12-13

Checked note: `README.md` in this folder. Every source below was opened during this check, as the published docs page or as the raw file in the tool's repository.

## Claim 1

Claim: diff-cover reads a coverage report (coverage.py XML, Cobertura, JaCoCo, LCOV) and reports only the lines that a diff changed, against a branch given with `--compare-branch` or a diff file given with `--diff-file`.

Source opened:
- diff-cover README, https://github.com/Bachmann1234/diff-cover/blob/main/README.rst
- diff-cover command source, https://github.com/Bachmann1234/diff-cover/blob/main/diff_cover/diff_cover_tool.py

Mark: `confirmed`

Line: The README says the tool "compares an XML coverage report with the output of `git diff`" and "reports coverage information for lines in the diff", takes "Cobertura, Clover or JaCoCo XML format, or LCov format" (coverage.py is listed as a producer), and documents `--compare-branch=origin/release` (default `origin/main`) and `--diff-file=diff.txt`; the source defines both options.

## Claim 2

Claim: gremlins (Go mutation testing) has `--diff <ref>` that limits a run to the code a change touched, and takes a branch or a commit.

Source opened:
- Gremlins docs, "unleash" command, https://gremlins.dev/latest/usage/commands/unleash/
- Gremlins repository, docs source and flag definition, https://github.com/go-gremlins/gremlins/blob/main/docs/docs/usage/commands/unleash/index.md and https://github.com/go-gremlins/gremlins/blob/main/cmd/unleash.go

Mark: `confirmed`

Line: The published page says `--diff` (default empty) runs "tests only for mutants inside code changes between current state and git reference (branch or commit)", with the examples `--diff "origin/main"` and `--diff "b62af323"`, and the docs source adds that the diff runs from the merge base with that ref; the note's quoted words "limits a run to the code a change touched" are a paraphrase, not the docs' text.

## Claim 3

Claim: cargo-mutants (Rust) has `--in-diff <file>` that tests only mutants that overlap the regions a diff file changed.

Source opened:
- cargo-mutants book, "Testing code changed in a diff", https://mutants.rs/in-diff.html
- Its source, https://github.com/sourcefrog/cargo-mutants/blob/main/book/src/in-diff.md

Mark: `confirmed`

Line: "The `--in-diff DIFF_FILE` option tests only mutants that overlap with regions changed in the diff"; the diff carries `b/` prefixes as `git diff` writes them, or none; non-Rust files are ignored, and only code under test is matched, not test code.

## Claim 4

Claim: mutmut (Python), Stryker JS and free PIT (Java) have no documented option to limit mutants to the lines of a git diff from a base.

Source opened:
- mutmut docs, https://mutmut.readthedocs.io/en/latest/
- mutmut command source, 3.x on main, https://github.com/boxed/mutmut/blob/main/src/mutmut/__main__.py
- mutmut command source, 2.5.1, https://github.com/boxed/mutmut/blob/2.5.1/mutmut/__main__.py
- Stryker JS configuration docs, https://stryker-mutator.io/docs/stryker-js/configuration/ (source https://github.com/stryker-mutator/stryker-js/blob/master/docs/configuration.md), options schema https://github.com/stryker-mutator/stryker-js/blob/master/packages/api/schema/stryker-core.json, incremental docs https://github.com/stryker-mutator/stryker-js/blob/master/docs/incremental.md
- PIT Maven quickstart, https://pitest.org/quickstart/maven/
- PIT release notes, https://github.com/hcoles/pitest/blob/master/README.md, and Maven goal source https://github.com/hcoles/pitest/blob/master/pitest-maven/src/main/java/org/pitest/maven/PitMojo.java

Mark: `confirmed`

Line: True for the current releases: mutmut 3 `run` takes only mutant name patterns and `--max-children` (it uses git only to spot changed non-Python files for its cache); the Stryker JS schema has no since, git or diff key (`mutate` takes `file:start-end` ranges, and `incremental` diffs against its own earlier report); PIT 1.18.0 notes "Fully remove deprecated scm maven goal", PitMojo has no git or diff parameter, and the quickstart ties `+GIT(from[...])` to "arcmutate's git integration"; caveat: mutmut 2.x (last 2.5.1) had `--use-patch-file`, "Only mutate lines added/changed in the given patch file", so the claim fails for a repo pinned to mutmut 2.

## Claim 5

Claim: Most coverage and mutation tools exit 0 by default when coverage is low or mutants survive, and exit non-zero only with a threshold option; cargo-mutants is an exception and exits 2 on missed mutants.

Source opened:
- cargo-mutants book, "Exit codes", https://mutants.rs/exit-codes.html (source https://github.com/sourcefrog/cargo-mutants/blob/main/book/src/exit-codes.md)
- Gremlins docs, "unleash" command, https://gremlins.dev/latest/usage/commands/unleash/
- Stryker JS configuration docs, `thresholds`, https://stryker-mutator.io/docs/stryker-js/configuration/
- PIT Maven goal source, https://github.com/hcoles/pitest/blob/master/pitest-maven/src/main/java/org/pitest/maven/PitMojo.java
- diff-cover command source, https://github.com/Bachmann1234/diff-cover/blob/main/diff_cover/diff_cover_tool.py
- coverage.py, "coverage report", https://coverage.readthedocs.io/en/latest/commands/cmd_report.html, and configuration, https://coverage.readthedocs.io/en/latest/config.html
- Jest configuration, https://jestjs.io/docs/configuration
- cargo-llvm-cov README, https://github.com/taiki-e/cargo-llvm-cov/blob/main/README.md
- JaCoCo "check" goal, https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html
- Go, "Coverage profiling support for integration tests", https://go.dev/doc/build-cover
- mutmut command sources, 3.x and 2.5.1, as in claim 4

Mark: `confirmed`

Line: Each threshold is opt-in (diff-cover `fail_under` defaults to 0 and exits 1 below `--fail-under`; coverage.py exits 2 below `--fail-under`; Jest `coverageThreshold` defaults to `undefined`; cargo-llvm-cov exits 1 with `--fail-under-lines`; the JaCoCo check needs `rules`, then `haltOnFailure` is true; gremlins thresholds default to 0, "Gremlins never exits with an error"; Stryker `break: null` means "never let your build fail"; PIT `mutationThreshold` defaults to 0 and `maxSurviving` to -1) and cargo-mutants exits 2, "Found some mutants that were not covered by tests"; nuances: Go cover and mutmut 3 have no threshold option at all (mutmut 3 exits 1 only when the clean test run fails, so survivors give 0), mutmut 2.x exits 2 on survivors by default (a second exception), coverage.py's pages do not state the exit code without `--fail-under`, and gremlins can exit non-zero with no threshold set (12 with `--fail-on`, 19 when no mutant got a verdict, 20 when the `--diff` files are not walked).

## Claim 6

Claim: A value passed as the last word of a command fits diff-cover (`--compare-branch <base>` as a separate word) and gremlins (`--diff <base>`): each tool accepts the option value as a separate word after the option.

Source opened:
- Python docs, argparse, "Option value syntax", https://docs.python.org/3/library/argparse.html
- diff-cover command source, https://github.com/Bachmann1234/diff-cover/blob/main/diff_cover/diff_cover_tool.py, and git diff source, https://github.com/Bachmann1234/diff-cover/blob/main/diff_cover/git_diff.py
- Gremlins docs, "unleash" command, https://gremlins.dev/latest/usage/commands/unleash/, and flag definition, https://github.com/go-gremlins/gremlins/blob/main/cmd/unleash.go

Mark: `confirmed`

Line: diff-cover defines `--compare-branch` as a plain argparse string option (`metavar="BRANCH"`), and argparse says that in "the simplest case, the option and its value are passed as two separate arguments" (an argparse parser built with the same definitions read `coverage.xml --compare-branch b62af323` as `compare_branch='b62af323'`; diff-cover itself was not run, and its README shows only the `=` form); the gremlins docs show the separate-word form directly (`gremlins unleash --diff "origin/main"`), and `--diff` is a string flag with an empty default; side finding: diff-cover passes the value to `git diff` as `{compare_branch}...HEAD`, so git, not diff-cover, reads the base, and a commit hash goes through as any revision would.

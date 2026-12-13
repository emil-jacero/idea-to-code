# Test strategy example: a library published as a package

## Short answer

- A library has eight common kinds of test. Unit, public-API, version-matrix, packaging and semver checks are the core. Property-based, doc and fuzz tests add to them.
- The outside systems are the file system, the network, the package registry and the user's runtime. The sources say little on stand-ins for these. The stand-ins below are judgement.
- Beyond the four fixed criteria, only "irreversible or destructive operation" fits clearly. Availability, safety and privacy fit only some libraries, and no primary source settles them.
- The worked example is in section 6.

## 1 Kinds of test

Sources: 01 README section 2 (Google SWE book ch. 11, Fowler's test pyramid) for the general size and scope model. Everything below is for a library.

| Kind | Runs against | Where and command | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Unit | One function or class, with no outside I/O | Rust: in `src/`, run by `cargo test`. [1] | A wrong result from one piece of code. [1] | How the pieces combine (judgement). | Not settled. Fast in the Rust example (judgement). |
| Property-based | Many generated inputs for one property | Python: Hypothesis tests with the `given` decorator. Run with the test runner. [2] | Inputs the author did not write, including edge cases. [2] | A property the author did not state (judgement). | Runs `max_examples` inputs, default 100. [3] Shrinking and the example database: not settled. |
| Public API | Only the names the library exports, as a caller uses them | Rust: a `tests/` folder at the top of the project, run by `cargo test`. Only library crates have these. [1] | A change that breaks how another crate calls the library. [1][5] | Internal logic (judgement). | Not settled. |
| Doc tests and runnable examples | The code blocks in the docs | Rust: code in doc comments, run by `rustdoc --test` and `cargo test`. [4] Go: `Example` functions with an `// Output:` comment, run by `go test`. [7] | An example in the docs that no longer runs or prints the wrong output. [4][7] | Edge cases the example does not show (judgement). | Compile time is the slow part. Example: 27 s compile, 4 s run in one crate. [4] |
| Test matrix | The whole suite on each supported Python or language version | CI config. Tools: tox [8] and nox [9] run the same suite in one isolated environment per version. | Code that works on one version and fails on another (judgement). | Platforms not in the matrix (judgement). | A full CI run can take up to 20 minutes in one project. [10] |
| Semver check | The new public API against the last published version | CI step. Rust: `cargo semver-checks`, which fetches the previous version from crates.io. [5] | Removed or changed public items. [5] Incompatible changes are MAJOR under the rules. [6] | Some breaking type, generic and lifetime changes are not linted yet. [5] | One tool run per release (judgement). |
| Packaging | The built package, installed into a clean environment | CI step after the build. Python: `python3 -m build`, then install into a new virtual environment. [11] | A package that does not build or install (the install step is the test). [11] Missing files: judgement. | Code paths that the install does not run (judgement). | One build and one install per run (judgement). |
| Fuzzing | Random or changed inputs to an entry point, such as a parser | Go: `func FuzzXxx(*testing.F)` in a `_test.go` file; seeds in `testdata/fuzz/`. [7] OSS-Fuzz runs Atheris harnesses for Python. [12] | Crashes and edge cases that people miss. [7][12] Security holes in parsers. [7] | Bugs that need a specific valid sequence of calls (judgement). | May run forever. The owner chooses the time. [7] |

## 2 Outside systems

Sources: Rust `no_run` for network code [4]; TestPyPI install [11]. Stand-in choices other than these are judgement.

| System | Stand-in |
|---|---|
| The package registry | The real registry in the packaging test, against TestPyPI for a trial install [11]. Judgement for anything else: a local index. |
| The network | A fake server in the test (judgement). Doc examples that need the network use `no_run` so they compile but do not run [4]. |
| The file system | A temporary folder made by each test (judgement). |
| The user's runtime (Python or OS version) | The test matrix, not a stand-in [8][9]. |
| The previous release | The last published version, fetched from the registry, for the semver check [5]. |

The Google order (real first, then fakes, then stubs and mocks) comes from 01 README section 2, citing ch. 13 of the Google book. [13] It is not stated for libraries in the sources read here.

## 3 Not tested

- How callers combine the API. Unit tests and public-API tests check one call at a time (judgement). No source read here names this gap.
- The user's environment beyond the matrix: other OS builds, locales, and installed extras (judgement).
- Breaking changes the semver tool has no lint for, such as some type, generic and lifetime changes. Source: [5].
- Long fuzz runs. The owner decides how long to run them, so a run can end before all bugs are found. Source: [7].
- Network behaviour in doc examples. These compile but do not run. Source: [4].
- Performance over time. Not settled.

## 4 Criteria

- public contract: a change to a public function's result that breaks callers, such as a changed return type or a changed default, must be a MAJOR release. Source: semver rule 8 [6]. This criterion already holds in every repo.
- irreversible or destructive operation: a helper that deletes or overwrites a directory tree the caller names, where a bad path removes user files (judgement).
- availability: a library that must keep a server running, such as a retry or failover helper, where a wrong result stops a service (judgement; not settled for libraries in general).
- safety: a library used in a device or vehicle controller, where a wrong value can harm a person (judgement; not settled for libraries in general).
- privacy: a library that stores or sends personal data, where a logging change could leak it (judgement; not settled as a criterion).

Only the first candidate fits most libraries. The others depend on what the library does.

## 5 Published guides

Hypothesis project, Contributing guide, https://github.com/HypothesisWorks/hypothesis/blob/master/CONTRIBUTING.rst. Read on the page's own text. Sections:

- Contributing
- Just tell me how to make a pull request
- AI Policy
- Ways to Contribute
- Installing from source and testing
- Copyright and Licensing
- The actual contribution (with: Pull request or external package?; The build; Running Tests, with Test Layout and Useful Arguments)

The guide runs tests with `pytest hypothesis/tests/cover/`, and runs the full matrix through tox. It says a full CI run can take up to twenty minutes. It does not mention flaky tests. This is one project's guide, not a general template.

Click (Pallets) CONTRIBUTING: the GitHub page returned 404. Not read. See Gaps.

## 6 Draft of the worked example

Each row carries its source or `judgement`.

```
## Kinds of test
- Unit: one function, no I/O; next to the code; run by the language test command. Catches wrong results. Misses how parts combine. [1] catches; misses = judgement
- Property-based: generated inputs for a stated property; in the test folder. Catches unwritten inputs. Misses unstated properties. [2][3]
- Public API: only exported names, from a test folder outside the source. Catches broken callers. Misses internals. [1][5]
- Doc examples: code in the docs, run as tests; output checked. Catches stale examples. Misses edge cases. [4][7]
- Version matrix: the suite on each supported version via tox or nox. Catches version-specific breaks. Misses unlisted platforms. [8][9] catches; misses = judgement
- Semver check: new API against the last release, in CI. Catches removed items. Misses some type changes. [5][6]
- Packaging: build the package, install into a clean venv, import. Catches a broken build or install. [11]
- Fuzzing: changed inputs to parsers. Catches crashes. Misses specific sequences. [7][12]

## Outside systems
- Package registry: the real registry in the packaging test, or TestPyPI for a trial. [11]
- Network: a fake server in tests (judgement); doc examples use no_run. [4]
- File system: a temporary folder per test (judgement).
- User runtime: the version matrix, not a stand-in. [8][9]
- Previous release: fetched from the registry for the semver check. [5]

## Not tested
- How callers combine the API (judgement).
- Other OS builds and locales outside the matrix (judgement).
- Breaking changes without a semver lint (repo page [5]).
- Fuzz runs past the owner's chosen time (go.dev [7]).

## Criteria of a critical behaviour
- public contract: a changed result that breaks callers needs a MAJOR release [6].
- irreversible or destructive operation: a helper that deletes a tree from a bad path (judgement).
- availability: a retry or failover helper that stops a service when wrong (judgement).
```

Note on section 6: the example is about 40 lines in the form above, with the four sections. Its "Kinds of test" rows use a list here, not a table, to keep it short. The kit can choose the table form.

## Gaps

- Hypothesis: the shrinking and example-database behaviour is not on the pages read. Marked not settled.
- OSS-Fuzz Python: the harness code was not on the page read. The page links to a sample project (ujson) that was not read. Running a harness outside OSS-Fuzz: not settled.
- Click CONTRIBUTING (https://github.com/pallets/click/blob/main/CONTRIBUTING.rst): returned 404. Not read.
- Rust book test chapter intro: did not show the folders; the folder facts come from ch. 11-03.
- tox: the homepage did not state the matrix or fresh-install sentence in the words used; the package-check bullet is quoted as written.
- Python packaging: the tutorial gives the build and TestPyPI install. It does not describe a general packaging test. That part is judgement.
- Test runner docs (pytest, cargo test reference, Go `testing` reference for timing): not read.
- The library row in 01 README section 3 is judgement, with Google ch. 11 as the shape source. It was not re-read here.

## Sources

[1] The Rust Programming Language, ch. 11-03 Test Organization: https://doc.rust-lang.org/book/ch11-03-test-organization.html
[2] Hypothesis, home page: https://hypothesis.readthedocs.io/en/latest/
[3] Hypothesis, tutorial introduction (the `given` decorator, `max_examples`, default 100): https://hypothesis.readthedocs.io/en/latest/tutorial/introduction.html
[4] The rustdoc book, Documentation tests: https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html
[5] cargo-semver-checks, repository README: https://github.com/obi1kenobi/cargo-semver-checks
[6] Semantic Versioning 2.0.0: https://semver.org/
[7] The Go Programming Language, Fuzzing tutorial: https://go.dev/doc/security/fuzz/ ; and the `testing` package: https://pkg.go.dev/testing
[8] tox documentation: https://tox.wiki/en/latest/
[9] nox documentation: https://nox.thea.codes/en/stable/
[10] Hypothesis project, Contributing guide: https://github.com/HypothesisWorks/hypothesis/blob/master/CONTRIBUTING.rst
[11] Python Packaging User Guide, Packaging projects tutorial: https://packaging.python.org/en/latest/tutorials/packaging-projects/
[12] OSS-Fuzz documentation, Python new-project guide: https://google.github.io/oss-fuzz/getting-started/new-project-guide/python-lang/ ; and the home page https://google.github.io/oss-fuzz/
[13] Google, Software Engineering at Google, ch. 13 (as read in 01 README section 2): https://abseil.io/resources/swe-book/html/ch13.html

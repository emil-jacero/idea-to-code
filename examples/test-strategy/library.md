# Test strategy: library published as a package

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Unit | One function or class, with no outside I/O | Beside the code; in Rust, run by `cargo test` | A wrong result from one piece of code | How the pieces combine | Not settled |
| Property-based | Many generated inputs for one stated property | Hypothesis tests with the `given` decorator, run by the test runner | Inputs that the author did not write, edge cases included | A property that the author did not state | Runs 100 inputs by default; the rest is not settled |
| Public API | Only the names that the library exports, as a caller uses them | In Rust, a `tests/` folder at the top of the project, run by `cargo test` | A change that breaks how another crate calls the library | Internal logic | Not settled |
| Doc test | The code blocks in the docs | In Rust, doc comments run by `cargo test --doc`; in Go, `Example` functions with an `// Output:` comment, run by `go test` | An example in the docs that no longer runs or prints the wrong output | Edge cases that the example does not show | Compile time is the slow part; not settled |
| Version matrix | The whole suite on each supported version | tox or nox, with one isolated environment for each version | Code that works on one version and fails on another | Platforms outside the matrix | One full CI run took up to 20 minutes in one project |
| Semver check | The new public API against the last published version | A CI step; in Rust, `cargo semver-checks`, which fetches the previous version from the registry | Removed or changed public items | Some breaking changes of types, generics and lifetimes, which it does not lint yet | One tool run for each release; time not settled |
| Packaging | The built package, installed into a clean environment | A CI step after the build; in Python, `python3 -m build`, then an install into a new virtual environment and an import | A package that does not build or install | Code paths that the install does not run | Not settled |
| Fuzzing | Random or changed inputs to an entry point, such as a parser | In Go, a `FuzzXxx` function in a test file; in Python, Atheris harnesses | Crashes and edge cases that people miss | Bugs that need a specific valid sequence of calls | May run forever; the owner chooses the time |

## Outside systems

| System | Stand-in |
| --- | --- |
| Package registry | The real registry in the packaging test, or its test instance such as TestPyPI for a trial install |
| Network | A fake server in the test; doc examples that need the network are compiled and not run |
| File system | A temporary folder made by each test |
| Runtime of the user, such as the Python version | The version matrix, which is no stand-in |
| Previous release | The last published version, fetched from the registry for the semver check |

## Not tested

- How callers combine the API: unit tests and public API tests check one call at a time.
- The environment of the user beyond the matrix, such as other operating systems, locales and installed extras.
- Breaking changes that the semver tool has no lint for, such as some changes of types, generics and lifetimes.
- Long fuzz runs: the owner decides how long to run them, so a run can end before all bugs are found.
- Network behaviour in doc examples: they compile and do not run.
- Performance over time: not settled.

## Criteria of a critical behaviour

- public contract: a change to the result of a public function that breaks callers, such as a changed return type or a changed default, needs a major release.
- destructive operation: a helper that deletes or overwrites a directory tree that the caller names, where a bad path removes files of the user.

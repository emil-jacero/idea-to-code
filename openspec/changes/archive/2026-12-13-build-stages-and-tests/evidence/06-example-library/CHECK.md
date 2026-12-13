# Check of the note

## Claim 1

Text: A library commonly has unit, public-API, version-matrix, packaging and semantic-version checks, with property-based, doc and fuzz tests beside them.

Lines of the note that state it: the short answer (line 5), the table of section 1 (lines 16 to 23) and the draft of section 6 (lines 80 to 87). Unit cites [1]. Public API cites [1] and [5]. Version matrix cites [8] and [9]. Packaging cites [11]. Semver check cites [5] and [6]. Property-based cites [2] and [3]. Doc tests cite [4] and [7]. Fuzzing cites [7] and [12].

### Sources opened

- [1] https://doc.rust-lang.org/book/ch11-03-test-organization.html
  The page names two kinds of test for a library crate: "_Unit tests_ are small and more focused, testing one module in isolation at a time, and can test private interfaces. _Integration tests_ are entirely external to your library and use your code in the same way any other external code would, using only the public interface". It also says "they can only call functions that are part of your library's public API" and "Only library crates expose functions that other crates can use". This states unit tests and public-API tests. The book calls the public-API tests "integration tests".
- [8] https://tox.wiki/en/latest/
  tox is for "checking your package builds and installs correctly under different environments (such as different Python implementations, versions or installation dependencies)" and for "running your tests in each of the environments with the test tool of choice". This states the version matrix and the build-and-install check of a package.
- [9] https://nox.thea.codes/en/stable/
  "`nox` is a command-line tool that automates testing in multiple Python environments". It also says "For each session, Nox will automatically create an isolated environment with the appropriate Python interpreter". The home page shows no session that runs the same tests on several Python versions.
- [10] https://github.com/HypothesisWorks/hypothesis/blob/master/CONTRIBUTING.rst (the note cites this page for CI time, not for this claim; opened as a check of the matrix)
  The guide of one library project says "Actually running the tests is managed by tox", "`./build.sh check-py311` (etc.) will run most of the test suite against a particular python version" and "The build requires a lot of different versions of python". The page does not use the words "full matrix".
- [11] https://packaging.python.org/en/latest/tutorials/packaging-projects/
  The tutorial builds the package with `python3 -m build`, uploads it to TestPyPI, says "Create a virtual environment and install your package from TestPyPI", then "You can test that it was installed correctly by importing the package." It shows this as a manual trial of one package. It does not call it a CI step.
- [5] https://github.com/obi1kenobi/cargo-semver-checks
  "Lint your crate API changes for semver violations." The quick start says "Lint a new release for SemVer breakage before `cargo publish`" and "Or use as a GitHub Action". It also says "By default, `cargo-semver-checks` uses crates.io to look up the previous version of the crate". This states the semver check for a published crate. The tool is for Rust only.
- [6] https://semver.org/
  The page gives the rule only: "MAJOR version when you make incompatible API changes", and rule 8, "Major version X (X.y.z | X > 0) MUST be incremented if any backward incompatible changes are introduced to the public API." It describes no test or automated check, apart from a regular expression for the version string. The semver check rests on [5] alone.
- [2] https://hypothesis.readthedocs.io/en/latest/
  "Hypothesis is the property-based testing library for Python. With Hypothesis, you write tests which should pass for all inputs in whatever range you describe, and let Hypothesis randomly choose which of those inputs to check - including edge cases you might not have thought about." The example tests a plain function. The page does not say that libraries use it.
- [3] https://hypothesis.readthedocs.io/en/latest/tutorial/introduction.html
  "Property-based testing is a powerful *addition* to unit testing. It is not always a replacement." The code under test is a standalone function (`selection_sort` in `example.py`), not a library or package.
- [4] https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html
  "`rustdoc` supports executing your documentation examples as tests. This makes sure that examples within your documentation are up to date and working." `rustdoc --test` and `cargo test --doc` run them. This states doc tests for the documentation of a crate.
- [7] https://pkg.go.dev/testing
  "Package testing provides support for automated testing of Go packages." "The package also runs and verifies example code." It states that example functions may end with an "Output:" comment. It also defines fuzz tests (`func FuzzXxx(*testing.F)`) as "a testing technique where a function is called with randomly generated inputs to find bugs not anticipated by unit tests." This states doc examples and fuzz tests as tests of a Go package.
- [7] https://go.dev/doc/security/fuzz/
  "Fuzzing is a type of automated testing which continuously manipulates inputs to a program to find bugs." It adds: "Since it can reach edge cases which humans often miss, fuzz testing can be particularly valuable for finding security exploits and vulnerabilities."
- [12] https://google.github.io/oss-fuzz/getting-started/new-project-guide/python-lang/
  "Python fuzzing in OSS-Fuzz depends on Atheris." This shows fuzzing for Python projects.
- [12] https://google.github.io/oss-fuzz/
  OSS-Fuzz is "a free service that runs fuzzers for open source projects". It says "Fuzz testing is a well-known technique for uncovering programming errors in software" and names OpenSSL, a library, as one of these projects.

### Each kind

| Kind | Stated by | For a library |
|---|---|---|
| Unit | [1] | Yes, in a library crate. |
| Public API | [1] | Yes, "only library crates" have them. [5] adds the public API of a crate. |
| Version matrix | [8], [9], [10] | Yes, for a package ([8]) and in one library project ([10]). |
| Packaging | [8], [11] | Yes, "your package builds and installs correctly" ([8]); build, install and import ([11]). |
| Semver check | [5] | Yes, for a crate's API before publishing. [6] gives the rule, not the check. |
| Property-based | [2], [3] | Stated as a kind of test for any Python code, "an addition to unit testing". Not stated for libraries in particular. |
| Doc tests | [4], [7] | Yes, for crate documentation ([4]) and Go packages ([7]). |
| Fuzzing | [7], [12] | Yes, for Go packages ([7]) and open source projects, OpenSSL among them ([12]). |

### Limits

- No source says that a library "commonly" has these kinds, or how often they are used. No source splits them into "core" kinds and kinds "beside them". The word "commonly", the count of eight and the split are the note's own synthesis.
- Property-based testing is stated as a general kind of test that adds to unit tests. No source opened says that it is a test for libraries in particular. It counts here only because library code is code that these tests apply to.
- The packaging check is a manual trial in [11]. Only [8] states it as a check that a tool runs.
- The semver check comes from one Rust tool ([5]). No source opened states a semver check for Python or Go.

### Mark

confirmed: the sources opened state each of the eight kinds as a kind of test that applies to a library. "Commonly" and the core and side split are not stated by any source. Property-based testing is stated for code in general, not for libraries in particular.

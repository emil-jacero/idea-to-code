# Check of the note

Checked on 2026-12-12. Every source was opened with a web fetch tool that returns text extracted from the page. The quotes below are the verbatim text that tool returned.

## Claim 1

> A command-line tool is tested with unit tests and with process-level tests that run the built binary on fixture files and check its output, exit code and written files; testscript, assert_cmd, trycmd, snapbox, Click's CliRunner and bats-core are such tools.

Lines of the note that state it: "Short answer" lines 5 and 7, section 1 lines 15 to 40, and the table in section 6.

### Part A: unit tests for the logic

- https://abseil.io/resources/swe-book/html/ch11.html (Google, Software Engineering at Google, ch. 11). This source is general and not about command-line tools. It says "small tests must run in a single process", "Small tests, regardless of the scope, are almost always faster and more deterministic", and names "around 80% of our tests being narrow-scoped unit tests".
- https://github.com/cli/cli/blob/trunk/docs/testing.md (the testing guide of a real command-line tool). It says "Start with affected-package tests" and "Command suites generally separate constructor tests from run-function tests". It sets the live acceptance tests apart as "not ordinary unit tests or the `integration` tag". So the tool has in-process unit tests next to its other tests.

### Part B: process-level tests that run the built binary on fixture files and check output, exit code and written files

- https://pkg.go.dev/github.com/rogpeppe/go-internal/testscript. It says "A testscript directory holds test scripts with extension txtar or txt run during 'go test'". The `exec` command will "Run the given executable program with the arguments. It must (or must not) succeed". Other commands check the stdout and stderr "from the most recent exec or wait command". `cmp` will "Check that the named files have (or do not have) the same content", and `exists` checks that "Each of the listed files or directories must (or must not) exist". It also says "Each script runs in a fresh temporary work directory tree" and "The command functions will be called in a separate process".
- https://docs.rs/trycmd/latest/trycmd/. A `*.in/` folder "will automatically be picked as the CWD for the command". For a `*.out/` folder, "each file in this directory will be compared to generated or modified files". The exit status is checked with a "`? <status>`" line, and the expected text is compared with stdout and stderr.
- https://raw.githubusercontent.com/BurntSushi/ripgrep/master/tests/util.rs (a real command-line tool's test helpers). The tests run the `rg` executable (doc comment "Returns the path to the ripgrep executable.") through `process::Command::new(rg)` in a folder under `env::temp_dir()`. The helpers check stdout and exit codes: "Runs the command and asserts that it resulted in an error exit code."
- https://github.com/cli/cli/blob/trunk/acceptance/README.md. The acceptance tests "are built on top of the go-internal/testscript package", "which provides a framework for building tests for command line tools", and "`exec gh` commands delegate to a binary set up by `testscript`".

### Part C: each named tool runs a command or a binary in a test and checks output or exit code

- testscript, https://pkg.go.dev/github.com/rogpeppe/go-internal/testscript. Yes: `exec` runs an executable that "must (or must not) succeed", and `stdout`/`stderr` match its output (quotes in Part B).
- assert_cmd, https://docs.rs/assert_cmd/latest/assert_cmd/. Yes: the crate "aims to simplify the process for doing integration testing of CLIs". `Command::cargo_bin(name)` builds the command, and `assert` offers `success`, `failure`, `code`, `stdout` and `stderr`. Example: `.assert().failure().code(42).stdout("hello\n")`.
- trycmd, https://docs.rs/trycmd/latest/trycmd/. Yes: "`trycmd` is a test harness that will enumerate test case files and run them to verify the results". "The first argument is the program to run", and it checks stdout, stderr and the `? <status>` line.
- snapbox, https://docs.rs/snapbox/latest/snapbox/ and https://docs.rs/snapbox/latest/snapbox/cmd/struct.OutputAssert.html. Yes: "`cmd::Command`: Process spawning for testing of non-interactive commands". `OutputAssert` has `success` ("Ensure the command succeeded."), `code` ("Ensure the command returned the expected code.") and `stdout_eq` ("Ensure the command wrote the expected data to `stdout`."). The examples use `Command::new(cargo_bin("snap-fixture"))`.
- Click's CliRunner, https://click.palletsprojects.com/en/stable/testing/. Yes for the check in Part C: the runner is "used to invoke commands as command line scripts", and its `Result` "Captures output data, exit code, optional exception". The example asserts `result.exit_code == 0` and `result.output == 'Hello Peter!\n'`. Qualification: it runs the command inside the test's own Python interpreter, not as the built binary in a separate process. Its docs say "These tools should only be used for testing since they change the entire interpreter state for simplicity."
- bats-core, https://bats-core.readthedocs.io/en/stable/writing-tests.html. Yes: "Bats includes a `run` helper that invokes its arguments as a command, saves the exit status and output into special global variables". "The `$status` variable contains the status code of the command", and `$output` holds stdout and stderr together. The example checks `[ "$status" -eq 1 ]` and `$output`.

### Mark

**confirmed**

Qualification: five of the six tools run a separate process. Click's CliRunner runs the command in-process, by its own docs. It passes the check in Part C (it runs a command and checks output and exit code). But a plan should not call it a process-level tool that runs the built binary. The note itself files it under in-process tests of parsing and help text (section 1).

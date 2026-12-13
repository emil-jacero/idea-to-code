# Test strategy example: command-line tool

## Short answer

- A CLI is tested in two layers: unit tests for logic, and process-level tests that run the built binary on fixture files and check output, exit code and written files.
- Run each test in a fresh temporary folder with the user's home, config and tokens kept out. Stand in for the network and keep the real file system.
- The tools the sources name are testscript (Go), assert_cmd, trycmd and snapbox (Rust), Click's CliRunner (Python) and bats-core (shell).
- Usually left untested: real terminal behaviour, prompts, colour, and shells other than the one a test runs in.
- Critical candidates beyond the four fixed ones: a destructive flag, and data sent off the machine (judgement).

## 1 Kinds of test

Sources for the general test-size and pyramid ideas are in the general note, `evidence/01-test-strategy-templates/README.md`, sections 2 and 3. Not repeated here.

- **Unit tests.** Runs against: functions in the code, in one process.
  - Where: next to the code, run by the language's own test command. The cli/cli search snippet names `go test ./...`, but the contributing guide was not fetched (see Gaps).
  - Catches: parsing and logic errors, fast.
  - Misses: the built binary, its exit codes and its files.
  - Costs: cheap and quick. Source for "small tests are fast and deterministic": Google, Software Engineering at Google, ch. 11, https://abseil.io/resources/swe-book/html/ch11.html (read in the general note).
  - Source for the Go unit-test command: https://github.com/cli/cli/blob/trunk/CONTRIBUTING.md was a 404 on trunk; see Gaps. The Go test command is `not settled` from a primary CLI source.

- **Script tests (process-level).** Runs against: the built binary, on fixture files, checking stdout, stderr, exit code and written files.
  - Where: a `testdata/` folder of script files, run by the test command. testscript: `testscript.Run(t, testscript.Params{Dir: "testdata"})` in a normal Go test; each `.txtar` or `.txt` file is one subtest. Source: https://pkg.go.dev/github.com/rogpeppe/go-internal/testscript
  - Also: bats-core runs `*.bats` files with the `bats` command. Source: https://bats-core.readthedocs.io/en/stable/writing-tests.html
  - Catches: flag wiring, exit codes, file output, the whole path from input to output.
  - Misses: the inside of each function; a failing command stops the script, so later checks do not run.
  - Costs: slower than unit tests. testscript runs each command in a separate process. bats evaluates the test file once per test, so code outside tests runs many times. Cost in time: `not settled` from the sources read.

- **Golden or snapshot output tests.** Runs against: the binary's output text, compared with a stored expected file.
  - Where: trycmd keeps cases as `*.trycmd`, `*.md` or `*.toml` files; snapshots are updated with `TRYCMD=overwrite cargo test`. Source: https://docs.rs/trycmd/latest/trycmd/
  - snapbox: `assert_data_eq!` and `file!` for expected output; updates use the `SNAPSHOTS` variable through `action_env`. Source: https://docs.rs/snapbox/latest/snapbox/
  - Catches: any change in output text, including accidental ones.
  - Misses: whether the change is right. A refreshed snapshot can hide a bug.
  - Costs: cheap to write; flaky when output holds paths, times or random values. trycmd normalises newlines and path separators by default, and has `[..]` and `...` wildcards. Source: the trycmd page above.

- **Argument parsing and help text tests.** Runs against: the parser and the `--help` output, without the real work.
  - Where: Click's CliRunner for Python: `runner.invoke(cli, [...])`. Source: https://click.palletsprojects.com/en/stable/testing/ . In Rust, assert_cmd checks exit status and output. Source: https://docs.rs/assert_cmd/latest/assert_cmd/
  - Catches: renamed or removed flags, wrong exit code on bad input, help drift.
  - Misses: what the command does after parsing.
  - Costs: cheap, in-process. Click's runner "change[s] the entire interpreter state", so it is not a real process (source above).

- **Temporary-folder tests.** Runs against: the binary in a fresh folder with a set environment.
  - Where: ripgrep's `tests/util.rs` builds a folder per test under the system temp directory, sets the working directory to it, removes `RIPGREP_CONFIG_PATH`. Source: https://raw.githubusercontent.com/BurntSushi/ripgrep/master/tests/util.rs . testscript gives each script a fresh `$WORK` folder and `HOME=/no-home`. Source: testscript page above.
  - Catches: leftover state between tests, reliance on the user's config.
  - Misses: the real home folder setup of a user.
  - Costs: setup code per test. Cost in time: `not settled`.

- **OS and shell matrix.** Runs against: the same suite on each operating system.
  - Where: a CI workflow. The cli/cli Go CI runs `go test -count=1 -race -tags=integration ./...` on Linux, Windows and macOS. Source: https://github.com/cli/cli/blob/trunk/docs/testing.md (section "CI and live acceptance tests are different").
  - Catches: path, newline and symlink differences by OS. ripgrep has Windows and Unix symlink code in `tests/util.rs` (source above).
  - Misses: shells other than the one under test. testscript runs "a small script engine ... (not the system shell)" (testscript page above).
  - Costs: CI minutes per OS. Not `settled` beyond that.

## 2 Outside systems

The sources name these systems. The stand-in each source uses is in the right column.

- File system. Stand-in: the real file system, inside a temporary folder that the test owns. Source: cli/cli rule, "Filesystem and Git work must stay in test-owned temporary environments" (https://github.com/cli/cli/blob/trunk/docs/testing.md, section "Isolate effects and observe streams"). ripgrep does the same (util.rs, source above).
- Environment variables and home config. Stand-in: set each one per test, and unset the user's. cli/cli sets `HOME` and `GH_CONFIG_DIR` in acceptance tests (https://github.com/cli/cli/blob/trunk/acceptance/README.md). ripgrep removes `RIPGREP_CONFIG_PATH` (util.rs). The rule "ordinary tests must not use the operator's ... home/configuration" is in the cli/cli testing guide.
- Terminal (stdin and TTY). Stand-in: explicit input and separate streams. Click feeds input with `input=` and emulates prompts (Click testing page). cli/cli: "stdout being a terminal does not imply stdin is interactive" (testing guide). A real terminal is not used by any source read: `not settled`.
- Remote API. Stand-in: a stub registry that fails when a stub is not used. cli/cli uses `httpmock.Registry` and requires `defer reg.Verify(t)` (testing guide, section "HTTP doubles and generated mocks"). The real API is used only in acceptance tests with authorised credentials (acceptance README).
- Keyring and credentials store. Stand-in: none named. cli/cli's rule is that ordinary tests must not touch the keyring (testing guide). The replacement is `not settled`.
- Other programs, such as git. Stand-in: the real program, run in a test-owned folder (cli/cli testing guide, rule above). testscript's `exec` runs the real external program in a separate process (testscript page).

Order of preference (general note, section 2, Google ch. 13, "Prefer Realism Over Isolation", https://abseil.io/resources/swe-book/html/ch13.html): real, then fake, then stub, then mock. The CLI sources above follow that order for the file system and for git. For the network they use a stub registry, because the real service is not allowed in ordinary tests.

## 3 Not tested

- Real interactive prompts and key input. Why: a prompt needs a terminal, and the sources set input in advance (Click input=; testscript has no terminal). Judgement for the reason; the sources say what they do not cover, not why.
- Colour and styling. Why: clig.dev says colour is turned off when stdout or stderr is not a terminal, and checks `NO_COLOR` (https://clig.dev/ , section "Colour and TTY detection"). Tests run with no terminal, so colour output is often not checked. Whether any tool tests colour is `not settled`.
- Real network and live services. Why: cli/cli bans them from ordinary tests and moves them to acceptance tests (testing guide). Judgement: most tool repos keep these out of ordinary runs.
- Shells other than the one in use. Why: testscript runs its own script engine, not the system shell; bats runs in bash only (testscript page; bats page). Judgement.
- Behaviour at real scale, such as very large inputs. Why: `not settled` in the sources read. Judgement: tests use small fixtures for speed.
- Signals and pagers. Why: clig.dev says pagers run only in an interactive terminal (clig section "Colour and TTY detection"); no test source read covers them. `not settled`.

## 4 Criteria

Beyond the four fixed criteria (money, lost data, security, public contract). Candidates for a CLI:

- destructive-operation: a command or flag that deletes or overwrites user files, for example a `clean --all` that removes a folder, or `--force` that skips a prompt. clig.dev says a moderate danger, such as deleting a directory, should prompt, and that without a terminal "require `-f` or `--force`" (https://clig.dev/ , section "Confirmation prompts for destructive actions").
- data-leaves-machine: a flag or command that sends local file content or a token to a remote service, for example an upload of a file to an API. Judgement; no primary source read. `not settled` as a standard category.

Note: exit codes that scripts depend on are a public contract, so the fixed "public contract" criterion covers them. clig.dev says "Scripts depend on them" (https://clig.dev/ , section "The Basics"). A separate criterion would repeat it.

## 5 Published guides

- cli/cli, `docs/testing.md` (https://github.com/cli/cli/blob/trunk/docs/testing.md). Sections: Testing; Local validation; Choose the behavioral seam; Isolate effects and observe streams; HTTP doubles and generated mocks; CI and live acceptance tests are different.
- cli/cli, `acceptance/README.md` (https://github.com/cli/cli/blob/trunk/acceptance/README.md). Covers testscript scripts, the `acceptance` build tag, fixture modes, `defer` cleanup and debug variables. No section headings were returned by the summary read; the content is as listed in the summary.
- ripgrep has no testing guide in the sources read. Its test layout is read from `tests/` (file names, `tests/util.rs`): https://github.com/BurntSushi/ripgrep/tree/master/tests . Its CHANGELOG does not describe tests (https://github.com/BurntSushi/ripgrep/blob/master/CHANGELOG.md).

## 6 Draft of the worked example

Source tags: [G11] Google ch. 11; [G13] Google ch. 13; [CC] cli/cli testing guide; [CA] cli/cli acceptance README; [RG] ripgrep tests/util.rs; [TS] testscript page; [CL] Click testing page; [TC] trycmd page; [CG] clig.dev; [J] judgement.

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Unit [G11] | functions, one process | next to the code, language test runner | logic errors, fast | the built binary | cheap |
| Script test [TS] | built binary, fixture files | `testdata/`, run by the test command | flags, exit codes, files written | function internals | slower, a process per run |
| Golden output [TC] | output text | expected-output files, update by flag | unexpected output change | a wrong but refreshed snapshot | flaky if paths or times appear |
| Help and parsing [CL] | parser and help text | in-process runner, `--help` snapshot | renamed flags, help drift | behaviour after parsing | cheap |
| Temp folder [RG] | binary in a fresh folder | per-test folder, unset user config | leftover state, config leaks | the user's real setup | setup code per test |
| OS matrix [CC] | the suite on each OS | CI matrix | path and newline differences | other shells [TS] | CI minutes per OS |

## Outside systems

| System | Stand-in |
|---|---|
| File system [CC] | real, in a test-owned temporary folder |
| Environment and home config [RG] [CA] | set per test, user config unset |
| Terminal [CL] [CC] | explicit input and separate streams; no real terminal |
| Remote API [CC] | stub registry that fails on unused stubs; real only in acceptance |
| Keyring [CC] | none; not touched in ordinary tests (`not settled` for a replacement) |
| Other programs, such as git [CC] [TS] | the real program, in a test-owned folder |

## Not tested

- Real prompts and key input: a prompt needs a terminal the tests do not have. [J]
- Colour output: colour is off without a terminal, so tests rarely check it. [CG]
- Live network and services: kept out of ordinary runs. [CC] [J]
- Shells other than the one under test: testscript uses its own engine. [TS] [J]
- Large inputs at real scale: not settled. [J]

## Criteria of a critical behaviour

- destructive-operation: a command or flag that deletes or overwrites user files, such as a clean command or a force flag. [CG]
- data-leaves-machine: a command that sends local files or a token to a remote service. [J]

## Gaps

- The cli/cli CONTRIBUTING.md and docs/working-with-the-codebase.md returned 404 on the trunk branch (two URLs tried, once each). The cli/cli testing guide and acceptance README were read through the search result and a fetch; their text is as summarised.
- The Go unit-test command for cli/cli is `not settled`, because the contributing guide was not read.
- Tool costs in time and flakiness: `not settled` for testscript, bats, trycmd and snapbox. The sources do not state them.
- Shell coverage beyond bats (bash) and testscript: `not settled`.
- Which OS each ripgrep CI job runs: not read. ripgrep's CI configuration was not fetched.
- The Click page was summarised with `isolated_filesystem` deprecated; the summary is from the page as read.
- The fetch tool gives summaries, not raw text. Quotes in this note are as reported in those summaries; the wording should be checked against the page before it is copied into any template.
- Google ch. 11 and ch. 13 are cited from the general note, which read them; they were not re-read here.

## Sources

Read on 2026-12-12 unless noted. Each source is primary (a tool's docs or a project's own repo) except where marked.

- testscript (go-internal), package docs: https://pkg.go.dev/github.com/rogpeppe/go-internal/testscript
- assert_cmd (docs.rs): https://docs.rs/assert_cmd/latest/assert_cmd/
- trycmd (docs.rs): https://docs.rs/trycmd/latest/trycmd/
- snapbox (docs.rs): https://docs.rs/snapbox/latest/snapbox/
- Click, testing guide: https://click.palletsprojects.com/en/stable/testing/
- bats-core, writing tests: https://bats-core.readthedocs.io/en/stable/writing-tests.html
- Command Line Interface Guidelines: https://clig.dev/
- cli/cli, testing guide: https://github.com/cli/cli/blob/trunk/docs/testing.md
- cli/cli, acceptance README: https://github.com/cli/cli/blob/trunk/acceptance/README.md
- ripgrep, tests directory: https://github.com/BurntSushi/ripgrep/tree/master/tests
- ripgrep, tests/util.rs: https://raw.githubusercontent.com/BurntSushi/ripgrep/master/tests/util.rs
- ripgrep, CHANGELOG (checked, no test layout): https://github.com/BurntSushi/ripgrep/blob/master/CHANGELOG.md
- Google, Software Engineering at Google, ch. 11 and 13 (read in general note): https://abseil.io/resources/swe-book/html/ch11.html ; https://abseil.io/resources/swe-book/html/ch13.html
- General note: evidence/01-test-strategy-templates/README.md

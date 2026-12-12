# Test strategy: command-line tool

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Unit | Functions of the code, in one process | Beside the code, run by the test command of the language | Parsing and logic errors, fast | The built binary, its exit codes and its files | Cheap; small tests are almost always faster and more deterministic |
| Script test | The built binary, on fixture files | A `testdata/` folder of script files, run by testscript in Go; `*.bats` files run by bats-core | Flag wiring, exit codes, output and written files | The inside of each function; a failing command stops the script | Slower than unit tests, with a separate process for each command; time not settled |
| Golden output | The output text of the binary, compared with a stored expected file | trycmd case files, updated with `TRYCMD=overwrite cargo test`; snapbox in Rust | Any change in the output text, accidental ones included | Whether the change is right; a refreshed snapshot can hide a bug | Cheap to write; flaky when the output holds paths, times or random values |
| Parsing and help test | The parser and the help output, without the real work | Click's CliRunner in Python, which runs the command in the interpreter of the test; assert_cmd in Rust, which runs the binary | Renamed or removed flags, a wrong exit code on bad input, help drift | What the command does after parsing | Cheap; CliRunner changes the state of the whole interpreter, so it is no real process |
| Temporary-folder test | The binary in a fresh folder with a set environment | A folder for each test under the system temp directory, with the user's config unset | State left between tests, and reliance on the config of the user | The real home folder of a user | Set-up code for each test; time not settled |
| OS matrix | The same suite on each operating system | A CI workflow that runs the tests on Linux, Windows and macOS | Differences of paths, newlines and symlinks between systems | Shells other than the one under test | CI minutes for each system |

## Outside systems

| System | Stand-in |
| --- | --- |
| File system | The real file system, in a temporary folder that the test owns |
| Environment variables and home config | Set for each test, with the user's own unset |
| Terminal | Explicit input and separate streams; no real terminal |
| Remote API | A stub registry that fails when a stub is not used; the real API only in acceptance tests with authorised credentials |
| Keyring and credentials store | No stand-in settled; ordinary tests must not touch it |
| Other programs, such as git | The real program, run in a folder that the test owns |

## Not tested

- Real interactive prompts and key input: a prompt needs a terminal, and the tests set the input in advance.
- Colour and styling: colour is turned off when the output is not a terminal, so tests rarely check it.
- The real network and live services: ordinary tests keep them out, and acceptance tests hold them.
- Shells other than the one in use: testscript runs its own script engine, not the system shell, and bats runs in bash.
- Behaviour at real scale, such as very large inputs: not settled.
- Signals and pagers: not settled.

## Criteria of a critical behaviour

- destructive operation: a command or flag that deletes or overwrites files of the user, such as a clean command or a force flag.
- public contract: the exit codes that scripts depend on.
- data leaves the machine: a command that sends local file content or a token to a remote service.

---
name: library-check
description: Fetch the public facts of a library and write its library sheet. Use before the design depends on a library that the repo does not use yet, or on a new version of one.
---

# The library check

`library_check.py` fetches the public facts of one library from deps.dev, from the vulnerability database OSV and, for `pypi`, `npm` and `go`, from the registry of the system. It writes the library sheet, `sheet.md`, and the facts, `facts.json`.

## Run the script

`library_check.py` stands for the full path of the file beside this SKILL.md, in the folder of this skill. The harness shows that folder when it loads the skill. Run `python3` with that path, from the repo that holds the work. It needs `python3` only: no other library and no key.

```sh
python3 library_check.py --system pypi --name rsa --version 4.9.1 --out "<result folder>"
python3 library_check.py --system go --name github.com/google/uuid --out "<result folder>"
python3 library_check.py --system npm --name is-number --version 7.0.0 --out "<result folder>" --answers "<saved answers>" --today 2018-08-01
```

- `--system` is `cargo`, `go`, `maven`, `npm`, `nuget`, `pypi` or `rubygems`.
- `--name` is the name as the registry writes it. For `go` it is the module path. For `maven` it is the group and the artifact with a colon between them.
- `--version` is optional. With none, the script takes the latest version, says so on the sheet, and `version_taken` in `facts.json` is `true`.
- `--out` is the folder of the result: `sheet.md`, `facts.json` and the folder `answers/`, one saved answer for each call. Choose a folder outside the repo, or a place that the repo ignores.
- `--today` is the day of the check as `YYYY-MM-DD`. With none, it is the day of the call.
- `--answers` names a folder of saved answers. The script then calls no service. `--help` lists the options.

Exit codes:

- Exit 0: the sheet is written, with or without a `FLAG` line. A flag marks a bad fact and never changes the exit code.
- Exit 1: the library, or only its version, was not found. The first lines of the sheet say which service does not know it. For `pypi`, `npm` and `go` the registry decides; for every other system deps.dev decides. OSV never decides.
- Exit 2: the call is wrong, and no sheet is written. Fix the call.
- Exit 3: a service gave no answer in time, or answered with an error. The sheet names the service, and each fact of it reads `unknown`. A silent service is never a missing library: run the check again later, and state the unknown facts as unknown wherever the sheet is used.

A fact that the script does not read for a system reads `not read`. A fact that no service gave reads `unknown`. Neither gets a flag.

### What leaves the machine

Each call holds the system, the name and the version of the library, and the client name `library-check`. No other text of the repo, of the project or of the person leaves the machine. A check makes at most eight calls and waits at most 20 seconds for each. With `--answers` nothing leaves the machine.

### Save new answers for the fixtures

The tests of the script replay saved answers, in `maintainer/fixtures/library-check/`, one folder for each case.

1. Run the script with no `--answers`, on a public library, with an `--out` outside the repo.
2. Copy `<out>/answers/` to `maintainer/fixtures/library-check/<system>-<name>-<version>/`.
3. Replace each name and each mail address of a person in the files with a neutral value such as `maintainer-1` and `redacted`. Keep each file as JSON with the four keys `url`, `request`, `status` and `body`, and keep the count of maintainers.
4. For a service that gave no answer in the case, leave its file out.

A saved answer counts only when its `url` and its `request` equal what the script would send, so change neither.

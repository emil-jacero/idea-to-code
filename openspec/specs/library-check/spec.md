# library-check Specification

## Purpose

The library check gathers the public facts of a library that a plan adds or changes, before the owner decides on it. A script fetches what a machine can fetch, a reader judges what a script cannot, and the result is one library sheet that goes with the question to the owner.

## Requirements

### Requirement: A script fetches the public facts of a library
The plugin SHALL hold a script, `library_check.py`, in the folder of the skill `library-check`. A call SHALL name a package system, the name of a library and a folder for the result, and MAY name a version. The script SHALL write the facts as `facts.json` and the library sheet as `sheet.md` into that folder. It SHALL need only Python, no other library and no key.

#### Scenario: A library that exists
- **WHEN** a session runs the script for the system `pypi`, a name and a version that the registry knows
- **THEN** the exit code is 0, and the folder of the result holds `facts.json` and `sheet.md`

#### Scenario: A wrong call
- **WHEN** a session runs the script with the system `conda`
- **THEN** the exit code is 2, and the folder of the result holds no sheet

### Requirement: A call with no version takes the latest
With no version in the call, the script SHALL take the version that the registry gives as the latest, and the sheet SHALL say which version the script took.

#### Scenario: No version is named
- **WHEN** a session runs the script for a name with no version
- **THEN** the sheet names the version that the registry gives as the latest, and says that the script took it

### Requirement: The script covers seven package systems
The package system SHALL be one of `cargo`, `go`, `maven`, `npm`, `nuget`, `pypi` and `rubygems`. For every system the script SHALL fetch the facts of the service deps.dev and of the vulnerability database OSV. For `pypi`, `npm` and `go` it SHALL also fetch the facts of the registry of that system. It SHALL send to a service only the system, the name and the version of the library.

#### Scenario: A Go module
- **WHEN** a session runs the script for the system `go` and a module that the Go module proxy knows
- **THEN** the sheet holds the date of the version and the source repository that the proxy gives

#### Scenario: A system with no registry of its own in the script
- **WHEN** a session runs the script for the system `cargo`
- **THEN** the sheet holds the facts of deps.dev and of the vulnerability database, and says that the facts of the registry were not read

### Requirement: A name that the registry does not know is reported as such
When the registry of the system does not know the name or the version, the script SHALL exit 1, and the sheet SHALL say in its first lines that the library was not found and in which service. For `pypi`, `npm` and `go` the registry of the system SHALL decide; for every other system deps.dev SHALL decide. An answer of the vulnerability database SHALL never count as proof that a library exists.

#### Scenario: An invented name on PyPI
- **WHEN** a session runs the script for the system `pypi` and a name that the registry answers with not found
- **THEN** the exit code is 1, and the sheet says that the registry does not know the name

#### Scenario: An invented Go module
- **WHEN** a session runs the script for the system `go` and a module that the Go module proxy answers with not found
- **THEN** the exit code is 1

#### Scenario: A version that does not exist
- **WHEN** a session runs the script for a name that the registry knows and a version that it does not hold
- **THEN** the exit code is 1, and the sheet names the version as not found

### Requirement: A library that only its registry knows is still checked
Where the registry of the system knows a library and deps.dev does not, the script SHALL write the sheet with each fact of deps.dev as unknown, SHALL say that deps.dev does not know the library, and SHALL exit 0.

#### Scenario: A module that deps.dev does not know yet
- **WHEN** the Go module proxy knows a module and deps.dev answers with not found
- **THEN** the exit code is 0, and the sheet says that deps.dev does not know the module

### Requirement: A service that gives no answer is not a missing library
When a service gives no answer in time, or answers with an error that is not a not found, the script SHALL exit 3. The sheet SHALL mark each fact of that service as unknown and SHALL name the service. The script SHALL never report a library as not found because a service gave no answer. A not found of the registry SHALL win over another service that gave no answer.

#### Scenario: The vulnerability database gives no answer
- **WHEN** the registry and deps.dev answer and the vulnerability database does not
- **THEN** the exit code is 3, and the sheet says that the known vulnerabilities are unknown

#### Scenario: The registry gives no answer
- **WHEN** the registry of the system gives no answer
- **THEN** the exit code is 3, and the sheet does not say that the library was not found

#### Scenario: An invented name and a silent service
- **WHEN** the registry answers with not found and the vulnerability database gives no answer
- **THEN** the exit code is 1, and the sheet says that the registry does not know the name

### Requirement: The library sheet has five groups
The sheet SHALL open with the system, the name, the version and the day of the check, and SHALL hold five groups in this order: real and the one meant, maintained, safe, comes with it, and used by others. Each group SHALL list its facts with their values, and a fact that no service gave SHALL read as unknown. The first group SHALL hold a line for a look-alike name, which the reader fills.

#### Scenario: The five groups
- **WHEN** the script has written the sheet of a library that exists
- **THEN** the sheet holds the five groups in order, with the date of the last release, the licence, the known vulnerabilities of the version and the number of its own dependencies, and the line of the look-alike name reads `for the reader`

### Requirement: A bad fact is a flag and no stop
The sheet SHALL mark a fact with the word `FLAG` and the source of its limit in five cases: the last release is older than 12 months on the day of the check; the registry names one maintainer only; the chosen version has a known vulnerability; the library declares no licence; the chosen version is withdrawn or deprecated by its publisher. A flag SHALL NOT change the exit code. A call MAY name the day of the check; with none, the script SHALL take the day of the call.

#### Scenario: A version with a known vulnerability
- **WHEN** the vulnerability database names a vulnerability for the chosen version
- **THEN** the sheet flags the fact and names the id of the vulnerability, and the exit code is 0

#### Scenario: An old release
- **WHEN** the last release of a library is 13 months before the day of the check that the call names
- **THEN** the sheet flags the date of the last release

#### Scenario: One maintainer
- **WHEN** the registry of npm names one maintainer for a package
- **THEN** the sheet flags the number of maintainers, and the exit code is 0

#### Scenario: No declared licence
- **WHEN** neither the registry nor deps.dev gives a licence for the version
- **THEN** the sheet flags the licence

#### Scenario: A withdrawn version
- **WHEN** the registry says that the publisher withdrew or deprecated the chosen version
- **THEN** the sheet flags the fact and gives the reason of the publisher where the registry holds one

#### Scenario: A library with no bad fact
- **WHEN** no fact of a library meets one of the five cases
- **THEN** the sheet holds no flag

### Requirement: Saved answers replay a check
The script SHALL save each answer of a service into the folder `answers/` of the result, with the address that it called and the text that it sent. A call that names a folder of saved answers SHALL read each answer from that folder and SHALL make no call to a service. A saved answer that is missing, or whose address or sent text differs from what the script would send, SHALL count as a service that gave no answer.

#### Scenario: A check from saved answers
- **WHEN** a session runs the script with the folder of saved answers of an earlier check and the same day of the check
- **THEN** the sheet equals the sheet of that check, and the script makes no call to a service

#### Scenario: A missing saved answer
- **WHEN** the folder of saved answers holds no answer of the vulnerability database
- **THEN** the exit code is 3, and the sheet says that the known vulnerabilities are unknown

#### Scenario: A saved answer for another address
- **WHEN** the saved answer of deps.dev holds an address with one more value than the system, the name and the version
- **THEN** the exit code is 3, and the sheet says that the facts of deps.dev are unknown

### Requirement: A reader judges what a script cannot
For a library that is new to the repo, the session SHALL start one reader after the script. The reader SHALL look for a look-alike name that is more popular, SHALL read how the project handles security reports, and SHALL say for each flag of the sheet whether it is real. It SHALL write its findings as `reader.md` beside the sheet. For a changed version of a library that the repo has, the session SHALL run the script only.

#### Scenario: A library that is new to the repo
- **WHEN** a plan wants a library that no dependency file of the repo names
- **THEN** the folder of the check holds `sheet.md` and `reader.md`, and `reader.md` holds one line for each flag of the sheet

#### Scenario: A changed version
- **WHEN** a plan changes the version of a library that the repo already has
- **THEN** the folder of the check holds `sheet.md` and no `reader.md`

### Requirement: The library check is side work of Program design
The session SHALL run the library check as side work of the level Program design, in a folder of the evidence of the run, before it puts the question on the library to the owner. The question SHALL carry the sheet, and the session SHALL say for each flag whether it holds it to be real.

#### Scenario: The sheet goes with the question
- **WHEN** the session asks the owner whether a new library may be added
- **THEN** the question names the sheet of that library, and the entry of the question names the folder of the check as its evidence

### Requirement: With side steps off the library check does not run
When side steps are off in the config file of the repo, the session SHALL NOT call the script, and the question on the library SHALL say that the check did not run.

#### Scenario: Side steps are off
- **WHEN** side steps are off in the config file of the repo, and a plan wants a new library
- **THEN** the session makes no call of the script, and the question to the owner says that the library was not checked

### Requirement: A private library is not sent to a public service
The session SHALL NOT call the script for a library that the owner names as private, or for which the config of the package manager in the repo names a registry of its own. The plan SHALL list such a library with the words that it was not checked.

#### Scenario: A library that the owner names as private
- **WHEN** the owner names a library of a plan as private
- **THEN** the session makes no call of the script for it, and the Libraries section of the design says that it was not checked

#### Scenario: A repo with a registry of its own
- **WHEN** the config of the package manager in the repo names a registry of its own for the scope of a library
- **THEN** the session makes no call of the script for that library

# Check of the note

## Claim 1

> CUE validates data against schemas with cue vet and checks that values are concrete with cue vet -c; Pkl and KCL have built-in test commands, and the Jsonnet docs describe none.

Lines of the note that state it: Short answer (line 5), section 1.1 (lines 16 to 19), section 1.6 (lines 61 to 63), Gaps (line 149).

### Part: CUE validates data against schemas with `cue vet`

- Source opened: https://cuelang.org/docs/reference/command/cue-help-vet/
- What it says: "The vet command validates CUE and other data files." By default "each file is checked against the root of the loaded CUE", and "the -d flag" selects "a schema at a particular expression instead"; the `-d` row reads "expression to select schema for evaluating values in non-CUE files." Inputs can be JSON, YAML, TOML or text files.

### Part: `cue vet -c` checks that values are concrete

- Source opened: https://cuelang.org/docs/reference/command/cue-help-vet/
- What it says: the `-c, --concrete` row reads "require the evaluation to be concrete, or set -c=false to allow incomplete values."
- Note: the same page says "By default, vet ensures that the result of validation is concrete", so the current `cue vet` checks concreteness without `-c`, and `-c=false` turns it off. The claim holds, but a plan should not read it as "without `-c`, concreteness is not checked."

### Part: Pkl has a built-in test command

- Sources opened: https://pkl-lang.org/main/current/pkl-cli/index.html and https://pkl-lang.org/blog/testing-in-pkl.html
- What they say: the CLI reference gives the synopsis "pkl test [<options>] [<modules>]" and the description "Evaluate the given `<modules>` as _tests_, producing a test report and appropriate exit code." The blog says "Pkl provides tooling for writing and running tests" and that test modules amend `pkl:test`.

### Part: KCL has a built-in test command

- Source opened: https://kcl-lang.io/docs/tools/cli/kcl/test
- What it says: `kcl test` is the KCL CLI's test command, "a simple testing framework to test KCL code". It runs files that match "*_test.k" with "test functions that starts with "test_*"", and prints PASS or FAIL for each test.

### Part: the Jsonnet docs describe no test command

- Source the note cites, opened: https://jsonnet.org/learning/tutorial.html
- What I looked for: the words "test", "unit", "golden", "expected" and "assert", and any named test runner or test command.
- What it says: none of "test", "unit", "golden" or "expected" appears. "assert" appears only as a language construct, for example "To assert a condition before an expression: `assert "foo";`". No test runner or test command is named.
- Other Jsonnet docs pages opened, found on jsonnet.org:
  - https://jsonnet.org/learning/tools.html : the tools bundled with the binaries are the formatter (`jsonnetfmt`) and the linter (`jsonnet-lint`); neither is a test command. The page lists the Bazel rules from rules_jsonnet, among them "jsonnet_to_json_test", without describing them. That is a rule of a separate Bazel project, not a test command of Jsonnet.
  - https://jsonnet.org/ref/stdlib.html : `std.assertEqual(a, b)`: "Ensure that `a == b`. Returns `true` or throws an error message." This is an assertion function. The page has no section on testing and names no test runner.
- Caveat: "describe none" holds for a test command of Jsonnet itself. The docs do name one test rule from an outside build tool (Bazel's `jsonnet_to_json_test`) and give no description of it.

### Mark

confirmed

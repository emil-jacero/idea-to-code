# Test strategy example: a configuration language model

## Short answer

- A CUE model is tested by validating data against schemas (`cue vet`), by checking that values are concrete (`cue vet -c`, `cue eval -c`), and by diffing the exported output (snapshots). Pkl and KCL have built-in test commands. Jsonnet has none that its docs describe.
- The outside systems are the consumer of the generated files (for example the Kubernetes API) and the schema modules the model imports. The real consumer in dry-run mode fits first. A pinned copy of the schema module fits second.
- The usual gaps are the semantic meaning of values and the behaviour of the consumer tool.
- Four criteria beyond the fixed four fit: a default value that changes every output, a generated file that a deploy tool applies, a schema that lets an unsafe value through, and an irreversible change such as a pruned resource.

## 1 Kinds of test

Section 2 and section 3 of the general note (`evidence/01-test-strategy-templates/README.md`) give the general test-size and pyramid models. This section applies them to a configuration model.

### 1.1 Validation of data against a schema

- Runs against: data files (YAML, JSON) checked against the CUE schema at the root of a file, or against a schema chosen with `-d`.
- Where: no fixed folder is named by the docs. Commands run from the module root. The CUE module is marked by `cue.mod/module.cue`. Source: https://cuelang.org/docs/reference/modules/
- Command: `cue vet <data> <schema>`, with `-c` to require concrete values. Source: https://cuelang.org/docs/reference/command/cue-help-vet/ . The docs say the command "is silent when it succeeds; otherwise it reports any errors found." The docs give no exit-status values; exit codes are `not settled`.
- Catches: data that breaks a constraint; a missing field, when `-c` is on, because "by default, vet ensures that the result of validation is concrete."
- Misses: a value that is valid but wrong for the system; a schema that is too loose. Source for the second point: judgement.
- Costs: cheap. It runs in one process with no network. Source for the timing: judgement.

### 1.2 Tests of the schema with good and bad fixtures

- Runs against: the schema, with a set of valid and invalid example files.
- Where: judgement. The CUE docs name no fixture layout. A Rust project (cuenv-core) uses `tests/fixtures/valid` and `tests/fixtures/invalid` and runs the CUE CLI over them, but its file was seen only in a search summary; it is a lead. https://docs.rs/crate/cuenv-core/0.1.1/source/tests/schema_conformance.rs
- Command: `cue vet` on each fixture, in a test script or a CI step. The exact form is judgement.
- Catches: a schema that rejects a good file, or accepts a bad file.
- Misses: the fixtures only show what the author thought of.
- Costs: low. Each fixture is one file. A `cue vet` call per file adds start-up time. Source for the cost: judgement.

### 1.3 Tests of the CUE tool itself (module authors)

This kind matters only to a repo that ships CUE tools. It is not common in a model repo.

- Runs against: the `cue` binary, with script files.
- Where: `cmd/cue/cmd/testdata/script/` in the cue-lang/cue repo, with files named `*.txtar`, for example `cmd_*.txtar`, `def_jsonschema.txtar`. Source: https://github.com/cue-lang/cue/tree/master/cmd/cue/cmd/testdata/script . The file names were read from a listing page; the file contents were not read.
- Catches: regressions in the command. Misses: a model's own values. Costs: `not settled` for speed.

### 1.4 Golden tests of the exported output (snapshot tests)

- Runs against: the exported output of the whole model, `cue eval -c ./...` or `cue export`.
- Where: a snapshot file kept in the repo or made in a test step. The cue-by-example tutorial writes `snapshot` and `snapshot2` files and diffs them. Source: https://github.com/cue-labs/cue-by-example/blob/main/003_kubernetes_tutorial/README.md
- Command: `cue eval -c ./... > snapshot`, then `diff`. The tutorial's commands are cited above.
- Catches: any change to a generated value, including a changed default. It shows a refactor changed no output (the tutorial's rule: `diff -wu snapshot snapshot2 | wc -l` prints 0).
- Misses: whether the new output is correct. A snapshot taken from a wrong output locks the wrong value in.
- Costs: cheap to run. Each change of an output needs a review of the diff. Source for the review cost: judgement.

Pkl has the same kind built in. Its expected output is kept in a `pkl-expected.pcf` file next to the test. The blog says the expected value is "written to a sibling file that ends in `pkl-expected.pcf`." Source: https://pkl-lang.org/blog/testing-in-pkl.html . The CLI reference gives `--overwrite` ("Force generation of expected examples") and exit code 10 when only expected files were written. Source: https://pkl-lang.org/main/current/pkl-cli/index.html

### 1.5 Checks of the generated file by the tool that consumes it

- Runs against: the generated file, as the consumer reads it.
- Where: in a CI step next to the model. The cue-by-example tutorial runs `kubectl create --dry-run=client -f -` on the stream of objects through a workflow command (`create_tool.cue`). Source: https://github.com/cue-labs/cue-by-example/blob/main/003_kubernetes_tutorial/README.md . The docs of `cue cmd` say the command "executes the named workflow command for each of the named instances" and that workflow commands live in files "ending in `_tool.cue`." Source: https://cuelang.org/docs/reference/command/cue-help-cmd/
- Catches: a file the consumer rejects, a field name the consumer does not know.
- Misses: a valid file that the consumer treats in a wrong way. A dry run does not apply anything.
- Costs: needs the consumer tool installed and a reachable server for a server-side dry run. Source for the cost: judgement.

### 1.6 Kinds in other languages

- Pkl: `pkl test` runs test modules that extend `pkl:test`. Facts are boolean assertions; examples are compared to expected values. Source: https://pkl-lang.org/blog/testing-in-pkl.html and https://pkl-lang.org/main/current/pkl-cli/index.html . Runs against: the module. Where: `not settled` (the blog gives a folder named `examples` in its example only). Catches: a false fact, a changed example. Misses: what the consumer does. Costs: `not settled`.
- KCL: `kcl test` runs each lambda named `test_*` in a `*_test.k` file. Each test prints PASS or FAIL. Source: https://kcl-lang.io/docs/tools/cli/kcl/test . Catches: a failed `assert`. Also a check of an error message, with `runtime.catch`. Misses: `not settled`. Costs: `not settled`.
- Jsonnet: the tutorial uses `assert` as a language feature that raises an error. It names no test runner and no golden-file rule. Source: https://jsonnet.org/learning/tutorial.html . Test runner: `not settled`.
- Dhall: `not settled` (not researched in this run).

## 2 Outside systems

| System | What the model depends on it for | Stand-in, in order of preference |
|---|---|---|
| The consumer of the generated files (Kubernetes API server, CI runner, Terraform) | Accepts or rejects the output | 1. The real consumer in dry-run or validation mode (`kubectl create --dry-run=client`, source above). 2. A pinned copy of the consumer's schema, used with `cue vet`. 3. A stub that checks only the shape. |
| Kubernetes type definitions (upstream Go types imported with `cue get go`) | Field types of the generated objects | 1. The imported module at a pinned version. 2. A local copy of the types. Source for `cue get go`: the cue-by-example tutorial above. |
| A CUE module imported from a registry (`CUE_REGISTRY`) | Shared schemas and definitions | 1. The real module at a minimum version. The docs say `v` is "the minimum required version of the module" and that "the build list is not saved in a 'lock' file." Source: https://cuelang.org/docs/reference/modules/ 2. A local copy in the same module tree. Note: because no lock file records the chosen versions, a copy is the only way to make a test fixed. Judgement for the choice. |

The order of preference (real, fake, stub, mock) is from Google, "Prefer Realism Over Isolation": https://abseil.io/resources/swe-book/html/ch13.html (cited in the general note, section 2). A CUE model has few mocks: the data is plain, so a stub is rarely needed. Judgement.

## 3 Not tested

- The meaning of a value. A schema checks shape and range; it does not check that a replica count suits the load. Why: the schema does not know the intent. Judgement.
- The behaviour of the consumer after it accepts a file, such as a rollout or a resource that a controller later changes. Why: the model repo does not run the consumer. Judgement.
- Output of the `cue` binary itself, when the repo only uses it. Why: the tool has its own tests (see 1.3). Judgement.
- Every combination of inputs. Why: the number of inputs grows faster than any test set. Judgement.
- The registry and its modules. Why: they belong to other repos. Judgement.
- Secrets in generated output. Why: a snapshot test can record a secret in the repo. This is a risk, not a settled fact; `not settled` for the rule that covers it.

## 4 Criteria

The four fixed criteria hold. These candidates fit this kind of repo. The example behaviours are judgement, except where a source is named.

- Public contract: the generated files are the contract with the consumer. Example: renaming a field in the schema changes every generated Kubernetes object that uses it. Source for the idea of a public contract: judgement (the Pact page in the general note, section 2, covers contracts between parties).
- Availability: a generated file that the consumer rejects can stop a deploy. Example: a schema change that makes a required label mandatory, so a rollout of an older file fails. Source: the availability candidate in ISO/IEC 25010:2023, via the general note, section 5 (secondary source). Judgement for the link.
- Irreversible or destructive operation: a generated file that prunes or replaces a resource. Example: a default value that changes a resource name, so the consumer deletes the old object and creates a new one. Source: judgement.
- Safe default: a default value that changes every generated file. Example: a default `replicas` value changed from 2 to 1 changes every manifest in the repo. Source: judgement; the snapshot test in 1.4 is the check for this.

## 5 Published guides

- cue-labs/cue-by-example, Kubernetes tutorial (https://github.com/cue-labs/cue-by-example/blob/main/003_kubernetes_tutorial/README.md). It has no unit or integration tests. Its checks are `cue eval -c` (every value must be concrete) and snapshot diffs before and after each refactor. It runs a dry run with `kubectl create --dry-run=client` as a workflow command. The tutorial is a teaching text, not a production repo.
- jpluscplusm/scuemastore (https://github.com/jpluscplusm/scuemastore/blob/main/README.md). A CUE model of the SchemaStore schemas. Its README shows one check: `cue vet -c` on existing workflow YAML files. It names no fixture folder and no CI workflow in the README. It says tests "will not pass" unless the repo is cloned in a given way.
- Pkl: the Pkl team's blog post "Testing in Pkl" (https://pkl-lang.org/blog/testing-in-pkl.html) describes the built-in test and the expected-output files. It is the project's own text, not a survey of other projects.

Both CUE projects show the same pattern: a validation command with `-c`, and a diff of exported output. Neither shows a fixture suite in its docs. The cuenv-core fixture layout (section 1.2) is seen only in a search summary; it is a lead.

## 6 Draft of the worked example

Draft for the template, for a CUE model that generates Kubernetes manifests. Each row names its source or `judgement`.

```
## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Validation | Data files against the schema | `cue vet -c`, run from the module root | Values that break a constraint; missing fields | Wrong but valid values | Cheap, one process (cue-help-vet; judgement) |
| Schema fixtures | Good and bad example files | `fixtures/valid`, `fixtures/invalid`; `cue vet` in CI (judgement) | A schema that is too strict or too loose | What the fixtures do not cover | Low (judgement) |
| Golden output | Exported output of the whole model | `cue eval -c ./... > snapshot`, then diff in CI (cue-by-example) | Any change to a generated value | Whether the new value is right | Cheap to run; review each diff (judgement) |
| Consumer check | Generated files, as the consumer reads them | Dry-run workflow command (cue-help-cmd; cue-by-example) | Files the consumer rejects | Valid files that behave wrongly | Needs the consumer tool (judgement) |

## Outside systems

| System | Stand-in |
|---|---|
| Kubernetes API server | Dry run with the real client, `kubectl create --dry-run=client` (cue-by-example) |
| Upstream Kubernetes types | The imported module at a pinned version (cue-by-example; judgement) |
| Shared CUE module from a registry | The real module at a minimum version (https://cuelang.org/docs/reference/modules/); a local copy for a fixed test (judgement) |
| Any other consumer | A pinned schema, checked with `cue vet` (judgement) |

## Not tested

- The meaning of a replica count or a size. The schema does not know the load (judgement).
- What a controller does after it accepts a file (judgement).
- Every combination of inputs (judgement).
- The registry's modules, which belong to other repos (judgement).

## Criteria of a critical behaviour

- Public contract: a field rename changes every generated object that uses it (judgement).
- Availability: a schema change that a deploy cannot accept stops a rollout (ISO/IEC 25010:2023, secondary; judgement for the link).
- Destructive operation: a change of a resource name makes the consumer delete and recreate it (judgement).
- Safe default: a default value that changes every generated file (judgement).
```

## Gaps

- The CUE how-to page on validating data with a schema returned 404. Not read.
- The CUE tour page (https://cuelang.org/docs/tutorials/tour/) returned 404. Not read.
- The CUE "The Logic of CUE" concept page was not reached. Validation semantics (unification) are `not settled` here.
- The CUE command reference gives no exit codes for `cue vet`. Exit codes are `not settled`.
- The cue-lang/cue test folder was read as a file listing only. Test contents are `not settled`.
- The Pkl test page at `https://pkl-lang.org/main/current/testing.html` returned 404. The `pkl test` facts came from the blog and the CLI reference instead.
- The KCL test page's `kcl-lang.io/docs/reference/cli/kcl/test` path returned 404. The current page was read at `https://kcl-lang.io/docs/tools/cli/kcl/test`.
- The Jsonnet test runner: `not settled`. Jsonnet's docs name none.
- Dhall: not researched.
- The cuenv-core fixture layout was seen only in a search summary. Not read in full.
- Published CUE projects that have a fixture suite were not found in the search results. `not settled`.

## Sources

- CUE, vet command: https://cuelang.org/docs/reference/command/cue-help-vet/
- CUE, cmd command: https://cuelang.org/docs/reference/command/cue-help-cmd/
- CUE, command reference: https://cuelang.org/docs/reference/command/
- CUE, modules: https://cuelang.org/docs/reference/modules/
- CUE, tutorial on Kubernetes (cue-by-example): https://github.com/cue-labs/cue-by-example/blob/main/003_kubernetes_tutorial/README.md
- cue-lang/cue, command test scripts folder: https://github.com/cue-lang/cue/tree/master/cmd/cue/cmd/testdata/script
- Pkl, Testing in Pkl (blog): https://pkl-lang.org/blog/testing-in-pkl.html
- Pkl, CLI reference: https://pkl-lang.org/main/current/pkl-cli/index.html
- KCL, test command: https://kcl-lang.io/docs/tools/cli/kcl/test
- Jsonnet, tutorial: https://jsonnet.org/learning/tutorial.html
- scuemastore README (a project's own repo): https://github.com/jpluscplusm/scuemastore/blob/main/README.md
- Lead, cuenv-core schema conformance test (search summary only): https://docs.rs/crate/cuenv-core/0.1.1/source/tests/schema_conformance.rs
- Google, Software Engineering at Google, ch. 13: https://abseil.io/resources/swe-book/html/ch13.html
- General note, sections 2 and 3: evidence/01-test-strategy-templates/README.md

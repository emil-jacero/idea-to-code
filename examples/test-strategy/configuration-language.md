# Test strategy: configuration language model

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Validation | Data files checked against the CUE schema | `cue vet` from the module root; it checks that values are concrete by default | Data that breaks a constraint, and a missing field | A value that is valid but wrong for the system | Not settled |
| Schema fixtures | A set of valid and invalid example files | `cue vet` on each fixture, in a script or a CI step | A schema that rejects a good file or accepts a bad one | What the fixtures do not cover | Not settled |
| Golden output | The exported output of the whole model | `cue eval -c ./...` into a snapshot, then a diff | Any change to a generated value, including a changed default | Whether the new output is correct | Each change of an output needs a review of the diff; time not settled |
| Test command of the language | Test modules or files | `pkl test`, and `kcl test` for files that match `*_test.k`; the Jsonnet docs describe no test command | Failing tests, with a report and an exit code | Values that no test covers | Not settled |
| Consumer check | The generated files, as the consumer reads them | A dry run with the consumer's own client, such as `kubectl create --dry-run=client` | A file that the consumer rejects | A valid file that the consumer treats in a wrong way | Needs the consumer tool installed |

## Outside systems

| System | Stand-in |
| --- | --- |
| Kubernetes API server, or another consumer of the generated files | The real client in dry-run mode; a pinned copy of the schema of the consumer, checked with `cue vet`, is the next choice |
| Upstream Kubernetes types | The module imported with `cue get go`, at a pinned version |
| CUE module from a registry | The real module at a minimum version; a local copy in the same module tree for a fixed test, since no lock file records the versions chosen |

## Not tested

- The meaning of a value: a schema checks shape and range, and does not know that a replica count suits the load.
- What the consumer does after it accepts a file, such as a rollout or a resource that a controller changes: the model repo does not run the consumer.
- Every combination of inputs: the number of inputs grows faster than any set of tests.
- The registry and its modules: they belong to other repos.
- Secrets in generated output: a snapshot can record one; the rule that covers it is not settled.

## Criteria of a critical behaviour

- public contract: the generated files are the contract with the consumer, and a field rename changes every object that uses it.
- availability: a schema change that the consumer cannot accept stops a rollout.
- destructive operation: a change of a resource name makes the consumer delete the old object and create a new one.
- safe default: a default value that changes every generated file.

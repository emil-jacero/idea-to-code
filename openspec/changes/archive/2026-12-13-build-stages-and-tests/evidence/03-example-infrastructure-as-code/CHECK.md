# Check of the note

## Claim 1

Claim: Terraform's test command runs plan-only tests with `command = plan`, creates real infrastructure by default and destroys it at the end, and has mock providers from version 1.7.

Note lines: section 1, "Plan-only tests" and "Apply tests in short-lived resources"; section 2, row "Cloud provider API".

Sources opened:

- https://developer.hashicorp.com/terraform/language/tests
  - The `command` attribute of a run block is "either `apply` or `plan`", and "By default, each `run` block executes with `command = apply`". The page shows that you can replace it "with `command = plan`".
  - "By default, tests within Terraform create real infrastructure". Also: "At the conclusion of a test file, Terraform attempts to destroy every resource it created". The page says "attempts", and the destroy runs at the end of each test file.
  - "Terraform v1.7.0 introduced the ability to mock data returned by the providers during a `terraform test` execution."
- https://developer.hashicorp.com/terraform/language/tests/mocking
  - "Test mocking is available in Terraform v1.7.0 and later." Also: "In Terraform tests, you can mock a provider with the `mock_provider` block". Mock providers "generate fake data for any computed attributes".

Mark: `confirmed`. The destroy step is an attempt made at the end of each test file, not a promise.

## Claim 2

Claim: Conftest runs policy checks on parsed files with `conftest test` and tests the policies with `conftest verify`, and kind runs a local Kubernetes cluster in Docker containers.

Note lines: section 1, "Policy checks on plan output or manifests" and "Helm lint and install tests"; section 2, row "Kubernetes cluster".

Sources opened:

- https://www.conftest.dev/
  - "Conftest is a utility to help you write tests against structured configuration data." The page lists the supported formats (JSON, YAML, HCL, Dockerfile and others) and runs `conftest test deployment.yaml`. On `parse_config` it says: "This is the same logic that conftest uses when testing configurations", and the function "returns the parsed configuration as a Rego object."
  - Under "Testing/Verifying Policies": "You can then use `conftest verify` to execute them and report on the results", with `conftest verify --policy ./policy`.
- https://kind.sigs.k8s.io/
  - "kind is a tool for running local Kubernetes clusters using Docker container "nodes"."

Mark: `confirmed`.

# Test strategy: infrastructure as code

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Static check | The files only | `terraform fmt -check`, `terraform validate` and TFLint in CI | Syntax, attribute names, value types and deprecated syntax | Wrong values, and anything in remote services, which validate does not check | Seconds |
| Plan-only test | The configuration and a provider, real or mock | `.tftest.hcl` files run with `terraform test`, with `command = plan` | Assertions on planned values | Values known only after apply | A real provider needs credentials and a mock provider does not; time not settled |
| Policy check | A parsed file, such as a manifest | A policy folder run with `conftest test`, and the policies tested with `conftest verify` | Forbidden settings | What the policy author did not write | Seconds |
| Schema check | Manifest files | `kubeconform` on files or folders | Fields that the Kubernetes OpenAPI schema does not allow | Server-side checks, which kubeconform does not cover | Seconds |
| Render test | The rendered templates of a chart, with no cluster | YAML suites in the `tests/` folder of the chart, run with `helm unittest` | Wrong values in the rendered output | Runtime behaviour, since it creates nothing on a cluster | Seconds |
| Install test | A real cluster, such as kind | `helm lint`, `helm test RELEASE` and chart-testing `ct install` | A chart that fails to install, and a test pod that fails | A release that installs but misbehaves later | Minutes; kind needs Docker |
| Apply test | Real resources in short-lived accounts | The same test files, where apply is the default command | Real provider behaviour and resource wiring | Little | Money, flakiness from the cloud and clean-up risk; no figure settled |

## Outside systems

| System | Stand-in |
| --- | --- |
| Cloud provider API | A mock provider for plan-only tests (Terraform 1.7 and later); short-lived real resources for apply tests |
| Kubernetes cluster | kind, a local cluster in Docker containers; no cluster for render tests and schema checks |
| State backend | `terraform init -backend=false` skips the backend for validate; other stand-ins not settled |
| Secrets store | Not settled |
| Container registry | Not settled |

## Not tested

- The provider's own behaviour: mocked values will rarely match the real ones.
- Runtime behaviour of workloads: render tests create nothing on a cluster.
- Server-side Kubernetes checks, such as admission: kubeconform says they are not covered.
- Real cost and quota of cloud resources: plan-only and mock tests cannot show them.
- Drift after apply: a plan shows drift only when someone runs it.
- IAM permissions in a real account: mocks and render tests do not check them.

## Criteria of a critical behaviour

- destructive operation: a plan that destroys or replaces a stateful resource, such as a rename that makes a database replace itself.
- security: a resource open to the public, such as a storage bucket with public read.
- public contract: a chart value or a CRD change that breaks the users of the chart.
- availability: a change that removes all replicas of a service at once.

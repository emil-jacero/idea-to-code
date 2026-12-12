# Research note: test strategy for infrastructure as code

## Short answer

- Common tests here: static checks, plan-only tests, offline render tests, policy checks, and a few real apply tests in short-lived resources.
- The tools' own docs point to mock providers for cloud calls and to a local cluster (kind) for Kubernetes. Real apply tests cost money and need cleanup.
- Usually untested: provider behaviour, runtime behaviour of workloads, and server-side admission checks.
- Extra critical criteria that fit: a destructive plan, public exposure of a resource, and a chart value change that breaks consumers.
- The published guides read are thin. The Helm charts guide names only chart-testing.

## 1 Kinds of test

Sources: the general note, section 3, for the IaC row (https://developer.hashicorp.com/terraform/language/tests) and the general note section 2 for the size model (https://abseil.io/resources/swe-book/html/ch11.html).

- Static checks. Runs against: the files only. Where: `terraform fmt -check`, `terraform validate`, and TFLint in CI. Catches: syntax, attribute names and value types, deprecated syntax (`validate` source: https://developer.hashicorp.com/terraform/cli/commands/validate; TFLint source: https://github.com/terraform-linters/tflint). Misses: wrong values, and anything in remote services, because `validate` "does not validate remote services" (same source). Costs: seconds; no credentials needed for `validate` (judgement on the credentials; the page does not say so outright).
- Plan-only tests. Runs against: the configuration and a provider. Where: `.tftest.hcl` files, run with `terraform test`; a run block with `command = plan` (https://developer.hashicorp.com/terraform/language/tests). OpenTofu uses `tofu test` and the same `command` setting (https://opentofu.org/docs/cli/commands/test/). Catches: assertions on planned values. Misses: values known only after apply. Costs: minutes; a real provider needs credentials; a mock provider does not (see section 2).
- Apply tests in short-lived resources. Runs against: a real cloud account. Where: the same test files; apply is the default (https://developer.hashicorp.com/terraform/language/tests). Catches: real provider behaviour and resource wiring. Misses: little, but it is slow. Costs: money, flakiness from the cloud, and clean-up risk. Terratest's docs say tests "always cleanup after themselves" and give no cost figures (https://terratest.gruntwork.io/docs/).
- Policy checks on plan output or manifests. Runs against: a parsed file, for example the JSON of a plan (`terraform show -json`) or a manifest. Where: a policy folder, run with `conftest test`; policy unit tests with `conftest verify` (https://www.conftest.dev/). Checkov and Trivy also scan IaC for misconfigurations (https://github.com/bridgecrewio/checkov; https://github.com/aquasecurity/trivy). Catches: forbidden settings. Misses: what the policy author did not write. Costs: seconds. Whether Conftest reads Terraform plan JSON is `not settled` (the page does not name it).
- Schema checks on manifests. Runs against: manifest files. Where: `kubeconform` on files or folders (https://github.com/yannh/kubeconform). Catches: fields that the Kubernetes OpenAPI schema does not allow. Misses: server-side checks, which the page says "are not covered" (same source). Costs: seconds; schemas download over HTTP unless a local path is given.
- Helm render tests. Runs against: rendered templates, no cluster. Where: YAML suites in the chart's `tests/` folder with suffix `_test.yaml`, run with `helm unittest CHART` (https://github.com/helm-unittest/helm-unittest). Catches: values in the rendered output. Misses: runtime behaviour (inference from the page: it "creates nothing on your cluster"). Costs: seconds.
- Helm lint and install tests. Runs against: a real cluster. Where: `helm lint`; `helm test RELEASE` runs test pods with the hook annotation `helm.sh/hook: test` under `templates/` (https://helm.sh/docs/topics/chart_tests/). chart-testing `ct lint` and `ct install` for pull requests (https://github.com/helm/chart-testing). Catches: a chart that fails to install, and a test pod that fails. Misses: a release that installs but misbehaves later. Costs: minutes; needs a cluster, for example kind, which needs Docker (https://kind.sigs.k8s.io/).

## 2 Outside systems

Sources: as cited in the rows.

| System | Stand-in |
| --- | --- |
| Cloud provider API | Real: a short-lived test account or resources (https://developer.hashicorp.com/terraform/language/tests). Mock provider for plan-only tests, Terraform 1.7 and later, which "do not call the underlying provider" when overridden (https://developer.hashicorp.com/terraform/language/tests/mocking); OpenTofu `mock_provider` (https://opentofu.org/docs/cli/commands/test/). Emulator for AWS: LocalStack, which says it is for "development and test workloads" (https://docs.localstack.cloud/). Its Terraform support is `not settled`. |
| Kubernetes cluster | Real: kind, a local cluster of Docker containers (https://kind.sigs.k8s.io/). No cluster: Helm render tests and kubeconform, which check the manifests only (https://github.com/helm-unittest/helm-unittest; https://github.com/yannh/kubeconform). |
| State backend | `terraform init -backend=false` skips the backend for `validate` (https://developer.hashicorp.com/terraform/cli/commands/validate). Other stand-ins: `not settled`. |
| Secrets store | `not settled`. Not researched. |
| Container registry | `not settled`. Not researched. |

The tools' docs do not rank these stand-ins by the Google order (real, fake, stub, mock). Mapping the mock provider to "mock" in that order is `judgement`. Google's order is in general note section 2 (https://abseil.io/resources/swe-book/html/ch13.html).

## 3 Not tested

- The provider's own behaviour. The mock page says mocked values "will rarely match" the real ones (https://developer.hashicorp.com/terraform/language/tests/mocking). Judgement: the provider is out of scope.
- Runtime behaviour of workloads. Helm render tests create nothing on a cluster (https://github.com/helm-unittest/helm-unittest). Judgement: runtime checks need a cluster test.
- Server-side Kubernetes checks, such as admission and controllers. The kubeconform page says these are "not covered" and suggests `kubectl --dry-run=server` (https://github.com/yannh/kubeconform). The `kubectl` page was not fetched.
- Real cost and quota of cloud resources. Judgement: plan-only and mock tests cannot show these.
- Drift after apply. `plan` reads the real state, so it shows drift only when someone runs it (https://developer.hashicorp.com/terraform/cli/commands/plan). Judgement: drift between runs is not tested.
- IAM permissions in a real account. Judgement: mocks and render tests do not check them.

## 4 Criteria

The four fixed criteria hold. These extra ones fit this kind of repo:

- Destructive operation: a plan that destroys a resource. `terraform plan -destroy` "creates a plan whose goal is to destroy all remote objects" (https://developer.hashicorp.com/terraform/cli/commands/plan). Example: a rename that makes a database replace itself.
- Security: a resource open to the public. Checkov and Trivy scan for misconfiguration (https://github.com/bridgecrewio/checkov; https://github.com/aquasecurity/trivy). Example: a storage bucket with public read. Trivy's coverage of IaC is `not settled` (its page does not list it).
- Public contract: a chart value or CRD change that breaks the users of the chart. Judgement, with the Helm test page (https://helm.sh/docs/topics/chart_tests/) as background. Example: renaming a chart value that a user sets.
- Availability: a change that removes all replicas of a service at once. Judgement. Example: a rollout with `replicas: 0`.
- Safety and privacy: `not settled` for IaC. Not researched.

## 5 Published guides

- Prometheus Community, Helm charts, CONTRIBUTING.md (https://github.com/prometheus-community/helm-charts/blob/main/CONTRIBUTING.md). Sections: Contributing Guidelines; Sign off Your Work; How to Contribute (Technical Requirements, Immutability, Versioning); Community Requirements. Testing: the guide requires that changed charts pass chart-testing lint and install CI jobs. It names no other check.
- Terraform AWS VPC module, README (https://github.com/terraform-aws-modules/terraform-aws-vpc). The page is long and was cut at 100000 characters. It has an Examples section. Its CONTRIBUTING.md returned 404 on the master branch (https://github.com/terraform-aws-modules/terraform-aws-vpc/blob/master/CONTRIBUTING.md). The test tooling is `not settled`.

## 6 Draft of the worked example

Tools named as examples only.

| Kind | Runs against | Where | Catches | Misses | Costs | Source |
| --- | --- | --- | --- | --- | --- | --- |
| Static check | Files | CI, `validate` and lint | Syntax, wrong types | Wrong values | Seconds | https://developer.hashicorp.com/terraform/cli/commands/validate |
| Plan test | Config and mock provider | `tests/*.tftest.hcl` | Planned values | Values known after apply | Minutes | https://developer.hashicorp.com/terraform/language/tests |
| Policy check | Plan JSON or manifests | `policy/`, `conftest test` | Forbidden settings | Unwritten rules | Seconds | https://www.conftest.dev/ |
| Schema check | Manifests | CI, `kubeconform` | Invalid fields | Server-side checks | Seconds | https://github.com/yannh/kubeconform |
| Render test | Rendered chart | `tests/*_test.yaml`, `helm unittest` | Wrong rendered values | Runtime | Seconds | https://github.com/helm-unittest/helm-unittest |
| Install test | kind cluster | CI, `ct install` | Install failures | Later failures | Minutes | https://github.com/helm/chart-testing |
| Apply test | Short-lived real resources | `tests/`, apply mode | Real wiring | Little | Money, clean-up | https://developer.hashicorp.com/terraform/language/tests |

| System | Stand-in |
| --- | --- |
| Cloud API | Mock provider for plan tests; real short-lived resources for apply tests |
| Kubernetes cluster | kind for install tests; none for render and schema tests |
| State backend | Skipped for `validate` with `-backend=false` |

Not tested:
- Provider behaviour: the provider is trusted; mocks return values that "rarely match" (judgement).
- Runtime behaviour of workloads: needs a cluster test (judgement).
- Cloud cost and quota: plan tests cannot show them (judgement).
- IAM permissions in a real account (judgement).

Criteria of a critical behaviour:
- Destructive: a plan that destroys or replaces a stateful resource. Source: https://developer.hashicorp.com/terraform/cli/commands/plan
- Security: a resource open to the public. Source: https://github.com/bridgecrewio/checkov (IaC scanning); the example is judgement.
- Public contract: a chart value or CRD change that breaks consumers. Judgement.
- Availability: a change that removes all replicas at once. Judgement.

## Gaps

- The AWS VPC CONTRIBUTING.md returned 404. The README was cut at 100000 characters.
- Terratest's test loop (deploy, validate, undeploy) is not described on its page. Its docs say only "deploy real resources."
- TFLint: the page does not say whether it calls cloud APIs. Not settled.
- Trivy: its IaC coverage page was not fetched. Not settled.
- Conftest: the page does not name Terraform plan JSON. Not settled.
- chart-testing: no repo layout or version-bump check confirmed.
- Secrets store and state backend stand-ins: not researched.
- The `kubectl --dry-run=server` page was not fetched; its use is cited from the kubeconform page.
- Safety and privacy criteria for IaC: not researched.

## Sources

- HashiCorp, Terraform tests: https://developer.hashicorp.com/terraform/language/tests
- HashiCorp, Terraform test mocking: https://developer.hashicorp.com/terraform/language/tests/mocking
- HashiCorp, terraform validate: https://developer.hashicorp.com/terraform/cli/commands/validate
- HashiCorp, terraform plan: https://developer.hashicorp.com/terraform/cli/commands/plan
- OpenTofu, tofu test: https://opentofu.org/docs/cli/commands/test/
- TFLint: https://github.com/terraform-linters/tflint
- Conftest: https://www.conftest.dev/
- Checkov: https://github.com/bridgecrewio/checkov
- Trivy: https://github.com/aquasecurity/trivy
- kubeconform: https://github.com/yannh/kubeconform
- Helm, chart tests: https://helm.sh/docs/topics/chart_tests/
- helm-unittest: https://github.com/helm-unittest/helm-unittest
- chart-testing: https://github.com/helm/chart-testing
- kind: https://kind.sigs.k8s.io/
- Terratest: https://terratest.gruntwork.io/docs/
- LocalStack: https://docs.localstack.cloud/
- Prometheus Community Helm charts, CONTRIBUTING: https://github.com/prometheus-community/helm-charts/blob/main/CONTRIBUTING.md
- Terraform AWS VPC module: https://github.com/terraform-aws-modules/terraform-aws-vpc
- Google, Software Engineering at Google, ch. 11 and 13 (via general note): https://abseil.io/resources/swe-book/html/ch11.html ; https://abseil.io/resources/swe-book/html/ch13.html

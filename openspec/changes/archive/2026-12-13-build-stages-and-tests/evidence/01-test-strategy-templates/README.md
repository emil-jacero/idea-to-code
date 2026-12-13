# Test strategy document: templates for setup

## Short answer

- Setup should have one shared template with fixed sections (the four parts of the decided content), plus a short set of optional sections keyed to the repo kind, filled from what setup reads in the repo.
- The four parts map to sources: kinds of test (Google SWE book, Fowler, Dodds, Spotify, Microsoft L0 to L4), stand-ins (Fowler's test doubles, Google's "Prefer Realism Over Isolation"), what is not tested (no primary template covers this; judgement), and critical behaviour (ISO/IEC 25010:2023 Safety and Security, plus risk-based testing, with the ISTQB text not read).
- Primary sources for the standard wording of a test strategy (ISTQB, ISO/IEC/IEEE 29119-3) could not be read in full here. Their section headings are cited; their wording is marked `not settled`.
- Published templates found are thin: the Kubernetes testing guide is the one primary example read. Other TESTING.md files are leads only.
- Recommendation for the kit: option 1 (one template with optional sections), with a short worked example per repo kind added later only if the first drafts show that setup misses the repo kind.

## 1. What a test strategy holds, by its primary sources

- ISTQB Standard Glossary (v3.1 copy on astqb.org): defines an analytical test strategy as one where the team examines the test basis to choose which test conditions to cover, based on factors such as product risk. Source: https://astqb.org/assets/documents/Glossary-of-Software-Testing-Terms-v3.pdf (read via search summary only; the full text was not fetched).
- ISTQB Foundation Level syllabus v4.0.1: the PDF was downloaded but its text is compressed and could not be decoded with the tools available. The section on test strategy and test approach is `not settled` here. Source: https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- Secondary description (a study guide built on the 2018 syllabus, read as a lead only): the test strategy is the product or organisation level policy, and the test approach is the project-level tailoring of it. It names the test techniques, levels and types as the approach's content. Lead: https://magdalenaolak.gitbook.io/istqb-foundation-level/5-test-management/5.2-test-planning-and-estimation/5.2.2-test-strategy-and-test-approach (not a primary source).
- ISO/IEC/IEEE 29119-3:2021 (test documentation): the table of contents, as shown by a DIN preview and an iTeh catalogue page, puts a Test strategy as clause 7.2.7 inside the Test plan (clause 7.2), after Overview (7.2.1), Context of testing (7.2.2, with test items, scope and test basis), Assumptions and constraints (7.2.3). The contents of clause 7.2.7 are `not settled` (the full text is paywalled). Catalogue: https://www.iso.org/standard/56737.html
- IEEE 829: superseded by 29119-3, per the IEEE standards page (https://standards.ieee.org/findstds/standard/29119-3-2013.html). Its content is `not settled` for this note.
- Glossary entry citing ISO 29119 (secondary): a test strategy is the part of the test plan that describes the approach to testing for a specific test project; an organisational test strategy is distinct from it. Not read in full.

What the primary sources let us say: a test strategy is the general approach (risk, levels, types, techniques), the test approach is its tailoring for one project, and in 29119-3 it sits inside the test plan. What it lists as contents beyond that is `not settled`.

## 2. Models of the kinds of test, with catch, miss and cost

Google, Software Engineering at Google, chapter "Testing Overview" and "Test Size" (https://abseil.io/resources/swe-book/html/ch11.html)
- Size: small (one process, no I/O, uses test doubles), medium (processes, localhost, a real database or browser), large (multiple machines).
- Scope: unit, integration, end-to-end. Size and scope are separate axes.
- Catches: small tests catch logic errors fast; medium tests catch integration problems; large tests catch configuration and whole-system issues.
- Misses: large tests give poor diagnosis; small tests miss interaction failures.
- Cost: small tests are "almost always faster and more deterministic"; the flakiness rate is discussed (about 0.15% at Google; near 1% tests "begin to lose value"). Guidance of about 80% unit, 15% integration, 5% end-to-end by count is given as a guideline.

Google, chapter on test doubles, "Prefer Realism Over Isolation", "The Dangers of Overusing Stubbing" (https://abseil.io/resources/swe-book/html/ch13.html)
- Real implementations come first, fakes next, then stubs and interaction tests.
- Catches: real behaviour, highest fidelity. Misses: nothing when real.
- Cost of fakes: effort and domain knowledge; the team that owns the real implementation should write the fake. Overused stubs make tests "brittle" and "less effective"; interaction tests "can't tell you that the system under test is working properly."

Martin Fowler, "TestPyramid" (https://martinfowler.com/bliki/TestPyramid.html)
- Layers: unit (base), service or subcutaneous (middle), UI or broad-stack (top).
- UI tests are "brittle, expensive to write, and time consuming to run" and "increase build times."
- Ratio: "many more" unit tests; no numeric ratio given.

Martin Fowler, "Practical Test Pyramid" (https://martinfowler.com/articles/practical-test-pyramid.html)
- Layers: unit, integration, contract, UI, end-to-end.
- Unit: catches logic errors; misses boundary problems; cheap ("thousands of unit tests within a few minutes").
- Integration: catches reading and writing at external boundaries (databases, filesystems, services); misses behaviour outside the one point; slower.
- Contract: catches breaking changes between consumer and provider; misses whether a stub matches the real service unless both sides verify it; needs cross-team coordination.
- UI: catches whether input triggers the right actions; misses usability and visual quality; moderate cost, more with screenshot checks.
- End-to-end: catches whole-system failure ("the biggest confidence"); misses edge cases; "notoriously flaky," slowest, highest maintenance.
- Advice: push tests down; delete high-level tests that lower levels cover.

Kent C. Dodds, "Write tests" (Testing Trophy) (https://kentcdodds.com/blog/write-tests)
- Layers: static (types, lint), unit, integration, end-to-end.
- Static: cheap; "can't ensure your business logic is free of bugs."
- Integration: "strike a great balance on the trade-offs"; mocking removes confidence in the integration.
- End-to-end: most confidence, highest cost.
- Advice: spend "most (not all, mind you) of your effort" on integration tests. The article is about JavaScript apps.

Spotify, "Testing of microservices" (honeycomb) (https://engineering.atspotify.com/2018/01/testing-of-microservices)
- Integrated tests (ideally none): depend on other systems; fragile.
- Integration tests (the bulk): verify the service's interaction points in isolation; slower (milliseconds to a few seconds in their example).
- Implementation detail tests (a few): for naturally isolated complex code. Overuse "would just be in the way."
- Misses: precise failure diagnosis for integration tests (their own statement).

Microsoft, "Shift testing left with unit tests" (DevOps test taxonomy) (https://learn.microsoft.com/en-us/devops/develop/shift-left-make-testing-fast-reliable)
- Levels: L0 and L1 are unit tests (depend only on the code under test; L0 in-memory); L2 functional tests with other dependencies (SQL, file system); L3 functional tests against deployed service with stubs for key dependencies; L4 restricted integration tests against production.
- Speed targets: average under 60 ms per L0 test, under 400 ms per L1, none over 2 s.
- Note: the levels run to L4 on this page. The search result summary that mentioned L0 to L3 was incomplete.

Microsoft, Unit test basics (https://learn.microsoft.com/en-us/visualstudio/test/unit-test-basics): describes unit tests and the Arrange-Act-Assert pattern. It does not define L-levels. Read only for context.

Pact, "What is contract testing" (https://docs.pact.io/getting_started/what_is_contract_testing)
- Catches: each side conforms to a shared contract, checked in isolation; consumer-driven contracts test only the parts the consumer uses.
- Misses: a standalone provider check gives no assurance that consumers call it correctly.
- Cost: cheaper than brittle end-to-end integration tests (the page's claim).
- Note: the Pact docs root page was read; the primary text on limits was thin.

Fowler, "TestDouble" (https://martinfowler.com/bliki/TestDouble.html)
- Definitions: dummy (passed, never used); fake (working but with a shortcut, "not suitable for production"); stub (canned answers); spy (stub that records calls); mock (pre-programmed expectations that are verified).
- Mock risk is not discussed in depth here; see Fowler's "Mocks Aren't Stubs" (not read).

Meszaros, xUnit Test Patterns, "Test Double": the page could not be fetched (connection refused). Its definitions are `not read`; Fowler's list is used instead.

## 3. How the kind of repo changes the strategy

Where a primary source exists it is cited. Otherwise the row is my judgement.

- Library. Typical tests: unit tests and contract tests on the public API. Stand-ins: few outside systems; fakes for I/O. Untested: integration with users' environments (judgement). Source for the shape: Google chapter 11 (small tests dominant; judgement for the library case).
- Web service with a database and outside APIs. Typical: unit, integration with a real database, contract tests with the outside APIs (Pact), a few end-to-end tests. Stand-ins: a real database in a container; a fake or contract test for outside APIs. Untested: load and failure modes of outside systems (judgement). Sources: Fowler practical pyramid; Pact; Spotify honeycomb.
- Command-line tool. Typical: unit tests, plus process-level tests that run the binary on fixtures. Stand-ins: the file system and environment are usually real in temporary directories (judgement). Untested: interactive or terminal behaviour (judgement).
- Frontend app. Typical: unit, component or integration tests, and a few UI-driven end-to-end tests. Stand-ins: mocked network APIs or a stub server. Untested: visual and usability aspects, which Fowler places outside the pyramid. Sources: Fowler practical pyramid (UI layer); Dodds (testing trophy for JavaScript).
- Infrastructure as code (Terraform, Kubernetes manifests). Typical: plan-only tests (no resources created), real apply tests in short-lived resources, and policy checks on manifests. Stand-ins: mock providers (Terraform 1.7+); policy as code with Conftest on the parsed file. Untested: the provider's own behaviour and cost. Sources: HashiCorp, "Test" (https://developer.hashicorp.com/terraform/language/tests): `command = plan` is the unit-style mode, default `command = apply` "creates real infrastructure," destroy at the end; mocks introduced in 1.7. Conftest (https://www.conftest.dev/): policies in Rego, tested with `conftest verify`. The page's plan example contradicts its own text; noted. Cost is not stated by the source.
- Configuration language (CUE). Typical: validation of data against schemas, with `cue vet`; unit-like checks of the schema. Stand-ins: none needed (judgement). Untested: semantic correctness of values. Source: the CUE docs homepage (https://cuelang.org/docs/) shows `cue vet` and describes CUE as a data validation language. Detail pages returned 404 (not read); the rest is `not settled`.
- Data pipeline. Typical: data tests on each model (uniqueness, not-null, accepted values, relationships, custom SQL assertions); a few end-to-end pipeline runs. Stand-ins: small fixture tables or a local database. Untested: freshness and volume at production scale (judgement). Source: dbt data tests (https://docs.getdbt.com/docs/build/data-tests): generic tests (four built in), singular SQL tests; "generic tests should make up the bulk." The page states no cost.
- Repo of text and scripts for AI agents (Markdown tests). Typical: unit tests of the scripts; tests that parse Markdown for structure (links, headings, required sections, mentions). Stand-ins: fixture Markdown files. Untested: whether an agent follows the text (judgement; no primary source). This is the case where a test reads prose, so checks are mostly structural.

## 4. Existing templates

- Kubernetes, "Testing guide" (contributors/devel/sig-testing/testing.md), https://github.com/kubernetes/community/blob/master/contributors/devel/sig-testing/testing.md. Read.
  - Sections: unit tests (with hermetic rule), integration tests, end-to-end tests, Testing Strategy, running a contribution through CI, PR process.
  - Length: about 295 lines.
  - Written for: Kubernetes contributors and developers; the Testing Strategy section is for feature owners and maintainers.
  - It requires each area to "define a testing strategy", and links a separate document, "Defining a Robust Testing Strategy in Kubernetes", which was not read.
- GOV.UK Service Manual, service standard point 14 (test with users): the page returned 404 and was not read. No government template is confirmed.
- Slim template "TESTING.md" (riverma.github.io/slim, redirected to riverma.com): not read (redirect not followed). Its summary mentions a "Testing Categories" checklist. Lead only.
- Search leads, not read: review-bot-automator, claude-skills-mcp, gerrit-mcp-server and Actual-sync TESTING guides on GitHub and similar hosts. Each lists unit and integration sections; none was opened, so their sections are `not settled`.

## 5. Criteria of a critical behaviour

- ISO/IEC 25010:2023 (secondary: a Sonar summary of the standard, https://www.sonarsource.com/resources/library/iso-iec-25010-explained/; the ISO page returned 403). Top-level characteristics: functional suitability, performance efficiency, compatibility, interaction capability, reliability, security, maintainability, flexibility, safety. Safety is new in the 2023 edition, with sub-characteristics: operational constraint, risk identification, fail-safe behaviour, hazard warning, safe integration; it "measures the degree to which software avoids causing unacceptable risk to people". Reliability has availability and recoverability. Security has confidentiality, integrity, non-repudiation, accountability, authenticity, resistance. Privacy is not a characteristic (`not settled` as a field of the standard; the Sonar page lists none).
- ISTQB risk-based testing: the syllabus text was not readable (see section 1). Secondary sources say risk-based testing orders tests by likelihood of failure and its damage. The ISTQB wording is `not settled`.
- Candidates beyond the four fixed ones, from the sources above plus judgement:
  - Availability of a service people depend on (ISO 25010 Reliability: availability, recoverability).
  - Safety to people or property (ISO 25010 Safety).
  - Irreversible or destructive operations (judgement; the Terraform doc describes destroy of resources and short-lived test resources, which suggests the risk is recognised).
  - Privacy of personal data (judgement: not in ISO 25010; not researched further, `not settled`).
  - Behaviour that a later step cannot detect or undo, such as a migration or a deletion in an operations repo (judgement).

## 6. The options for the kit

Option 1: one template with optional sections.
- Pros: one file for setup to fill; the four parts are fixed, so the planning phase and the test-writing agent read the same shape; matches the Kubernetes example (one guide, with an area strategy section). Consistent with 29119-3 putting the strategy inside one plan (secondary reading).
- Cons: optional sections invite setup to skip them; the kind-specific examples (Terraform, CUE, dbt) must be explained inside each section, which makes the template long.
- Judgement: this is the best fit if setup can read the repo and choose sections.

Option 2: one template per kind of repo.
- Pros: each template is short and exact for its kind; the reader sees only what applies.
- Cons: setup must classify the repo correctly first; eight templates to keep in step; mixed repos (a service with Terraform) fit none cleanly. No primary source recommends per-kind documents; the Kubernetes guide uses one document with a per-area strategy.
- Judgement: the cost of keeping eight files consistent is high for a kit.

Option 3: one template plus a short example for each kind of repo.
- Pros: one structure the readers rely on, and examples teach setup the stand-ins and kinds of test for each repo type without making sections optional; examples can be cited to the sources above.
- Cons: examples can be copied as rules; they add files to maintain; the examples need the same review as the template.
- Judgement: this is the closest to the decided content and the cheapest to keep honest, and it can be added after option 1 without changing the template.

Recommendation (judgement): option 1 now; add option 3's examples only if the first drafts show setup misses the kind of repo. Option 2 is not recommended.

## Gaps

- The ISTQB syllabus, ISO/IEC/IEEE 29119-3 clause 7.2.7 and IEEE 829 contents could not be read; their wording in this note is `not settled`.
- Meszaros and the GOV.UK page could not be fetched.
- The Kubernetes "Defining a Robust Testing Strategy" page and the search-lead TESTING guides were not read.
- The CUE detail pages returned 404.

## Sources

- Google, Software Engineering at Google, ch. 11 and 13: https://abseil.io/resources/swe-book/html/ch11.html ; https://abseil.io/resources/swe-book/html/ch13.html
- Martin Fowler, TestPyramid: https://martinfowler.com/bliki/TestPyramid.html
- Martin Fowler, Practical Test Pyramid: https://martinfowler.com/articles/practical-test-pyramid.html
- Martin Fowler, TestDouble: https://martinfowler.com/bliki/TestDouble.html
- Kent C. Dodds, Write tests: https://kentcdodds.com/blog/write-tests
- Spotify Engineering, Testing of microservices: https://engineering.atspotify.com/2018/01/testing-of-microservices
- Microsoft Learn, Shift testing left with unit tests: https://learn.microsoft.com/en-us/devops/develop/shift-left-make-testing-fast-reliable
- Microsoft Learn, Unit test basics: https://learn.microsoft.com/en-us/visualstudio/test/unit-test-basics
- Pact, What is contract testing: https://docs.pact.io/getting_started/what_is_contract_testing
- HashiCorp, Terraform test: https://developer.hashicorp.com/terraform/language/tests
- Conftest: https://www.conftest.dev/
- CUE docs: https://cuelang.org/docs/
- dbt, Data tests: https://docs.getdbt.com/docs/build/data-tests
- ISTQB CTFL syllabus v4.0.1 (PDF, not readable here): https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf
- ISTQB Glossary v3.1 copy on astqb.org: https://astqb.org/assets/documents/Glossary-of-Software-Testing-Terms-v3.pdf
- ISO/IEC/IEEE 29119-3:2021 catalogue: https://www.iso.org/standard/56737.html
- IEEE Standards, 29119-3-2013 superseded: https://standards.ieee.org/findstds/standard/29119-3-2013.html
- ISO/IEC 25010:2023 (secondary summary): https://www.sonarsource.com/resources/library/iso-iec-25010-explained/
- Kubernetes community, Testing guide: https://github.com/kubernetes/community/blob/master/contributors/devel/sig-testing/testing.md

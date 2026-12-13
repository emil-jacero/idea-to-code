# Check of the note

Checked on 2026-12-12 against the sources the note cites, plus one primary source found by search for claim 3. Only the three claims below were checked.

## Claim 1

Claim: Fowler's Practical Test Pyramid names unit, integration, contract, UI and end-to-end tests, and says what each catches, what it misses and what it costs.

Note lines: section 2, "Martin Fowler, Practical Test Pyramid" (the five layer bullets).

Source opened: https://martinfowler.com/articles/practical-test-pyramid.html

What the source says:
- Authorship: the byline is Ham Vocke, 26 February 2018. The article is hosted on martinfowler.com, but Fowler did not write it.
- The article has its own sections for unit, integration, contract, UI and end-to-end tests. It also has sections on acceptance tests and exploratory testing.
- Unit: "Your unit tests make sure that a certain unit (your subject under test) of your codebase works as intended". Cost: "On a decent machine you can expect to run thousands of unit tests within a few minutes." Miss: the integration section says of the code's links to outside parts, "Unit tests can't help you with that."
- Integration: tests "the integration of your application with all the parts that live outside of your application". Cost: "much slower than running unit tests" and "harder to write". Miss: with a stubbed outside service, "the separate service could change its API and our tests would still pass."
- Contract: makes "deviations from the contract" noticed early. Cost: "The effort of writing the tests is the same", and the teams must coordinate ("Both teams talk to each other once the CDC tests break"; the pact file has to reach the provider team). Limits: "this only makes sense if you can convince the other team to use pact as well", and "Public-facing APIs can't consider every single consumer out there". Of the five layers, this one has the weakest statement of what it misses.
- UI: "User input should trigger the right actions, data should be presented to the user, the UI state should change as expected." Miss: "computers are notoriously bad at checking if something 'looks good'". Cost: "Running a fully-fledged browser in your test suite can be a hassle."
- End-to-end: they "give you the biggest confidence when you need to decide if your software is working or not." Cost: "notoriously flaky", and they "require a lot of maintenance and run pretty slowly". Miss: edge cases are left to the lower layers ("There's no need to repeat these tests on a higher level").

Mark: `confirmed`, with one correction. The article names all five layers and gives what each catches, misses and costs. The author is Ham Vocke, not Fowler, so the plan should credit "Ham Vocke, The Practical Test Pyramid (martinfowler.com)".

## Claim 2

Claim: Software Engineering at Google ranks the stand-ins of a test: a real implementation first, then a fake, then a stub or an interaction test.

Note lines: section 2, "Google, chapter on test doubles, 'Prefer Realism Over Isolation'..." ("Real implementations come first, fakes next, then stubs and interaction tests.").

Source opened: https://abseil.io/resources/swe-book/html/ch13.html (chapter 13, "Test Doubles"; primary).

What the source says: "A real implementation should be preferred over a test double." "If using a real implementation is not feasible within a test, the best option is often to use a fake in its place." "A fake is preferred over other test double techniques because it behaves similarly to the real implementation". On stubbing: "even when stubbing is appropriate, real implementations or fakes are still preferred". On interaction tests: "Interaction testing should be avoided when possible". The chapter has a section titled "Prefer Realism Over Isolation".

Mark: `confirmed`. The source ranks a real implementation first, a fake second, and stubbing and interaction testing after both. It does not rank stubbing against interaction testing, which matches the claim's "a stub or an interaction test".

## Claim 3

Claim: ISO/IEC 25010:2023 adds Safety as a quality characteristic, and its Reliability holds availability as a sub-characteristic.

Note lines: section 5, first bullet (ISO/IEC 25010:2023, from the Sonar summary). The note says the ISO page returned 403.

Sources opened:
- https://www.sonarsource.com/resources/library/iso-iec-25010-explained/ (secondary, cited by the note). It lists nine top-level characteristics, Safety among them. It calls Safety "One of the most significant additions in ISO/IEC 25010:2023" and says the 2023 revision introduces "Safety as a new top-level quality characteristic". It says Reliability has four sub-characteristics: faultlessness, availability, fault tolerance and recoverability.
- https://www.iso.org/standard/78176.html (primary catalogue page): HTTP 403, not read.
- https://committee.iso.org/standard/78176.html (primary catalogue page): the abstract says the model "is composed of nine characteristics (which are further subdivided into subcharacteristics)". It names none of them.
- https://assets.vde-verlag.de/iec-normen/preview-pdf/info_isoiec25010%7Bed2.0%7Den.pdf (primary text: the publisher's preview of ISO/IEC 25010:2023, ed. 2.0, found by search; the PDF text was extracted locally). The Foreword lists, among the main changes: "Safety has been added as a quality characteristic with subcharacteristics, i.e. operational constraint, risk identification, fail safe, hazard warning and safe integration." It also says "User interface aesthetics and maturity have been replaced with user engagement and faultlessness respectively" (in the 2011 edition, maturity was a sub-characteristic of Reliability; this is background knowledge, not from a source opened here). The preview stops before the model's clauses, so it shows no list of Reliability's sub-characteristics.

Mark: `confirmed`. The primary text confirms Safety as new. That Reliability includes availability is stated only by the Sonar summary, because the parts of the primary text I could open do not list Reliability's sub-characteristics. The primary also names the sub-characteristic "fail safe", where the note says "fail-safe behaviour"; this does not affect the claim.

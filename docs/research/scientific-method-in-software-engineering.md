# Applying the Scientific Method to Software Engineering

*How falsifiability and related scientific concepts turn into concrete engineering practice*

---

## 1. Summary

Science moves forward by trying to prove ideas wrong. Claims that survive serious attempts at refutation earn trust; claims that can't be tested earn none. Software has the same problem. Tests, monitoring, backups and design decisions are all claims about how a system behaves. Many of those claims are never put at risk.

This report maps six scientific concepts to software practice:

| Scientific concept | Core idea | Software practice |
| --- | --- | --- |
| Falsifiability | A claim is only meaningful if some observation could prove it false | Tests that must fail first, mutation testing, measurable SLOs |
| Counterexample | One counterexample disproves a universal claim | Property-based testing, fuzzing, shrinking |
| Multiple working hypotheses / strong inference | Hold several competing explanations and eliminate them | Hypothesis-driven debugging, `git bisect` |
| Replication | A result must be reproducible to be trusted | Flaky-test handling, hermetic builds, reproducible bugs |
| Pre-registration | Fix success criteria before seeing data | Canary rollback criteria, A/B test plans, SLOs |
| Duhem-Quine thesis | A failed test may point to a wrong auxiliary assumption | Test isolation, environment parity, testing the test |

The rule that ties them together is simple: **if you haven't seen it fail when it should, you don't know that it works.**

---

## 2. Falsifiability

### The concept

Karl Popper argued that what makes a theory scientific is that it can be tested and possibly refuted. "Everything happens for a reason" can't be wrong, so it says nothing. "Light bends by 1.75 arcseconds near the sun" can be wrong. When it survived the 1919 eclipse measurements, that meant something.

### In software

A test is a falsifiable claim: *"given this input, the system produces this output."* A test only has value if it could fail.

**Tests that can't fail (anti-patterns):**

- Assertions against mocks you configured to return the expected value
- Tautological tests that compute the expected value with the same logic as the code under test
- Tests that catch and swallow exceptions
- Snapshot tests that get re-approved without being read
- `assert response is not None` where the response can never be `None`

**Practices that make claims falsifiable:**

1. **Red before green (TDD).** Write the test, watch it fail, then make it pass. The failure proves the test can tell broken code from working code. Matt Pocock's `/tdd` skill for coding agents ([AIHero](https://www.aihero.dev/skills-tdd)) puts this into practice: one failing test at a time, only enough code to pass it, and expected values taken from the spec rather than from the implementation.

2. **Mutation testing.** Tools such as Stryker, PIT and mutmut inject small bugs (flipping a `<` to `<=`, deleting a line) and check whether your tests catch them. A surviving mutant is a bug your test suite can't detect. This is falsifiability applied to the tests themselves.

3. **Specific claims over vague ones.**
   - Not falsifiable: "the service should be fast"
   - Falsifiable: "p99 latency < 300 ms over a rolling 30-day window"

4. **Test through behaviour, not internals.** A test tied to private implementation details fails for the wrong reasons, such as a rename, and can pass for the wrong reasons too. Test through public seams so that a failure means the behaviour broke.

---

## 3. Counterexamples

### The concept

In mathematics, a universal claim ("for all n, P(n)") is disproved by a single counterexample. Confirming instances, however many, prove nothing.

### In software

Example-based tests check a handful of hand-picked cases. That is confirmation. **Property-based testing** turns this around: you state a universal property and let the tool look for a counterexample.

```python
from hypothesis import given, strategies as st

@given(st.text())
def test_roundtrip(s):
    assert decode(encode(s)) == s
```

The framework generates hundreds of inputs: empty strings, unicode, control characters, very long strings. When it finds a failure it **shrinks** it to the smallest reproducing case, the cleanest counterexample possible.

**Useful properties to state:**

- Round-trips: `parse(format(x)) == x`
- Invariants: a sorted list has the same length and elements as the input
- Idempotency: `apply(apply(x)) == apply(x)`. This is essential for Kubernetes reconcilers and IaC
- Oracle comparison: a new implementation matches the old or naive one

**Fuzzing** (AFL, libFuzzer, `go test -fuzz`) takes the same idea further: it searches the input space for inputs that crash the program or break an invariant.

---

## 4. Multiple Working Hypotheses and Strong Inference

### The concept

T.C. Chamberlin (1890) warned that scientists get attached to their first explanation and then notice only the evidence that supports it. His remedy was to keep several competing hypotheses alive at once. John Platt (1964) turned this into **strong inference**:

1. Devise alternative hypotheses
2. Design a crucial experiment that excludes one or more of them
3. Run it and get a clean result
4. Repeat with the survivors

### In software: debugging

Most wasted debugging time comes from chasing the first plausible cause.

**Hypothesis-driven debugging:**

1. Write down at least two or three candidate causes *before* changing anything.
   > *Pods are OOM-killed after deploy. H1: memory leak in new code. H2: new memory limit set too low. H3: traffic spike coincided with deploy.*
2. For each one, ask what observation would rule it out.
   > *H2 is excluded if the previous release also exceeds the new limit. H3 is excluded if request rate is flat.*
3. Run the cheapest test that rules out the most hypotheses.
4. Fix only once a single hypothesis is left standing.

**Tools that support elimination:**

- `git bisect` repeatedly falsifies "the bug was introduced before commit X," halving the search space each time
- Feature flags isolate one variable at a time
- Minimal reproductions strip away everything that isn't needed for the failure

### In software: design

In a design review, require at least two serious alternatives for any significant decision, and write down what evidence would favour each one. An ADR that lists only the chosen option is a confirmation, not a decision.

---

## 5. Replication

### The concept

One anomalous result rarely overturns a theory. It could be measurement error, contamination or chance. Results earn trust once they are independently reproduced.

### In software

**Reproducibility is a precondition for both testing and debugging.** A failure you can't reproduce can't be falsified, and neither can a fix you can't verify.

- **Flaky tests destroy evidence.** A test that sometimes fails teaches the team to ignore red builds, so the test stops being falsifiable in practice. Quarantine it, fix it or delete it. Never leave it in the suite as noise.
- **Hermetic and reproducible builds** (Nix, Bazel, pinned dependencies, lockfiles, digest-pinned container images) make sure the experiment is the same each time it runs.
- **Reproduce before you fix.** Write a failing test that captures the bug before you touch the code. It proves you understand the cause, and it stops the bug from coming back.
- **Benchmarks need repeated runs** with variance reported. A single 5% speedup is often noise.
- **Environment parity:** a result in staging only replicates in production if the environments really match.

---

## 6. Pre-registration

### The concept

If researchers choose their success criteria *after* seeing the data, almost any result can be made to look like support. Pre-registration means publishing the hypothesis and analysis plan before the experiment.

### In software

Decide what failure looks like **before** you look.

- **Canary and progressive delivery:** define the rollback criteria before the rollout (e.g. error rate > 0.5% or p99 > 400 ms for 5 minutes) and automate them (Argo Rollouts, Flagger). Otherwise a degraded canary gets rationalised away ("probably just noise").
- **A/B tests and product experiments:** fix the primary metric, minimum effect size and sample size up front. Checking results daily and stopping when they look good is p-hacking.
- **SLOs and error budgets** are pre-registered claims about reliability, with consequences agreed in advance.
- **Performance work:** state the expected improvement before optimising. If it doesn't appear, your model of the bottleneck was wrong. That tells you something.

---

## 7. The Duhem-Quine Thesis

### The concept

No hypothesis is tested in isolation. Every experiment depends on auxiliary assumptions: the instrument works, the sample is clean, the background theory holds. When a prediction fails, logic alone can't tell you whether the hypothesis or one of the assumptions is wrong.

### In software

A red test means *something* in the chain is wrong, and the code under test is only one candidate:

- The test itself is wrong
- Test data or fixtures are stale
- The environment differs (time zone, locale, network, versions)
- A mock no longer matches the real dependency's behaviour
- Shared state leaked in from another test

**Practices:**

- **Keep auxiliary assumptions few.** Isolated, deterministic tests have fewer places to go wrong.
- **Mock only at system boundaries** (external APIs, time, randomness). Every mock of your own code adds an assumption that can silently drift from reality. The `/tdd` skill states this explicitly: never mock your own modules.
- **Contract tests** (e.g. Pact) check that the assumptions encoded in mocks still match the real service.
- **Test the instruments:** verify that alerts fire, that health checks can actually fail, and that monitoring sees what you think it sees.

---

## 8. Risky Predictions in Operations

Popper valued *risky* predictions, ones that would clearly be refuted if the theory were false. Operations is full of claims that are never put at risk.

| Untested claim | Risky test |
| --- | --- |
| "We have backups" | Scheduled restore drills with measured RTO/RPO |
| "The system tolerates node loss" | Chaos engineering: kill the node (Chaos Mesh, Litmus) |
| "The alert will fire" | Trigger the condition deliberately and confirm the page arrives |
| "Failover works across sites" | Game days with real failover between sites |
| "The cluster can be rebuilt from Git" | Periodically rebuild a cluster from scratch with GitOps |
| "Security controls block X" | Red-team exercises, penetration tests |

Chaos engineering follows the scientific method most directly:

1. Define steady state (a measurable hypothesis)
2. Predict that steady state will hold under a specific failure
3. Inject the failure
4. Try to disprove the prediction

---

## 9. Proof by Contradiction and Adversarial Review

### The concept

Assume the claim is false and follow the consequences until they become impossible. More broadly, take the adversary's position on purpose.

### In software

- **Pre-mortems:** "It's six months from now and this project failed. Why?" Assume failure, then work out the causes.
- **Threat modelling (STRIDE):** assume an attacker and look for how the design breaks.
- **Red teaming and devil's advocate reviews:** give someone the job of attacking the proposal.
- **Assertions and invariants in code:** state what must never happen and fail loudly if it does, rather than continuing in an impossible state.
- **Formal methods** (TLA+, model checkers) search the whole state space for a counterexample to a safety property. This is the rigorous version of the same idea.

---

## 10. Applying This to AI-Assisted Development

Coding agents make these principles more important, because agents readily produce tests that pass. That is not the same as tests that could fail.

Common failure modes:

- Writing implementation first, then tests shaped to fit it
- Computing expected values with the code under test (tautology)
- Mocking internal modules until everything goes green
- Writing many tests at once before any behaviour exists

The `/tdd` skill by Matt Pocock ([AIHero](https://www.aihero.dev/skills-tdd)) counters these with rules that all come down to falsifiability:

- **One test at a time, red before green.** Every test is shown to be capable of failing.
- **Expected values come from the spec**, not the implementation. No tautologies.
- **Agreed seams first.** Tests target public behaviour, so they fail for the right reasons.
- **Mocks only at system boundaries.** Fewer hidden auxiliary assumptions.
- **Signs it's working:** renaming an internal function breaks no tests, and test names describe capabilities rather than internals.

The skill is also candid that agents don't always comply and that critical slices need watching. That fits the theme too: don't trust the claim "the agent did TDD" without evidence.

---

## 11. Checklist

**For every test**

- [ ] Have I seen it fail?
- [ ] Does the expected value come from the requirement, not the code?
- [ ] Would it survive an internal refactor that keeps the behaviour?
- [ ] Are mocks limited to real system boundaries?

**For the test suite**

- [ ] Does mutation testing show that it catches injected bugs?
- [ ] Are universal claims covered by property-based tests?
- [ ] Are flaky tests quarantined and tracked?

**For debugging**

- [ ] Did I list at least two hypotheses before changing code?
- [ ] Did I reproduce the bug as a failing test before fixing it?

**For releases and experiments**

- [ ] Were rollback and success criteria defined before rollout?
- [ ] Are they automated?

**For operations**

- [ ] Have backups been restored recently?
- [ ] Have alerts been triggered on purpose?
- [ ] Has failure tolerance been tested with real fault injection?

**For design decisions**

- [ ] Were at least two serious alternatives considered?
- [ ] Is it written down what evidence would show the decision was wrong?

---

## 12. Conclusion

Popper's point was that scientific credibility comes from surviving attempts at refutation, not from piling up confirmations. Engineering credibility works the same way. A green build, a backup job that reports success and a healthy dashboard are confirmations. They only carry weight if the tests, backups and dashboards behind them have been shown to fail when they should.

---

## Sources and Further Reading

- Matt Pocock, *The /tdd Skill*, AIHero, <https://www.aihero.dev/skills-tdd>
- Karl Popper, *The Logic of Scientific Discovery* (1959); *Conjectures and Refutations* (1963)
- T.C. Chamberlin, "The Method of Multiple Working Hypotheses," *Science* (1890)
- John R. Platt, "Strong Inference," *Science* 146 (1964)
- Pierre Duhem, *The Aim and Structure of Physical Theory* (1906); W.V.O. Quine, "Two Dogmas of Empiricism" (1951)
- Principles of Chaos Engineering, <https://principlesofchaos.org>
- Kent Beck, *Test-Driven Development: By Example* (2002)

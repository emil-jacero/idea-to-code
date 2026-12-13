# Test strategy: frontend web app

## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
| --- | --- | --- | --- | --- | --- |
| Static check | Source files | `pnpm typescript` and `pnpm eslint` | Type errors and lint rule breaks | Business logic bugs | Cheap and fast |
| Unit | Functions, reducers and hooks, in jsdom with no real browser | `pnpm test:unit`, run by Vitest | Logic errors | Rendering and wiring | Fast |
| Component | One component, in a real browser | `npx playwright test --project=components`, with story files and the `mount` fixture | The behaviour of one component, queried by user-facing roles and text | Page wiring and the real network | Medium |
| Integration with a mocked network | A page or a large part of the app, with the network mocked | MSW in the test, or `page.route()` with `route.fulfill()` in Playwright | Data handling, and loading and error states | The contract with the real backend | Medium; stubs persist unless reset |
| End-to-end | The full app in a real browser | Playwright or Cypress | Whole-flow failures | Edge cases | Slowest and most prone to flakiness; sharding in CI and trace files on retry reduce the cost |
| Visual regression | Page screenshots | `toHaveScreenshot` in Playwright, with baseline images stored beside the test file | A screenshot that differs from the stored one: it compares each screenshot with a stored one | Not settled | Rendering varies with the host operating system, its version, its settings and its hardware, so run it in one fixed environment |
| Accessibility check | The rendered DOM | axe-core in the tests, or the Storybook a11y addon | About 57% of accessibility issues; a person checks the rest, and incomplete results need manual review | The rest of the issues, which a person checks | Cheap to add to existing tests; not settled |

## Outside systems

| System | Stand-in |
| --- | --- |
| Backend API | The real backend in a few end-to-end tests; MSW mocks or Playwright route mocks in integration tests |
| Auth provider | A stub of the provider that skips its interface |
| Analytics and third-party scripts | Blocked or routed in the tests; their own behaviour is not tested |
| Browser | A real browser, and only the browsers that the tests need |

## Not tested

- Every browser and every operating system: each added browser costs CI time, so install only what is needed.
- Look and feel beyond the baseline screenshots: baselines are flaky across environments and cost upkeep.
- Usability with real users: it needs people, not tests.
- Real backend load and failure modes: integration tests mock the network, so they need a real environment.
- Third-party scripts and their own behaviour: they are not under the control of the team.
- Accessibility beyond the automated rules: a person checks the rest.

## Criteria of a critical behaviour

- accessibility: the sign-in form can be used with a keyboard and a screen reader.
- availability: a signed-in user can still reach the main page when the backend is slow.
- privacy: analytics does not load before consent is given.
- destructive operation: a delete-account button asks for confirmation and cannot run twice.

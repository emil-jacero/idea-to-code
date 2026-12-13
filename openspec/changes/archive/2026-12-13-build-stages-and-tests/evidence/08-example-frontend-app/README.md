# Research note: test strategy for a frontend web app

## Short answer

- A frontend app usually needs static checks, unit tests, component tests, integration tests with a mocked network, a few end-to-end tests in a real browser, and accessibility checks. Visual regression is optional.
- Test what the user sees, through roles and text (S2, S1). Prefer a real browser for end-to-end and component tests (S1, S4, S8).
- Stand-ins: a real backend for a few end-to-end flows, MSW or Playwright route mocks for the rest (S1, S3). Stub third-party sites you do not control (S1, S9).
- Visual regression and axe-core catch some problems but not all (S5, S6). Manual checks stay needed.

Source tags: S-numbers are in Sources. E01 is the earlier general note at `evidence/01-test-strategy-templates/README.md` (sections 2 and 3). Its claims are cited as E01 and were not re-fetched here.

## 1 Kinds of test

Each kind below is common in frontend repos. The tool names are examples from the cited docs.

- **Static checks (types, lint).** Runs against source files. Tools: TypeScript (S13), ESLint and Prettier. Seen as `pnpm typescript` and `pnpm eslint` in MUI (S11). Catches type errors and lint rule breaks. Misses business logic bugs (E01, Dodds). Cheap and fast.
- **Unit tests.** Runs against functions, reducers and hooks, without a real browser. Vue runs them with Vitest, via `nr test` and `nr test-unit` (S12). MUI runs them in jsdom via `pnpm test:unit` (S11). Catches logic errors. Misses rendering and wiring. Fast.
- **Component tests.** Renders one component. Two options: Vitest browser mode with a provider such as Playwright or WebDriverIO (S8), or Playwright component tests in a real browser, run with `npx playwright test --project=components`, using `*.story.tsx` files and the `mount` fixture (S4). Queries should follow user-facing roles and text (S2). Catches the behaviour of one component. Misses page wiring and the real network. Medium cost.
- **Integration tests with a mocked network.** Renders a page or a large part of the app. Network calls are mocked with MSW, which intercepts requests with the Service Worker API in the browser (S3), or with `page.route()` and `route.fulfill()` (S1). Catches data handling, loading and error states. Misses the real backend contract (E01, Pact). Medium cost. Cleanup needs care: stubs persist unless reset (S9).
- **End-to-end tests in a real browser.** Runs the full app with Playwright (S1) or Cypress (S9). Catches whole-flow failures (E01, Fowler). Misses edge cases. Slowest and most prone to flakiness (E01, Fowler). Cost reduces with CI sharding and trace files on retry (S1).
- **Visual regression.** Playwright `toHaveScreenshot` compares against baseline images stored beside the test file in a `*.spec.ts-snapshots` folder (S5). Catches unwanted pixel changes. Misses meaning and usability. Flaky across host OS, fonts and hardware, so run in one fixed environment (S5). Default threshold is 0.2 (S5).
- **Accessibility checks.** axe-core runs in tests or through the Storybook a11y addon (S6, S10). Catches WCAG violations in the rendered DOM. Misses most issues: axe-core finds on average 57 percent of WCAG issues automatically (S6, S10). Incomplete results need manual review (S6). Cheap to add to existing tests.

## 2 Outside systems

Stand-in order follows E01 (real first, then fake, then stub, then mock, from Google chapter 13). Frontend-specific stand-ins come from the sources named.

- **Backend API.** Real backend in a few end-to-end tests (S1: "guarantee the response needed"). Mock in integration tests with MSW (S3) or `page.route()` (S1). Contract checks with the backend are judgement, with E01 (Pact) as the lead.
- **Auth provider (for example OAuth).** Real provider is hard to reach in tests. Cypress suggests stubbing the provider and bypassing its UI (S9). Playwright says not to test third-party sites you do not control (S1).
- **Analytics and other third-party scripts.** Not tested for their own behaviour (S1). Block or route them in tests (S1). Whether to block them in every test is judgement.
- **The browser itself.** Real browser in end-to-end and component tests (S4, S8). Install only the browsers you need (S1). Choice of browsers is judgement.

## 3 Not tested

- **Every browser and every OS.** Playwright advises installing only the browsers needed (S1). Running several browsers in CI is optional in MUI (S11, `VITEST_BROWSERS`). Why: cost. Source for the choice: S1, S11. Coverage per browser: judgement.
- **Look and feel beyond baseline screenshots.** Visual baselines are flaky across environments (S5). Why: maintenance cost. Judgement.
- **Usability with real users.** Fowler places UI tests outside what they catch (E01, Fowler practical pyramid). Why: needs people, not tests. Judgement with E01 lead.
- **Real backend load and failure modes.** Mocked in integration tests (S3). Why: needs a real environment. Judgement.
- **Third-party scripts' own behaviour.** Not tested (S1). Why: not under the team's control.
- **Accessibility beyond automated rules.** Axe-core covers about 57 percent (S6). Why: rest needs manual review. Source: S6, S10.

## 4 Criteria

Four criteria always hold: money, lost data, security, public contract. Candidates beyond them:

- **accessibility**: the sign-in form can be used with a keyboard and a screen reader. Source for the tool: S6, S10. Criterion itself: judgement.
- **availability**: a signed-in user can still reach the main page when the backend is slow. ISO/IEC 25010 Reliability lists availability (E01, secondary Sonar summary). Judgement for the frontend case.
- **privacy**: analytics does not load before consent is given. Not settled as an ISO field (E01). Judgement.
- **irreversible operation**: a delete-account button asks for confirmation and cannot run twice. Judgement.

Examples for the four fixed ones (judgement, using the example behaviours the owner asked for): money: the checkout button sends the total the backend expects; security: the sign-in form does not leak the token to a third-party script.

## 5 Published guides

- **MUI (material-ui)**, https://github.com/mui/material-ui/blob/master/CONTRIBUTING.md (S11). Sections on testing: "Sending a pull request", "CI checks and how to fix them" (one entry per job: test_static, test_unit, test_browser, test_regressions, test_types, argos), "Coding style". Commands: `pnpm test:unit`, `pnpm test:browser`, `pnpm test:regressions`, `pnpm typescript`, `pnpm eslint`.
- **Vue core**, https://github.com/vuejs/core/blob/main/.github/contributing.md (S12). Sections: "Development Setup", "Git Hooks", "Scripts", "Project Structure", "Contributing Tests", "Testing Type Definition Correctness". Commands: `nr test-unit`, `nr test-e2e`, `nr test-dts`. Vitest is named. Playwright and Cypress are not named.

Excalidraw's CONTRIBUTING.md was also fetched. It is a pointer to an external page only, so it is not counted here.

## 6 Draft of the worked example

```
## Kinds of test

| Kind | Runs against | Where | Catches | Misses | Costs |
|---|---|---|---|---|---|
| Static checks | source files | `tsconfig.json`, lint config; `pnpm typescript`, `pnpm eslint` (S11) | type errors, lint breaks | business logic (E01) | cheap |
| Unit | functions, hooks, reducers (jsdom) | `src/**/*.test.ts`; `pnpm test:unit` (S11, S12) | logic errors | rendering, wiring | fast |
| Component | one component in a real browser | `*.story.tsx` and `tests/components/*.spec.ts`; `npx playwright test --project=components` (S4) | component behaviour by role and text (S2) | page wiring, network | medium |
| Integration, mocked network | a page, network mocked | `tests/integration/*.test.ts`; MSW (S3) | data, loading, error states | backend contract (E01) | medium |
| End-to-end | full app in a real browser | `tests/e2e/*.spec.ts`; `npx playwright test` (S1) | whole flows (E01) | edge cases (E01) | slow, flaky (E01) |
| Visual regression | page screenshots | `*.spec.ts-snapshots/`; `toHaveScreenshot` (S5) | pixel changes | meaning (judgement) | medium, flaky across OS (S5) |
| Accessibility | rendered DOM | axe-core in tests (S6) | WCAG violations (S6) | issues axe-core cannot flag automatically (S6: 57 percent are found) | cheap |

## Outside systems

| System | Stand-in |
|---|---|
| Backend API | real backend in end-to-end (S1); MSW mocks in integration (S3) |
| Auth provider | stub the provider and skip its UI (S9) |
| Analytics and third-party scripts | block or route them (S1) |
| Browser | real browser, only the needed ones (S1, S4) |

## Not tested

- Every browser and OS: cost; install only what is needed (S1).
- Look and feel beyond baselines: flaky and costly to keep (S5); judgement.
- Real users' usability: needs people (E01); judgement.
- Backend load and failure: needs a real environment; judgement.
- Third-party scripts' own behaviour: not under our control (S1).

## Criteria of a critical behaviour

- money: the checkout button sends the total the backend expects; judgement.
- lost data: a form draft is kept after a failed save; judgement.
- security: the sign-in form does not expose the token to third-party scripts; judgement.
- public contract: the API client sends the request shape the backend documents; judgement with E01 (Pact).
- accessibility: the sign-in form works with keyboard and screen reader; judgement with S6.
- availability: the main page loads when the backend is slow; judgement with E01 (ISO 25010).
- privacy: analytics does not load before consent; not settled.
```

Row sources: rows tagged with S-numbers rest on that source. Rows marked judgement have no primary source here.

## Gaps

- web.dev, "UI testing strategies" (https://web.dev/articles/ui-testing-strategies): returned 404 twice. Not read. Its trade-offs are not settled here.
- Excalidraw CONTRIBUTING.md: only a pointer to an external page. Not read.
- Vitest browser mode: the page does not state whether it is stable. Not settled.
- ISO/IEC 25010 and the TypeScript handbook on runtime behaviour: not re-read here. Taken from E01 as lead only.
- ESLint, Prettier and Testing Library per-framework docs: not read.
- Auth and analytics stand-ins beyond the cited pages: not settled.
- The Storybook addon page for visual regression: not read.

## Sources

- S1 Playwright, Best practices: https://playwright.dev/docs/best-practices
- S2 Testing Library, Guiding principles: https://testing-library.com/docs/guiding-principles
- S3 Mock Service Worker, docs: https://mswjs.io/docs/
- S4 Playwright, Component tests: https://playwright.dev/docs/test-components
- S5 Playwright, Visual comparisons: https://playwright.dev/docs/test-snapshots
- S6 axe-core, README: https://github.com/dequelabs/axe-core/blob/develop/README.md
- S7 Storybook, Vitest addon: https://storybook.js.org/docs/writing-tests/integrations/vitest-addon
- S8 Vitest, Browser mode: https://vitest.dev/guide/browser/
- S9 Cypress, Best practices: https://docs.cypress.io/app/core-concepts/best-practices
- S10 Storybook, Accessibility testing: https://storybook.js.org/docs/writing-tests/accessibility-testing
- S11 MUI, CONTRIBUTING.md: https://github.com/mui/material-ui/blob/master/CONTRIBUTING.md
- S12 Vue core, contributing guide: https://github.com/vuejs/core/blob/main/.github/contributing.md
- S13 TypeScript, Handbook intro: https://www.typescriptlang.org/docs/handbook/intro.html
- E01 (earlier general note, sections 2 and 3, cited through that note): https://abseil.io/resources/swe-book/html/ch13.html ; https://martinfowler.com/articles/practical-test-pyramid.html ; https://kentcdodds.com/blog/write-tests ; https://docs.pact.io/getting_started/what_is_contract_testing ; https://www.sonarsource.com/resources/library/iso-iec-25010-explained/ (secondary)

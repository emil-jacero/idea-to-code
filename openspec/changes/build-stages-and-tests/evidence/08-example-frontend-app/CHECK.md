# Check of the note

## Claim 1

Claim: Testing Library's guiding principles advise testing what the user sees through roles and text, and MSW or Playwright route mocks stand in for the network.

Note lines: Short answer, bullets 2 and 3 (S2, S1; S1, S3); section 1, "Component tests" and "Integration tests with a mocked network" (S2; S3, S1).

Sources opened:

- S2 https://testing-library.com/docs/guiding-principles (and its source file https://raw.githubusercontent.com/testing-library/testing-library-docs/main/docs/guiding-principles.mdx): the page says "The more your tests resemble the way your software is used, the more confidence they can give you" and asks for utilities that "deal with DOM nodes rather than component instances" and are useful "for testing the application components in the way the user would use it". It does not mention roles, text, labels, queries or accessibility.
- S1 https://playwright.dev/docs/best-practices: "Automated tests should verify that the application code works for the end users"; "we recommend prioritizing user-facing attributes and explicit contracts", with `page.getByRole('button', { name: 'submit' })` as the recommended locator. For third-party dependencies it says to use the Playwright Network API to "guarantee the response needed", with an example using `page.route(...)` and `route.fulfill(...)`.
- S3 https://mswjs.io/docs/: "Mock Service Worker (MSW) is an API mocking library for browser and Node.js. It helps you intercept, observe, and affect the network of your application"; "MSW uses the Service Worker API to intercept actual production requests on the network level."
- Not cited by the note, opened to find a fix: https://testing-library.com/docs/queries/about ("Priority" section): "your test should resemble how users interact with your code"; the query order puts `getByRole`, `getByLabelText`, `getByPlaceholderText`, `getByText`, `getByDisplayValue` first.

Mark: not confirmed. The network part holds (S3 for MSW, S1 for `page.route` and `route.fulfill`), and S2 does advise testing the way the user uses the app. The part that fails is "through roles and text": the Testing Library guiding principles page (S2) says nothing about roles or text. Playwright (S1) states it for its locators, and the Testing Library "About Queries" page above states it, so citing that page in place of S2, or naming Playwright, would fix the claim. The same misattribution is in section 1 of the note ("Queries should follow user-facing roles and text (S2)").

## Claim 2

Claim: Visual regression tools and axe-core catch some visual and accessibility problems but not all, so manual checks stay needed.

Note lines: Short answer, bullet 4 (S5, S6); section 1, "Visual regression" (S5) and "Accessibility checks" (S6, S10); section 3, last bullet (S6, S10).

Sources opened:

- S6 https://github.com/dequelabs/axe-core/blob/develop/README.md: "With axe-core, you can find on average 57% of WCAG issues automatically." and "axe-core will return elements as "incomplete" where axe-core could not be certain, and manual review is needed."
- S10 https://storybook.js.org/docs/writing-tests/accessibility-testing: axe-core "automatically catches up to 57% of WCAG issues"; the Incomplete tab "highlights areas that you should confirm manually because they could not be checked automatically".
- S5 https://playwright.dev/docs/test-snapshots: `toHaveScreenshot()` compares screenshots against reference images, with a pixel `threshold` (default `0.2`) and an optional `maxDiffPixels`; rendering "can vary based on the host OS, version, settings, hardware", so tests should run "in the same environment where the baseline screenshots were generated". The only sentence on review is "You should commit this directory to your version control (e.g. `git`), and review any changes to it." The page does not say that screenshot comparison misses visual problems or that manual checks are still needed.

Mark: not confirmed. The axe-core part holds: S6 and S10 state that it finds about 57 percent of WCAG issues and that incomplete results need manual review. The part that fails is the visual regression half: S5 does not state that visual regression catches only some visual problems, or that manual checks are still needed because of it. That half is the note's own inference (the note's "Misses meaning and usability" in section 1 carries no source). Mark it as judgement, or cite a source that states it.

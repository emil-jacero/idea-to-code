# Second pass on two frontend claims

## Short answer

1. Testing Library and network mocks: settled. The priority order comes from About Queries, the user-first principle from Guiding Principles, and the network stand-in part from MSW and Playwright route mocks.
2. Visual regression and axe-core: not settled for the visual part. The axe-core part is settled (automated testing finds about 57% of WCAG issues, and incomplete results need manual review). No primary source checked states that screenshot comparison misses visual problems.

Note on quotes: the fetch tool returned page content through a summarizing model, so each quote below is the text as returned, not a verified verbatim copy. Check the exact wording against the live page before the example ships.

## Claim 1: "Testing Library advises testing what the user sees by querying through roles and text, and MSW or Playwright route mocks stand in for the network."

Mark: `settled`

Sources:

- https://testing-library.com/docs/queries/about (section Priority). Quotes:
  - getByRole: "This should be your top preference for just about everything."
  - getByLabelText: "This method emulates that behavior, so it should be your top preference."
  - getByText: "Outside of forms, text content is the main way users find elements."
- https://testing-library.com/docs/guiding-principles. Quote: "The more your tests resemble the way your software is used, the more confidence they can give you." This page is the source for the user-first principle. It names no roles or text, so the role and text ranking comes from About Queries.
- https://mswjs.io/docs/. Quote: "MSW uses the Service Worker API to intercept actual production requests on the network level." It also says it works "without patching the application's code" (the page's "Instead of patching `fetch`..." line).
- https://playwright.dev/docs/network (page.route and route.fulfill). Quote: "You can mock API endpoints via handling the network requests in your Playwright script." and "route.fulfill() answers it without touching the network".

## Claim 2: "Visual regression tools and axe-core catch some visual and accessibility problems but not all, so manual checks stay needed."

Mark: `not settled` (visual part); the axe-core part is `settled`.

Sources for the axe-core part (settled):

- https://github.com/dequelabs/axe-core (README). Quotes: "With axe-core, you can find on average 57% of WCAG issues automatically." and "axe-core will return elements as "incomplete" where axe-core could not be certain, and manual review is needed."

Visual part (not settled): no source checked states that screenshot comparison misses visual problems or needs human review for what it cannot see.

Searched:

- https://playwright.dev/docs/test-snapshots (visual comparisons). It lists rendering variation by host OS, hardware and settings, the need for consistent environments, and hover effects captured in screenshots. It says to review snapshot changes in version control. It never says what comparison fails to catch.
- https://storybook.js.org/docs/writing-tests/visual-testing. It says UI changes "need to be verified by your team" and that visual tests check "a large subset of component functionality". The second line implies a gap but does not state that visual comparison misses problems. Not enough to settle the claim.

To settle the visual part, a source would need to state a limit of screenshot comparison (for example, that it cannot judge meaning, usability, or content that is not pixel-visible). Options: quote a sentence from another visual testing tool's docs, or reword the example to say only "axe-core finds about 57% of WCAG issues automatically, so manual checks stay needed" and drop the visual claim.

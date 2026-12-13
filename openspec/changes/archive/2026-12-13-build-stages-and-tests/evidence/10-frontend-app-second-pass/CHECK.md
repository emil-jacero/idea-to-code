# Check of the note

Each source was opened with the web fetch tool. Quotes marked "verbatim" were also matched against the raw source text of the page (the docs repo file, or the page's HTML).

## Claim 1

Claim: "Testing Library advises testing what the user sees by querying through roles and text, and MSW or Playwright route mocks stand in for the network."

Sources opened:

- https://testing-library.com/docs/queries/about (raw source: https://raw.githubusercontent.com/testing-library/testing-library-docs/main/docs/queries/about.mdx). The Priority section says that "your test should resemble how users interact with your code (component, page, etc.) as much as possible", and recommends first "Queries Accessible to Everyone", which "reflect the experience of visual/mouse users as well as those that use assistive technology". On `getByRole`: "This should be your top preference for just about everything." On `getByText`: "Outside of forms, text content is the main way users find elements." (verbatim)
- https://testing-library.com/docs/guiding-principles (raw source: https://raw.githubusercontent.com/testing-library/testing-library-docs/main/docs/guiding-principles.mdx). "The more your tests resemble the way your software is used, the more confidence they can give you." (verbatim) This page states the user-first principle but names no query.
- https://mswjs.io/docs/. Describes MSW as an "API mocking library for browser and Node.js" (page description) and says "MSW uses the Service Worker API to intercept actual production requests on the network level." (verbatim, from the page HTML)
- https://playwright.dev/docs/network (raw source: https://raw.githubusercontent.com/microsoft/playwright/main/docs/src/network.md). The Mock APIs section points to how to "mock API requests and never hit the API", and the Handle requests section says "You can mock API endpoints via handling the network requests in your Playwright script." The section on request interception says `route.fulfill()` "answers it without touching the network". (verbatim)

Note on wording: the docs say tests should resemble how users interact with the code; "what the user sees" is the note's paraphrase. The query ranking (role first, text as the main way outside forms) backs it.

Mark: `confirmed`

## Claim 2

Claim: "axe-core finds on average about 57% of WCAG issues automatically, and its incomplete results need manual review."

Sources opened:

- https://github.com/dequelabs/axe-core (README; raw source: https://raw.githubusercontent.com/dequelabs/axe-core/develop/README.md). "With axe-core, you can find on average 57% of WCAG issues automatically. Additionally, axe-core will return elements as "incomplete" where axe-core could not be certain, and manual review is needed." (verbatim, bold markup removed)

Mark: `confirmed`

# Pages Markdown rendering (read 2026-12-06)

Written by the session from the research agent's report (the agent could not write files).

## 1. Classic Pages build (branch source, Jekyll)
- Default plugins, cannot be disabled: jekyll-optional-front-matter, jekyll-readme-index, jekyll-titles-from-headings, jekyll-relative-links, others. https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/about-github-pages-and-jekyll
- jekyll-relative-links rewrites `bar.md#frag` to `bar.html#frag` (keeps the fragment). https://github.com/benbalter/jekyll-relative-links/blob/master/lib/jekyll-relative-links/resolver.rb
- Processor: kramdown, input GFM (kramdown-parser-gfm 1.1.0). https://github.com/github/pages-gem/blob/master/lib/github-pages/configuration.rb
- Alerts: no alert handling in kramdown-parser-gfm or cmark-gfm; `> [!NOTE]` most likely renders as a plain blockquote with literal text. Inferred from source, UNCONFIRMED by a build.
- Heading ids: kramdown-parser-gfm generate_gfm_header_id matches GitHub (`Stage 3: Tests first` -> `stage-3-tests-first`). By source, UNCONFIRMED on a live build. https://github.com/kramdown/parser-gfm/blob/master/lib/kramdown/parser/gfm.rb

## 2. Actions publishing
- Source "GitHub Actions" in Settings > Pages; environment `github-pages`. https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Latest: configure-pages v6.0.0, upload-pages-artifact v5.0.0, deploy-pages v5.0.1 (GitHub API, 2026-12-06).
- Deploy job needs `pages: write`, `id-token: write`. https://github.com/actions/deploy-pages
- configure-pages `enablement: true` needs a token other than GITHUB_TOKEN; so Pages is turned on once by hand in Settings. https://github.com/actions/configure-pages/blob/main/action.yml

## 3. Renderers
| option | alerts | anchors | dependency |
|---|---|---|---|
| Pages classic (kramdown GFM) | no (inferred) | yes (by source) | none |
| markdown-it-py (alerts since 4.1.0) + mdit-py-plugins | yes | UNCONFIRMED | 2 pip packages (+ mdurl) |
| Python-Markdown 3.11 | no | partial | 1 pip package |
| pandoc gfm (alerts since 3.1.10) | yes | UNCONFIRMED | one binary |
| REST POST /markdown mode=gfm | yes (live test) | no ids returned | token + network per document |

Sources: https://github.com/executablebooks/markdown-it-py/blob/master/CHANGELOG.md, https://github.com/jgm/pandoc/releases, https://docs.github.com/en/rest/markdown/markdown

## 4. Limits
- Site 1 GB; 10 builds/hour applies to the branch build, not a custom Actions workflow. https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- Actions upload any directory; the site is served under `/idea-to-code/`, so links must stay relative.

# Library health indicators: what sources name, and how a script gets them

Research date: 2026-12-09. Raw fetch and probe output is in `raw/` next to this file. `raw/probe_log.txt` holds the URL, HTTP code and time of each probe call.

## Answer

Four public sources name most of the indicators a planning step needs: the OpenSSF Scorecard checks, the OpenSSF evaluation guide, the CHAOSS metrics, and the OpenSSF Best Practices badge. The deps.dev v3 API gives most of the machine-readable values in one place: the package versions, licences, advisory IDs, provenance, the Scorecard result for the source repository, and the dependency graph. The OSV API answers the known-vulnerability question for one package version. The PyPI JSON API and the npm registry add release dates, yanked or deprecated versions, maintainers and npm install scripts. Two checks cannot be done from a public API: a commit count over a period (the registries do not give it) and the "Time to First Response" and "Contributor Absence Factor" metrics, which need a tool run against the repository. The two numeric thresholds the sources give most clearly are 12 months (OpenSSF evaluation guide: activity and release recency) and "one commit per week in the last 90 days" (Scorecard Maintained). The probe shows that a missing package returns 404 from the registries and from deps.dev, but OSV returns an empty result for it, so OSV cannot prove that a name exists. Existence has to come from the registry or deps.dev.

## Sources used

Short labels used in the tables below.

- S1 Scorecard checks: https://raw.githubusercontent.com/ossf/scorecard/main/docs/checks.md
- S2 OpenSSF evaluation guide: https://raw.githubusercontent.com/ossf/wg-best-practices-os-developers/main/docs/Concise-Guide-for-Evaluating-Open-Source-Software.md (page: https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software)
- S3 deps.dev API v3 reference: https://docs.deps.dev/api/v3/
- S4 OSV API: https://google.github.io/osv.dev/api/ , POST /v1/query: https://google.github.io/osv.dev/post-v1-query/ , GET /v1/vulns/{id}: https://google.github.io/osv.dev/get-v1-vulns/
- S5 CHAOSS metric pages (HTML read, tags stripped): https://www.chaoss.community/kbtopic/all-metrics/ and the single pages under https://www.chaoss.community/kb/metric-<name>/ (names used below: contributor-absence-factor, libyears, time-to-first-response, release-frequency, upstream-code-dependencies, licenses-declared, open-source-security-foundation-openssf-best-practices-badge)
- S6 Registry APIs: PyPI JSON API https://docs.pypi.org/api/json/ (read, HTML with tags stripped); npm downloads API https://github.com/npm/registry/blob/main/docs/download-counts.md (read); npm registry document fields: probe only (the raw npm registry API document was not found, see Open points).
- S7 Best Practices Badge API: https://raw.githubusercontent.com/coreinfrastructure/best-practices-badge/main/docs/api.md ; endoflife.date API: probe only (see Open points).

## The indicators

Each row names its source label. "none" means the source gives no number. "by reading" means the value needs a person or a tool run.

### 1. The library exists and is the one meant

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Package record in its registry | The name is published in the registry the plan names | S2 "Verify Authenticity" (check its name) | none | PyPI: `GET https://pypi.org/pypi/<name>/json`, HTTP 200 or 404. npm: `GET https://registry.npmjs.org/<name>`. deps.dev: `GET /v3/systems/{pypi or npm}/packages/{name}`, HTTP 404 when missing |
| Source repository linked from the package | Lets a reader check the code that is published | S2 "Verify Authenticity" (check the project website; verify the fork relation on GitHub/GitLab) | none | deps.dev `GET /v3/systems/{system}/packages/{name}/versions/{version}`, field `relatedProjects[].projectKey.id`; PyPI `info.project_urls`; npm `repository` |
| Affiliation with a foundation | Whether a foundation stands behind the project | S2 "Verify Authenticity" | none | by reading (no field in the sources read) |
| Creation time of the project | Age of the project; very new projects give little history | S2 "Verify Authenticity" (check its creation time) | none | npm `time.created`; PyPI: earliest `upload_time_iso_8601` in `releases`, a proxy only |
| Popularity | Adoption as a rough sign of who looks at the code | S2 "Verify Authenticity" (popularity), "Adoption" | none | deps.dev `GET /v3/projects/{id}`, fields `starsCount`, `forksCount` (host-reported); npm downloads API, see section 6 |
| Similar name more popular (typosquatting check) | A look-alike name may be the trap | S2 "Name Verification" | none | by reading (the sources give no lookup of similar names) |
| Scorecard `Maintained`-style check for a new project | Scorecard does not score a project younger than 90 days | S1 "Maintained" | "younger than 90 days: not assessed" (the source's own rule) | deps.dev `GET /v3/projects/{id}`, `scorecard.checks[]` with `name` "Maintained" |

### 2. Maintenance

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Activity level | Recent commits exist | S2 "Activity Level" | "significant recent activity ... within the previous 12 months" (S2) | by reading for the commit date (not in any registry or deps.dev field read); host API not probed |
| Release recency | The last release is recent | S2 "Release Recency" | "within the previous 12 months" (S2) | deps.dev `GET /v3/systems/{system}/packages/{name}`, `versions[].publishedAt` and `versions[].isDefault`; PyPI `releases.<v>[].upload_time_iso_8601`; npm `time.<version>` |
| Recent release or announcement | The maintainer communicates | S2 "Communication" | none | by reading |
| Maintainer count | More than one maintainer reduces single-person risk | S2 "Maintainer Diversity" (S2 also notes that many widely used projects have one maintainer) | "more than one" (S2) | npm `maintainers[]` in `GET https://registry.npmjs.org/<name>`; PyPI: no maintainer list in the JSON, only `info.author` and `info.maintainer` strings (see Open points) |
| Version string stability | Pre-1.0 or pre-release labels signal instability | S2 "Version Stability" | "begin with 0, or include alpha or beta" (S2) | deps.dev `versions[].versionKey.version`; the version string is read and tested by a script |
| Scorecard `Maintained` | Commits in the last 90 days | S1 "Maintained" | "at least one commit per week during the previous 90 days" for the highest score; archived projects get the lowest score (S1) | deps.dev `GET /v3/projects/{id}`, `scorecard.checks[]` name "Maintained", field `score` and `reason` |
| Scorecard `Contributors` | Recent contributors from several companies | S1 "Contributors" | "at least 3 different companies in the last 30 commits; each with at least 5 commits in the last 30" (S1) | deps.dev `scorecard.checks[]` name "Contributors" (field `score`, `reason`); the company field is not in the API |
| Contributor Absence Factor (former Bus Factor) | How many contributors make half of all contributions | S5 "Contributor Absence Factor" | none | by reading or tool run (no public API named in S5) |
| Time to First Response | Time between a request and a first reply | S5 "Time to First Response" | none | tool run against the repository host (S5 names Augur and GrimoireLab as tools) |
| Release Frequency | How often releases come | S5 "Release Frequency" | none | derived from release dates in the registry or deps.dev (`publishedAt`); S5 gives no threshold |
| Deprecated version | The maintainer marked a version as no longer for use | S3 (field description) | none | deps.dev `versions[].isDeprecated` and `deprecatedReason`; npm `versions.<v>.deprecated`; PyPI yanked flag, see section 5 |
| End-of-life status of a runtime | Whether a release line still gets support | endoflife.date (not a source read in full, see Open points) | none | `GET https://endoflife.date/api/<product>.json`, field `eol` per cycle (probe, see section 3) |
| OpenSSF Best Practices Badge | The project declared it meets the badge criteria | S5 (badge metric); S1 `CII-Best-Practices` | "passing" needs all required criteria; silver and gold are higher tiers (S1, S5) | `GET https://www.bestpractices.dev/projects.json?url=<repo URL>` (S7 probe, see section 3); `GET https://www.bestpractices.dev/projects/<id>.json`, field `badge_level` |

### 3. Security

Scorecard checks (S1). Each check has a risk level given in S1. The one-line meaning is the first sentence of the check in S1, shortened by hand.

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Scorecard overall score | Average of the checks, 0 to 10 | S1 (scale of checks), S3 (`scorecard.overallScore`) | none stated in S1 | deps.dev `GET /v3/projects/{id}`, field `scorecard.overallScore` |
| `Binary-Artifacts` (risk High) | Generated executables committed to the repository | S1 | none | deps.dev `scorecard.checks[]` name "Binary-Artifacts" |
| `Branch-Protection` (risk High) | Default and release branches protected | S1 | tiered scoring, a tier must be complete before the next (S1) | deps.dev `scorecard.checks[]` name "Branch-Protection" |
| `CI-Tests` (risk Low) | The project runs tests before merge | S1 | none | deps.dev `scorecard.checks[]` name "CI-Tests" |
| `CII-Best-Practices` (risk Low) | Holds an OpenSSF Best Practices badge | S1 | three tiers: passing, silver, gold (S1) | deps.dev `scorecard.checks[]` name "CII-Best-Practices"; bestpractices.dev, see section 2 |
| `Code-Review` (risk High) | Recent changes were approved by a person | S1 | "last ~30 commits"; 3 points off if a bot change is unreviewed, 7 off for one human change, 3 more for several (S1) | deps.dev `scorecard.checks[]` name "Code-Review" |
| `Dangerous-Workflow` (risk Critical) | GitHub Actions workflows avoid dangerous patterns | S1 | none (the highest score is when all workflows avoid the patterns) | deps.dev `scorecard.checks[]` name "Dangerous-Workflow" |
| `Dependency-Update-Tool` (risk High) | An update tool such as Dependabot is set up | S1 | none | deps.dev `scorecard.checks[]` name "Dependency-Update-Tool" |
| `Fuzzing` (risk Medium) | The project is fuzzed, for example in OSS-Fuzz | S1 | none | deps.dev `scorecard.checks[]` name "Fuzzing"; deps.dev `ossFuzz` object on the project |
| `Maintained` (risk High) | Active maintenance, see section 2 | S1 | see section 2 | see section 2 |
| `Pinned-Dependencies` (risk Medium) | Build and release dependencies are pinned | S1 | none | deps.dev `scorecard.checks[]` name "Pinned-Dependencies" |
| `SAST` (risk Medium) | Static analysis runs | S1 | none | deps.dev `scorecard.checks[]` name "SAST" |
| `Security-Policy` (risk Medium) | A SECURITY policy file exists, with reporting instructions | S1 (points: linking requirements 6 of 10, free text 3 of 10) | points only, see S1 | deps.dev `scorecard.checks[]` name "Security-Policy" |
| `Token-Permissions` (risk High) | Workflow tokens follow least privilege | S1 | none | deps.dev `scorecard.checks[]` name "Token-Permissions" |
| `Vulnerabilities` (risk High) | Open, unfixed vulnerabilities in the project or its dependencies, by OSV | S1 | none (S1 says an open vulnerability "should be fixed as soon as possible") | deps.dev `scorecard.checks[]` name "Vulnerabilities"; OSV, see section 4 |
| `Webhooks` (risk Critical) | Repository webhooks use a token to check request origin | S1 | none | deps.dev `scorecard.checks[]` name "Webhooks" |
| Security audits | Audit exists and its findings are fixed | S2 "Security Audits" | none | by reading (OpenSSF security-reviews list, S2) |
| Security response | Bugs and security fixes come in a timely way; LTS if any | S2 "Security Response" | "timely" (no number) | by reading |
| Vulnerability reporting | The project says how to report a flaw | S2 "Vulnerability Reporting" | none | by reading (the `Security-Policy` check is the closest machine signal) |
| Secure defaults and guidance | Defaults and examples are secure | S2 "Secure Defaults", "Security Guidance" | none | by reading |
| Known vulnerabilities of one version | Known advisories for the exact version | S2 "Vulnerability Status" ("free of known important vulnerabilities") | none | OSV `POST https://api.osv.dev/v1/query` with body `{"package":{"name":"<name>","ecosystem":"PyPI or npm"},"version":"<v>"}`, field `vulns[].id` (S4); deps.dev `versions[].advisoryKeys[].id` (S3) |

Tool-run and other indicators (not on the machine list above):

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Code review of the project | Human review of changes | S2 "Code Evaluation" (test and static analysis run) | none | by reading or tool run |
| Test coverage and automated tests in CI | Tests run and cover code | S2 "Testing Practices" | none | by reading (no coverage field in the sources read) |
| Static analysis top findings | What a static tool reports | S2 "Static Analysis" | none | tool run |

### 4. Licence

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Licence declared | A licence exists in the package metadata | S2 "License Clarity"; S1 `License` | S1: points for a licence file (top level 3 of 10, a LICENSES directory 6 of 10, an FSF or OSI licence 1 of 10) | deps.dev `GET /v3/systems/{system}/packages/{name}/versions/{version}`, field `licenses[]` (SPDX 2.1 expressions; "non-standard" when no SPDX ID); PyPI `info.license` and `info.license_expression`; npm `license` |
| OSI-approved licence | Widely used open licence | S2 "License Clarity" (a widely used OSI license); S5 "OSI Approved Licenses" and "Licenses Declared" | none | deps.dev `licenses[]` compared with an OSI list (the list is not in the sources read) |
| Licence matches intended use | The licence suits the plan | S2 "License Clarity" | none | by reading |
| Licence per file | Declared licences per file | S5 "Licenses Declared" | none | tool run (S5) |

### 5. Its own dependencies

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Direct and transitive dependency graph | How much code comes in with the package | S2 "Dependency Impact"; S5 "Upstream Code Dependencies" | none | deps.dev `GET /v3/systems/{system}/packages/{name}/versions/{version}:dependencies`, fields `nodes[]` and `edges[]` (npm, Cargo, Maven, PyPI only, S3); PyPI `info.requires_dist`; npm `versions.<v>.dependencies` |
| Dependencies up to date | Pinned requirements lag behind | S2 "Dependency Management" ("relatively up to date") | none | S5 "Libyears" (cumulative age of dependencies against current stable releases; S5 gives no threshold); tool run |
| Libyears | Total or average age of the dependencies | S5 "Libyears" | none | tool run (S5: "Most tools that calculate Libyears provide dependency versions") |
| Pinned build dependencies | Build and release tools pinned by hash | S1 `Pinned-Dependencies` | none | deps.dev `scorecard.checks[]` name "Pinned-Dependencies" |
| Dependency update tool | Update bot is enabled | S1 `Dependency-Update-Tool` | none | deps.dev `scorecard.checks[]` name "Dependency-Update-Tool" |
| Install scripts | Code runs at install time | S2 "Malicious Code Check" (check installation scripts) | none | npm `versions.<v>.scripts` (keys `preinstall`, `install`, `postinstall`); PyPI: sdist build step, not read |
| Vulnerable dependencies | Advisories on dependencies, not the package itself | S3 (advisories "affect dependencies" are not listed in `advisoryKeys`) | none | deps.dev `GET /v3/systems/.../versions/<v>:dependencies` then per-node `versions/<v>` for `advisoryKeys`; OSV per dependency (S4) |

### 6. Use by others

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Number of dependents | How many other packages use it | none in the deps.dev v3 reference read (S3 lists no dependents field) | none | not available in deps.dev v3 (S3 has no such field); not settled whether another public API has it |
| Weekly downloads | Use by installs | S2 "Adoption" (significant use) | none | npm: `GET https://api.npmjs.org/downloads/point/last-week/<name>`, field `downloads` (S6). PyPI: `info.downloads` in the JSON holds -1 values in the probe, so it is not usable |
| Stars and forks | Host-reported interest | S2 "Adoption" | none | deps.dev `GET /v3/projects/{id}`, fields `starsCount`, `forksCount` (host-reported) |
| Security fuzzing coverage | OSS-Fuzz line coverage | S1 `Fuzzing` | none | deps.dev `ossFuzz.lineCount`, `ossFuzz.lineCoverCount` |

### 7. Integrity of releases

| Indicator | What it tells | Named by (source) | Threshold the source gives, or "none" | By machine (API and field), or "by reading" |
|---|---|---|---|---|
| Signed releases | Release assets are signed or have SLSA provenance | S1 `Signed-Releases` (risk High) | "signature ... a score of 8"; "SLSA provenance ... maximum score of 10" (S1) | deps.dev `scorecard.checks[]` name "Signed-Releases" |
| Publish provenance (attestations) | The release was built from a named commit | S3 `attestations[]` and `slsaProvenances[]` | none | deps.dev `GET /v3/systems/{system}/packages/{name}/versions/{version}`, fields `attestations[].verified`, `attestations[].sourceRepository`, `attestations[].commit`; npm `dist.attestations` in the registry document (see Open points for a mismatch) |
| Packaging | The project is published as a package | S1 `Packaging` (risk Medium) | none | deps.dev `scorecard.checks[]` name "Packaging" |
| SBOM | Software bill of materials is published | S1 `SBOM` (risk Medium) | "an SBOM exists: 5 of 10; published as release artifact: 5 of 10" (S1) | deps.dev `scorecard.checks[]` name "SBOM" |
| Yanked release (PyPI) | Release withdrawn by its publisher | S6 (PyPI JSON field `yanked`, `yanked_reason`) | none | PyPI `releases.<v>[].yanked` and `info.yanked` |
| Deprecated version (npm) | Version marked as deprecated | S6 (npm version field) | none | npm `versions.<v>.deprecated`; deps.dev `isDeprecated` |
| Known advisories per version | Known issues for this version | S4 | none | OSV, see section 3 |
| Release cadence | How often versions appear | S5 "Release Frequency" | none | derived from release dates (see section 2) |

## The live probe

Every call below was run with `curl -sL` and a generic User-Agent. No key and no login were needed for any call. Timings are `curl -w '%{time_total}'` from `raw/probe_log.txt`. Values are as they came back on 2026-12-09.

Package `requests` (PyPI):

- `GET https://pypi.org/pypi/requests/json`, HTTP 200, 0.055 s. Fields: `info.version` = 2.34.2, `info.license` = Apache-2.0, `info.yanked` = false, `info.downloads` = {last_day: -1, last_month: -1, last_week: -1}, `info.project_urls` keys = Documentation, Source, `info.author_email` set, `info.maintainer` = null, `releases` = 163 versions, first upload 2011-02-14 (0.2.0), last upload 2026-05-14 (2.34.2), 4 yanked files across the history. Each file has `digests` (md5, sha256, blake2b_256) and `upload_time_iso_8601`. No `provenance` key on the file.
- `GET https://api.deps.dev/v3/systems/pypi/packages/requests`, HTTP 200, 0.138 s. 161 versions. Default version 2.34.2, `publishedAt` 2026-05-14T19:25:26Z, `isDeprecated` false.
- `GET .../requests/versions/2.34.2`, HTTP 200, 0.097 s. `licenses` = [Apache-2.0]. `projectStatus` = {status: active}. `relatedProjects` lists github.com/psf/requests (two entries, one with relationProvenance PYPI_PUBLISH_ATTESTATION). `registries` = [https://pypi.org/simple]. `attestations[0]`: type https://docs.pypi.org/attestations/publish/v1, verified true, sourceRepository https://github.com/psf/requests, commit 6e83187b8feb273ed4c6cdab5efd8d54901dfab3.
- `GET .../requests/versions/2.34.2:dependencies`, HTTP 200, 0.120 s. 5 nodes (including itself) and 4 edges.
- `GET .../requests/versions/2.19.0`, HTTP 200, 0.109 s. `advisoryKeys` = 10 IDs (GHSA-9hjg-9r4m-mvj7, GHSA-9wx4-h78v-vm56, GHSA-gc5v-m9x4-r6x2, GHSA-j8r2-6x86-q33q, GHSA-x84v-xcm2-53pg, PYSEC-2018-28, PYSEC-2023-74, PYSEC-2026-1872, PYSEC-2026-1873, PYSEC-2026-2275). `publishedAt` 2018-06-12T14:46:15Z.
- `GET https://api.deps.dev/v3/projects/github.com%2Fpsf%2Frequests`, HTTP 200, 0.129 s. starsCount 54775, forksCount 10897, openIssuesCount 258, license Apache-2.0. `scorecard.date` 2026-08-24, `scorecard.overallScore` 8.2, scorecard version v5.5.1-0.20260815060127-d1fab88f5463. Check results: Code-Review 8, Security-Policy 10, Dangerous-Workflow 10, Maintained 10, Binary-Artifacts 10, Token-Permissions 10, Pinned-Dependencies 5, CII-Best-Practices 0, Fuzzing 10, License 10, Signed-Releases 0, Branch-Protection -1 (reason: "internal error: error during branchesHandler.setup: internal error: some github tokens can..."), Packaging 10, SAST 10. `ossFuzz` lineCount 8518, lineCoverCount 3679, date 2026-12-08.

Package `express` (npm):

- `GET https://registry.npmjs.org/express`, HTTP 200, 0.107 s. `dist-tags`: latest 5.3.0, latest-4 4.22.3. `time.created` 2010-12-29T19:38:25.450Z, `time.modified` 2026-11-07. 290 versions, 173 of them with a `deprecated` field. Latest version: `license` MIT, 3 entries in `maintainers`, `scripts` keys include test and lint but no `install`, `preinstall` or `postinstall` key, `dependencies` count 28, `dist.attestations` with `provenance.predicateType` https://slsa.dev/provenance/v1 and `dist.signatures` present.
- `GET https://api.npmjs.org/downloads/point/last-week/express`, HTTP 200, 0.059 s. `downloads` = 224072352 (2026-12-02 to 2026-12-08).
- `GET https://api.deps.dev/v3/systems/npm/packages/express`, HTTP 200, 0.124 s. Default version 5.3.0, `publishedAt` 2026-10-09T12:56:54Z, `isDeprecated` false.
- `GET .../express/versions/5.3.0`, HTTP 200, 0.097 s. `licenses` = [MIT]. `projectStatus` = null. `attestations` = [] (see the mismatch in Where an indicator misleads). `relatedProjects`: github.com/expressjs/express as ISSUE_TRACKER and SOURCE_REPO, both UNVERIFIED_METADATA.
- `GET .../express/versions/5.3.0:dependencies`, HTTP 200, 0.213 s. 68 nodes.
- `GET https://api.deps.dev/v3/projects/github.com%2Fexpressjs%2Fexpress`, HTTP 200, 0.124 s. starsCount 69765, forksCount 25748, openIssuesCount 267, license MIT. `scorecard.overallScore` 8.5, date 2026-08-24. Check results: Maintained 10, Code-Review 10, Packaging -1 ("packaging workflow not detected"), Dangerous-Workflow 10, Binary-Artifacts 10, Pinned-Dependencies 6, CII-Best-Practices 0, Token-Permissions 10, License 10, Fuzzing 0, Signed-Releases -1 ("no releases found"), Security-Policy 10, Branch-Protection -1, SAST 10.

OSV (all `POST https://api.osv.dev/v1/query`, no key, HTTP 200):

- requests 2.34.2 (PyPI), body `{"package":{"name":"requests","ecosystem":"PyPI"},"version":"2.34.2"}`, 0.293 s. `vulns` = 0 (no page token).
- requests 2.19.0 (PyPI), same body with version 2.19.0, 0.314 s. `vulns` = 10 IDs, the first GHSA-9hjg-9r4m-mvj7, and 10 matches the deps.dev `advisoryKeys` count.
- express 5.3.0 (npm), body with `"ecosystem":"npm"`, 0.305 s. `vulns` = 0.
- express 4.16.0 (npm), 0.300 s. `vulns` = 2 (GHSA-qw6h-vgh9-j6wx, GHSA-rv95-896h-c2vc).
- A package that does not exist, `requestz-auth-helper-9431` on PyPI, version 1.0.0, 0.306 s. HTTP 200 with body `{}`, so no vulnerabilities and no error.

Other calls:

- `GET https://endoflife.date/api/express.json`, HTTP 200, 0.129 s. Five cycles. Cycle "5": `releaseDate` 2024-09-09, `eol` false, `latest` 5.3.0, `latestReleaseDate` 2026-10-09, `lts` false.
- `GET https://endoflife.date/api/python.json` (for comparison), HTTP 200, 0.093 s. First cycle 3.15 with `eol` = 2031-10-31 (a date, not a boolean). The field `eol` is a boolean or a date, so a script must handle both.
- `GET https://www.bestpractices.dev/projects.json?url=https%3A%2F%2Fgithub.com%2Fpsf%2Frequests`, HTTP 200, 0.168 s, body is an empty list. The same for express (0.139 s). Not settled whether these projects have no badge entry or are stored under another URL form.
- `GET https://www.bestpractices.dev/projects/1.json` (for format), HTTP 200, 0.135 s. Fields include `badge_level` ("gold") and many `OSPS-...` keys with `_status` and `_justification`.

Nonexistent package `requestz-auth-helper-9431`:

- PyPI `GET https://pypi.org/pypi/requestz-auth-helper-9431/json`, HTTP 404, body `{"message": "Not Found"}`, 0.189 s.
- npm `GET https://registry.npmjs.org/requestz-auth-helper-9431`, HTTP 404, body `{"error":"Not found"}`, 0.244 s.
- npm downloads `GET https://api.npmjs.org/downloads/point/last-week/requestz-auth-helper-9431`, HTTP 404, body `{"error":"package requestz-auth-helper-9431 not found"}`, 0.656 s.
- deps.dev PyPI `GET https://api.deps.dev/v3/systems/pypi/packages/requestz-auth-helper-9431`, HTTP 404, plain text body `package not found`, 0.099 s.
- deps.dev npm, same name, HTTP 404, plain text body `package not found`, 0.108 s.
- OSV, see above: HTTP 200 with `{}`.

Result: the registries and deps.dev return a 404 for a missing name. OSV does not, so a script must not read an OSV empty result as proof that a package exists.

## Where an indicator misleads

From the sources:

- S1 says of several checks that a low score "is therefore not a definitive indication that the project is at risk". This is written for `CI-Tests`, `Dependency-Update-Tool`, `Fuzzing` and `Packaging`, because "it is challenging for an automated tool like Scorecard to detect them all" (S1).
- S1 `Maintained`: "a lack of active maintenance is not necessarily always a problem. Some software, especially smaller utility functions, does not normally need to be maintained." The check also cannot succeed for a GitHub project younger than 90 days (S1).
- S1 `Contributors`: "Some projects cannot meet this requirement, such as small projects with only one active participant" (S1).
- S1 `Code-Review`: if recent changes are only from bots, "the check returns inconclusively" (S1).
- S1 `Branch-Protection`: some settings need an admin token; without one the result uses only the settings visible to non-admins (S1). The probe shows `-1` with an internal error for both packages.
- S2: "many widely-used projects have one maintainer", so the maintainer count alone does not show risk (S2, linked from the "Maintainer Diversity" row).
- S5 on Contributor Absence Factor: the metric "was previously called 'Bus Factor'" (S5). The name changed, so older articles may use the other name.

Analysis (my reasoning, not from a source):

- The deps.dev Scorecard data is a snapshot. For both packages the `scorecard.date` is 2026-08-24, about 3.5 months before the research date. A plan step should show that date next to the score.
- The probe shows a mismatch for express 5.3.0. The npm registry document has `dist.attestations` with a SLSA provenance predicate, but deps.dev returns `attestations: []` for the same version. The probe does not show why. One possible reason is that deps.dev has not yet ingested the attestation. That is not settled.
- Also for express, deps.dev Scorecard reports `Signed-Releases` = -1 with the reason "no releases found", although the registry lists 290 versions. Not settled why. The reading that the project publishes releases only outside the checked location is a guess and is not tested.
- A 404 from the registry proves only that the name is not in that registry. It does not show that a name is a hallucination, because a private registry or a renamed package gives the same 404 (analysis).
- The `scorecard.checks[].score` value of -1 means the check was not scored. A script must not read -1 as a failing score (the deps.dev results above use -1 for "not detected" and for internal errors).

## Open points

- Activity level needs a commit date. No registry or deps.dev field read gives the last commit date. The host API (GitHub or GitLab) was not probed, because the brief named no host API. `not settled`
- Maintainer list for PyPI. The JSON read gives only the `author` and `maintainer` strings. The PyPI JSON doc read (https://docs.pypi.org/api/json/) lists no maintainer array. `not settled`
- npm registry document field reference. The raw npm registry API doc was not fetched as text (the URL I tried, https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md, returned a GitHub page, not the doc). Field names for npm come from the probe response, not from a read doc. `not settled`
- deps.dev attestations mismatch for express 5.3.0 (see Where an indicator misleads). `not settled`
- deps.dev `Branch-Protection` returns -1 with an internal error for both packages. The cause is not settled from the sources read (the error text is cut in the saved JSON). `not settled`
- Scorecard public API (`api.scorecard.dev`). It appears only as a badge link in the Best Practices repo README, and I did not call it. `not settled`
- Best Practices Badge lookup by repository URL returned an empty list for both packages. `not settled` whether they have no entry or are stored under another URL.
- endoflife.date: only the API response was probed. The site's own description of fields was not read. `not settled` beyond the probe.
- Numeric thresholds in S1: I searched the checks file for numbers and wrote the ones it gives. For checks not listed with a number, the file gives no pass mark, but the file was not read line by line in full. `not settled` for a complete read.
- S5 CHAOSS pages were read as HTML with tags stripped, not as Markdown. The quoted definitions are close to the page text but may differ in wording from the source's Markdown.
- S2 (OpenSSF evaluation guide): I read the whole Markdown file. Its "Testing Practices" and "Security Audits" rows give no number, so no threshold is listed for them.
- Dependents count: the deps.dev v3 reference read (S3) has no dependents field. Whether another public API provides it is `not settled`.
- Libyears and Upstream Code Dependencies: the CHAOSS pages give no threshold, and no public API is named. `not settled` for a ready API.
- The deps.dev `versions` list for `requests` returned 161 versions, while PyPI lists 163 releases. The difference (yanked or removed releases) is `not settled`.

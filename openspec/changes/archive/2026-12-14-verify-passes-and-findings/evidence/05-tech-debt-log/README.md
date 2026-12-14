# Tech-debt log: fields, tools, life of an item, SATD

Question: which fields does a log of technical debt and similar findings need, by the sources, and does the `finding` entry of the runbook-road change fit them?

Reading guide: a claim without a link is one I did not source. `not settled` means I could not find a source for it in this run. Where I only saw a search summary or an excerpt and did not open the full text, the source line says so.

## What the reference files say

- The ledger form in `skills/grilling/LEDGER.md` (section "The form") holds one list of `entries`. Each entry has an `id`, a `status` (`open`, `settled`, `dropped`, `replaced`), timestamps, and a `replaces` pointer. The `replaces` pointer is the only built-in way the form links one entry to another. A debt log would need the same kind of pointer for duplicates.
- `openspec/changes/runbook-road/specs/ledger-tool/spec.md` and `openspec/changes/runbook-road/specs/question-ledger/spec.md` define the `finding` entry. Its fields are:

| Field | Value |
|---|---|
| `type` | `finding` |
| `step` | the step of the run that found it |
| `kind` | `deviation`, `issue` or `problem`; any other kind is refused |
| text | what happened; a secret must not be written in it |
| time | when it was added |
| `status` | `open`, then `fixed` |
| commit | the commit that fixed it, written by `finding fix` |

- The spec says a finding holds no options and no predictions. It does not name a location, a scope, a size, a priority, or a duplicate link.
- `openspec/changes/runbook-road/design.md` says a finding is open until `runbook-learn` fixes it. Learn reads the ledgers of past runs. So a finding is a record of one run, and its life ends when learn marks it fixed.

## 1. Fields of a debt item

| Source | What it gives |
|---|---|
| Seaman and Guo, "Measuring and Monitoring Technical Debt", in *Advances in Computers* vol. 82 (2011). Link: https://www.bohrium.com/paper-details/measuring-and-monitoring-technical-debt/813324753195499521-2818 (abstract page; full text not opened) | A "technical debt list". Each item has a description, a principal estimate and an interest estimate. The paper gives estimation procedures for principal, interest probability and interest amount, and says the list supports release planning and monitoring. Seaman's slides rate these as high, medium or low. Source for the slide detail: a talk by Seaman, https://ccsl.ime.usp.br/files/events/files/old/TD%20talk%20USP.pdf (seen in search excerpt only). |
| Dagstuhl Seminar 16162 report, Avgeriou, Kruchten, Ozkaya, Seaman (2016), *Managing Technical Debt in Software Engineering*, Dagstuhl Reports vol. 6, issue 4, pp. 110-138. Link: https://www.dagstuhl.de/16162 | Defines debt and its two sides. The page quotes the definition as: "In software-intensive systems, technical debt is a collection of design or implementation constructs that are expedient in the short term..." It also says the debt is "an actual or contingent liability whose impact is limited to internal system qualities". The full wording of the rest of the sentence I did not check. The report PDF itself returned HTTP 403 in this run. The report does not give a field list. |
| Kruchten, Nord, Ozkaya (2012), "Technical Debt: From Metaphor to Theory and Practice", IEEE Software | Not checked in this run. Field list: `not settled`. |
| SEI blog, "Got Technical Debt? Track Technical Debt to Improve Your Development Practices". Link: https://www.sei.cmu.edu/blog/got-technical-debt-track-technical-debt-to-improve-your-development-practices | Says a debt item should be described with a set of properties, and that these can be put in fixed fields in an issue tracker. I did not open the page, so the exact property names are `not settled`. |
| SQALE method, Letouzey. Link: https://www.cutter.com/article/managing-technical-debt-sqale-method-490726 and https://en.wikipedia.org/wiki/SQALE | Principal is the remediation cost: the time to fix a violation. Interest is the non-remediation cost: the business cost of leaving it unfixed. Each requirement has a remediation function that turns a rule violation into minutes. The sum of these is the debt index. Letouzey wrote this method, so it is his framing, not an independent test. |
| Ernst, Bellomo, Ozkaya, Nord, Gorton, "Measure It? Manage It? Ignore It? Software Practitioners and Technical Debt", ESEC/FSE 2015, pp. 50-60. Link: https://sei.cmu.edu/library/measure-it-manage-it-ignore-it-software-practitioners-and-technical-debt | Survey of over 1800 developers. Finds architectural decisions are the largest source of debt they named. Recommends a debt timeline to focus management and tools. It gives no field list. |
| Ernst, Delange, Kazman, *Technical Debt in Practice: How to Find It and Fix It*, MIT Press (2021). Link: https://penguinrandomhouse.com/books/isbn/9780262542111 | The book's authors are Neil Ernst, Julien Delange and Rick Kazman. Not Bellomo, Ozkaya and Nord as the question stated; those three are co-authors of the 2015 paper above. The book covers kinds of debt (requirements, implementation, testing, architecture, documentation, deployment, social). Field list: `not settled` (not opened). |
| Li, Avgeriou, Liang (2015), "A systematic mapping study on technical debt and its management", *JSS* 101, pp. 193-220, DOI 10.1016/j.jss.2014.12.027. Link: https://www.cs.rug.nl/~paris/papers/JSS15.pdf | Reports ten types of debt and eight management activities. The list of the ten types was not in the search excerpts, so the names are `not settled` here. The eight activities include identification, measurement, prioritization, prevention, repayment, monitoring, representation and documentation (from a thesis summary, not the paper). |
| Rios, Mendonça Neto, Spínola (2018), "A tertiary study on technical debt: Types, management strategies, research trends, and base information for practitioners", *Information and Software Technology*. Link: https://publica.fraunhofer.de/handle/publica/256296 (search index; full text not opened) | Builds a taxonomy of debt types and a list of situations where debt items appear. Map of activities, strategies and tools for management. The exact type names: `not settled` here. |

Fields that the sources name, in a minimal form:

- **Description** (Seaman and Guo; SEI blog as a property set).
- **Principal** (Seaman and Guo; Dagstuhl's "cost to build a better solution" phrasing as quoted in a 2025 arXiv paper; SQALE remediation cost).
- **Interest amount** and **interest probability** (Seaman and Guo). Interest is the extra work if the debt causes trouble; probability is the chance that it does, and it changes over time (a systematic review, https://arxiv.org/pdf/2105.14232, quoted in a search excerpt only).

## 2. Tools

### SonarQube

| Item | What the docs say | Source |
|---|---|---|
| Issue fields | Each issue has a type, a severity, a status, a resolution and a remediation effort. The effort is taken from the rule that raised it, in minutes. | https://docs.sonarsource.com/sonarqube-server/2026.6/user-guide/code-metrics/metrics-definition |
| Statuses | Open, Confirmed, Resolved, Accepted, False Positive. In SonarQube for IDE connected to Server 10.4 and later, "Won't Fix" is now called "Accept". | https://docs.sonarsource.com/sonarqube-for-eclipse/using/fixing-issues ; https://docs.sonarsource.com/sonarqube-server/10.1/user-guide/issues |
| Accepted and False Positive | Both are left out of quality reports and ratings. False Positive needs the "Administer Issues" permission. | https://docs.sonarsource.com/sonarqube/10.6/user-guide/issues/managing |
| Remediation effort | The overall metric (`software_quality_maintainability_remediation_effort`) is the effort to fix all maintainability issues. Its new-code twin counts only issues first raised on new code. Sonar's own estimates are reported as often too high; a study by researchers from Bari, LUT and Tampere says so (I saw this in a search summary only). | https://docs.sonarsource.com/sonarqube-server/2026.6/user-guide/code-metrics/metrics-definition |
| SQALE | Sonar's metrics page did not name SQALE in the excerpts I saw. The SQALE model is described in the Letouzey sources above. | none |
| New code vs overall code | Overall code is old plus new code. New code is what falls under the project's new-code definition. The two ratings can differ: overall A, new code B, for example. | https://docs.sonarsource.com/sonarqube-server/2026.6/user-guide/code-metrics/metrics-definition |
| Clean as You Code: a new issue fails the gate, an old one does not | I did not find the quality-gate sentence in the excerpts. The docs state that a line-level suppression comment does not comply with Clean as You Code, because it silences current and future issues on that line. Whether a gate fails on new-code issues: `not settled` here. | https://docs.sonarsource.com/sonarqube/10.6/user-guide/issues/managing |

Matching of issues across analyses (how an issue is kept or closed when the code changes): SonarQube matches an issue to the last analysis by rule, then by line and content. A match on the same rule and line hash counts even when the message changed (current docs). An issue whose code block moved inside the file still matches if it has the same message. An issue with no match is marked Fixed. The docs differ by version, so the exact rule for a given release should be checked. https://docs.sonarsource.com/sonarqube-server/2025.5/user-guide/issues/solution-overview

Persistence of a Won't Fix or False Positive status: a 2020 community answer says the status stays unless the issue's context changes, and that Won't Fix can roll back if the issue was not really fixed. It is an old answer; treat as `not settled` for current versions. https://community.sonarsource.com/t/mark-wont-fix-and-false-positive/24118/2.md

### GitHub and GitLab labels

- GitHub: I found no official GitHub document with a tech-debt label convention. `not settled` for an official rule. Community practice exists (for example the dwyl labels repository defines a `tech-debt` label as a feature built in a sub-optimal way). https://www.github.com/dwyl/labels/issues
- GitLab: its foss labels page lists scoped labels `tech-debt-impact::high` (debt that compounds over time) and `tech-debt::priority-tradeoff` (debt knowingly taken on to meet a deadline). https://gitlab.com/gitlab-org/gitlab-foss/-/labels?page=218 . A GitLab issue discusses bringing back a `~tech debt` label. https://gitlab.com/gitlab-org/gitlab/-/issues/494693 . The issue is a proposal; its status is not settled.

## 3. Life of an item

States the sources name:

| State | Where it comes from |
|---|---|
| open | SonarQube status Open; the Dagstuhl and Seaman lists both start an item as open. |
| accepted (deferred on purpose) | SonarQube "Accepted" (Server 10.1 docs; formerly "Won't Fix"). |
| fixed | SonarQube "Resolved" or "Fixed" (set when the issue is no longer detected). |
| false positive | SonarQube "False Positive". Not a debt item; an analysis mistake. |
| wont-fix | Older SonarQube name for accepted. |
| repaid / removed | No source I checked names this state for a debt list. `not settled`. |

Duplicates (the same smell found twice): `not settled` in the primary sources I checked. The SonarQube docs match one issue to one earlier issue by rule and line hash, which is a tool rule, not a rule for a register. The ledger form's `replaces` pointer is the closest existing pattern: a new entry names the old one it replaces.

An item that goes away because the code changed: SonarQube marks it Fixed when no analysis detects it any more. No source I checked says what a register should do with an item whose code was deleted rather than fixed. `not settled`.

## 4. Self-admitted technical debt (SATD)

- Potdar and Shihab, "An Exploratory Study on Self-Admitted Technical Debt", ICSME 2014, pp. 91-100, DOI 10.1109/ICSME.2014.31. Link: https://bibtex.github.io/ICSME-2014-PotdarS.html . Looked at source comments in four open source projects (Eclipse, Chromium OS, Apache HTTP Server, ArgoUML). From a search excerpt: SATD in 2.4% to 31% of files, and 26.3% to 63.5% of it removed after it was added. I did not open the full paper, so verify the numbers before quoting them.
- Maldonado and Shihab, "Detecting and Quantifying Different Types of Self-Admitted Technical Debt", MTD 2015 (7th IEEE International Workshop on Managing Technical Debt), pp. 9-15, DOI 10.1109/MTD.2015.7332619. Link: https://dblp1.uni-trier.de/rec/conf/icsm/MaldonadoS15.html . Five types of SATD in comments: design, defect, documentation, requirement and test. Design debt is the most common, at 42% to 84% of classified comments (abstract excerpt). The paper is manual classification of comments in five projects. The dataset of more than 33K comments is public.
- Implication for the log: a TODO or FIXME comment is a pointer to a debt item. The comment is not the item itself. Comments are cheap to add, and the research shows many are never removed. A log entry should name the file and line, and link back to the comment.

## One-line answer

By the sources, a minimal debt log needs: an id; a short description; the kind of debt; a location (file and line); a principal estimate (the cost to fix); an interest estimate (the cost of delay, with its probability); a status with at least open, accepted, fixed and false-positive; a link to a duplicate or the item it replaces; and the commit that fixed it. The runbook-road `finding` entry fits only the status, text, time and fix-commit fields. Its `step` and its three kinds (`deviation`, `issue`, `problem`) describe a run, not a debt kind, and it has no location, estimate, accepted state or duplicate link, so it does not fit as it stands; a debt log would need its own type, or a new `finding` type with those fields added.

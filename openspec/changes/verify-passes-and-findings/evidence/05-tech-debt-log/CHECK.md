# Check of the research note: Tech-debt log

Date: 2026-12-13

## 1. Seaman and Guo: the technical debt list

- Claim: Seaman and Guo, "Measuring and Monitoring Technical Debt" (Advances in Computers vol. 82, 2011), describe a technical debt list whose items carry a description, a principal estimate (the cost to fix) and an interest estimate (an amount and a probability).
- Source opened: the chapter itself could not be opened. ScienceDirect, https://www.sciencedirect.com/science/article/pii/B9780123855121000025 (DOI 10.1016/B978-0-12-385512-1.00002-5), returned HTTP 403. The open-access link Semantic Scholar gives for the DOI points to mdsoar.org, which holds Guo's 2016 UMBC dissertation, not the chapter, and it returned HTTP 400. Opened instead: Carolyn Seaman, "Measuring and Monitoring Technical Debt", talk at USP, 27 March 2013, https://ccsl.ime.usp.br/files/events/files/old/TD%20talk%20USP.pdf (the site timed out; read from the web archive copy https://web.archive.org/web/20260721104258/https://ccsl.ime.usp.br/files/events/files/old/TD%20talk%20USP.pdf).
- Mark: `not confirmed`
- Line: The chapter's wording is unchecked. The first author's own talk, with the same title, says on slide 10 "Content of TD Item: Description - what, where, why? Principal - how much will it cost to do the work? Interest - Amount ... Probability ...". The example item on slide 11 also has ID, Date, Responsible, Type and Location, and it rates each estimate high, medium or low. So the author's own slides back the substance of the claim, but not the citation to the 2011 chapter.

## 2. SonarQube issue statuses and ratings

- Claim: SonarQube issues carry a status, among them Open, Accepted (formerly Won't Fix) and False Positive, and Accepted and False Positive issues are left out of the ratings.
- Source opened: SonarQube 10.6 docs, "Managing issues", https://docs.sonarsource.com/sonarqube/10.6/user-guide/issues/managing ; SonarQube Server 2026.6 docs, same page, https://docs.sonarsource.com/sonarqube-server/2026.6/user-guide/issues/managing ; SonarQube for Eclipse docs, "Fixing issues", https://docs.sonarsource.com/sonarqube-for-eclipse/using/fixing-issues ; SonarQube 10.1 docs, "Issues", https://docs.sonarsource.com/sonarqube-server/10.1/user-guide/issues
- Mark: `confirmed`
- Line: The 10.6 and 2026.6 pages name the statuses Open, Confirmed, Accepted and False positive, and say "SonarQube Server ignores accepted issues in the quality reports and ratings of the code", with the same sentence for False positive issues. The Eclipse page says "When running in connected mode with SonarQube Server 10.4 or newer, Won't Fix becomes Accept". The 10.1 page still has Won't Fix ("represents accepted technical debt") as a resolution, not an Accepted status. So the note's "Accepted (Server 10.1 docs)" in section 3 cites the wrong version.

## 3. SonarQube new code and overall code

- Claim: SonarQube reports new code and overall code apart.
- Source opened: SonarQube Server 2026.6 docs, "Metrics definition", https://docs.sonarsource.com/sonarqube-server/2026.6/user-guide/code-metrics/metrics-definition
- Mark: `confirmed`
- Line: The page says "For most metrics, SonarQube computes two values or ratings: one for overall code and one for new code", where overall code is "the old code plus new code". It defines maintainability remediation effort on new code as the effort to fix the issues "raised for the first time on new code".

## 4. Maldonado and Shihab: five types of SATD

- Claim: Maldonado and Shihab (MTD 2015) classify self-admitted technical debt in comments into design, defect, documentation, requirement and test debt.
- Source opened: Everton da S. Maldonado and Emad Shihab, "Detecting and Quantifying Different Types of Self-Admitted Technical Debt", MTD 2015, author copy at http://users.encs.concordia.ca/~eshihab/pubs/Maldonado_MTD2015.pdf (the note's link is the dblp record; IEEE Xplore and Semantic Scholar gave no text)
- Mark: `confirmed`
- Line: The abstract says "self-admitted technical debt can be classified into five main types - design debt, defect debt, documentation debt, requirement debt and test debt". It says design debt makes up "between 42% to 84% of the classified comments". The data is more than 33K comments from five Java projects.

## 5. Security as a kind of debt

- Claim: The literature names security as a kind of debt, or at least does not contradict keeping security apart from code, test and documentation debt.
- Source opened: Martinez, Quintano, Ruiz, Santamaria, Martinez de Soria, Arias, "Security Debt: Characteristics, Product Life-Cycle Integration and Items", TechDebt 2021 (author preprint), https://zenodo.org/records/4629703 ; Li, Avgeriou, Liang, "A systematic mapping study on technical debt and its management", JSS 101 (2015), https://www.cs.rug.nl/~paris/papers/JSS15.pdf (that URL now redirects to the author's home page; read from the web archive copy https://web.archive.org/web/2023/https://www.cs.rug.nl/~paris/papers/JSS15.pdf). Rios et al. 2018 was not opened: Semantic Scholar marks it closed access, and the Fraunhofer page refused the fetch with a bot check.
- Mark: `confirmed`
- Line: Martinez et al. define security debt as debt "incurred when limited approaches or solutions are applied (intentionally or unintentionally) to reach the needed security levels", derived from the technical debt metaphor, with interest counted as added security risk rather than maintenance work. Two caveats. First, Li et al. 2015 does not support the claim: none of its ten types is security, and security appears only as an ISO 25010 quality attribute that debt compromises (Table 6, four studies). Second, Martinez et al. say security debt "can be incurred through different artefact types", with categories that include code, design, documentation and testing. So security cuts across code, test and documentation debt rather than standing beside them, and a single-valued kind field would force a choice between them.

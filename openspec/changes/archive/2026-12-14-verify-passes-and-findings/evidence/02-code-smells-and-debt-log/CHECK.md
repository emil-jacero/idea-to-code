# Check of the research note: code smells and the debt log

Date: 2026-12-13

## Claim 1: Fowler's smell list beyond the twelve

Claim: Fowler's *Refactoring*, 2nd edition (2018), chapter 3, lists smells beyond the twelve that the code review uses today, among them Long Function, Global Data and Loops; the chapter has 24 smells in all.

Source opened: InformIT (Pearson, the Addison-Wesley publisher), "When to Start Refactoring Code - and When to Stop", the sample chapter that the page says is from *Refactoring: Improving the Design of Existing Code, 2nd Edition*, https://www.informit.com/articles/article.aspx?p=2952392. Also the Pearson product page, https://www.pearson.com/en-us/subject-catalog/p/refactoring-improving-the-design-of-existing-code/P200000000254, for the chapter number.

Mark: `confirmed`

The chapter's 24 section headings are Mysterious Name, Duplicated Code, Long Function, Long Parameter List, Global Data, Mutable Data, Divergent Change, Shotgun Surgery, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Loops, Lazy Element, Speculative Generality, Temporary Field, Message Chains, Middle Man, Insider Trading, Large Class, Alternative Classes with Different Interfaces, Data Class, Refused Bequest and Comments, so all twelve smells the review uses are in the list, 12 more are not, and the total is 24. The excerpt page does not print a chapter number. Pearson's contents list names chapter 3 "Bad Smells in Code", but the rest of that list is the 1st edition's.

## Claim 2: the test smell catalogue and tsDetect

Claim: Test smells form a published catalogue (van Deursen et al. 2001; Meszaros 2007), and tsDetect (Peruma et al., ESEC/FSE 2020) detects 19 smell types, each from one test file.

Sources opened:
- van Deursen, Moonen, van den Bergh, Kok, "Refactoring Test Code", CWI report SEN-R0119 (31 July 2001), https://ir.cwi.nl/pub/4324/04324D.pdf
- Publisher page of Meszaros, *xUnit Test Patterns: Refactoring Test Code*, https://www.informit.com/store/xunit-test-patterns-refactoring-test-code-9780131495050, and the author's companion site, http://xunitpatterns.com/Test%20Smells.html
- Peruma, Almalki, Newman, Mkaouer, Ouni, Palomba, "tsDetect: An Open Source Test Smells Detection Tool", ESEC/FSE 2020, https://testsmells.github.io/assets/publications/FSE2020_TechnicalPaper.pdf (DOI https://doi.org/10.1145/3368089.3417921)

Mark: `not confirmed`

The catalogue and the count of 19 hold: van Deursen et al. name 11 smells (Smell 1 to Smell 11), Meszaros's book (Addison-Wesley, 21 May 2007) has a part "The Test Smells" with chapters on code, behavior and project smells, and the tsDetect paper says the tool "currently supports the detection of 19 common test smells" in JUnit test files. But "each from one test file" is false: the paper says that to detect some smells, "e.g., Eager Test and Lazy Test, the production file associated with the unit test file is required".

## Claim 3: the four CWE entries in the 2025 Top 25

Claim: The CWE Top 25 of 2025 includes OS command injection (CWE-78), SQL injection (CWE-89), path traversal (CWE-22) and missing authentication for a critical function (CWE-306).

Source opened: MITRE, "2025 CWE Top 25 Most Dangerous Software Weaknesses", https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html

Mark: `confirmed`

All four are on the list: CWE-89 at rank 2, CWE-22 at rank 6, CWE-78 at rank 9 and CWE-306 at rank 21.

## Claim 4: Souza et al. on LLM smell detection

Claim: Souza et al., "Beyond Strict Rules: Assessing the Effectiveness of Large Language Models for Code Smell Detection" (arXiv 2601.09873, 2026), reports that LLM detection precision falls on complex or subjective smells, and that per-smell prompting and voting helped.

Source opened: the paper on arXiv, abstract page and full text of v2 (29 May 2026; v1 of 14 January 2026 checked for the same statements), https://arxiv.org/abs/2601.09873

Mark: `not confirmed`

Only the first half holds. On the most subjective smells (Long Parameter List, Refused Bequest, Shotgun Surgery), no model reaches 0.70 on any metric, except Llama-3.3's precision of 0.88 on Long Parameter List. Voting, which counts a smell when 3 of 6 votes agree, gives the best F1 on 5 of 9 smells and the best recall on 7 of 9. But it costs precision, gives "a higher rate of false positives ... for some complex or subjective smells", and loses to the best single detector on Feature Envy, Intensive Coupling, Long Parameter List and Refused Bequest. Every run uses the same chain-of-thought prompt, one per smell, and the paper never compares it with any other prompt, so it does not report that per-smell prompting helped.

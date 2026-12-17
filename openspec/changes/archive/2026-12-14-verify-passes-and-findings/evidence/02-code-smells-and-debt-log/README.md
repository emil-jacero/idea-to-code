# Code smells and anti-patterns: catalogues, diff judgement, LLM reviewers, tools

Research note for the verify step. Today the code review (`skills/code-review/SKILL.md`) checks a diff against 12 Fowler smells, as judgement calls, and reads only the diff. This note asks what other catalogues exist, which entries a reader can judge from a diff, what studies say about LLM reviewers, and which tools already detect smells by machine.

Status key: a claim marked `not settled` has no source I could check. A claim marked `my reading` is my judgement from the sources, not a sentence in them.

## 1. Catalogues

### 1.1 Fowler, Refactoring, 2nd edition (2018)

- Source: Martin Fowler, *Refactoring: Improving the Design of Existing Code*, 2nd ed., Addison-Wesley, 2018. Chapter 3, "Bad Smells in Code."
- Entries: 24 smells in the 2nd edition (from my knowledge of chapter 3; the list is not checked against the book text, so the count is `not settled` until someone reads the chapter).
- Examples: Mysterious Name; Shotgun Surgery; Feature Envy.
- Scope: mixed. Most smells are at the level of a line, a function or a class. Divergent Change and Shotgun Surgery are about several places (a module or the whole system).
- The code review uses 12 of these. Insider Trading, Lazy Element, Loops, Global Data, Mutable Data, Comments and others are not in its list.

### 1.2 Suryanarayana, Samarthyam, Sharma, Refactoring for Software Design Smells (2014)

- Source: Girish Suryanarayana, Ganesh Samarthyam, Tushar Sharma, *Refactoring for Software Design Smells: Managing Technical Debt*, Morgan Kaufmann, 2014. Publisher listing: https://shop.elsevier.com/books/refactoring-for-software-design-smells/suryanarayana/978-0-12-801397-7
- Entries: 25 structural design smells (publisher description and the Skillsoft listing, both found by search; the book text was not read). An earlier paper by the same group lists 31 design smells. Why the count fell is `not settled`.
- Examples (names from the book's catalogue as I recall them; `not settled` until checked): Broken Hierarchy; Cyclic-Dependent Modularization; Hub-Like Modularization. The names are not checked against a source here.
- Scope: class, module, and the links between them.
- A reader can judge many of these from a diff plus the files it touches. Cyclic and hub-like smells need the dependency graph of the program, not one diff (my reading).

### 1.3 Test smells

**van Deursen, Moonen, van den Bergh, Kok, "Refactoring Test Code" (2001).** Eleven test smells, each with a refactoring. Source: the paper as cited in search results (https://www.academia.edu/31982301/Refactoring_Test_Code). Count of 11 comes from a secondary summary; `not settled` from the paper itself.

**Meszaros, *xUnit Test Patterns: Refactoring Test Code* (2007).** Source: Gerard Meszaros, Addison-Wesley, 2007. Meszaros extends the van Deursen list and gives causes and side effects of each smell. Exact smell count: `not settled`. Scope: test code, one test or one test class.

**Peruma and others, tsDetect (2020).** Anthony Peruma, Mohamed Wiem Mkaouer, et al., "tsDetect: An Open Source Test Smells Detection Tool," ESEC/FSE 2020 tool demo. https://2020.esec-fse.org/details/esecfse-2020-tool-demos/4/tsDetect-An-Open-Source-Test-Smells-Detection-Tool. The demo reports detection rules for 19 smell types in Java tests, with average precision 96% and recall 97% on 65 test files (from the search summary of that page, not read in full). Scope: one test file. A reader can judge most of these from the test file alone.

**Aljedaani, Peruma et al., "Test Smell Detection Tools: A Systematic Mapping Study" (EASE 2021).** arXiv:2104.14640, https://arxiv.org/abs/2104.14640. The paper catalogues 22 test smell detection tools (Java, Scala, Smalltalk and C++ test suites). Whether tsDetect is one of the 22: `not settled` (the abstract page does not name the tools).

### 1.4 Architecture smells

**Garcia, Popescu, Edwards, Medvidovic, "Toward a Catalogue of Architectural Bad Smells," QoSA 2009, LNCS 5581, pp. 146-162.** DOI 10.1007/978-3-642-02351-4_10. Author PDF: https://jgarcia.ics.uci.edu/wp-content/uploads/10.1.1.183.9958.pdf (the fetched PDF was not readable as text).
- Entries: from search summaries, four smells in the 2009 paper. Names seen in later work: Ambiguous Interface; Scattered Functionality (called Scattered Parasitic Functionality in a 2021 Medvidovic-related work); Extraneous Adjacent Connector. The fourth name is not confirmed. Exact definitions: `not settled`.
- Scope: components, connectors and interfaces, so the whole system.
- A reader can judge an Ambiguous Interface from one interface and its callers. Scattered Functionality needs the set of components that realise one concern, so it needs the program, not the diff (my reading).

### 1.5 Anti-patterns

**Brown, Malveau, McCormick, Mowbray, *AntiPatterns* (1998).** Wiley, 1998. Covers design and project anti-patterns (for example, the God Object, the Blob). Entry count and exact names: `not settled` (not read). Scope: class and system. Most are judged on the whole system, not a diff.

**Tufano et al., "When and Why Your Code Starts to Smell Bad" (ICSE 2015).** Empirical study of when smells appear in history. Its result is that many smells are added at creation, not by later drift. This supports the view that history is needed for some smells. Source: Michele Tufano et al., ICSE 2015. Full claim and page: `not settled` (not read).

### 1.6 Security weaknesses

**CWE Top 25 Most Dangerous Software Weaknesses, 2025.** MITRE. https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html. The page lists 25 entries. The top three are CWE-79 (cross-site scripting), CWE-89 (SQL injection) and CWE-352 (cross-site request forgery). Others include CWE-22 (path traversal), CWE-78 (OS command injection) and CWE-306 (missing authentication for a critical function). Scope: a line, a function or a route. Most can be judged from a diff plus the code it calls. Authorization entries (CWE-862, CWE-863, CWE-639) need the access rules of the whole system (my reading).

### 1.7 LLM-generated code smells

**Paul, Zhu, Bayley, "Investigating the Smells of LLM Generated Code" (arXiv 2510.03029, submitted 3 October 2025).** https://arxiv.org/abs/2510.03029. Compares Gemini Pro, ChatGPT, Codex and Falcon on Java tasks against reference solutions. The abstract states an average smell increase of 63.34% across the four models. Falcon had the smallest increase (42.28%) and Codex the largest (84.97%). The paper is a preprint; its revised version date is not settled.

**Copilot and ChatGPT comparison (SBC/ENIAC conference paper).** 64 code units from open-source projects, four assistants (ChatGPT, DeepSeek, Amazon CodeWhisperer, GitHub Copilot). 60.9% of units had at least one smell. Long Method was the most common. Found by search; the title, year and link were not checked, so the details are `not settled`.

**Copilot-in-the-Loop (arXiv, January 2024).** 102 Python smells; Copilot Chat fixed up to 87.1% of them. Source: arXiv 2401.14176, https://arxiv.org/html/2401.14176v2. Not read in full.

**Velasco et al., "How Propense Are LLMs at Producing Code Smells?" (arXiv, December 2024).** A benchmark that measures how likely a model is to produce a given Pylint smell. It tests CodeLlama and Mistral only. Not read in full.

## 2. What a reader can judge on a diff

The sources below say little about diff-only review. The split is mostly my reading.

| Entry type | Judgeable from diff plus touched files | Needs the whole program or history |
|---|---|---|
| Mysterious Name, Long Parameter List, Data Clumps, Primitive Obsession, Repeated Switches (Fowler) | yes (my reading) | no |
| Feature Envy, Middle Man, Speculative Generality (Fowler) | yes if the callee is in the touched files (my reading) | the callee in an untouched file |
| Shotgun Surgery, Divergent Change (Fowler) | no, needs the change history or the callers across the repo | yes (my reading; the Fowler text describes change across time, `not settled` against the text) |
| Duplicated Code (Fowler) | yes within the diff; across the repo needs a search | partly |
| Test smells, one test file (van Deursen, Meszaros, tsDetect) | yes, from the test file | no |
| Architecture smells (Garcia) | Ambiguous Interface: yes | Scattered Functionality: yes, needs the components of a concern (my reading) |
| Design smells (Suryanarayana) | class-level ones: yes | module-level cycles and hubs: yes |
| CWE Top 25 | injection, path traversal, deserialization, missing check: yes | authorization and access-control rules: yes |

Rule of thumb (my reading): an entry is diff-judgeable when its evidence sits in one function, class or test file. It needs the whole program when the evidence sits in several modules or in the history of changes.

## 3. LLM reviewers

**Souza, Santana, Figueiredo, Muzetti, Montandon, Briand, "Beyond Strict Rules: Assessing the Effectiveness of Large Language Models for Code Smell Detection" (arXiv 2601.09873, January 2026).** https://arxiv.org/abs/2601.09873. Four LLMs (DeepSeek-R1, GPT-5 mini, Llama-3.3, Qwen2.5-Coder) on nine Java smells in 30 projects. Ground truth from developers: 268 candidates checked by 76 developers.
- Precision and F1 are in the paper's Table VI. Examples: Large Class with Llama-3.3, precision 0.95 and F1 0.88; Refused Bequest across all four models, F1 0.15 to 0.38 (low); Shotgun Surgery with Qwen2.5-Coder, precision 0.00.
- False positives: the authors say the combined strategy "can also lead to a higher rate of false positives and thus higher validation cost for some complex or subjective smells."
- What helped: voting (a smell counts when at least three of six votes agree; four LLMs and two tools); chain-of-thought prompting with four guiding questions per smell, based on detection strategies of Lanza and Marinescu. The paper does not test checklists or one smell at a time as separate variables. My reading: the per-smell prompt is the closest to "one smell at a time."

**Ghosh Paul, Zhu, Bayley (2025)** above measures the generators, not reviewers. It is evidence that generated code carries more smells, not that LLMs find them well.

**Lucas, Gheyi, Soares, Ribeiro, Machado, "Evaluating Large Language Models in Detecting Test Smells" (arXiv 2407.19261, 2024).** https://arxiv.org/abs/2407.19261. ChatGPT-4 detected 21 of 30 test smell types and had 70% overall accuracy; Gemini Advanced 17 types; Mistral Large 15 types. Precision and recall: `not settled` (not in the search snippets; the full PDF is needed).

**Santana Jr. et al. (arXiv 2506.07594, 2025).** Reports detection percentages for test smells: Gemini highest (74.35% Python, 80.32% Java). Source: https://arxiv.org/abs/2506.07594. Not read in full.

Summary of what the studies support: LLMs do best on structurally simple smells such as Large Class and Long Method (Souza et al., above). Precision drops on complex or subjective smells. No study found here measures a checklist against no checklist, or one smell per call against all smells per call, so those effects are `not settled`.

## 4. Static tools

The plugin adds no library. This list only names what a repo might already run.

- **PMD (Java).** Design category: 45 rules on the PMD rule page (https://pmd.github.io/pmd/pmd_rules_java_design.html; the page shows PMD 7.31.0-SNAPSHOT). Examples: GodClass, DataClass, ExcessiveParameterList, LawOfDemeter, CognitiveComplexity, CyclomaticComplexity, TooManyMethods. The page is the official PMD docs.
- **ESLint `complexity` rule.** Cyclomatic complexity per function. Default maximum 20. Official docs: https://eslint.org/docs/latest/rules/complexity.
- **Pylint refactoring messages.** Messages with the R prefix, for example no-else-return (R1705), too-many-nested-blocks (R1702), consider-using-with (R1732). Official docs list the messages; the extension page that names which messages come from the refactoring checker was not reached (403 on a second page; `not settled`).
- **DesigniteJava (Java).** Design and implementation smells and OO metrics; the README lists 17 design smells. Developed by Tushar Sharma and others. Found by search, README not read in full: `not settled` on the 17 count until checked. One 2019 study reports precision of 72.9% to 84.1% (`not settled` as a general figure).
- **tsDetect (Java test smells).** See 1.3. Command-line and IntelliJ plugin.
- **SonarQube rules.** Not researched. `not settled`.

## One-line answer

Beyond Fowler, the catalogues that add the most a reading agent can judge on a diff and its neighbourhood are the test smell catalogue (van Deursen, Meszaros, tsDetect's 19 types, each judged from one test file) and the CWE Top 25 (injection, path traversal and missing checks, each judged from the touched code), with Suryanarayana's class-level design smells as a third; architecture smells and cycle-type design smells need the whole program.

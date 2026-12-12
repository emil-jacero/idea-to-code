# The draft of the test strategy document

Step 5 of `SKILL.md` offers this draft. The document holds the kinds of test of the repo, its outside systems with their stand-ins, what it leaves untested, and the criteria of its own for a critical behaviour. The Idea phase and the test writer read it through `repo.test_strategy`.

1. **The offer.** Where `repo.test_strategy` names a file that exists, setup drafts nothing and leaves that file as it is. Where the key is absent, or names a file that does not exist, ask one question in the form of the `idea-to-code:grilling` skill: draft the test strategy document, yes or no. On a decline, setup writes no document and no `repo.test_strategy`, and goes on. Done when the owner has answered, or the file exists.

2. **The kind of the repo.** Name the kind of the repo from its files, and read the worked example of each kind that fits. The worked examples stand in the folder `examples/test-strategy/` of the plugin, each with its kinds of test, its stand-ins and what it leaves untested:

   - Web service: `web-service.md`, the example for a service with a database and outside APIs.
   - Infrastructure as code: `infrastructure-as-code.md`, the example for Terraform files and manifests.
   - Configuration language: `configuration-language.md`, the example for CUE and its kin.
   - Agent kit: `agent-kit.md`, the example for a repo of Markdown skills and scripts.
   - Library: `library.md`, the example for a package that others import.
   - Command-line tool: `command-line-tool.md`, the example for a program that runs from a shell.
   - Frontend app: `frontend-app.md`, the example for a browser app.
   - Data pipeline: `data-pipeline.md`, the example for models and jobs that move data.

   A mixed repo, a web service with its Terraform files, takes the example of each kind that fits: read every one of them. Done when you can name each kind that you read and the file of the repo that shows it.

3. **The repo.** Read the test folders, the fakes and the outside systems that the code calls: the clients, the databases, the queues and the files outside the repo. Done when each kind of test that the repo runs, each outside system and each fake has a file that shows it.

4. **The draft.** Fill the template `examples/test-strategy.md` from the worked examples and the reading of the repo, with its four sections and nothing else. Each line of a table and each item of a list names its source file, the file of the repo that shows it, in a cell or at the end of the line. A line with no source file stays out of the draft. Propose a candidate criterion of the template only where the repo shows it: a repo that deletes resources shows a destructive operation, and a repo with a user interface shows accessibility. Done when each line of the draft holds its source file.

5. **The approval.** Show the draft with the kinds that you read, then propose the path `docs/test-strategy.md`, which the owner may change. The owner may also correct the draft, and the approval then covers the corrected draft. Setup writes nothing before the approval. On the approval, write the document at that path and `repo.test_strategy` with the same path in `i2c.yaml`, then run the check script as step 6 of `SKILL.md` says. Done when the check script exits 0 and the document stands at its path, or the owner declined.

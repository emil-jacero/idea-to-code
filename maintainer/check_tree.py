#!/usr/bin/env python3
"""Check the tree of the `idea-to-code` plugin repo.

Run:  python3 -I -B maintainer/check_tree.py [--tree DIR]

The script reads and never writes. It runs ten checks of the plugin's text
rules, and nine more checks:

  a  the leak grep, with an allow list of hits that were read; in checks 9 and
     a the address of the attribution line, `noreply@anthropic.com`, is no leak
  b  the three JSON manifests parse, hold no placeholder and hold the expected
     values; each plugin.json holds a `version` of the form MAJOR.MINOR.PATCH
     with no leading zero, no pre-release part, no build part and no `v`
     prefix, and the Antigravity manifest (.antigravity-plugin/plugin.json) equals the Claude Code manifest in
     `name`, `description`, `version`, `author`, `homepage`, `repository` and
     `license`
  c  every relative link of README.md, profiles/TEMPLATE.md, each `.md` file
     of docs/reference/ and each `.md` file under skills/ resolves, and so does
     each link of these files that starts with the `repository` address of
     .claude-plugin/plugin.json and `/blob/main/`
     (a link into this repo's main branch): its path is a file or folder of the
     tree, and its anchor is a heading of the file
  d  `agy plugin validate --strict` reports no error and no warning on the tree,
     except its warning that the root `AGENTS.md` is never loaded as a plugin
     rule: that file is the repo guide, not a rule of the plugin;
     without `agy` on the PATH the check prints SKIP and does not fail, except
     when the environment variable `CI` is set: then it fails
  e  a line of skills/ that names a Claude Code tool (`AskUserQuestion`, the
     Agent tool, the Skill tool) names the matching agy tool (`ask_question`,
     `invoke_subagent`, `read_file`), and the other way round
  f  the reference documents of docs/reference/: the eight documents
     (REFERENCE_DOCUMENTS) exist, the documents of the retired phases do not, the file of the old one-file flow does not stand
     at the root, and no file of the tree outside openspec/ and CHANGELOG.md names it;
     the list of the four phases and their 23 stages in docs/reference/README.md matches the
     stage table (PHASES), no document holds a `<details>` element, each blockquote is a
     GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`); each phase document that exists
     (PHASE_DOCUMENTS) holds its stages as `## Stage <n>: <name>` in the order
     of PHASES, each stage with the frame rows (FRAME_ROWS) in order, a `Runs`
     row that starts with `Only when` for a stage of ONLY_WHEN and with
     `Always` for every other stage, and a numbered list; four stages of idea.md hold their words
     (`critical behaviour`, `seam map`, `interface sheet`, `seam map`), whatever their case; before its first stage section each phase document
     holds one stage list, a numbered list with one link per stage section, in
     order, each with the text `Stage <n>: <name>` and the heading of that
     section as its target, and a link to the list of the overview
     (`README.md#the-phases-and-their-stages`)
  g  the four parts of the flow are called phases: no line of README.md,
     profiles/TEMPLATE.md, workflow.html, a document of docs/reference/ or a
     file of diagrams/ holds `five steps`, `five-step`, `five workflow steps`,
     `four steps`, `four-step`
     (each also with a capital first letter) or `Step <n>:` with a number from
     1 to 5; each is matched as whole words, so the page id
     `2-the-path-five-steps-from-an-idea-to-main` is no hit
  h  the current version of the setup skill stands in four places that agree:
     `CURRENT_VERSION` in skills/setup/check_config.py, the last entry of `STEPS` in
     skills/setup/migrate_config.py, the last `## Version <n>` heading of
     skills/setup/MIGRATE.md and the first line `version: <n>` of examples/i2c.yaml;
     each file that differs from the check script is named
  i  no file of the kit names a key or a block of the old form of `i2c.yaml`: not a file under
     skills/, docs/reference/, examples/ or profiles/, nor README.md or workflow.html; the migration
     guide and the migration program are left out; in a `.py` file only the strings and the
     comments count; `rules.specs` and `rules.design` of examples/openspec-config.yaml are keys of
     the OpenSpec config

Without `--tree` the script reads the files that
`git ls-files --cached --others --exclude-standard` lists from the repo root, the parent of
`maintainer/`: the files git would commit, and no file that git ignores. The checks that look
for a folder use that same list, and `agy` validates a temporary copy of it.
With `--tree DIR` it reads every file of another copy of the tree. The `maintainer/` folder,
the `.git` folder and `.agents/skills/` (written by `openspec init` and
`openspec update`) are never part of the tree that is read.

An optional file, `maintainer/private-words.txt` (git-ignored), adds a
maintainer's own search words to the leak checks. One line per word:
`<label><TAB><regex>`. A line that starts with `#` is a comment. A label that
starts with `page:` is for the page checker only. The label `allow` marks a
hit that is fine: its regex matches the line with the hit marked as `<<hit>>`.

Output: one line per check that passes or is skipped, one line per failure of
a check that fails. A failure names the file by its path in the tree that is
read, also with `--tree DIR`. Exit code 1 when a check fails, else 0.
"""

import io
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRIVATE = HERE / "private-words.txt"

SKILLS = [
    "chief-of-staff", "code-review", "codebase-design", "commit", "diagnosing-bugs", "domain-modeling",
    "grilling", "inbox", "ledger", "library-check", "owner-gate", "pr", "prototype", "research", "slice-build", "tdd", "worker",
]

# The three step commands. Each one is a skill folder whose `name:` is the folder name. The folder
# of `idea` also holds `LEVELS.md`, the four levels, `WRITE.md`, the write stage, and `SECTIONS.md`, the form of the four sections of a design; no other command folder holds a further file.
COMMANDS = ["build", "idea", "verify"]
STEP_FILES = {"idea": ["SKILL.md", "LEVELS.md", "WRITE.md", "SECTIONS.md"]}

# The setup command. Its folder is a skill folder whose `name:` is the folder name. It is
# no step command: it has no run folder, so check 10 does not read it, and check 1 reads it.
SETUP = "setup"

# THE LOCK. The commands whose frontmatter carries `disable-model-invocation: true`.
# To change the lock, change this list and the frontmatter of the command file
# together. Check 10 reads this list and nothing else.
LOCKED = []

# ---------------------------------------------------------------------------
# The fixed phrases. Each one stands word for word in the files that carry it.
# ---------------------------------------------------------------------------

P = {
    "GUIDE": "the repo guide (`AGENTS.md`, else `CLAUDE.md`)",
    "GUIDE-DEF": "The repo guide is `AGENTS.md`, else `CLAUDE.md`.",
    "GLOSSARY": "the repo's glossary (`GLOSSARY.md`, or the glossary file the repo guide names)",
    "TESTS-COMMIT": "the `Tests commit:` title form of the repo's `## Commit rules` (the "
                    "`idea-to-code:commit` skill says where the section sits; default: "
                    "`test(<scope>): <what the tests cover>`)",
    "TESTS-TRAILER": "The message of every tests commit ends with a trailer block: one empty "
                     "line, then the line `Tests-For: <slice name>`. Any other trailer line "
                     "follows it with no empty line between them, and the attribution line "
                     "stays last.",
    "SLICE-NAME": "The slice name is `S<n>` and nothing more, where `<n>` is the number of the "
                  "slice's section `## <n>.` in `tasks.md`. A fix slice uses the number of its "
                  "own section. In the fix round after verify, the value is the word `verify`.",
    "TESTS-KNOWN": "A commit whose message carries a `Tests-For` trailer is a tests commit, and "
                   "a commit without one is not. The title decides nothing.",
    "TESTS-WRITE": "Make the tests commit with plain git, and write no message file: "
                   "`git commit -m \"<title>\" --trailer \"Tests-For: <slice name>\"`. Where "
                   "the repo has an attribution line, add `--trailer \"<the attribution "
                   "line>\"` as the last option.",
    "TESTS-CHECK": "After the commit, read the trailer block as git reads it: "
                   "`git log -1 --format='%(trailers)'`. Its first line must be "
                   "`Tests-For: <slice name>`, and its last line must be the attribution line "
                   "where the repo has one. When it is not so, stop and make no further commit. "
                   "Put it to the owner as one question in the form of the "
                   "`idea-to-code:grilling` skill.",
    "TESTS-REDO": "The question offers two options: a new tests commit with the right trailer "
                  "block (recommended), or a stop. For the new commit, remove the cause first, "
                  "then run the same command with `--allow-empty`. The wrong commit stays, "
                  "because the flow never amends.",
    "FIRST-COMMIT": "The plan commits hold the change folder already. When Before the first "
                    "slice ran `claim update`, the first commit that this build makes also "
                    "carries `questions.yaml`, `questions.yaml.sha256` and `decisions.md`. That commit carries "
                    "a glossary, ADR or decision-record file that the write stage wrote only "
                    "when the owner chose that in Before the first slice.",
    "STUB": "A stub never returns a value: it raises the language's \"not implemented\" error, "
            "so a test that asserts a value cannot pass on a stub. Wiring that a test needs to "
            "reach the Seam (an export line, a registration) belongs to the stub. It may stand "
            "in the tests commit when it holds no behaviour.",
    "NONE": "The value `none` switches the default off and nothing more. So `Scope: none` means "
            "that a scope is not required, and a scope is still allowed. A repo that forbids a "
            "scope also writes an added rule.",
    "NONE-BAN": "The value `none` is refused on `Tags:`, on `Publishing:` and on `Mentions:`, "
                "because the default of each is a ban.",
    # The commands of a repo in `i2c.yaml`, word for word from the spec of the project config:
    # the keys under `repo.commands` are `check`, `test`, `test_files`, `slice_check` and `test_check`,
    # and no skill reads a command from the `context:` of `openspec/config.yaml`.
    "CHECK-RUN": "Before every commit, run the check command (`repo.commands.check` in `i2c.yaml`). "
                 "Run it after the checks of the message and before `git commit`. When it "
                 "fails, stop, make no commit and report its output. A tests commit is the one "
                 "exception: no check command runs before it, because its tests fail by design. "
                 "A repo with no `repo.commands.check` has no check command.",
    "CHECK-LINE": "In your report, write one line that starts with `Check command:`. It names "
                  "the command and its result, or it says `Check command: none`. For a tests "
                  "commit, it says `Check command: not run, tests commit`.",
    "PR-TITLE": "The title of the pull request takes the title form of the repo's "
                "`## Commit rules`. The `idea-to-code:commit` skill holds that form: load it, "
                "and write the title by its rules for the title of a commit.",
    "HAND-OVER": "Then give the owner the link to the pull request. Under the default merge "
                 "rule, say that the owner merges.",
    "RULES-LINE": "the `Project rules:` line that the `idea-to-code:commit` skill gave, once "
                  "for the build",
    "NAMES": "With the plugin, a short skill name in prose means the plugin's skill. An "
             "instruction to load a skill then uses the full name, `idea-to-code:<skill>`. "
             "Claude Code ships a skill of its own named `code-review`, so the short name "
             "`code-review` loads that skill and not the plugin's.",
    "CMD-NAMES": "The three step commands and the setup command ship in the plugin: "
                 "`/idea-to-code:idea`, `/idea-to-code:build`, "
                 "`/idea-to-code:verify` and `/idea-to-code:setup`. A repo carries no command "
                 "file. A step command is always written in full, because Claude Code has a "
                 "command of its own named `verify`.",
    "ROUTING": "A project with many repos may keep routing commands of its own: such a command "
               "picks the repo, and then starts the plugin's step command there. Where only a "
               "person can start a step command, the routing command names it, and the owner "
               "types it.",
    "COUNT": "fifteen method skills, three step commands and the setup command",
    "the setup command": "`/idea-to-code:setup`",
    "the file `i2c.yaml`": "`i2c.yaml`",
    "VERIFY-LINE": "A verify run on an OpenSpec change also applies `openspec/verify.md`, "
                   "because the generated verify skill does not name that file.",
    "CLAUDE-MD": "Claude Code loads `CLAUDE.md` at session start. Where the repo guide is "
                 "`AGENTS.md`, add a `CLAUDE.md` that holds the one line `@AGENTS.md`, so that "
                 "the guide binds a session that loaded no skill.",
    "INPUT": "The input of this command is the text that the owner typed after the command, if "
             "any. Claude Code also shows that text on an `ARGUMENTS:` line.",
    "BUILD-LINE": "A request in words to build, apply or implement an OpenSpec change, or to "
                  "work through its tasks, loads `idea-to-code:build` and never "
                  "`openspec-apply-change`.",
    "BUILD-REPORT": "Write the same report to `build-report.md` in the change folder, and "
                    "commit that file alone, after the last code commit.",
    "LOCK-VERIFY": "At verify, the test lock holds when no commit in `<default branch>..HEAD` "
                   "without a `Tests-For` trailer adds, changes, deletes or renames a test "
                   "file, and the tree holds no uncommitted test-file change.",
    "NEXT-VERIFY": "The next step is verify: name `/idea-to-code:verify <change>`, and tell the "
                   "owner to run it in a fresh session. Do not start verify in this session, so "
                   "that verify reads the work without the context that wrote it.",
    "NEXT-VERIFY-AUTO": "A session that goes on by itself starts a fresh sub-agent for verify, as the "
                        "`AUTONOMY.md` of the `idea-to-code:grilling` skill says.",
    "LEAD-PASS": "A lead stays in the report and does not keep verify from passing, unless the "
                 "repo guide says that a listed lead is an open finding.",
    "ADR": "the repo's ADR folder (`repo.adr_folder` in `i2c.yaml`)",
    "TEST-CMD": "the test command (`repo.commands.test` in `i2c.yaml`)",
    "CHECK-CMD": "the check command (`repo.commands.check` in `i2c.yaml`)",
    "TEST-FILES": "the repo's test-file patterns (`repo.commands.test_files` in `i2c.yaml`, else the "
                  "patterns of the repo's language and test runner)",
    "SLICE-SCRIPT": "the slice check script (`repo.commands.slice_check` in `i2c.yaml`)",
    "TEST-SCRIPT": "the test check script (`repo.commands.test_check` in `i2c.yaml`)",
    # A repo whose `i2c.yaml` names no check command has none.
    "NO-CHECK": "no `repo.commands.check`",
    # Verify runs the test command of `i2c.yaml` once (scenario Verify runs the test command).
    "VERIFY-TEST-ONCE": "The test command (`repo.commands.test` in `i2c.yaml`), once.",
    "NO-CMD": "When the config does not name a command this build runs, then before the first "
              "slice put it to the owner as one question in the form of the "
              "`idea-to-code:grilling` skill, with the command you found in the repo's build "
              "files as the recommended option.",
    # The gates of a repo in `i2c.yaml`, word for word from the spec of the project config: the
    # keys `repo.gates.plan` and `repo.gates.result` are each `on` or `off`. A gate whose key is `off` has
    # the outcome `off`, and its record names the config file as the source. The owner's word
    # for one change stays above the file.
    "GATES": "Read the gate in `i2c.yaml` at the root of the repo",
    "the key `repo.gates.plan`": "`repo.gates.plan`",
    "the key `repo.gates.result`": "`repo.gates.result`",
    "GATE-OFF": "A gate whose key is `off` has the outcome `off`",
    "GATE-SOURCE": "the source is `i2c.yaml`",
    "OWNER-WORD": "The owner's word for this change wins over `repo.gates`",
    "NO-REPORT": "Read the build report, `build-report.md` in the change folder, for the "
                 "`report` criterion. When that file does not exist, do not judge the `report` "
                 "criterion from memory. Put it to the owner as one question in the form of the "
                 "`idea-to-code:grilling` skill, unless the repo guide says what holds then.",
    "AMEND": "Never amend a commit. Make a new commit, because the branch tip may have moved.",
    "PUSH": "Push the working branch only with a lease push (`git push --force-with-lease "
            "origin <branch>`), never with `--force` or `-f`. Never push to the default branch.",
    "HOOK": "When a hook blocks a command, put it to the owner as one question in the form of "
            "the `idea-to-code:grilling` skill. Never work around the hook.",
    "BAN-END": "These bans hold against any default of the agent tool that asks for such a "
               "line. Only the owner, in this session, lifts one.",
    "RUN": "Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder "
           "with the command it gives",
    # Strings of `skills/grilling/RUN.md`, word for word from the design of the run folder.
    # The first line finds `M`, the root of the primary checkout. Fix slice S12 of the change
    # project-config-and-setup: in a submodule and in a repo made with `--separate-git-dir`,
    # the first line of `git worktree list --porcelain` names the git folder, not the
    # checkout. The shared git folder of a normal clone and of its linked worktrees is the
    # `.git` folder of the primary checkout, so the folder that holds it is `M`; any other
    # shared git folder stands apart from the checkout, and `M` is the top of the checkout.
    # Fix slice S13: in a linked worktree of a submodule, the shared git folder stands apart
    # too, but the top of the checkout is the linked worktree; `git submodule add` writes the
    # path of the submodule's checkout, relative to the shared git folder, as `core.worktree`
    # in its config, so `M` comes from that key when it is set.
    # maintainer/test_check_config.py runs the lines of the section in each kind of repo.
    "RUN-FIND": "G=$(git rev-parse --path-format=absolute --git-common-dir); "
                "W=$(git config --file \"$G/config\" core.worktree); "
                "if [ -n \"$W\" ]; then M=$(cd \"$G\" && cd \"$W\" && pwd); "
                "else case \"$G\" in */.git) M=${G%/.git} ;; "
                "*) M=$(git rev-parse --show-toplevel) ;; esac; fi",
    # The prose of Find the run folder and step 3 of the owner gate name the two repos in
    # which `M` is the top of the checkout (fix slice S12).
    "RUN-CHECKOUT": "also in a submodule and in a repo made with `--separate-git-dir`",
    "RUN-ECHO": "echo \"Run folder: $N\"",
    "RUN-LAYOUT-RUNS": "runs/<project>/<name>/",
    "RUN-LAYOUT-EVIDENCE": "evidence/<nn>-<name>/",
    "RUN-LAYOUT-CAPTURES": "captures/",
    "RUN-LAYOUT-SCRATCH": "scratch/<name>/",
    "RUN-LAYOUT-RESEARCH": "research/<project>/<name>/",
    "RUN-STEP": "step: idea # idea | build | verify",
    "RUN-EVENT": "event: started # started | ended | stopped",
    "RUN-NOTE": "note: null # for stopped: what the run waits for",
    "RUN-ASK": "go on, or stop",
    # Strings of `skills/grilling/LEDGER.md`, word for word from the question-ledger spec and
    # the design of the claims in the ledger.
    "LEDGER-PATH": "<run folder>/questions.yaml",
    "LEDGER-CLAIMS": "claims: - claim:",
    "LEDGER-MARK": "mark: true # true | false | open",
    "LEDGER-SOURCE": "# a file and a line, or the folder of a side step",
    "LEDGER-READ-AT": "read_at:",
    "LEDGER-COMMIT": "# the commit of the checkout at the read",
    "LEDGER-EVIDENCE": "evidence/01-retry-backoff",
    "LEDGER-DIFF": "git diff --quiet <read_at> -- <file>",
    # A source file that git does not track: `git diff --quiet` exits 0 for it, whatever its
    # content. So git cannot show that the file is unchanged, and the claim is looked up again
    # at every check.
    "LEDGER-UNTRACKED": "git does not track",
    "LEDGER-EVERY-CHECK": "again at every check",
    # Strings of the side steps, word for word from the side-steps spec and the design of the
    # folders of side steps.
    "SIDE-RESEARCH": ".i2c/research/",
    "SIDE-SCRATCH": "scratch/",
    "SIDE-UI-WORKTREE": "`mktemp -d`",
    # A kept side step writes into the `evidence/` of the folder that holds the ledger, word
    # for word from the side-steps spec: the run folder until the write stage has moved the
    # ledger, also when the change folder exists already. The write stage moves that folder
    # with the ledger.
    "SIDE-KEPT-RUN": "the run folder until the write stage has moved the ledger",
    "SIDE-KEPT-CHANGE": "the change folder after that",
    "SIDE-KEPT-MOVE": "each folder of the run folder's `evidence/`",
    # The capture rule, word for word from the design of the captures: a term or a decision
    # record of a run waits in `captures/` until the write stage writes it into its target.
    "CAPTURE": "A capture in `captures/` is one Markdown file. Its first line is "
               "`Target: <path of the repo file>`, or `Target: ADR folder` for a decision record",
    # The build still asks about the files that the write stage wrote from the captures.
    "CAPTURE-ASK": "asking whether the build's first commit carries it",
    # A capture waits only while the write stage can still write it, word for word from the
    # run-folder spec: a capture waits until the write stage has written the captures, and after
    # that step, in build and in verify, and outside a run, the text goes into the repo's file
    # at once.
    "CAPTURE-WAIT": "until the write stage has written the captures",
    "CAPTURE-AT-ONCE": "in build and in verify, and outside a run",
    # The one wording of "inside a run", in each skill that asks whether its session is in a
    # run. The phrase starts after the article, so that it also fits "no step command ...".
    "IN-A-RUN": "step command of the flow printed its `Run folder:` line in this session",
    # The rules of a project in `i2c.yaml`, word for word from the spec of the project config:
    # six rules sections stand under `repo.rules`, the `## Text rules` section stays in the
    # repo guide, an added rule is an item of the list `added`, a section under `repo.rules.own` is
    # read only on a pointer, and an absent key keeps its default.
    "RULES-HOME": "in `i2c.yaml` at the root of the repo",
    "TEXT-RULES": "the `## Text rules` section of the repo guide (`AGENTS.md`, else `CLAUDE.md`)",
    "ADDED": "Each item of the list `added` of a section is an added rule",
    "OWN": "under `repo.rules.own` only when a rule of the project points at it",
    "ABSENT-KEY": "An absent key keeps the default of this skill",
    "ABSENT-KEY-CONFIG": "An absent key keeps the default of the skill that reads it",
    "RULES-REPORT": "starts with `Project rules:` and names `i2c.yaml`",
    "the key `repo.rules.commit`": "`repo.rules.commit`",
    "the key `repo.rules.release`": "`repo.rules.release`",
    "the key `repo.rules.pull_request`": "`repo.rules.pull_request`",
    "the key `repo.rules.merge`": "`repo.rules.merge`",
    "the key `repo.rules.decision_records`": "`repo.rules.decision_records`",
    "the key `repo.rules.written_standards`": "`repo.rules.written_standards`",
    "the key `repo.rules.own`": "`repo.rules.own`",
    "the key `repo.rules.text`": "`repo.rules.text`",
    "the key `word_cap`": "`word_cap`",
    "the list `added`": "`added`",
    "the list `read`": "`read`",
    "the default of the word cap": "(default: 250)",
    "the skill `idea-to-code:commit`": "`idea-to-code:commit`",
    "the skill `idea-to-code:pr`": "`idea-to-code:pr`",
    "the skill `idea-to-code:code-review`": "`idea-to-code:code-review`",
    "the skill `idea-to-code:domain-modeling`": "`idea-to-code:domain-modeling`",
    # The keys that switch a part in `i2c.yaml`, word for word from the spec of the project
    # config: a key that names a place or a command is the switch of its part (a present key
    # means that the repo has the part), and `repo.specs` and `repo.side_steps` stay switches.
    # A skill names the switch of a part before any other key of that part. SWITCH_FIRST
    # below checks the order.
    "SWITCH-STORE": "`repo.openspec_store`",
    "SWITCH-TRACKER": "`repo.tracker`",
    "SWITCH-RELEASES": "`repo.rules.release.releases`",
    "SWITCH-SPECS": "`repo.specs` is `off`",
    "SWITCH-SIDE-STEPS": "`repo.side_steps` is `off`",
    "SWITCH-CAPTURES": "`repo.glossary`",
    # Idea with no key of the OpenSpec store asks no track question for a store (scenario The
    # repo names no store), and reads the words of the track question from
    # `repo.rules.own.tracking`, not from the repo guide.
    "STORE-OFF": "no track question for a store",
    "TRACKER-OFF": "no track question for a tracker issue",
    "the key `repo.rules.own.tracking`": "`repo.rules.own.tracking`",
    # The guided reviews of the owner gate (specs/plannotator-inbox): the gate reads the switch
    # of Plannotator as the inbox skill says, each gate is a guided review with a verdict, and
    # the verdict maps to the three answers.
    "GATE-SWITCH": "Read the switch of Plannotator as the `idea-to-code:inbox` skill says",
    "GUIDED-PLAN": "the plan gate is a guided review with a verdict",
    "GUIDED-RESULT": "the result gate is a guided review with a verdict",
    "GATE-CHAT": "show the summary and ask the one question below in the chat",
    "VERDICT-LINE": "**Approve with line comments**",
    "VERDICT-FEEDBACK": "**Send feedback**",
    # The phrases of the list of keys, CONFIG.md, which names the keys of the workspace file.
    "WS-FILE": "the `i2c.yaml` in the folder that holds the primary checkout of the repo",
    # The new form: Plannotator is `global.plannotator`, and the workspace file wins for each
    # key of `global`. CONFIG.md holds these.
    "the key `global.plannotator`": "`global.plannotator`",
    "CFG-WS-WINS-GLOBAL": "The workspace file wins for each key of `global`",
    "CFG-WS-SOURCE-VALUE": "the file that the value came from",
    "CFG-WS-SOURCE": "the file that the switch came from",
    "WS-BLOCK": "the `workspace` block",
    "WS-COMPLETE": "the `i2c.yaml` of each repo stays complete",
    # The start of a step command, word for word from the spec of the project config and the
    # design (The start of a step command): before its first other write, each of the four
    # step commands looks for an old place, then stops with no `i2c.yaml`, then runs the
    # check script and stops when it fails. START_FIRST below checks the order. Idea
    # converts an old place as `CONVERT.md` of the setup skill says; build and verify
    # do not convert, and stop. Each stop names the setup command.
    "START-OLD": "look for an old place",
    "START-FILE": "no `i2c.yaml` at the root of the repo",
    "CHECK-CALL": "python3 <folder of the setup skill>/check_config.py --root <root of the repo>",
    "CHECK-FAIL": "show the messages of the script and stop",
    "STOP-SETUP": "stop and name `/idea-to-code:setup`",
    "CONVERT-POINTER": "the `CONVERT.md` of the `idea-to-code:setup` skill",
    "NO-CONVERT": "do not convert",
    # What an old place is has one home: the section What an old place is of
    # `skills/setup/CONVERT.md` (`maintainer/designs/writing-pass.md`, One home: one meaning
    # stands in one place). Each of the three step commands and of the four skills that read a
    # rule looks for an old place and points at that section, and holds no item of the list.
    # ONE_HOME below fails a file under `skills/` other than the home that holds one.
    "OLD-POINTER": "what an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill",
    "OLD-HOME": "## What an old place is",
    # The three items of the list, word for word from the spec of the project config (Idea
    # and setup convert the old places): a rules section of the six, the `Rules file:`
    # line (below, with the strings of `CONVERT.md`), and a command line or a gate line.
    "OLD-SECTIONS": "a rules section of the six",
    "OLD-LINES": "a command line or a gate line",
    # The old line of scenario Build finds old places: a `Tests:` line in the `context:` block
    # is a command line. Build points at the list, so the list names that line.
    "OLD-CONTEXT": "in the `context:` block of `openspec/config.yaml` or in the repo guide",
    "the label `Tests:`": "`Tests:`",
    # A method skill that reads a rule makes the first check only: outside the three step
    # commands it stops at an old place, and with no file and no old place it goes on with
    # its defaults (scenario A method skill runs alone).
    "OUTSIDE-STEP": "outside the three step commands",
    "METHOD-NO-FILE": "no `i2c.yaml` and no old place",
    "METHOD-DEFAULTS": "go on with the defaults of this skill",
    # Strings of `skills/setup/CONVERT.md`, word for word from the spec of the project config
    # and the design (The conversion): each old value moves into its key in the words of the
    # project, each old line goes, and a rules file that is then empty; the required blocks
    # get their defaults; the check script runs; a key in both places with two values is one
    # question, and neither value changes before the answer; the notice names each file that
    # changed; a project that copies one rules file into several repos converts that file
    # too; no commit.
    "the `Rules file:` line": "the `Rules file:` line",
    "MOVE-WORDS": "in the words of the project",
    "REMOVE-OLD": "remove each old line",
    "REMOVE-EMPTY": "a rules file that is then empty",
    "REQUIRED-BLOCKS": "the required switches with their defaults",
    "KEY-BOTH": "change neither value before the answer",
    "the skill `idea-to-code:grilling`": "`idea-to-code:grilling`",
    "NOTICE": "each file that changed",
    "COPIED": "copies one rules file into several repos",
    "NO-COMMIT": "make no commit",
    # The value of a command line is the command alone: a trial conversion turned
    # ``Tests: `make test`.`` into `commands.test: "make test"`, against the text "Change no
    # word" (scenarios Explore finds a rules file and A repo set up the old way).
    "CMD-VALUE": "without its code-span marks and its closing period",
    # A rules file that holds only its title, notes and blank lines after the move is removed
    # too: a trial conversion removed such a file, against the text of step 4.
    "REMOVE-TITLE": "holds only its title, notes and blank lines",
    # Strings of `skills/setup/SKILL.md`, word for word from the spec of the setup command and
    # the design (The setup command). SETUP_ORDER below checks the order of its parts.
    # Its parts: find what the repo holds, run the conversion first when there is an old place
    # (scenario A repo set up the old way), run the steps of the setup that are missing for
    # each harness (scenario A fresh repo), ask before a step that changes the machine
    # (scenario The global OpenSpec config), ask each choice as one question per message in the
    # form of the grill, write each asked key also when the answer equals the default (scenario
    # An answer equals the default), run the check script after each write, show the values and
    # name how to change one choice on a second run (scenario Setup runs a second time), and list
    # each changed file with no commit (scenario The end of setup).
    "SETUP-FIND": "find what the repo holds",
    "SETUP-CONVERT": "run the conversion first",
    "SETUP-CONVERTED": "the converted values in one list",
    "SETUP-KEEP": "keep them all, or go through them one by one",
    "SETUP-NO-VALUE": "each choice that holds no value after the conversion",
    "SETUP-STEPS": "the steps of the setup that are missing",
    "SETUP-MACHINE": "a step that changes the machine",
    "SETUP-YES": "ask the owner for a yes",
    "SETUP-NO": "name the lines for the owner to run, and stop",
    "SETUP-ONE-QUESTION": "one question per message",
    "SETUP-RECOMMENDED": "as the recommended option",
    "SETUP-WRITE-ASKED": "also when the answer equals the default",
    "SETUP-CHECK-EACH": "after each write of `i2c.yaml`",
    "SETUP-SHOW": "show the values that the repo holds",
    "SETUP-AGAIN": "name how to change one choice",
    "SETUP-ONLY-NAMED": "no key that the owner did not name",
    # Scenario Text after the command: the text after the command names a choice.
    "SETUP-GO-TO": "go to that choice",
    "SETUP-FILES": "each file that setup wrote or changed",
    "SETUP-NO-RUN": "creates no run folder and writes no run event",
    # Scenario A repo set up the old way: the list of converted values comes with the notice
    # of the conversion. A trial setup gave the list and lost the sentence on a rules file
    # that a project copies.
    "SETUP-NOTICE": "the notice of step 6 of `CONVERT.md`",
    # Scenario A repo set up the old way: a section of the project's own stays under
    # `rules.own`. A trial setup, on an answer that left the choice to the agent, moved
    # `rules.own.naming` out of `i2c.yaml` into a docs file.
    "SETUP-KEEP-CONVERTED": "moves no converted value out of `i2c.yaml`",
    # Scenario The attribution line: setup writes an `Attribution:` point in `## Text rules`.
    "the point `Attribution:`": "`Attribution:`",
    # The steps of the setup that an agent can run, for each harness.
    "the line `openspec init`": "`openspec init`",
    "the tool `antigravity-cli`": "antigravity-cli",
    "the global profile line": "`openspec config set profile custom`",
    "the line `@AGENTS.md`": "`@AGENTS.md`",
    "the file `.claude/settings.json`": "`.claude/settings.json`",
    "the harness `agy`": "`agy`",
    "the command `/idea-to-code:idea`": "`/idea-to-code:idea`",
    "the file `CONVERT.md`": "`CONVERT.md`",
    # Strings of check 1 that are not fixed phrases.
    "the test command placeholder": "its test command, `<command>`",
    "the repo root placeholder": "<repo root>",
    "the test-file patterns placeholder": "<test-file patterns>",
    "the glossary placeholder": "<glossary file>",
    "the ADR placeholder": "<ADR folder>",
    "the code span `owner`": "`owner`",
    "the code span `criteria`": "`criteria`",
    "the key `claims:`": "claims:",
    "the key `read_at:`": "read_at:",
    "the key `evidence:`": "evidence:",
}

# Check 2. The four skills that read a rule of the project. In each one, the part under
# `## Project rules` (the first `## ` heading after the frontmatter, up to the next `## `
# heading) holds these phrases. The part reads its sections from the block `repo.rules`
# of `i2c.yaml`; the commit skill and the pull request skill also read `## Text rules` in the
# repo guide. The part also makes the first check of the start of a step command: outside the
# three step commands, a repo with an old place stops and names the setup command, and a repo
# with no `i2c.yaml` and no old place goes on with the defaults. The part looks for an old
# place and points at the list of them in `CONVERT.md` of the setup skill.
RULES_SHARED = ["RULES-HOME", "ADDED", "OWN", "ABSENT-KEY", "RULES-REPORT", "OUTSIDE-STEP",
                "START-OLD", "OLD-POINTER", "NO-CONVERT", "STOP-SETUP", "METHOD-NO-FILE",
                "METHOD-DEFAULTS"]

BLOCK_ROWS = {
    "commit": RULES_SHARED + ["TEXT-RULES", "the key `repo.rules.commit`", "the key `repo.rules.release`"],
    "pr": RULES_SHARED + ["TEXT-RULES", "the key `repo.rules.pull_request`",
                          "the key `repo.rules.release`", "the key `repo.rules.merge`"],
    "code-review": RULES_SHARED + ["the key `repo.rules.written_standards`",
                                   "the key `repo.rules.decision_records`"],
    "domain-modeling": RULES_SHARED + ["the key `repo.rules.decision_records`"],
}

CHECK1 = [
    ("skills/slice-build/SKILL.md",
     ["TEST-CMD", "CHECK-CMD", "TEST-FILES", "NO-CMD", "TESTS-COMMIT", "TESTS-TRAILER",
      "SLICE-NAME", "TESTS-KNOWN", "TESTS-WRITE", "TESTS-CHECK", "TESTS-REDO", "FIRST-COMMIT",
      "RULES-LINE", "NEXT-VERIFY", "NEXT-VERIFY-AUTO", "BUILD-REPORT", "SLICE-SCRIPT", "TEST-SCRIPT", "GLOSSARY", "ADR",
      "GUIDE-DEF", "CAPTURE-ASK", "NO-CHECK", "SWITCH-SPECS"]),
    ("skills/slice-build/CHECKS.md",
     ["SLICE-SCRIPT", "TEST-SCRIPT", "TEST-CMD", "TEST-FILES", "LOCK-VERIFY"]),
    ("skills/slice-build/BRIEFS.md",
     ["STUB", "the test command placeholder", "the repo root placeholder",
      "the test-file patterns placeholder", "the glossary placeholder", "the ADR placeholder"]),
    ("skills/tdd/SKILL.md", ["GLOSSARY", "GUIDE-DEF", "ADR"]),
    ("skills/diagnosing-bugs/SKILL.md", ["GLOSSARY", "GUIDE-DEF", "ADR"]),
    ("skills/codebase-design/SKILL.md", ["GLOSSARY", "GUIDE-DEF"]),
    ("skills/codebase-design/DESIGN-IT-TWICE.md", ["GLOSSARY", "GUIDE-DEF"]),
    ("skills/commit/SKILL.md",
     ["AMEND", "HOOK", "BAN-END", "TESTS-TRAILER", "NONE", "NONE-BAN", "CHECK-RUN",
      "CHECK-LINE", "SWITCH-RELEASES"]),
    ("skills/slice-build/NO-SPECS.md", ["CHECK-CMD", "NO-CHECK"]),
    ("skills/pr/SKILL.md", ["GLOSSARY", "PUSH", "HOOK", "BAN-END", "PR-TITLE", "HAND-OVER",
                            "the key `word_cap`", "the default of the word cap"]),
    # The list of the keys of `i2c.yaml`. maintainer/test_config_doc.py checks that it names
    # every key of examples/i2c.yaml.
    ("skills/setup/CONFIG.md",
     ["ABSENT-KEY-CONFIG", "TEXT-RULES", "the key `repo.rules.own`", "the key `repo.rules.text`",
      "the list `added`", "the list `read`", "the skill `idea-to-code:commit`",
      "the skill `idea-to-code:pr`", "the skill `idea-to-code:code-review`",
      "the skill `idea-to-code:domain-modeling`", "the key `global.plannotator`", "WS-FILE",
      "CFG-WS-WINS-GLOBAL", "CFG-WS-SOURCE-VALUE"]),
    # The conversion of the old places, which idea and setup load. It is the one
    # home of the list of the old places: the heading and the three items of the list.
    ("skills/setup/CONVERT.md",
     ["OLD-HOME", "OLD-SECTIONS", "the `Rules file:` line", "OLD-LINES", "OLD-CONTEXT",
      "the label `Tests:`", "MOVE-WORDS", "the key `repo.rules.commit`",
      "the list `added`", "the list `read`", "the key `repo.rules.own`", "REMOVE-OLD", "REMOVE-EMPTY",
      "REQUIRED-BLOCKS", "CHECK-CALL", "KEY-BOTH", "the skill `idea-to-code:grilling`", "NOTICE",
      "COPIED", "NO-COMMIT", "CMD-VALUE", "REMOVE-TITLE"]),
    ("skills/code-review/SKILL.md", ["GLOSSARY"]),
    ("skills/domain-modeling/SKILL.md",
     ["GLOSSARY", "CAPTURE", "CAPTURE-WAIT", "CAPTURE-AT-ONCE", "IN-A-RUN", "SWITCH-CAPTURES"]),
    ("skills/grilling/SKILL.md", ["SWITCH-SIDE-STEPS"]),
    ("skills/owner-gate/SKILL.md",
     ["GATES", "the key `repo.gates.plan`", "the key `repo.gates.result`", "GATE-OFF", "GATE-SOURCE",
      "OWNER-WORD", "NO-REPORT", "the code span `owner`", "the code span `criteria`",
      "GATE-SWITCH", "GUIDED-PLAN", "GUIDED-RESULT", "GATE-CHAT", "VERDICT-LINE",
      "VERDICT-FEEDBACK"]),
    ("skills/prototype/SKILL.md", ["GUIDE", "IN-A-RUN"]),
    ("skills/grilling/RUN.md",
     ["RUN-FIND", "RUN-CHECKOUT", "RUN-ECHO", "RUN-LAYOUT-RUNS",
      "RUN-LAYOUT-EVIDENCE", "RUN-LAYOUT-CAPTURES", "RUN-LAYOUT-SCRATCH", "RUN-LAYOUT-RESEARCH",
      "RUN-STEP", "RUN-EVENT", "RUN-NOTE", "RUN-ASK", "SIDE-KEPT-RUN", "SIDE-KEPT-CHANGE"]),
    ("skills/grilling/LEDGER.md",
     ["LEDGER-PATH", "LEDGER-CLAIMS", "LEDGER-MARK", "LEDGER-SOURCE", "LEDGER-READ-AT",
      "LEDGER-COMMIT", "LEDGER-EVIDENCE", "LEDGER-DIFF", "LEDGER-UNTRACKED",
      "LEDGER-EVERY-CHECK"]),
    ("examples/questions.yaml", ["the key `claims:`", "the key `read_at:`", "the key `evidence:`"]),
    ("skills/research/SKILL.md",
     ["SIDE-RESEARCH", "SIDE-SCRATCH", "RUN-LAYOUT-EVIDENCE", "IN-A-RUN"]),
    ("skills/prototype/UI.md", ["SIDE-UI-WORKTREE"]),
    # The setup command, for its eight scenarios.
    ("skills/setup/SKILL.md",
     ["INPUT", "SETUP-GO-TO", "SETUP-FIND", "SETUP-CONVERT", "the file `CONVERT.md`",
      "SETUP-CONVERTED", "SETUP-KEEP", "SETUP-NO-VALUE", "SETUP-STEPS", "the line `openspec init`",
      "the tool `antigravity-cli`", "BUILD-LINE", "the line `@AGENTS.md`",
      "the file `.claude/settings.json`", "the harness `agy`", "SETUP-MACHINE",
      "the global profile line", "SETUP-YES", "SETUP-NO", "SETUP-ONE-QUESTION",
      "the skill `idea-to-code:grilling`", "SETUP-RECOMMENDED", "SETUP-WRITE-ASKED",
      "TEXT-RULES", "the point `Attribution:`", "SETUP-CHECK-EACH", "CHECK-CALL", "SETUP-SHOW",
      "SETUP-AGAIN", "SETUP-ONLY-NAMED", "SETUP-FILES", "NO-COMMIT", "SETUP-NO-RUN",
      "the command `/idea-to-code:idea`", "SETUP-NOTICE", "SETUP-KEEP-CONVERTED"]),
]

# Check 1, strings that a file never holds, in any letter case. The setup command makes no
# commit (scenario The end of setup), makes no run (Setup is no step of a run: `RUN` is the
# pointer of a step command at its run folder), and reads no placeholder that only Claude
# Code fills in (scenario Text after the command).
ABSENT = [
    ("skills/setup/SKILL.md", ["git commit", "$ARGUMENTS", "RUN"]),
]

# Check 1, one home. Each row: a file, and the strings that only that file holds among the
# files under `skills/`, in any letter case. An entry that is a key of P stands for that
# phrase. The list of the old places stands in `CONVERT.md` of the setup skill alone: a
# skill that restates one of its three items beside its pointer fails.
ONE_HOME = [
    ("skills/setup/CONVERT.md", ["OLD-SECTIONS", "the `Rules file:` line", "OLD-LINES"]),
]

# Check 1, the order. A skill names the switch of a part (or Plannotator) before the
# other keys or the behaviour of that part: in each file, the first hit of the phrase stands
# before the first hit of each later string. An entry that is a key of P stands for that
# phrase. Every other entry is the string itself. Check 1 and check 10 report a phrase that
# is absent, so this list reports only a string that stands before it.
SWITCH_FIRST = [
    ("skills/idea/SKILL.md", "SWITCH-STORE", ["the key `repo.rules.own.tracking`"]),
    ("skills/idea/SKILL.md", "SWITCH-TRACKER", ["the key `repo.rules.own.tracking`"]),
    ("skills/commit/SKILL.md", "SWITCH-RELEASES", ["`Release tool:`", "`Releases:`"]),
    ("skills/domain-modeling/SKILL.md", "SWITCH-CAPTURES", ["the key `repo.rules.decision_records`"]),
]

# Check 1, the order of the start of a step command, by the same rule as SWITCH_FIRST: the
# old places, then the file, then the check script, and all three before the run folder,
# the first other write of the step. Check 10 reports a phrase that is absent.
START_FIRST = [row for command in COMMANDS for row in (
    ("skills/%s/SKILL.md" % command, "START-OLD", ["START-FILE", "CHECK-CALL", "RUN"]),
    ("skills/%s/SKILL.md" % command, "START-FILE", ["CHECK-CALL", "RUN"]),
    ("skills/%s/SKILL.md" % command, "CHECK-CALL", ["RUN"]))]

# Check 1, the order of the parts of the setup command, by the same rule as SWITCH_FIRST:
# each part stands before the next one. Its input, what it finds, the conversion first, the
# missing steps for each harness, the question before a step that changes the machine, each
# choice as one question in the form of the grill, the write of each asked key, the check
# script after each write, the second run, the list of the changed files.
SETUP_PARTS = ["INPUT", "SETUP-FIND", "SETUP-CONVERT", "SETUP-STEPS", "SETUP-MACHINE",
               "SETUP-ONE-QUESTION", "SETUP-WRITE-ASKED", "SETUP-CHECK-EACH", "SETUP-AGAIN",
               "SETUP-FILES"]
SETUP_ORDER = [("skills/%s/SKILL.md" % SETUP, first, [later])
               for first, later in zip(SETUP_PARTS, SETUP_PARTS[1:])]

# Check 1, the order of the home of the old places, by the same rule as SWITCH_FIRST: the
# heading What an old place is stands before each item of its list, so the pointer of a
# skill at that section finds the list there.
HOME_ORDER = [(home, "OLD-HOME", names) for home, names in ONE_HOME]

NO_LOOKUP = [
    "the repo guide", "AGENTS.md", "CLAUDE.md", "Rules file:", "openspec/config.yaml",
    "context:", "GLOSSARY.md", "## Project rules", "## Commit rules", "## Release rules",
    "## Text rules", "## Pull request rules", "## Merge rule", "## Decision records",
    "## Written standards",
]

RETIRED = ["scripts/kit", "in the same `context:`", "`profile`", '"profile"',
           "text before the first `<`", "the `Tests commit:` form",
           "a temporary file outside the repo", "git commit -F", "returns a zero value",
           "or `openspec/config.yaml` turns one off", "so no test passes on a stub",
           "has the right scope", "run no test-lock check by hand",
           "When this session holds no final report of the build",
           "the user asks to build a change's slices",
           "Say that the result gate will ask about this report",
           # The ledger lives in the run folder, and propose reads it in any session.
           "openspec/explore/", "after an explore in the same session",
           "live only in this conversation", "this conversation holds no explore",
           "this conversation holds no record of decisions from an explore",
           # The session names the folder of a side step, and the folder is in the run folder.
           "the next free two-digit number in the change's `evidence/`, `01` in a scratch folder",
           "put that folder in a scratch folder outside any repo",
           "Every branch works in a scratch folder outside any repo",
           "a detached git worktree of the app inside the scratch folder",
           "left a scratch folder in this conversation",
           # The fourth check of the fast path runs a side step and does not stop.
           "When one check fails, write nothing more",
           # A capture of explore waits in the run folder, and propose writes it into the repo.
           "written for this change in explore",
           "When explore ends with no change, report the uncommitted file",
           # The skills share one wording of "inside a run" (`IN-A-RUN`). This is the other one.
           "a step command of the flow is at work",
           # The six rules sections stand in the block `repo.rules` of `i2c.yaml`. These are the old
           # lookup in the repo guide and in the file of its `Rules file:` line, and the stops
           # that belonged to it.
           "A section is a heading of that exact name in the repo guide",
           "the file that the guide names on its `Rules file:` line",
           "When the rules file that the guide names is missing",
           "one section is in both files",
           "a rules file that is missing, a section that is in both files",
           # The commands and the gates stand in the blocks `repo.commands` and
           # `repo.gates` of `i2c.yaml`. These are the old lookups in the `context:` of `openspec/config.yaml`
           # and in the repo guide. A bare label such as `Tests:` stays allowed, so that the
           # conversion can name the old line.
           "test command (the command after `Tests:` in the `context:` of "
           "`openspec/config.yaml`)",
           "check command (the command after `Checks before a commit:` in the `context:` of "
           "`openspec/config.yaml`)",
           "test-file patterns (after `Test files:` in the `context:` of `openspec/config.yaml`",
           "slice check script (the command after `Slice check:` in the `context:` of "
           "`openspec/config.yaml`)",
           "test check script (the command after `Test check:` in the `context:` of "
           "`openspec/config.yaml`)",
           "A repo with no `Checks before a commit:` line has no check command",
           "A repo with specs and no `Checks before a commit:` line has no check command",
           "When the config holds no `Checks before a commit:` line",
           "the line `Checks before a commit:` of the config",
           "unless a gate line turns one off",
           "The line stands in the repo guide (`AGENTS.md`, else `CLAUDE.md`), or in the "
           "`context:` of `openspec/config.yaml`.",
           "A gate line may be a list item",
           "write the gate line in its place",
           "the source is `guide` when the repo guide holds the line, else `config`",
           "`guide`, `config`, `owner` or `criteria`",
           '"source": "config"',
           # The review tool is `global.plannotator` of `i2c.yaml`, and the words on an
           # enhancement store and on tracker issues stand in `repo.openspec_store` and
           # `repo.tracker`. These are the old ways: the owner gate found the tool at run
           # time, and explore read the words in the repo guide.
           "With a review tool such as Plannotator",
           "Ask a track question only when the repo guide names",
           # Explore converts an old place before its run folder, so it makes one more write
           # than the five of the run.
           "Explore makes five writes",
           # A rules file that holds only its title, notes and blank lines is removed too
           # (`REMOVE-TITLE`). This is the old, narrower rule.
           "or that holds only blank lines"]

# Check 4, the second part: strings that no file of the public tree holds.
RETIRED_TREE = ["/opsx:", "verify block", "verify-block", "Verify follows `openspec/verify.md`",
                "refused on `Tags:` and on `Publishing:`", "master copy", "copy task",
                "one shared package",
                # The plugin also ships the setup command: the count and the names of the
                # commands name it (`COUNT`, `CMD-NAMES`).
                "method skills and four step commands",
                "The four step commands ship in the plugin"]

# Check 10, the names of the two old step commands, which no file under `skills/` holds.
OLD_COMMAND = re.compile(r"idea-to-code:(?:explore|propose)\b")

# Check 10, the strings. An entry that is a key of P stands for that phrase. Every
# other entry is the string itself.
# Each step command points at the run folder (`RUN`) and names its three events.
RUN_EVENTS = ["RUN", "`started`", "`ended`", "`stopped`"]
# Each step command makes the three checks of its start (START_FIRST checks their order),
# and its stops name the setup command. For the first check it points at the list of the
# old places in `CONVERT.md` of the setup skill (ONE_HOME: it holds no item of that list).
START = ["START-OLD", "OLD-POINTER", "START-FILE", "CHECK-CALL", "CHECK-FAIL", "STOP-SETUP"]
# Idea converts an old place; build and verify do not, and stop.
CONVERTS = ["CONVERT-POINTER"]
STOPS = ["NO-CONVERT"]

CHECK10 = {
    "idea": ["openspec-explore", "idea-to-code:grilling", "WRITE.md",
             "SWITCH-STORE", "SWITCH-TRACKER", "STORE-OFF", "TRACKER-OFF",
             "the key `repo.rules.own.tracking`"] + RUN_EVENTS + START + CONVERTS,
    "build": ["idea-to-code:slice-build", "/idea-to-code:verify"] + RUN_EVENTS + START + STOPS,
    "verify": RUN_EVENTS + ["openspec/verify.md", "openspec-verify-change", "idea-to-code:code-review",
               "idea-to-code:slice-build", "idea-to-code:owner-gate", "CHECK-CMD", "SLICE-SCRIPT",
               "TEST-SCRIPT", "TEST-CMD", "VERIFY-TEST-ONCE", "NO-CHECK", "LEAD-PASS", "Test lock at verify", "Verify rules: openspec/verify.md",
               "Verify rules: none, by hand"] + START + STOPS,
}

# Check 10, the strings of a file beside `SKILL.md` in the folder of a step command: the write
# stage of the Idea phase.
CHECK10_FILES = {
    ("idea", "WRITE.md"): ["openspec-propose", "SLICE-SCRIPT", "idea-to-code:owner-gate",
                           "/idea-to-code:build", "`replaces`", "CAPTURE", "SIDE-KEPT-MOVE",
                           "SWITCH-STORE", "SWITCH-SIDE-STEPS"],
}

PREFIX = "idea-to-code:"
NAMES_LONG = ["slice-build", "tdd", "diagnosing-bugs", "codebase-design", "code-review",
              "owner-gate", "grilling", "domain-modeling"]
NAMES_SPAN = ["commit", "pr", "research", "prototype"]

EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"

# Check 9, the search: the generic patterns. A maintainer's own words come from
# the private file and join this list.
LOCAL_PATH = (r"/var/home|/home/|(?-i:/Users/)|(?<![\w.])~/|file://|\b[A-Za-z]:\\")
DASH = "\u2014|&mdash;|&#8212;|&#x2014;|\u2013|&ndash;|&#8211;|&#x2013;"

PRIVATE_PATTERNS, PRIVATE_ALLOW = [], []

# Checks 9 and a: whole hits that are no leak. The address of the attribution line of the
# `## Text rules` of `AGENTS.md` is a public no-reply address, not a person's.
PUBLIC_ALLOW = {"noreply@anthropic.com"}

LEAK9 = [LOCAL_PATH, EMAIL]

# Check a. Wider than check 9: the dash also as an HTML entity.
# `/Users/` keeps its letter case: `/users/` is a route in an upstream code example.
LEAK_A = [
    ("local path", LOCAL_PATH),
    ("email address", EMAIL),
    ("dash", DASH),
]


def load_private():
    """Read the private file. Returns (patterns, allow, info line).

    `patterns` is a list of (label, regex source) for the tree checks. `allow` is a
    list of context regexes: a hit is fine when the regex matches the line with the
    hit marked as `<<hit>>`.
    """
    if not PRIVATE.is_file():
        return [], [], ("# private words: none (%s is absent), only the generic leak "
                        "checks run" % PRIVATE.name)
    patterns, allow = [], []
    for number, line in enumerate(PRIVATE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        label, _, regex = line.partition("\t")
        if not regex:
            print("FAIL  private  %s:%d is not `<label><TAB><regex>`" % (PRIVATE.name, number))
            sys.exit(1)
        try:
            re.compile(regex, re.IGNORECASE)
        except re.error as error:
            print("FAIL  private  %s:%d bad regex: %s" % (PRIVATE.name, number, error))
            sys.exit(1)
        if label == "allow":
            allow.append(regex)
        elif not label.startswith("page:"):
            patterns.append((label.removeprefix("tree:"), regex))
    return patterns, allow, "# private words: %d patterns, %d allow rules from %s" % (
        len(patterns), len(allow), PRIVATE.name)


def handles(tree):
    """The GitHub handles that the manifests name: the author and the owner."""
    found = set()
    for rel, keys in ((".claude-plugin/plugin.json", ("author", "name")),
                      (".claude-plugin/marketplace.json", ("owner", "name"))):
        doc = tree.get(rel)
        if doc is None:
            continue
        try:
            value = json.loads(doc.text)
            for key in keys:
                value = value[key]
        except (ValueError, KeyError, TypeError):
            continue
        if isinstance(value, str) and value:
            found.add(value.lower())
    return found


def allowed(line, start, end, names, allow):
    """A hit is fine when it is a whole hit of `PUBLIC_ALLOW`, when it lies inside a
    handle that the manifests name, or when a private allow rule matches the line with
    the hit marked."""
    if line[start:end].lower() in PUBLIC_ALLOW:
        return True
    low = line.lower()
    for name in names:
        at = low.find(name)
        while at >= 0:
            if at <= start and end <= at + len(name):
                return True
            at = low.find(name, at + 1)
    marked = "%s<<%s>>%s" % (line[:start], line[start:end], line[end:])
    return any(re.search(rule, marked, re.IGNORECASE) for rule in allow)


CLAUDE = ".claude-plugin/plugin.json"
ANTIGRAVITY = ".antigravity-plugin/plugin.json"
# The fields that the two plugin manifests share, value for value.
SHARED = ("name", "description", "version", "author", "homepage", "repository", "license")
# The version rule: the core of SemVer 2.0.0 (MAJOR.MINOR.PATCH) with no leading zero, no
# pre-release part, no build part and no `v` prefix.
SEMVER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")

PLACEHOLDER = re.compile(
    r"\b(todo|tbd|fixme|xxx+|changeme|placeholder|lorem|example\.(com|org|net)|"
    r"your[-_ ]?(name|org|repo|email|handle|plugin)|owner[-_ ]?name|user[-_ ]?name)\b"
    r"|<[^>]*>|\{\{|\$\{|\[[A-Z_ ]{3,}\]",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Reading
# ---------------------------------------------------------------------------


def squeeze(numbered):
    """Count each run of white space as one space.

    `numbered` yields (line number, text of the line). Returns the text and,
    for each of its characters, the line that the character comes from.
    """
    out, where = [], []
    for number, line in numbered:
        for char in line:
            if char.isspace():
                if out and out[-1] != " ":
                    out.append(" ")
                    where.append(number)
            else:
                out.append(char)
                where.append(number)
        if out and out[-1] != " ":
            out.append(" ")
            where.append(number)
    while out and out[-1] == " ":
        out.pop()
        where.pop()
    return "".join(out), where


class Para:
    def __init__(self, numbered):
        self.first = numbered[0][0]
        self.last = numbered[-1][0]
        self.text, self.where = squeeze(numbered)

    def line_at(self, pos):
        if not self.where:
            return self.first
        return self.where[min(max(pos, 0), len(self.where) - 1)]

    def sentence_at(self, pos):
        """The sentence that holds `pos`. A sentence ends at . ? or ! before a space."""
        start = 0
        for match in re.finditer(r"[.?!] ", self.text):
            if match.end() <= pos:
                start = match.end()
            else:
                return self.text[start:match.start() + 1]
        return self.text[start:]


class Doc:
    def __init__(self, rel, path):
        self.rel = rel
        self.path = path
        self.raw = path.read_bytes()
        self.text = self.raw.decode("utf-8", "replace")
        self.lines = [line.rstrip("\r") for line in self.text.split("\n")]
        if self.lines and self.lines[-1] == "":
            self.lines.pop()
        self._norm = None
        self._paras = None

    @property
    def shown(self):
        """The path of the file in the tree that is read, also with `--tree DIR`."""
        return self.rel

    @property
    def norm(self):
        if self._norm is None:
            self._norm = squeeze(enumerate(self.lines, 1))
        return self._norm[0]

    def line_at(self, pos):
        where = self._norm[1] if self._norm else squeeze(enumerate(self.lines, 1))[1]
        if not where:
            return 1
        return where[min(max(pos, 0), len(where) - 1)]

    @property
    def paras(self):
        if self._paras is None:
            self._paras, current = [], []
            for number, line in enumerate(self.lines, 1):
                if line.strip() == "":
                    if current:
                        self._paras.append(Para(current))
                        current = []
                else:
                    current.append((number, line))
            if current:
                self._paras.append(Para(current))
        return self._paras

    def frontmatter_end(self):
        """The index (0-based) of the line after the frontmatter, or 0."""
        if self.lines and self.lines[0].strip() == "---":
            for index in range(1, len(self.lines)):
                if self.lines[index].strip() == "---":
                    return index + 1
        return 0

    def fenced(self):
        """The numbers of the lines inside a fenced code block, fence lines included."""
        inside, marker, result = False, "", set()
        for number, line in enumerate(self.lines, 1):
            stripped = line.lstrip()
            match = re.match(r"(`{3,}|~{3,})", stripped)
            if not inside and match:
                inside, marker = True, match.group(1)[0] * 3
                result.add(number)
            elif inside:
                result.add(number)
                if stripped.startswith(marker) and stripped.strip(marker[0] + " \t") == "":
                    inside = False
        return result


def git_files(root):
    """The files that git would commit in `root`: tracked, or untracked and not ignored.

    Returns (paths relative to `root`, a problem or None)."""
    try:
        done = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return [], "`git ls-files` did not run: %s" % error
    if done.returncode != 0:
        return [], "`git ls-files` exits %d: %s" % (done.returncode, done.stderr.strip()[:200])
    return [Path(rel) for rel in done.stdout.split("\0") if rel], None


def build_tree(tree_dir):
    """Return ({path in the tree: Doc}, [problems]).

    With no folder: the files of the git list at the repo root. With a folder: every file of it."""
    problems = []
    if tree_dir is None:
        base = ROOT
        rels, problem = git_files(base)
        if problem:
            problems.append(problem)
    else:
        base = tree_dir
        rels = [path.relative_to(base) for path in sorted(base.rglob("*"))]
    files = {}
    for rel in sorted(rels):
        if rel.parts[0] in (".git", "maintainer") or "__pycache__" in rel.parts:
            continue
        if rel.parts[:2] == (".agents", "skills"):
            continue
        path = base / rel
        if path.is_file():
            files[rel.as_posix()] = path
    return {rel: Doc(rel, path) for rel, path in files.items()}, problems


def variants(phrase):
    """A phrase matches exactly. Only its first letter may be a capital."""
    capital = phrase[:1].upper() + phrase[1:]
    return [phrase] if capital == phrase else [phrase, capital]


def find_all(hay, phrase):
    hits = []
    for form in variants(phrase):
        start = hay.find(form)
        while start >= 0:
            hits.append(start)
            start = hay.find(form, start + 1)
    return sorted(set(hits))


def find_all_any_case(hay, phrase):
    hay, phrase = hay.lower(), phrase.lower()
    hits, start = [], hay.find(phrase)
    while start >= 0:
        hits.append(start)
        start = hay.find(phrase, start + 1)
    return hits


def nearest(doc, phrase):
    """Where an absent phrase nearly stands: (line, note)."""
    best, low, high = 0, 1, len(phrase)
    while low <= high:
        middle = (low + high) // 2
        if find_all(doc.norm, phrase[:middle]):
            best, low = middle, middle + 1
        else:
            high = middle - 1
    if best < 12:
        return 1, "no part of it stands in the file"
    pos = find_all(doc.norm, phrase[:best])[0]
    got = doc.norm[pos + best:pos + best + 40]
    want = phrase[best:best + 40]
    return doc.line_at(pos), 'nearest text: after "...%s" the file has "%s", the phrase has "%s"' % (
        phrase[max(0, best - 30):best], got, want)


def group_of(rel):
    parts = rel.split("/")
    if parts[0] == "skills" and len(parts) > 2:
        return parts[1]
    if parts[0] == "examples":
        return "examples"
    if rel == "workflow.html" or parts[0] == "diagrams":
        return "doc"
    if parts[:2] == ["docs", "reference"]:
        return "doc"
    if parts[0] == "profiles":
        return "template"
    return "root-files"


class Run:
    def __init__(self, tree, problems):
        self.tree = tree
        self.problems = problems
        self.fails = []
        self.skip = None

    def fail(self, rel, line, text):
        """Record one failure. `rel` is a path of the public tree, or a Doc, or None."""
        if isinstance(rel, Doc):
            doc = rel
            self.fails.append((group_of(doc.rel), "%s:%d" % (doc.shown, line), text))
        elif rel in self.tree:
            doc = self.tree[rel]
            self.fails.append((group_of(rel), "%s:%d" % (doc.shown, line), text))
        else:
            self.fails.append((group_of(rel) if rel else "root-files", "%s:%d" % (rel, line), text))

    def need(self, rel):
        """The Doc of a file that must exist, or None with a failure."""
        doc = self.tree.get(rel)
        if doc is None:
            self.fails.append((group_of(rel), "%s:0" % rel, "the file is not in the public tree"))
        return doc

    def under(self, prefix, suffix=""):
        return [doc for rel, doc in sorted(self.tree.items())
                if rel.startswith(prefix) and rel.endswith(suffix)]


# ---------------------------------------------------------------------------
# The ten checks
# ---------------------------------------------------------------------------


def check_1(run):
    """The fixed phrases."""
    for rel, names in CHECK1:
        doc = run.need(rel)
        if doc is None:
            continue
        for name in names:
            if not find_all(doc.norm, P[name]):
                line, note = nearest(doc, P[name])
                run.fail(doc, line, "%s is absent; %s" % (name, note))
    for rel, first, later in SWITCH_FIRST + START_FIRST + SETUP_ORDER + HOME_ORDER:
        # A CHECK1 row or check 10 reports a file that is absent.
        doc = run.tree.get(rel)
        if doc is None:
            continue
        hits = find_all(doc.norm, P[first])
        if not hits:
            continue
        for name in later:
            string = P.get(name, name)
            before = [pos for pos in find_all(doc.norm, string) if pos < hits[0]]
            if before:
                run.fail(doc, doc.line_at(before[0]), "%s stands here, before %s"
                         % (name, first))
    for rel, strings in ABSENT:
        doc = run.tree.get(rel)
        if doc is None:
            continue
        for name in strings:
            for pos in find_all_any_case(doc.norm, P.get(name, name)):
                run.fail(doc, doc.line_at(pos), "%s stands here, and this file never holds it"
                         % name)
    for home, names in ONE_HOME:
        for doc in run.under("skills/"):
            if doc.rel == home:
                continue
            for name in names:
                for pos in find_all_any_case(doc.norm, P.get(name, name)):
                    run.fail(doc, doc.line_at(pos), "%s stands here, and only %s holds it"
                             % (name, home))
    # The frontmatter of the setup command names its folder. The CHECK1 row above reports
    # a file that is absent.
    doc = run.tree.get("skills/%s/SKILL.md" % SETUP)
    if doc is not None:
        front = doc.lines[1:max(doc.frontmatter_end() - 1, 1)]
        if "name: %s" % SETUP not in [line.rstrip() for line in front]:
            run.fail(doc, 1, "the frontmatter holds no line `name: %s`" % SETUP)
    doc = run.tree.get("skills/prototype/SKILL.md")
    if doc is None:
        return
    for string in NO_LOOKUP:
        hits = find_all_any_case(doc.norm, string)
        if string in ("the repo guide", "AGENTS.md", "CLAUDE.md"):
            if len(hits) != 1:
                lines = ", ".join(str(doc.line_at(pos)) for pos in hits) or "none"
                run.fail(doc, doc.line_at(hits[-1]) if hits else 1,
                         '"%s" stands %d times, not once (lines: %s)' % (string, len(hits), lines))
        else:
            for pos in hits:
                run.fail(doc, doc.line_at(pos), 'the lookup string "%s" stands here' % string)


def check_2(run):
    """The project rules part."""
    for skill, names in BLOCK_ROWS.items():
        doc = run.need("skills/%s/SKILL.md" % skill)
        if doc is None:
            continue
        start = doc.frontmatter_end()
        heading = next((index for index in range(start, len(doc.lines))
                        if doc.lines[index].startswith("## ")), None)
        if heading is None:
            run.fail(doc, 1, "no line starts with `## ` after the frontmatter")
            continue
        if doc.lines[heading] != "## Project rules":
            run.fail(doc, heading + 1, "the first `## ` line is %r, not `## Project rules`"
                     % doc.lines[heading])
            continue
        end = next((index for index in range(heading + 1, len(doc.lines))
                    if doc.lines[index].startswith("## ")), len(doc.lines))
        numbered = [(index + 1, doc.lines[index]) for index in range(heading + 1, end)]
        part = Para([(heading + 1, "")] + numbered)
        if not part.text:
            run.fail(doc, heading + 1, "no text stands under `## Project rules`")
            continue
        for name in names:
            if not find_all(part.text, P[name]):
                run.fail(doc, heading + 1,
                         "%s is absent from the part under `## Project rules`" % name)


def check_3(run):
    """The repo guide is defined."""
    for doc in run.under("skills/", ".md"):
        for para in doc.paras:
            hits = find_all_any_case(para.text, "the repo guide")
            if not hits:
                continue
            if "`AGENTS.md`, else `CLAUDE.md`" not in para.text:
                run.fail(doc, para.line_at(hits[0]),
                         "the paragraph of the first `the repo guide` holds no "
                         "`` `AGENTS.md`, else `CLAUDE.md` ``")
            break


def check_4(run):
    """Retired strings."""
    for doc in run.under("skills/"):
        for string in RETIRED:
            for pos in find_all_exact(doc.norm, string):
                run.fail(doc, doc.line_at(pos), "the retired string %s stands here" % string)
    for doc in run.under(""):
        for string in RETIRED_TREE:
            for pos in find_all(doc.norm, string):
                run.fail(doc, doc.line_at(pos), "the retired string %s stands here" % string)


def find_all_exact(hay, string):
    hits, start = [], hay.find(string)
    while start >= 0:
        hits.append(start)
        start = hay.find(string, start + 1)
    return hits


def check_5(run):
    """`adr/` stands only in a fenced file tree of the domain skill."""
    domain = "skills/domain-modeling/SKILL.md"
    for doc in run.under("skills/", ".md"):
        if doc.rel.count("/") < 2 or doc.rel == "skills/pr/CREDITS.md":
            continue
        fenced = doc.fenced() if doc.rel == domain else set()
        for para in doc.paras:
            for pos in find_all_exact(para.text, "adr/"):
                line = para.line_at(pos)
                if doc.rel == domain and line in fenced:
                    continue
                run.fail(doc, line,
                         "`adr/` stands here, and it is not in a fenced file tree of the domain skill")


def check_6(run):
    """No lookup."""
    docs = [run.need(rel) for rel in ("skills/slice-build/BRIEFS.md", "skills/prototype/LOGIC.md",
                                      "skills/prototype/UI.md")]
    docs += run.under("skills/grilling/") + run.under("skills/research/")
    for doc in docs:
        if doc is None:
            continue
        for string in NO_LOOKUP:
            for pos in find_all_any_case(doc.norm, string):
                run.fail(doc, doc.line_at(pos), 'the lookup string "%s" stands here' % string)


def check_7(run):
    """Names, branches, dashes."""
    long_names = re.compile(r"(?<![\w\-/])(%s)(?![\w\-/])" % "|".join(map(re.escape, NAMES_LONG)))
    span_names = re.compile(r"(?<!`)(`+)(/?)(%s)\1(?!`)" % "|".join(NAMES_SPAN))
    name_line = re.compile(r"name:\s*(%s)\s*$" % "|".join(map(re.escape, SKILLS)))
    docs = run.under("skills/")
    examples = [run.need(rel) for rel in ("examples/openspec-config.yaml", "examples/verify.md")]
    for doc in docs + [doc for doc in examples if doc]:
        front = doc.frontmatter_end()
        for index, line in enumerate(doc.lines):
            if index < front and name_line.match(line):
                continue
            for match in long_names.finditer(line):
                if not line[:match.start()].endswith(PREFIX):
                    run.fail(doc, index + 1,
                             "the skill name `%s` stands without `%s`" % (match.group(1), PREFIX))
            for match in span_names.finditer(line):
                if (doc.rel == "skills/prototype/UI.md" and match.group(2) == ""
                        and match.group(3) == "prototype"):
                    continue
                run.fail(doc, index + 1, "the code span %s is a bare skill name" % match.group(0))
    url = re.compile(r"https?://[^\s)\]\"'>]*")
    # `main checkout` names the primary checkout of a repo, not a branch.
    branch = re.compile(r"\b(?:[Mm]ain(?! checkout)|[Mm]aster)\b")
    for doc in docs:
        # The one place that may name `main` and `master`: the section of CHECKS.md that
        # finds the default branch.
        skip_from = skip_to = -1
        if doc.rel == "skills/slice-build/CHECKS.md":
            skip_from = next((i for i, l in enumerate(doc.lines) if l == "## Default branch"), -1)
            skip_to = next((i for i, l in enumerate(doc.lines)
                            if i > skip_from >= 0 and l.startswith("## ")), len(doc.lines))
        for index, line in enumerate(doc.lines):
            if skip_from <= index < skip_to:
                continue
            for match in branch.finditer(url.sub("", line)):
                run.fail(doc, index + 1, "the branch name `%s` stands here" % match.group(0))
    for doc in run.under(""):
        for index, line in enumerate(doc.lines):
            if "\u2014" in line:
                run.fail(doc, index + 1, "U+2014 (em-dash) stands here")


def exact_line(doc, text):
    return next((index + 1 for index, line in enumerate(doc.lines) if line == text), None)


def md_links(doc):
    """The link targets of a Markdown file: (line, target). Code is left out.

    A link text may wrap over lines, so the search reads the whole file.
    """
    fenced = doc.fenced()
    masked = []
    for number, line in enumerate(doc.lines, 1):
        if number in fenced:
            masked.append("")
        else:
            masked.append(re.sub(r"`+[^`]*`+", lambda m: " " * len(m.group(0)), line))
    text = "\n".join(masked)
    patterns = (
        re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"),
        re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?", re.MULTILINE),
        re.compile(r"\b(?:src|href)=\"([^\"]+)\""),
    )
    found = []
    for pattern in patterns:
        for match in pattern.finditer(text):
            found.append((text.count("\n", 0, match.start(1)) + 1, match.group(1)))
    return sorted(found)


def resolve(doc, target):
    """The path in the public tree that a relative link target names, and its anchor."""
    path, _, anchor = target.partition("#")
    path = unquote(path)
    if path == "":
        return doc.rel, anchor
    return posixpath.normpath(posixpath.join(posixpath.dirname(doc.rel), path)), anchor


# The three files that a document of docs/reference/ links to (check 8).
LINK_TARGETS = ("examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md")


def main_branch(run):
    """The address of this repo's main branch: the `repository` field of
    `.claude-plugin/plugin.json` and `/blob/main/`, or None when the field is absent.
    Check b reports a manifest that is absent or is not JSON."""
    doc = run.tree.get(".claude-plugin/plugin.json")
    if doc is None:
        return None
    try:
        repository = json.loads(doc.text).get("repository")
    except (ValueError, AttributeError):
        return None
    if not isinstance(repository, str) or not repository.strip():
        return None
    return repository.strip().rstrip("/") + "/blob/main/"


def link_path(doc, target, base):
    """The path in the public tree and the anchor that a link names, or None.

    A relative link names a path from the folder of `doc`. A link that starts with
    `base` (this repo's main branch) names the path after `base`, from the root of
    the tree. Every other link with a scheme names no path of the tree.
    """
    if base and target.startswith(base):
        path, _, anchor = target[len(base):].partition("#")
        return posixpath.normpath(unquote(path)) if path else "", anchor
    if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("//"):
        return None
    return resolve(doc, target)


def check_8(run):
    """What another file names exists."""
    doc = run.need("skills/slice-build/SKILL.md")
    if doc:
        for heading in ("## Before the first slice", "## After the last slice",
                        "## After verify"):
            if exact_line(doc, heading) is None:
                run.fail(doc, 1, "no line is exactly `%s`" % heading)
    run.need("skills/codebase-design/DEEPENING.md")
    doc = run.need("skills/slice-build/CHECKS.md")
    if doc and exact_line(doc, "## Test lock at verify") is None:
        run.fail(doc, 1, "no line is exactly `## Test lock at verify`")
    doc = run.need("skills/slice-build/BRIEFS.md")
    if doc:
        for string in ("Bugs fixed", "Bugs left"):
            if string not in doc.norm:
                run.fail(doc, 1, "`%s` is absent" % string)
    doc = run.need("skills/pr/SKILL.md")
    if doc:
        for heading in ("## Squash footer", "## The body", "## Merge"):
            if exact_line(doc, heading) is None:
                run.fail(doc, 1, "no line is exactly `%s`" % heading)
        if "gh pr merge <n> --squash --body-file <file>" not in doc.norm:
            run.fail(doc, 1, "`gh pr merge <n> --squash --body-file <file>` is absent")
    for rel in LINK_TARGETS:
        run.need(rel)
    base = main_branch(run)
    linked = set()
    for doc in run.under(REFERENCE, ".md"):
        for _, target in md_links(doc):
            found = link_path(doc, target, base)
            if found is not None:
                linked.add(found[0])
    for rel in LINK_TARGETS:
        if rel not in linked:
            run.fail(REFERENCE, 0, "no link of a document of `%s` points at `%s`"
                     % (REFERENCE, rel))
    doc = run.need("examples/openspec-config.yaml")
    if doc:
        # The command lines and the gate lines left this file for `i2c.yaml`:
        # maintainer/test_openspec_config_example.py checks that none stands here.
        for string in ["idea-to-code:slice-build", "idea-to-code:owner-gate"]:
            if string not in doc.norm:
                run.fail(doc, 1, "`%s` is absent" % string)
    doc = run.tree.get("examples/verify.md")
    if doc:
        for string in ("idea-to-code:code-review", "/idea-to-code:verify"):
            if string not in doc.norm:
                run.fail(doc, 1, "`%s` is absent" % string)
    for rel, names in (
            ("examples/project-rules.md", ["NONE", "NONE-BAN"]),
            (REFERENCE + "optional-parts.md", ["ROUTING"]),
            (REFERENCE + "setup.md", ["NAMES", "CMD-NAMES", "VERIFY-LINE", "COUNT", "BUILD-LINE",
                                      "the file `i2c.yaml`"]),
            ("README.md", ["NAMES", "CMD-NAMES", "VERIFY-LINE", "COUNT", "CLAUDE-MD", "BUILD-LINE",
                           "the file `i2c.yaml`"]),
            ("skills/CREDITS.md", ["COUNT", "the setup command"]),
            ("profiles/TEMPLATE.md", ["the file `i2c.yaml`"])):
        # The lines above report the first two files when they are absent; check f
        # reports an absent reference document.
        doc = run.need(rel) if rel in ("README.md", "skills/CREDITS.md") else run.tree.get(rel)
        if doc is None:
            continue
        for name in names:
            if not find_all(doc.norm, P[name]):
                line, note = nearest(doc, P[name])
                run.fail(doc, line, "%s is absent; %s" % (name, note))
    # Check b reports a manifest that is absent or is not JSON.
    for rel in (CLAUDE, ANTIGRAVITY):
        doc = run.tree.get(rel)
        if not doc:
            continue
        try:
            description = json.loads(doc.text).get("description")
        except (ValueError, AttributeError):
            description = None
        if isinstance(description, str) and not find_all(description, P["COUNT"]):
            line = next((index + 1 for index, text in enumerate(doc.lines)
                         if '"description"' in text), 1)
            run.fail(doc, line, "COUNT is absent from the `description`")
    # The section on many repos of the flow document (`optional-parts.md` of the reference
    # documents) names the workspace block, with the rule that the file of each repo stays
    # complete (scenarios The workspace wins, A lone clone). Check f reports an absent document.
    doc = run.tree.get(REFERENCE + "optional-parts.md")
    if doc:
        heading = exact_line(doc, "## Many repos in one workspace")
        if heading is None:
            run.fail(doc, 1, "no line is exactly `## Many repos in one workspace`")
        else:
            start = heading - 1
            end = next((index for index in range(start + 1, len(doc.lines))
                        if doc.lines[index].startswith(("# ", "## "))), len(doc.lines))
            numbered = [(index + 1, doc.lines[index]) for index in range(start + 1, end)]
            part = Para([(start + 1, "")] + numbered)
            for name in ("WS-BLOCK", "WS-COMPLETE"):
                if not find_all(part.text, P[name]):
                    run.fail(doc, start + 1, "%s is absent from the section on many repos"
                             % name)


def check_9(run):
    """No leak."""
    patterns = [re.compile(source, re.IGNORECASE)
                for source in LEAK9 + [regex for _, regex in PRIVATE_PATTERNS]]
    names = handles(run.tree)
    for doc in run.under(""):
        for index, line in enumerate(doc.lines):
            hits = []
            for pattern in patterns:
                for match in pattern.finditer(line):
                    if allowed(line, match.start(), match.end(), names, PRIVATE_ALLOW):
                        continue
                    hits.append(match.group(0))
            if hits:
                run.fail(doc, index + 1, "the leak pattern finds: %s" % ", ".join(sorted(set(hits))))
    names = set(run.tree)
    for rel in sorted(names):
        parts = rel.split("/")
        if parts[-1] == "PLUGIN.md":
            run.fail(rel, 0, "the public tree holds a `PLUGIN.md`")
        if parts[0] == "profiles" and rel != "profiles/TEMPLATE.md":
            run.fail(rel, 0, "`profiles/` holds a file other than `TEMPLATE.md`")
        if "commands" in parts[1:-1]:
            run.fail(rel, 0, "the public tree holds a `commands/` folder")
    for folder in ("commands",):
        if any(rel.startswith(folder + "/") for rel in names):
            run.fail(folder + "/", 0, "the public tree holds a `%s/` folder" % folder)
    found = sorted({rel.split("/")[1] for rel in names
                    if rel.startswith("skills/") and rel.count("/") >= 2})
    wanted = sorted(SKILLS + COMMANDS + [SETUP])
    if found != wanted:
        extra = sorted(set(found) - set(wanted))
        missing = sorted(set(wanted) - set(found))
        run.fail("skills/", 0, "`skills/` does not hold exactly the twenty-one folders (extra: %s; "
                 "missing: %s)" % (", ".join(extra) or "none", ", ".join(missing) or "none"))
    for problem in run.problems:
        run.fail(None, 0, problem)


def check_10(run):
    """The step commands."""
    for command in COMMANDS:
        folder = "skills/%s/" % command
        rel = folder + "SKILL.md"
        for other in sorted(run.tree):
            if other.startswith(folder) and other[len(folder):] not in STEP_FILES.get(
                    command, ["SKILL.md"]):
                run.fail(other, 0,
                         "the folder of a step command holds a file other than `SKILL.md`")
        for name in sorted({other[len(folder):].split("/")[0] for other in run.tree
                            if other.startswith(folder) and "/" in other[len(folder):]}):
            run.fail(folder + name + "/", 0, "the folder of a step command holds a folder")
        doc = run.need(rel)
        if doc is None:
            continue
        # The frontmatter.
        end = doc.frontmatter_end()
        if end == 0:
            run.fail(doc, 1, "the file does not start with a frontmatter")
        front = [(index + 1, doc.lines[index]) for index in range(1, max(end - 1, 1))]
        if end:
            for field in ("description:", "argument-hint:"):
                if not any(line.startswith(field) for _, line in front):
                    run.fail(doc, 1, "the frontmatter holds no `%s` line" % field)
            names = [(number, line) for number, line in front if line.startswith("name:")]
            if not names:
                run.fail(doc, 1, "the frontmatter holds no `name: %s` line" % command)
            for number, line in names:
                if line.rstrip() != "name: %s" % command:
                    run.fail(doc, number, "the `name:` line is %r, not `name: %s`"
                             % (line.rstrip(), command))
        # The lock.
        lock = [(number, line) for number, line in front
                if line.startswith("disable-model-invocation")]
        if command in LOCKED:
            if end and not any(line.rstrip() == "disable-model-invocation: true"
                               for _, line in lock):
                run.fail(doc, 1, "the frontmatter does not hold the line "
                         "`disable-model-invocation: true`, and the LOCKED list locks this command")
        else:
            for number, _ in lock:
                run.fail(doc, number, "a line starts with `disable-model-invocation`, and the "
                         "LOCKED list does not lock this command")
        # The body.
        body = squeeze((index + 1, doc.lines[index]) for index in range(end, len(doc.lines)))[0]
        for pos in find_all_exact(doc.norm, "$ARGUMENTS"):
            run.fail(doc, doc.line_at(pos), "`$ARGUMENTS` stands here: no harness but Claude "
                     "Code fills it in")
        if not find_all(body, P["INPUT"]):
            line, note = nearest(doc, P["INPUT"])
            run.fail(doc, line, "INPUT is absent from the body; %s" % note)
        if not find_all(body, P["GUIDE"]):
            line, note = nearest(doc, P["GUIDE"])
            run.fail(doc, line, "GUIDE is absent from the body; %s" % note)
        for pos in find_all_exact(doc.norm, "## Project rules"):
            run.fail(doc, doc.line_at(pos), "`## Project rules` stands here")
        # The strings.
        for name in CHECK10[command]:
            if name in P:
                if not find_all(doc.norm, P[name]):
                    line, note = nearest(doc, P[name])
                    run.fail(doc, line, "%s is absent; %s" % (name, note))
            elif name not in doc.norm:
                run.fail(doc, 1, "`%s` is absent" % name)
        for (owner, beside), names in CHECK10_FILES.items():
            if owner != command:
                continue
            doc = run.need(folder + beside)
            if doc is None:
                continue
            for name in names:
                if name in P:
                    if not find_all(doc.norm, P[name]):
                        line, note = nearest(doc, P[name])
                        run.fail(doc, line, "%s is absent; %s" % (name, note))
                elif name not in doc.norm:
                    run.fail(doc, 1, "`%s` is absent" % name)
    # No file under `skills/` names a command that the plugin no longer ships.
    for doc in run.under("skills/"):
        for match in OLD_COMMAND.finditer(doc.norm):
            run.fail(doc, doc.line_at(match.start()),
                     "`%s` stands here: the plugin ships no such command" % match.group(0))


# ---------------------------------------------------------------------------
# The seven more checks
# ---------------------------------------------------------------------------


def check_a(run):
    """The wide leak grep, with its allow list."""
    patterns = [(label, re.compile(source, re.IGNORECASE))
                for label, source in LEAK_A + PRIVATE_PATTERNS]
    names = handles(run.tree)
    for doc in run.under(""):
        for index, line in enumerate(doc.lines):
            hits = []
            for label, pattern in patterns:
                for match in pattern.finditer(line):
                    if allowed(line, match.start(), match.end(), names, PRIVATE_ALLOW):
                        continue
                    hits.append("%s `%s`" % (label, match.group(0)))
            if hits:
                run.fail(doc, index + 1, "leak: %s" % ", ".join(sorted(set(hits))))


def check_b(run):
    """The JSON manifests."""
    wanted = {
        ".claude-plugin/plugin.json": [
            (("name",), "idea-to-code"), (("license",), "MIT"),
            (("author", "name"), None), (("description",), None),
        ],
        ".claude-plugin/marketplace.json": [
            (("name",), "idea-to-code"), (("owner", "name"), None),
            (("plugins", 0, "name"), "idea-to-code"), (("plugins", 0, "source"), None),
        ],
        ANTIGRAVITY: [],
    }

    def line_of(doc, needle):
        return next((index + 1 for index, line in enumerate(doc.lines) if needle in line), 1)

    def strings(value, key="(root)"):
        if isinstance(value, dict):
            for name, item in value.items():
                yield "key", name
                yield from strings(item, name)
        elif isinstance(value, list):
            for item in value:
                yield from strings(item, key)
        elif isinstance(value, str):
            yield key, value

    for rel, fields in wanted.items():
        doc = run.need(rel)
        if doc is None:
            continue
        try:
            data = json.loads(doc.text)
        except ValueError as error:
            run.fail(doc, getattr(error, "lineno", 1), "the file is not JSON: %s" % error)
            continue
        for key, string in strings(data):
            if string.strip() == "":
                run.fail(doc, line_of(doc, '"%s"' % key), "the value of `%s` is empty" % key)
            elif PLACEHOLDER.search(string):
                run.fail(doc, line_of(doc, string[:20]),
                         "a placeholder stands in `%s`: %s" % (key, string[:60]))
        for path, want in fields:
            value = data
            try:
                for step in path:
                    value = value[step]
            except (KeyError, IndexError, TypeError):
                run.fail(doc, 1, "the field `%s` is absent" % ".".join(map(str, path)))
                continue
            if want is not None and value != want:
                run.fail(doc, line_of(doc, '"%s"' % path[-1]),
                         "the field `%s` is %r, not %r" % (".".join(map(str, path)), value, want))
        # A plugin.json holds a `version`: `agy plugin validate --strict` asks for one,
        # and Claude Code updates when it changes. A release changes it in both
        # manifests. The marketplace entry holds none, so plugin.json alone sets it.
        # The value follows the version rule (SEMVER).
        if rel.endswith("plugin.json"):
            version = data.get("version") if isinstance(data, dict) else None
            if not isinstance(version, str) or not SEMVER.match(version):
                run.fail(doc, line_of(doc, '"version"'), "the field `version` is %r, not "
                         "MAJOR.MINOR.PATCH with no leading zero, such as `0.1.0`" % (version,))
        else:
            entries = [data] + (data.get("plugins") or [] if isinstance(data, dict) else [])
            if any(isinstance(entry, dict) and "version" in entry for entry in entries):
                run.fail(doc, line_of(doc, '"version"'), "a `version` field is set: the "
                         "version stands in the plugin.json files only")
    # The Antigravity manifest equals the Claude Code manifest in each shared field.
    docs = [run.tree.get(rel) for rel in (CLAUDE, ANTIGRAVITY)]
    if all(docs):
        try:
            claude, antigravity = (json.loads(doc.text) for doc in docs)
        except ValueError:
            claude = antigravity = None
        if isinstance(claude, dict) and isinstance(antigravity, dict):
            for field in SHARED:
                if claude.get(field) != antigravity.get(field):
                    run.fail(docs[1], line_of(docs[1], '"%s"' % field),
                             "the field `%s` differs from %s: %r, not %r"
                             % (field, CLAUDE, antigravity.get(field), claude.get(field)))
    pair = [handles({rel: run.tree[rel]}) for rel in (CLAUDE, ".claude-plugin/marketplace.json")
            if rel in run.tree]
    if len(pair) == 2 and pair[0] != pair[1]:
        run.fail(".claude-plugin/plugin.json", 1, "the author of plugin.json and the owner of "
                 "marketplace.json are not the same name")


def check_d(run):
    """Antigravity validates the plugin in strict mode."""
    agy = shutil.which("agy")
    if agy is None:
        # In CI (the environment variable `CI` is set) a missing `agy` fails, so a job
        # that lost its `agy` step cannot pass in silence. A local run skips.
        if "CI" in os.environ:
            run.fail(None, 0, "agy is not on the PATH")
        else:
            run.skip = "agy is not on the PATH"
        return
    # `agy` validates a temporary copy of the files of the tree, so it sees no ignored file.
    try:
        with tempfile.TemporaryDirectory() as copy:
            for rel, doc in run.tree.items():
                target = Path(copy) / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(doc.path, target)
            done = subprocess.run([agy, "plugin", "validate", copy, "--strict", "--json"],
                                  capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        run.fail(None, 0, "`agy plugin validate` did not run: %s" % error)
        return
    try:
        report = json.loads(done.stdout)
    except ValueError:
        run.fail(None, 0, "`agy plugin validate` printed no JSON (exit %d): %s"
                 % (done.returncode, (done.stderr or done.stdout).strip()[:200]))
        return
    findings = [item for item in report.get("findings") or []
                if item.get("severity") in ("error", "warning")]
    # The root `AGENTS.md` is the repo guide, for Claude Code and for `agy`, so `agy`
    # warns that the plugin never loads it as a rule. That one warning is accepted.
    accepted = [item for item in findings
                if item.get("severity") == "warning" and item.get("file") == "AGENTS.md"
                and (item.get("message") or "").startswith("never loaded:")]
    findings = [item for item in findings if item not in accepted]
    for item in findings:
        rel = item.get("file") or ""
        run.fail(rel if rel in run.tree else None, 0, "agy %s: %s%s" % (
            item.get("severity"), "" if rel in run.tree else rel + ": ", item.get("message")))
    if done.returncode != 0 and not findings and not accepted:
        run.fail(None, 0, "`agy plugin validate --strict` exits %d: %s"
                 % (done.returncode, done.stderr.strip()[:200]))


# Check e. Each pair names one mechanism: the Claude Code tool, then the agy tool.
# A line of `skills/` that names one names the other too.
HARNESS_TOOLS = [
    ("AskUserQuestion", "ask_question"),
    ("Agent tool", "invoke_subagent"),
    ("Skill tool", "read_file"),
]


def check_e(run):
    """A harness tool name never stands alone."""
    for doc in run.under("skills/", ".md"):
        for index, line in enumerate(doc.lines):
            for claude, agy in HARNESS_TOOLS:
                has_claude = re.search(r"\b%s\b" % re.escape(claude), line) is not None
                has_agy = re.search(r"\b%s\b" % re.escape(agy), line) is not None
                if has_claude != has_agy:
                    found, missing = (claude, agy) if has_claude else (agy, claude)
                    run.fail(doc, index + 1, "`%s` stands without `%s` on the same line"
                             % (found, missing))


def slug(heading):
    """The anchor that GitHub gives a Markdown heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*]", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def heading_anchors(doc):
    """The anchor of each heading of a Markdown file: {line: anchor}."""
    found = {}
    if doc.rel.endswith(".md"):
        fenced, seen = doc.fenced(), {}
        for number, line in enumerate(doc.lines, 1):
            match = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
            if number in fenced or not match:
                continue
            base = slug(match.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found[number] = base if count == 0 else "%s-%d" % (base, count)
    return found


def anchors(doc):
    found = set(heading_anchors(doc).values())
    found.update(re.findall(r"\b(?:id|name)=\"([^\"]+)\"", doc.text))
    return found


def check_c(run):
    """Relative links resolve in the public tree."""
    folders = {posixpath.dirname(rel) for rel in run.tree}
    folders |= {folder[:end] for folder in folders for end in range(len(folder)) if folder[end] == "/"}
    cache = {}
    base = main_branch(run)
    docs = [run.need(rel) for rel in ("README.md", "profiles/TEMPLATE.md")]
    docs += run.under(REFERENCE, ".md")
    docs += run.under("skills/", ".md")
    for doc in docs:
        if doc is None:
            continue
        for number, target in md_links(doc):
            found = link_path(doc, target, base)
            if found is None:
                continue
            path, anchor = found
            if path in ("", ".") and base and target.startswith(base):
                run.fail(doc, number, "the link `%s` names no file of the tree" % target)
                continue
            if path.startswith("..") or path.startswith("/"):
                run.fail(doc, number, "the link `%s` points outside the public tree" % target)
                continue
            if path not in run.tree:
                if path.rstrip("/") not in folders:
                    run.fail(doc, number, "the link `%s` points at `%s`, which is not in the "
                             "public tree" % (target, path))
                continue
            if anchor and (path.endswith(".md") or path.endswith(".html")):
                if path not in cache:
                    cache[path] = anchors(run.tree[path])
                if unquote(anchor) not in cache[path]:
                    run.fail(doc, number, "the link `%s` names an anchor that `%s` does not have"
                             % (target, path))


# Check f. The reference documents of the flow.
REFERENCE = "docs/reference/"
OVERVIEW = REFERENCE + "README.md"
STAGES_HEADING = "## The phases and their stages"

# THE STAGE TABLE. The four phases and their 23 stages, in order. This is the one
# place that holds the names: the overview's list is checked against it.
PHASES = (
    ("Idea", ("Intake", "Facts", "Product design", "Architecture design", "Program design",
              "Slices and tests", "Write", "Checks and gate")),
    ("Build", ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
               "Report and hand-off")),
    ("Verify", ("Intake", "Repo checks", "Review", "Report and verdict", "Fix round",
                "Result gate and hand-off")),
    ("Ship", ("Archive", "Pull request", "Merge")),
)

# The phase documents, one per phase of PHASES, in the same order.
PHASE_DOCUMENTS = ("idea.md", "build.md", "verify.md", "ship.md")

# The documents of the retired phases. None of them may stand in the tree.
STAGE_MAP = re.compile(r"diagrams/([^/]+)-stages\.svg")
RETIRED_DOCUMENTS = ("explore.md", "propose.md", "pull-request-and-archive.md")

# The form of a phase document. Before its first stage section the document holds a
# link to the list of the overview (OVERVIEW_LIST) and one stage list: a numbered
# list with one link per stage section, in order, each with the text
# `Stage <n>: <name>` and the heading of that section as its target. A numbered list
# is a stage list when the text of one of its links has that form (STAGE_LINK_TEXT).
# Each stage section opens with a frame, a table with these rows in this order. The
# `Runs` row of a stage of ONLY_WHEN starts with `Only when` and names the
# condition; the `Runs` row of every other stage starts with `Always`. Four stages of idea.md hold
# the words of their test work (STAGE_WORDS), found whatever their case.
FRAME_ROWS = ("Runs", "Goes in", "Who acts", "Checks", "Comes out", "Stops for the owner")
ONLY_WHEN = {("Verify", "Fix round")}
STAGE_WORDS = {
    ("Idea", "Product design"): "critical behaviour",
    ("Idea", "Architecture design"): "seam map",
    ("Idea", "Program design"): "interface sheet",
    ("Idea", "Slices and tests"): "seam map",
}
STAGE_HEADING = re.compile(r"## Stage (\d+): (.+?)\s*$")
OVERVIEW_LIST = "README.md#" + slug(STAGES_HEADING.lstrip("# "))
STAGE_LINK_TEXT = re.compile(r"Stage \d+: \S")
LIST_ITEM = re.compile(r" {0,3}\d+[.)]\s+(.*)")
INLINE_LINK = re.compile(r"\[([^\]]+)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")

# The eight reference documents. The file of the old flow is gone, and no file outside
# `openspec/` names it (OLD_FLOW matches its name).
REFERENCE_DOCUMENTS = ("README.md",) + PHASE_DOCUMENTS + (
    "other-roads.md", "optional-parts.md", "setup.md")
OLD_FLOW = re.compile(r"WORKFLOW\.md")

ALERTS = ("> [!NOTE]", "> [!IMPORTANT]")


def masked_lines(doc):
    """The lines of a Markdown file with fenced lines empty and code spans blanked."""
    fenced = doc.fenced()
    return [(number, "" if number in fenced
             else re.sub(r"`+[^`]*`+", lambda m: " " * len(m.group(0)), line))
            for number, line in enumerate(doc.lines, 1)]


def item_name(text, name):
    """True when a list item's text starts with `name` as a whole name."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_]", "", text).strip()
    return re.match(r"%s(?![\w-])" % re.escape(name), text) is not None


def check_overview(run):
    """The list of the phases and their stages in the overview matches PHASES."""
    doc = run.need(OVERVIEW)
    if doc is None:
        return
    heading = exact_line(doc, STAGES_HEADING)
    if heading is None:
        run.fail(doc, 1, "no line is exactly `%s`" % STAGES_HEADING)
        return
    end = next((index for index in range(heading, len(doc.lines))
                if doc.lines[index].startswith("## ")), len(doc.lines))
    fenced = doc.fenced()
    # The list: a top-level item is a phase, an indented item is a stage of it.
    found = []
    for index in range(heading, end):
        number = index + 1
        match = re.match(r"( *)(?:\d+[.)]|[-*+])\s+(.*)", doc.lines[index])
        if number in fenced or not match:
            continue
        if len(match.group(1)) < 2:
            found.append((number, match.group(2), []))
        elif found:
            found[-1][2].append((number, match.group(2)))
    for place, (phase, stages) in enumerate(PHASES):
        if place >= len(found) or not item_name(found[place][1], phase):
            line = found[place][0] if place < len(found) else heading
            run.fail(doc, line, "the list of `%s` does not name the phase `%s` as phase %d"
                     % (STAGES_HEADING, phase, place + 1))
            continue
        line, _, items = found[place]
        named = []
        for number, text in items:
            stage = next((stage for stage in stages if item_name(text, stage)), None)
            if stage is None:
                run.fail(doc, number, "phase `%s`: the item %r names no stage of the stage "
                         "table" % (phase, text))
            else:
                named.append(stage)
        for stage in stages:
            if stage not in named:
                run.fail(doc, line, "phase `%s`: the list does not name the stage `%s`"
                         % (phase, stage))
        kept = [stage for stage in named if stage in stages]
        if sorted(kept) == sorted(stages) and kept != list(stages):
            run.fail(doc, line, "phase `%s`: the stages stand in the order %s, not %s"
                     % (phase, ", ".join(kept), ", ".join(stages)))
    for number, text, _ in found[len(PHASES):]:
        run.fail(doc, number, "the item %r names no phase of the stage table" % text)


def stage_sections(doc):
    """The stage sections of a phase document: (line, number, name, [(line, text)]).

    A section runs from its heading `## Stage <n>: <name>` to the next `#` or `##`
    heading. Fenced lines are empty and code spans are blanked in its lines.
    """
    found, inside = [], False
    for number, line in masked_lines(doc):
        heading = doc.lines[number - 1] if line else line
        match = STAGE_HEADING.match(heading)
        if match:
            found.append((number, int(match.group(1)), match.group(2), []))
            inside = True
        elif re.match(r"#{1,2}\s", line):
            inside = False
            if re.match(r"##\s+Stage\b", line):
                found.append((number, None, line[2:].strip(), []))
        elif inside:
            found[-1][3].append((number, line))
    return found


def frame_of(lines):
    """The rows of the first table of a stage section: [(line, first cell, second cell)].

    The header row (an empty first cell) and the rule row are left out.
    """
    rows, started = [], False
    for number, line in lines:
        if line.lstrip().startswith("|"):
            started = True
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells[0] and not set(cells[0]) <= set("-: "):
                rows.append((number, cells[0], cells[1] if len(cells) > 1 else ""))
        elif started:
            break
    return rows


QUOTE_MARKS = re.compile(r"^\s*(?:>\s?)+")  # the quote marks at the start of a line


def numbered_lists(lines):
    """The numbered lists in the lines [(line, text)]: each a list of its items,
    (line of the item, text of the item).

    An item runs over its indented lines. An empty line does not end a list; a line
    that is not empty, not indented and no item does.
    """
    lists, current = [], None
    for number, line in lines:
        match = LIST_ITEM.match(line)
        if match:
            if current is None:
                current = []
                lists.append(current)
            current.append([number, match.group(1).strip()])
        elif current is not None and line.strip() and line[0] in " \t":
            current[-1][1] += " " + line.strip()
        elif line.strip():
            current = None
    return lists


def check_stage_list(run, doc, sections):
    """The part of a phase document before its first stage section: one stage list and
    a link to the list of the overview (spec, "Phase documents list their stages").

    `sections` holds the stage sections of the document, as `stage_sections` gives them.
    """
    first = sections[0][0] if sections else len(doc.lines) + 1
    where = sections[0][0] if sections else 1
    overview = resolve(doc, OVERVIEW_LIST)
    if not any(number < first and resolve(doc, target) == overview
               for number, target in md_links(doc)):
        run.fail(doc, where, "no link to `%s`, the list of the overview, stands before the "
                 "first stage section" % OVERVIEW_LIST)
    head = [(number, line) for number, line in masked_lines(doc) if number < first]
    found = []
    for items in numbered_lists(head):
        links = [(number, " ".join(text.split()), target) for number, item in items
                 for text, target in INLINE_LINK.findall(item)]
        if any(STAGE_LINK_TEXT.match(text) for _, text, _ in links):
            found.append((items[0][0], links))
    if not found:
        run.fail(doc, where, "no stage list stands before the first stage section: a "
                 "numbered list with one link per stage section, in order, each with the "
                 "text `Stage <n>: <name>` and the heading of that section as its target")
    if len(found) > 1:
        run.fail(doc, found[1][0], "%d stage lists stand before the first stage section, "
                 "not one" % len(found))
    # What the list must hold: (name of the stage, text of its link, anchor of its heading).
    anchor_of = heading_anchors(doc)
    expected = [(name, doc.lines[line - 1].strip()[2:].strip(), anchor_of.get(line))
                for line, number, name, _ in sections if number is not None]
    for top, links in found:
        named = []
        for number, text, target in links:
            path, _, anchor = target.partition("#")
            same = resolve(doc, path)[0] == doc.rel
            by_text = next((place for place, (_, want, _) in enumerate(expected)
                            if want == text), None)
            by_target = next((place for place, (_, _, want) in enumerate(expected)
                              if same and want == unquote(anchor)), None)
            if by_text is not None:
                if by_target != by_text:
                    run.fail(doc, number, "the stage list: the link `%s` has the target "
                             "`%s`, not the heading of its stage section, `#%s`"
                             % (text, target, expected[by_text][2]))
                named.append(by_text)
            elif by_target is not None:
                run.fail(doc, number, "the stage list: the link to the stage `%s` has the "
                         "text `%s`, not `%s`" % (expected[by_target][0], text,
                                                  expected[by_target][1]))
                named.append(by_target)
            else:
                run.fail(doc, number, "the stage list: the link `[%s](%s)` names no stage "
                         "section of the document" % (text, target))
        for place, (name, text, anchor) in enumerate(expected):
            if place not in named:
                run.fail(doc, top, "the stage list has no link for the stage `%s`: "
                         "`[%s](#%s)`" % (name, text, anchor))
            elif named.count(place) > 1:
                run.fail(doc, top, "the stage list holds %d links for the stage `%s`, not "
                         "one" % (named.count(place), name))
        if named != sorted(named):
            run.fail(doc, top, "the stage list holds the stages in the order %s, not in the "
                     "order of the stage sections"
                     % ", ".join(expected[place][0] for place in named))


def holds(text, words):
    """True when `text` holds `words`, whatever the case and the breaks between them."""
    return " ".join(words.lower().split()) in " ".join(text.lower().split())


def check_phase_document(run, doc, phase, stages):
    """The form of one phase document (design.md, "The form of a phase document", and the
    spec, "Phase documents list their stages")."""
    sections = stage_sections(doc)
    check_stage_list(run, doc, sections)
    for place, (line, number, name, _) in enumerate(sections):
        if number is None:
            run.fail(doc, line, "the heading `## %s` is not of the form `## Stage <n>: <name>`"
                     % name)
        elif place >= len(stages):
            run.fail(doc, line, "the stage `%s` is stage %d, but phase `%s` has %d stages in "
                     "the stage table" % (name, number, phase, len(stages)))
        elif (number, name) != (place + 1, stages[place]):
            run.fail(doc, line, "the heading `## Stage %d: %s` stands where the stage table has "
                     "`## Stage %d: %s`" % (number, name, place + 1, stages[place]))
    for place in range(len(sections), len(stages)):
        line = sections[-1][0] if sections else 1
        run.fail(doc, line, "the stage `%s` (`## Stage %d: %s`) is missing"
                 % (stages[place], place + 1, stages[place]))
    for line, number, name, lines in sections:
        if number is None:
            continue
        rows = frame_of(lines)
        names = [row for _, row, _ in rows]
        for row in FRAME_ROWS:
            if row not in names:
                run.fail(doc, line, "stage `%s`: the frame has no row `%s`" % (name, row))
        if set(FRAME_ROWS) <= set(names) and tuple(names) != FRAME_ROWS:
            run.fail(doc, line, "stage `%s`: the frame rows stand in the order %s, not %s"
                     % (name, ", ".join(names), ", ".join(FRAME_ROWS)))
        runs = next(((row_line, value) for row_line, row, value in rows if row == "Runs"), None)
        if runs is not None:
            row_line, value = runs
            if (phase, name) in ONLY_WHEN:
                if not re.match(r"Only when\s+\S", value):
                    run.fail(doc, row_line, "stage `%s`: the row `Runs` is `%s`; it must start "
                             "with `Only when` and name the condition" % (name, value))
            elif not re.match(r"Always\b", value):
                run.fail(doc, row_line, "stage `%s`: the row `Runs` is `%s`; it must start with "
                         "`Always`" % (name, value))
        if not any(re.match(r" {0,3}\d+\.\s", text) for _, text in lines):
            run.fail(doc, line, "stage `%s`: no numbered list of steps" % name)
        words = STAGE_WORDS.get((phase, name))
        if words is not None:
            fenced = doc.fenced()
            span = [line] + [n for n, _ in lines]
            text = " ".join(QUOTE_MARKS.sub("", doc.lines[n - 1])
                            for n in span if n not in fenced)
            if not holds(text, words):
                run.fail(doc, line, "stage `%s` does not hold the words `%s`" % (name, words))


def check_set(run):
    """The eight reference documents exist, the documents of the retired phases do not,
    no stage map of `diagrams/` is of a retired phase,
    and the file of the old flow neither stands
    in the tree nor is named by a file outside `openspec/`. `CHANGELOG.md` may name it:
    release-please writes it from the titles of past commits."""
    for name in REFERENCE_DOCUMENTS:
        run.need(REFERENCE + name)
    for name in RETIRED_DOCUMENTS:
        if REFERENCE + name in run.tree:
            run.fail(run.tree[REFERENCE + name], 0, "the document of a retired phase stands "
                     "in the tree; Explore and Propose are the Idea phase (`idea.md`), and "
                     "Pull request and archive is Ship (`ship.md`)")
    phases = [name[:-3] for name in PHASE_DOCUMENTS]
    for rel, doc in sorted(run.tree.items()):
        stage_map = STAGE_MAP.fullmatch(rel)
        if stage_map and stage_map.group(1) not in phases:
            run.fail(doc, 0, "the stage map `%s` is not one of the four phases (%s); the "
                     "stage maps are `diagrams/<phase>-stages.svg`" % (rel, ", ".join(phases)))
        if OLD_FLOW.fullmatch(rel):
            run.fail(rel, 0, "the file of the old flow stands in the tree; the flow is in "
                     "the documents of `%s`" % REFERENCE)
        if rel.startswith("openspec/") or rel == "CHANGELOG.md":
            continue
        for number, line in enumerate(doc.lines, 1):
            match = OLD_FLOW.search(line)
            if match:
                run.fail(doc, number, "`%s` names the file of the old flow; point at the "
                         "documents of `%s`" % (match.group(0), REFERENCE))


# What ship.md says. Ship opens no pull request, and marks the draft ready for review.
SHIP_DOCUMENT = REFERENCE + "ship.md"
SHIP_OPENS = re.compile(r"\bShip\s+opens\s+(?:a|the)\s+(?:draft\s+)?pull\s+request\b",
                        re.IGNORECASE)
GLOSSARY_TERMS = ("Idea", "Parked change", "Refine", "Ship")


def check_ship(run):
    """ship.md holds `ready for review` and does not say that Ship opens a pull request."""
    doc = run.tree.get(SHIP_DOCUMENT)
    if doc is None:
        return
    if "ready for review" not in " ".join(doc.text.split()):
        run.fail(doc, 1, "the Ship document does not hold the words `ready for review`")
    for number, line in enumerate(doc.lines, 1):
        if SHIP_OPENS.search(line):
            run.fail(doc, number, "the Ship document says that Ship opens a pull request; the "
                     "draft was opened after the plan gate, and Ship marks it ready for review")


def check_glossary(run):
    """GLOSSARY.md defines Idea, Parked change, Refine and Ship."""
    doc = run.tree.get("GLOSSARY.md")
    if doc is None:
        return
    for term in GLOSSARY_TERMS:
        heads = [index for index, line in enumerate(doc.lines) if line.strip() == "**%s**:" % term]
        after = doc.lines[heads[0] + 1] if heads and heads[0] + 1 < len(doc.lines) else ""
        if not heads or not after.strip() or after.startswith("_Avoid_"):
            run.fail(doc, 1, "no entry `**%s**:` with a definition stands in the glossary" % term)


def check_f(run):
    """The reference documents."""
    check_set(run)
    check_overview(run)
    for (phase, stages), name in zip(PHASES, PHASE_DOCUMENTS):
        doc = run.tree.get(REFERENCE + name)
        if doc is not None:
            check_phase_document(run, doc, phase, stages)
    check_ship(run)
    check_glossary(run)
    docs = run.under(REFERENCE, ".md")
    for doc in docs:
        open_quote = False
        for number, line in masked_lines(doc):
            if re.search(r"<details\b", line, re.IGNORECASE):
                run.fail(doc, number, "a `<details>` element stands here")
            quote = re.match(r"\s*>", line) is not None
            if quote and not open_quote and doc.lines[number - 1].strip() not in ALERTS:
                run.fail(doc, number, "the blockquote is no GitHub alert: its first line is "
                         "not `> [!NOTE]` or `> [!IMPORTANT]`")
            open_quote = quote or (open_quote and line.strip() != "")


# Check g. The four parts of the flow are phases. The files that the rule reads, and
# the words that call a phase a step. `step command` and `side step` stay.
PHASE_WORDING_FILES = ("README.md", "profiles/TEMPLATE.md", "workflow.html")
PHASE_WORDING_FOLDERS = (REFERENCE, "diagrams/")
STEP_FOR_PHASE = re.compile(
    r"\b[Ff]ive steps\b|\b[Ff]ive-step\b|\b[Ff]ive workflow steps\b"
    r"|\b[Ff]our steps\b|\b[Ff]our-step\b|\bStep [1-5]:")


def check_g(run):
    """The four parts are called phases."""
    docs = [run.tree[rel] for rel in PHASE_WORDING_FILES if rel in run.tree]
    for folder in PHASE_WORDING_FOLDERS:
        docs += run.under(folder)
    for doc in docs:
        for number, line in enumerate(doc.lines, 1):
            for match in STEP_FOR_PHASE.finditer(line):
                run.fail(doc, number, "`%s` calls a phase a step; call the four parts of the "
                         "flow phases" % match.group(0))


# Check h. The current version of the setup skill stands in four places. The check script is the
# first of them: each other place that differs from it is named, and so is a place with no version.
def version_of_check(text):
    found = re.findall(r"^CURRENT_VERSION = (\d+)\s*$", text, re.M)
    return int(found[0]) if found else None


def version_of_program(text):
    block = re.search(r"^STEPS = \[(.*?)^\]", text, re.M | re.S)
    found = re.findall(r"^\s*\((\d+),", block.group(1), re.M) if block else []
    return int(found[-1]) if found else None


def version_of_guide(text):
    found = re.findall(r"^## Version (\d+)\s*$", text, re.M)
    return int(found[-1]) if found else None


def version_of_example(text):
    found = re.match(r"version: (\d+)\s*$", text.split("\n", 1)[0])
    return int(found.group(1)) if found else None


VERSION_PLACES = [
    ("skills/setup/check_config.py", version_of_check, "the line `CURRENT_VERSION = <n>`"),
    ("skills/setup/migrate_config.py", version_of_program,
     "the last entry `(<n>, ...)` of the list `STEPS`"),
    ("skills/setup/MIGRATE.md", version_of_guide, "the last heading `## Version <n>`"),
    ("examples/i2c.yaml", version_of_example, "the first line `version: <n>`"),
]


def check_h(run):
    """The version stands in four places that agree."""
    versions = []
    for rel, read, where in VERSION_PLACES:
        doc = run.need(rel)
        got = read(doc.text) if doc is not None else None
        versions.append((doc, rel, where, got))
        if doc is not None and got is None:
            run.fail(doc, 1, "the file holds no current version: it needs %s" % where)
    reference = versions[0][3]
    for doc, rel, where, got in versions[1:]:
        if doc is not None and got is not None and reference is not None and got != reference:
            run.fail(doc, 1, "the version %d (%s) differs from the version %d of %s"
                     % (got, where, reference, VERSION_PLACES[0][0]))


# Check i. No file of the kit names a key or a block of the old form of `i2c.yaml`. The pattern is a
# copy of OLD_KEY (maintainer/test_setup_choices.py) and OLD_BLOCK (maintainer/test_repo_block.py):
# this script imports no test file, and the three must mean the same.
NOT_A_FILE = r"(?!(?:md|jsonl?|ya?ml|py|html|txt)\b)"
OLD_KEY = re.compile(r"\b(parts|agents)\." + NOT_A_FILE + r"[a-z_]"
                     r"|\bworkspace\.(plannotator|review_tool)"
                     r"|(?<![\w.])(gates|commands|rules)\." + NOT_A_FILE + r"[a-z_]")
OLD_BLOCK = re.compile(r"(?:`|<code>)(parts|agents|gates|commands|rules)(?:`|</code>) block")
# The keys of the OpenSpec config that stand in one example file: they are no keys of `i2c.yaml`.
OPENSPEC_KEYS = re.compile(r"\brules\.(specs|design)\b")
OPENSPEC_KEYS_FILE = "examples/openspec-config.yaml"
OLD_KEY_PLACES = ("skills/", "docs/reference/", "examples/", "profiles/")
OLD_KEY_FILES = ("README.md", "workflow.html")
OLD_KEY_LEFT_OUT = ("skills/setup/MIGRATE.md", "skills/setup/migrate_config.py")


def text_lines_of(doc):
    """The (number, line) pairs to read: all lines, but in a `.py` file only strings and comments."""
    if not doc.rel.endswith(".py"):
        return list(enumerate(doc.lines, 1))
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(doc.text).readline):
            if tok.type in (tokenize.STRING, tokenize.COMMENT) or \
                    tok.type == getattr(tokenize, "FSTRING_MIDDLE", None):
                for number, line in enumerate(tok.string.splitlines(), tok.start[0]):
                    out.append((number, line))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return list(enumerate(doc.lines, 1))
    return out


def check_i(run):
    """No file of the kit names a key of the old form."""
    for rel, doc in sorted(run.tree.items()):
        if rel in OLD_KEY_LEFT_OUT:
            continue
        if not (rel.startswith(OLD_KEY_PLACES) or rel in OLD_KEY_FILES):
            continue
        for number, line in text_lines_of(doc):
            if rel == OPENSPEC_KEYS_FILE:
                line = OPENSPEC_KEYS.sub("", line)
            found = OLD_KEY.search(line) or OLD_BLOCK.search(line)
            if found:
                run.fail(doc, number, "names a key or a block of the old form of `i2c.yaml` (`%s`); "
                         "write the key of the current form" % found.group(0).rstrip("`<"))


CHECKS = [
    ("check 1", check_1), ("check 2", check_2), ("check 3", check_3), ("check 4", check_4),
    ("check 5", check_5), ("check 6", check_6), ("check 7", check_7), ("check 8", check_8),
    ("check 9", check_9), ("check 10", check_10),
    ("check a", check_a), ("check b", check_b), ("check c", check_c), ("check d", check_d),
    ("check e", check_e), ("check f", check_f), ("check g", check_g),
    ("check h", check_h), ("check i", check_i),
]


def main(argv):
    global PRIVATE_PATTERNS, PRIVATE_ALLOW
    tree_dir = None
    if len(argv) == 3 and argv[1] == "--tree":
        tree_dir = Path(argv[2]).resolve()
        if not tree_dir.is_dir():
            print("FAIL  args     %s is not a folder" % tree_dir)
            return 1
    elif len(argv) != 1:
        print("usage: python3 -I -B maintainer/check_tree.py [--tree DIR]")
        return 2
    PRIVATE_PATTERNS, PRIVATE_ALLOW, info = load_private()
    tree, problems = build_tree(tree_dir)
    print("# tree: %s, %d files" % (tree_dir or "the repo root", len(tree)))
    print(info)
    failed = total = 0
    for name, function in CHECKS:
        run = Run(tree, problems)
        function(run)
        title = function.__doc__.strip().splitlines()[0].rstrip(".")
        if run.skip and not run.fails:
            print("SKIP  %-8s %s (%s)" % (name, title, run.skip))
            continue
        if not run.fails:
            print("PASS  %-8s %s" % (name, title))
            continue
        failed += 1
        total += len(run.fails)
        for group, place, text in run.fails:
            print("FAIL  %-8s [%s] %s  %s" % (name, group, place, text))
    print("# %d checks, %d failed, %d failures" % (len(CHECKS), failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

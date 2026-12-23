# Build report: hosted-platform

The build record was written after S8's code, from the writers' reports in the build session, and not part by part during S1 to S7.

Base: main

## Slices and commits

- Set-up: c299b034 chore(config): count the go tests of platform as test files
- Design text: c30a0dd7 docs(openspec): name the module path of substrate in hosted-platform
- S1: 3f3ea597 test(platform): cover starting one run from the management ui; 3e7f638b feat(platform): start one run from the management ui
- S2: ff4070d5 test(platform): cover building the cluster on hetzner; 72e024a8 feat(platform): build the install's cluster on hetzner with talos
- S3: bd181619 test(platform): cover the web terminal of each run; 496bf3d3 feat(platform): open a web terminal on each run
- S4: 0c93ecf4 test(platform): cover the model and effort of a run; dbcd3971 feat(platform): set the model and effort of a run
- S5: 8684a564 test(platform): cover deleting a run only on its typed name; 73a27599 feat(platform): delete a run only on its typed name
- S6 (tests only): b0278ddc test(platform): guard the install files; eae8e7a7 chore(openspec): mark the install guards of hosted-platform as built
- S7: 057807d1 test(platform): cover publishing both images with each release; c4eb1523 ci(platform): build both images and publish them with each release
- S8: a36c52cf test(platform): cover the clear state of a failed start; 4173ba6b feat(platform): leave a clear state after a failed start

## Added to the test list

- S1: maintainer/test_reference_tree.py, maintainer/test_tree_check_files.py, maintainer/test_tree_check_rules.py
- S2: maintainer/test_platform_install.py
- S3: maintainer/test_platform_ui.py, maintainer/test_platform_install.py
- S4: maintainer/test_platform_ui.py, platform/ui/ui_test.go, platform/ui/list_test.go
- S5: maintainer/test_platform_ui.py
- S6: maintainer/test_platform_cluster.py, maintainer/test_platform_install.py
- S7: maintainer/test_ci_workflow.py, maintainer/test_release_workflow.py
- S8: platform/ui/delete_test.go, platform/ui/list_test.go, maintainer/test_platform_ui.py

## Assumptions

S1:
- How does a non-root image set the hostname? A `hostname` wrapper runs `sudo -n /bin/hostname`; a sudoers rule allows only `/bin/hostname i2c-*` for the agent user. Untested under gVisor.
- Where does the start server listen? 0.0.0.0, because the router reaches an actor on its own address; the UI, the Inboxes and ttyd bind loopback.
- How does the Tailscale key reach `tailscale up`? On stdin (`--auth-key=file:/dev/stdin`) and as TS_AUTHKEY in that process only. Whether the real CLI accepts `file:/dev/stdin` is untested.
- How do git and gh get the GitHub token? GITHUB_TOKEN and GH_TOKEN in the environment, with a credential helper set through GIT_CONFIG_* variables; no file holds it.
- Where is the tailscaled socket? Its default path, made writable for the non-root user; state under I2C_DATA_DIR (/srv/agent/data).
- Where do clones go? $HOME/work/<name>, assuming the trust preset on /srv/agent/work covers subfolders.
- Which hosts may a sandbox reach? An egress policy per actor (the evidence 11 Tailscale list plus api.anthropic.com and GitHub); a guess until a real run.
- How does the hub pod reach the router? ServiceAccount, ClusterTrustBundle and pod certificate from Substrate's guide; router at https://atenet-router.ate-system.svc:8443; not tried on a cluster.
- Which plugin version is pinned? v0.17.0; OpenSpec 2.4.2, gh 2.108.0; images linux/amd64 only.
- Which S6 checks came early? `check` validates the full config and `apply` refuses a secrets file inside a git checkout.
- What does S1 `apply` run? kubectl only (namespaces, Secret on stdin, worker pool, atespace and template, hub); Helm came with S2.

S2:
- How is Substrate installed? Substrate v1.1.0 has no Helm chart; `apply` writes its S3 storage settings and the i2c-s3 Secret, and installing Substrate itself (ate-setup) is not done by `apply`.
- Where is the Talos control-plane endpoint? A Hetzner load balancer (lb11, tcp 6443) made before the servers; checked only against stand-ins.
- Which Talos image do servers use? The new config key `hetzner.talos_image`, the ID of a Hetzner snapshot.
- What endpoint do render's Talos configs carry? A placeholder; `cluster` makes its own configs with the real address.
- What if talosctl is missing? `render` exits 3 naming it.
- Which chart versions? Not pinned; the hcloud CCM Secret key `token` is the chart default.
- Which Kubernetes version? 1.37.1, a constant.
- What does a rerun of `cluster` do? It refuses while kubeconfig or talosconfig sit beside the config; a failed run leaves its Hetzner resources.

S3:
- Where is the terminal published? At the root of HTTPS 443 on the sandbox's tailnet host (`tailscale serve --bg http://127.0.0.1:7681`).
- How does the UI build the links? From its config (Tailnet, InboxURL), set by the hub manifest; it does not ask the sandbox, which would wake a suspended one.
- Which thread does a run link? The hub thread whose computer is i2c-<run>, the newest by activity; archived threads are left out; `threads list --all` reads every page.
- Where does ttyd log? <data dir>/ttyd.log, with no token.

S4:
- What does an empty model or effort do? No flag; Claude Code uses its defaults.
- Are the values checked? No; they go to claude as separate arguments, and Claude Code judges them.

S5:
- What name confirms a delete? The run name exactly; case, prefix and the actor name are refused.
- What do a missing run and a refused delete answer? 404 and 502, each with the page and an alert; a GET of the route is 405.
- What happens to the run's thread? It stays in the hub Inbox.

S6:
- Where does `render`'s secrets file sit in the test? Beside the config, where an owner keeps it.
- Does a base64 value count as holding a secret? Yes.
- What counts as a token-like literal? Known prefixes, and random-looking runs of 64, 40 or 20 characters (a heuristic).

S7:
- Where do the CI image builds run? As steps of the job `check`, the required check of main.
- Which tag do the images get? The release version without its `v`.
- How does the image job log in? Its own default token, in a job of its own with `packages: write` alone.
- How are Go and talosctl installed? actions/setup-go with go-version-file platform/ui/go.mod; talosctl v1.14.8 as a raw binary checked by SHA-256.

S8:
- What does a taken name show? An alert that says the name is taken; a sandbox in any state holds a name.
- What does a row show when /status fails or says starting? `running (no status)` or `running (starting)`.
- What if the egress policy, the link offer or the start request fails after CreateActor? The error says the sandbox exists, and it stays for the delete button.
- When is the link offer made? After CreateActor (decision r-3pmnq3daqf64): Plannotator 0.29.49 cannot withdraw an offer.

## Notes on slices

- S6 was built as a tests-only slice: S1 and S2 had built its three behaviours early, so its tests are guards, each passed the break check, and its code commit ticks its tasks alone. Its Delivers line in design.md does not start with `Tests only:`, because the plan did not foresee this.

## Departures

- S8: the order of a start in the interface sheet (offer before CreateActor, withdrawn on a refusal) became name check, CreateActor, offer, start request. design.md, tasks.md 8.2 and decisions.md are corrected in S8's code commit.

## Bugs fixed

none

## Leads

- `install.py apply` does not install Substrate (ate-setup); platform/README.md must name it as a manual step, or apply must run it.
- The sudoers rule `/bin/hostname i2c-*` lets extra arguments through.
- The Hetzner Helm charts have no pinned version.
- A `cluster` run that fails part way leaves its load balancer and servers on Hetzner.
- An open link offer stays up to 10 minutes when the start request fails after the offer.

## Disputed tests

none

## Guard tests

- S3: TestTheListShowsEachSandboxWithItsState (The UI lists each sandbox with its links).
- S4: TestAFormWithNoModelOrEffortStillStartsTheRun, test_session_keeps_the_idea_as_its_prompt, test_absent_model_and_effort_pass_no_flag, test_empty_model_and_effort_pass_no_flag (The start form sets the model and effort).
- S5: TestADeleteWithoutTheTypedNameKeepsTheActor, TestNoOtherActionOfTheUIDeletesAnActor (A delete without the typed name is refused); both passed the break check.
- S6: all 17 tests of maintainer/test_platform_guard.py (An unknown or a missing key fails with its name; No generated file holds a secret; A secrets file inside a git checkout is refused); each passed the break check.
- S7: TheReleaseCredential.test_names_no_default_token_and_no_other_secret, test_grants_contents_read_at_the_top_and_writes_only_on_jobs (The release credential, scoped to release-please and the move of stable).
- S8: TestANameThatNoSandboxHoldsIsNotTaken, TestARefusalOfSubstrateShowsItsError, TestARefusalOfSubstrateLeavesNoActor, TestAStartWithAFreeNameMakesItsOfferAfterTheActor, TestAFailedStartHasADeleteButton, TestARunningStartIsNotListedAsFailed, TestNoRequestReachesASandboxThatIsNotRunning (UI); the 8 tests of TestAFailedCloneShowsInTheStatus and TestAFailedTailnetShowsInTheStatus (A failed step shows in the status).

## Break checks

- S1: 18 breaks over the critical scenarios (access, secrets, install config); each test failed on its assertion.
- S3: 2 breaks (terminal on loopback, no funnel); each failed.
- S5: 7 breaks; each failed.
- S6: 17 guards, each failed under its break.

## Base failures and checkout failures

none

## Failed checks

- Whole suite and docs, first run: maintainer/test_check_config.py failed once (git worktree add in a temporary folder exited 128); the file passed 3 times alone and the second whole-suite run passed 71 of 71. The owner answered: Log it as debt and go on (debt D399).

- Every red check failed only the slice's new tests, as it should; no test lock, test list or check command failed.

## Stops

none

## Project rules

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before each code commit

## Docs commit

- abbe61ea docs(platform): add the guide to deploy a hosted install (new platform/README.md; README.md: what it needs, and a section Run it hosted). The Talos guide link moved from v1.12 to v1.14, the pinned Talos line.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 14 | 51 | 755.7 |
| S2 | 8 | 20 | 731.8 |
| S3 | 2 | 13 | 906.7 |
| S4 | 2 | 10 | 1006.2 |
| S5 | 4 | 7 | 866.1 |
| S6 | 12 | 17 | 743.2 |
| S7 | 11 | 15 | 639.6 |
| S8 | 10 | 22 | 630.4 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 715 |
| Whole suite and docs | 633.4 |
| Whole suite and docs | 631.5 |
| Whole suite and docs | 866.7 |

### Answers

- Whole suite and docs, first run: maintainer/test_check_config.py failed once, outside the change; the owner answered Log it as debt and go on (debt D399).

## Fix round

Round 1, after verify pass 1 (full; 32 findings, 24 leads).

### Findings, routes and outcomes

- Test first, fixed: F2 (hub image pin, guard tests), F10 and F36 (apply installs Substrate v1.1.0 with ate-setup and puts the S3 settings on its sidecars), F11 (the UI refuses a non-https repo before any sandbox), F14 (cross-site posts refused with 403), F15 (ttyd checks the WebSocket origin), F16 (bad Content-Length refused), F19 (the release passes its version as the plugin version), F21 (git, python3, python3-yaml and the Plannotator marketplace pinned), F25 (hub entrypoint, guard tests).
- Fix, fixed: F4 and F5 (the missing modules added to the Libraries section of design.md).
- Docs, fixed: F1, F23, F33, F35, F40, F41, F51, F52, F53, F54.
- Owner, answered: F6, F7, F8, F9, F12, F13 (the owner kept the seven unasked behaviours; the delta spec now asks for them); F37, F38, F39 (the owner exempted evidence checks from the Python rule; CODING_STANDARDS.md says so); F27 (the owner chose a manual first run on a real cluster before merge; it is owed at Ship).

### Questions put to the owner

- Should `install.py apply` install Substrate itself? apply installs Substrate.
- Keep the seven checks and guards the writers added beyond the spec? Keep all seven.
- May the runnable checks in a change's evidence folder be shell scripts? Exempt evidence checks.
- S1 asked for a first run on a real Substrate cluster; how do we cover it? A manual first run before merge.
- May `install.py apply` need Go and git on your machine? Yes: Go and git.

### Commits

- 157aef5f test(platform): cover the findings of the first verify pass (with the spec edits and the CODING_STANDARDS.md exemption)
- 0eb84979 fix(platform): close the findings of the first verify pass
- 86b4b28e docs(platform): correct the docs findings of the first verify pass

### Break checks

- test_the_s3_keys_reach_the_sidecars_by_reference_only, the four TestACrossSite* tests and test_ttyd_refuses_a_websocket_of_another_origin each failed under their break.

### Leads

- The 24 leads of pass 1 stay in the debt log (D400 to D423 range, as the pass report names each).
- A test helper quirk: `ServerCase.fail = None` in maintainer/test_platform_start.py hides `TestCase.fail`, so a failing assertion there ends in a TypeError.
- The UI's cross-origin check and ttyd's origin check assume `tailscale serve` passes the Host header through; the manual first run must confirm both.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix and docs commits

Round 2, after verify pass 2 (full; 22 findings, 12 leads).

### Findings, routes and outcomes

- Test first, fixed: F71 and F80 (render refuses the root of a git checkout, `--out .` there included), F74 (apply clones Substrate into `<out>/substrate-src`, a folder that render does not write into; the stand-in git now refuses a clone into a folder that is not empty, as real git does), F69 and F70 (the two new scenarios of round 1 got their tests, as guard tests).
- Docs, fixed: F58, F59 (a new decision driver, one provider), F75, F76, F77, F78, F88 to F94 (each evidence note names the upstream commit that was newest when the plan was committed, 16:40 UTC on 2026-12-21).
- Owner, answered: F65, F66, F67, F68 (the owner kept the four behaviours; the delta spec now asks for them in three requirements).

### Questions put to the owner

- Keep the four behaviours that round 1's security fixes and the build added beyond the spec? Keep all four.

### Commits

- 22b3595d test(platform): cover the findings of the second verify pass (with the spec edits)
- 32dddebf fix(platform): close the findings of the second verify pass
- 786587f6 docs(platform): correct the docs findings of the second verify pass

### Break checks

- test_render_into_the_root_of_a_checkout_is_refused failed on its assertion (`0 != 1`) with the path itself left out of `inside_git_checkout`, run by the session; the file was restored and compared.

### Leads

- The 12 leads of pass 2 stay in the debt log (D437 to D449, as the pass report names each).
- The docs writer first named the newest upstream commit of the whole day 2026-12-21, after the plan commit; the session corrected each to the commit newest at the plan commit.
- The hub runs tailscaled in userspace mode with no outbound proxy for Plannotator (F64, D440); the manual first run must check that the hub reaches each sandbox's Inbox.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix and docs commits

Round 3, after verify pass 3 (full; 9 findings, 14 leads).

### Findings, routes and outcomes

- Test first, fixed: F106 (the UI counts a 409 on a later try of the start request as an accepted start; a 409 on the first try stays an error).
- Fix, fixed: F95, F96, F97 (the three modules that platform/ui/go.sum lists added to the Libraries section of design.md).
- Docs, fixed: F98, F102, F112, and the guide brought in line with the three requirement changes of this round.
- Owner, answered: F105 and F107 (the owner kept the time limit of each step and the delete's 404 and 502; the delta spec now asks for them). F106's retry was kept too, with the 409 fixed.

### Questions put to the owner

- Keep the time limit on each step of a run's start? Keep the limits.
- How should the UI's retry of the start request work? Retry, 409 counts as started.
- Keep the delete's answers 404 and 502? Keep both.

### Commits

- 506047b6 test(platform): cover the findings of the third verify pass (with the spec edits)
- 16ed4b06 fix(platform): close the findings of the third verify pass
- ea2e3872 docs(platform): correct the docs findings of the third verify pass

### Leads

- The 14 leads of pass 3 stay in the debt log (D450 to D463 range, as the pass report names each).
- The clause of "Each step of a start has a time limit" on install.py (an outside tool past its limit ends with exit 3) has no scenario and no test.
- Eleven wait loops of earlier writers never ended (each waited on `pgrep -f` for a text its own command held); the session stopped them. Later briefs forbid that wait.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix and docs commits

Round 4, after verify pass 4 (full; 4 findings, 13 leads). Four findings were still open after the third round, so each went to the owner, who asked for a fix of each.

### Findings, routes and outcomes

- Test first, fixed: F142 (the `hostname` wrapper of the sandbox image is now the Python program `platform/sandbox/hostname.py`, with the same sudo rule).
- Docs, fixed: F127 (README.md names the secrets file), F135 (design.md: the start server binds all interfaces on port 80; every other listener of the sandbox binds loopback).
- Owner, answered: F126 (the owner kept the talosctl retry of `cluster`; the delta spec now asks for it as "Cluster waits for new Talos nodes", covered by guard tests).

### Questions put to the owner

- Keep the retry of talosctl while new Talos nodes boot? Keep it, write it in the spec.
- Fix the README sentence on one config file? Fix it.
- Fix the design line on loopback listeners? Fix it.
- The shell wrapper of `hostname`? Make it a Python shim.

### Commits

- 0a86e4d6 test(platform): cover the findings of the fourth verify pass (with the spec edit)
- 087a7457 fix(platform): close the findings of the fourth verify pass
- 0160ce1b docs(platform): correct the docs findings of the fourth verify pass

### Leads

- The 13 leads of pass 4 stay in the debt log (D464 to D476, as the pass report names each).
- `COPY --chmod` of the shim needs BuildKit (the default builder of current Docker); the image tests built the image.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix and docs commits

Round 5, after verify pass 5 (full; 10 findings, 7 leads). The ten findings went to the owner, who chose for each.

### Findings, routes and outcomes

- Docs, fixed: F148 (the guide's retry sentence says 60 tries 10 seconds apart, and that the wait can run past 10 minutes), F155 (ADR-007: a rebuilt cluster cannot resume its runs, because Substrate keeps its run records in its own PostgreSQL inside the cluster). The guide also says once that a sandbox reaches only Tailscale, Let's Encrypt, the Anthropic API and GitHub.
- Owner, answered: F143, F144, F145 (the owner kept the egress allow-list, the owner-only modes of the cluster's keys and the status words; the delta spec now asks for them, covered by guard tests).
- Owner, kept: F162 (the shell fixture of the Go UI tests, D484) and F163 to F166 (four records of findings.yaml with no commit, D485 to D488).

### Questions put to the owner

- Keep the egress allow-list? Keep, write it down (a configurable host list is debt D489).
- Keep the file modes and the status words? Keep both.
- Fix ADR-007 and the guide's retry sentence? Fix both sentences (an outside database is debt D490).
- Keep or fix the five rule readings? Keep them.
- Run the next pass on the fix commits only? Scoped to the fix commits. The verify tool picks a full pass after 3 findings or more; pass 6 is set to scoped from the end of pass 5 on the owner's word.

### Commits

- 2335b3d0 test(platform): cover the findings of the fifth verify pass (with the spec edits; the retry tests now give each kind of error its own line)
- bdbe6c0e docs(platform): correct the docs findings of the fifth verify pass

### Leads

- The 7 leads of pass 5 stay in the debt log (D477 to D483, as the pass report names each).
- For the manual first run: Talos may answer an early bootstrap with "bootstrap is not available yet" (FailedPrecondition), and gRPC may report "connection closed before server preface received"; the retry pattern matches neither. Unconfirmed.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the docs commit

Round 6, after verify pass 6 (scoped to round 5's commits on the owner's word; 2 findings, 8 leads, 3 items outside). The two findings and one outside item went to the owner, who asked for a fix of each.

### Findings, routes and outcomes

- Test first, fixed: F169 (the spec names `waiting` beside `starting`, and an error answer or an unreadable body beside no answer; guard tests for each case), F171 (the scenario "Another talosctl failure stops at once" speaks of an error that is none of the kinds the requirement waits on), F179 (an outside item the owner asked to fix: `cluster` creates `kubeconfig` and `talosconfig` under an owner-only umask, so they are never readable by another user; the spec says so).

### Questions put to the owner

- Fix the two spec sentences? Fix both.
- Create the cluster key files owner-only from the start? Fix it in this round.
- Scope the next pass to this round's commits? Scoped again.

### Commits

- 3f8f2498 test(platform): cover the findings of the sixth verify pass (with the spec edits)
- 8daecda2 fix(platform): close the findings of the sixth verify pass

### Break checks

- TestClusterNeverLetsItsKeysBeRead failed on its assertion (`['0o644 at os.chmod'] != []`) with the umask set back to 0o022, run by the code writer; the file was restored and compared.

### Leads

- The 11 leads and outside items of pass 6 stay in the debt log (D491 to D501, as the pass report names each).

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix commit

Merge round, after Ship's merge test at Push and checks (`merge: conflict` in `GLOSSARY.md` against main at 0.18.0). The round is outside the count of three.

### Findings, routes and outcomes

- Merge, fixed: F191 (the branch and main both added terms at the end of `GLOSSARY.md`; the merge keeps this change's four terms, then main's five).

### Questions put to the owner

- None.

### Commits

- b2d20f65 chore(platform): merge main 0.18.0 into hosted-platform

### Whole suite

- The first run on the merged tree passed 72 of 74 files. The two failures (`test_context_inbox.py` and `test_context_send.py`, the tests that run the real Plannotator) came from the machine: `plannotator` had become the Towpath container wrapper, which looks for its folder under the scratch `HOME` of the tests. Both passed on the merged tree with a shim ahead in `PATH` that names the wrapper's folder, and the whole suite then passed, 74 of 74, with that shim.

### Leads

- D511: the real-Plannotator tests fail when `plannotator` is the Towpath container wrapper.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the merge commit

Host-check round, after Ship's push: the check of the pull request was red. The round is outside the count of three.

### Findings, routes and outcomes

- Test first, fixed: F193 (the host check: on the runner's Python 3.12 the recorder of `cluster_in_process` took the short sleeps of `subprocess`, which waits for a child with a timeout, as pauses of `install.py`; it now records only the sleeps that `install.py` itself calls and really sleeps every other; a guard test, with stand-ins that end a moment after they close their output, holds the helper to it). No production code changed.

### Questions put to the owner

- None.

### Commits

- 4e79d100 test(platform): record only the pauses of install.py in the cluster tests

### Break checks

- Under Python 3.12 with the old helper and stand-ins that linger 0.1 s, the two tests of the wait and the new guard failed on the same lists of short sleeps as the CI job; the corrected helper passed under the same condition.
- With the pause of `install.py` made 5 s, and with a pause added after another failure, the two tests of the wait failed on both Pythons (`(2, [5]) != (2, [10])`, `(3, True, 1, [5]) != (3, True, 1, [])`); the file was restored.

### Whole suite

- 74 of 74 files passed, run with the PATH shim for D511; `maintainer/test_platform_cluster.py` passed under Python 3.15 and under Python 3.12.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: not run, tests commit

Round 7, after verify pass 9 (scoped to the host-check round on the owner's word; 1 finding, 1 lead, 1 item outside).

### Findings, routes and outcomes

- Docs, fixed: F194 (the pass-8 note of the code review wrote an at sign straight before a word, against the Mentions rule of `AGENTS.md`); the docs writer dropped the sign at all seven places of `findings.yaml` that held it, the outside item of the same text included, and kept the meaning ("the classmethod decorator", "the anthropic-ai npm scope").

### Questions put to the owner

- Scope the next pass to the host-check round? Scoped to the round.

### Commits

- 9555ee0e docs(openspec): drop the at sign before words in the verify records

### Whole suite

- 74 of 74 files passed after the docs commit, run with the PATH shim for D511; the check command passed, 11 checks.

### Leads

- D512: older pass notes held the same form (now corrected with the finding).
- D513: the guard test of the sleep recorder only bites on a Python before 3.14.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the docs commit

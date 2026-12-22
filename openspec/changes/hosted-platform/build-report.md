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

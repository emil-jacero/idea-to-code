# Changelog

## [0.20.0](https://github.com/emil-jacero/idea-to-code/compare/v0.19.0...v0.20.0) (2026-12-24)


### Features

* **ship:** split the final review into code, tests and docs ([#77](https://github.com/emil-jacero/idea-to-code/issues/77)) ([308e468](https://github.com/emil-jacero/idea-to-code/commit/308e468245b42b9547e616fb03b547e751c46378))

## [0.19.0](https://github.com/emil-jacero/idea-to-code/compare/v0.18.0...v0.19.0) (2026-12-23)


### Features

* **platform:** deploy idea-to-code on kubernetes in substrate sandboxes ([#94](https://github.com/emil-jacero/idea-to-code/issues/94)) ([d2783a8](https://github.com/emil-jacero/idea-to-code/commit/d2783a8f188b6672f3b154adfa6552f3b37dc509))

## [0.18.0](https://github.com/emil-jacero/idea-to-code/compare/v0.17.0...v0.18.0) (2026-12-22)


### Features

* **skills:** make a build quiet and verify explain each finding ([#93](https://github.com/emil-jacero/idea-to-code/issues/93)) ([a2312d5](https://github.com/emil-jacero/idea-to-code/commit/a2312d5b4c66fe0e381ede176ed7dc3527b83adb))

## [0.17.0](https://github.com/emil-jacero/idea-to-code/compare/v0.16.0...v0.17.0) (2026-12-21)


### Features

* **skills:** give each question to the owner its context ([#90](https://github.com/emil-jacero/idea-to-code/issues/90)) ([9a1f232](https://github.com/emil-jacero/idea-to-code/commit/9a1f2324ffa4f8d0e4f11c35e531178f3a74e9a4))


### Bug Fixes

* **context:** send a message again on two plannotator refusals ([#91](https://github.com/emil-jacero/idea-to-code/issues/91)) ([9477427](https://github.com/emil-jacero/idea-to-code/commit/947742719a284a91ca5d8ab6aa0a5d66916debae))

## [0.16.0](https://github.com/emil-jacero/idea-to-code/compare/v0.15.0...v0.16.0) (2026-12-19)


### Features

* **context:** send each message of a run with one command ([#87](https://github.com/emil-jacero/idea-to-code/issues/87)) ([24a9875](https://github.com/emil-jacero/idea-to-code/commit/24a98759883698577a68b3ed176727f52a2a3ee9))

## [0.15.0](https://github.com/emil-jacero/idea-to-code/compare/v0.14.2...v0.15.0) (2026-12-18)


### Features

* **skills:** split five large skills by condition ([#80](https://github.com/emil-jacero/idea-to-code/issues/80)) ([0788852](https://github.com/emil-jacero/idea-to-code/commit/0788852e2b56295c97dd3355aee9978286aa9434))

## [0.14.2](https://github.com/emil-jacero/idea-to-code/compare/v0.14.1...v0.14.2) (2026-12-18)


### Bug Fixes

* **context:** let a question and a decision replace each other ([#85](https://github.com/emil-jacero/idea-to-code/issues/85)) ([cae8af3](https://github.com/emil-jacero/idea-to-code/commit/cae8af33d1c7415eac85e7bf56a5b716bb111ee7))

## [0.14.1](https://github.com/emil-jacero/idea-to-code/compare/v0.14.0...v0.14.1) (2026-12-18)


### Bug Fixes

* **context:** convert an old question that holds a keep ([#83](https://github.com/emil-jacero/idea-to-code/issues/83)) ([1c3cb0d](https://github.com/emil-jacero/idea-to-code/commit/1c3cb0d78c9de7e65c87739b641689b534beb8dd))

## [0.14.0](https://github.com/emil-jacero/idea-to-code/compare/v0.13.0...v0.14.0) (2026-12-18)


### ⚠ BREAKING CHANGES

* **context:** the question ledger and ledger.py are removed; every skill records through the context commands. A run folder of the old form is converted with context-convert; archived ledgers stay as they are.

### Features

* **context:** add the context system and move every skill to it ([e200ec7](https://github.com/emil-jacero/idea-to-code/commit/e200ec71bd902e637d4abb36825ee7427b1eca6b))
* **idea:** ask for ADRs and glossary terms on multi-choice cards ([#73](https://github.com/emil-jacero/idea-to-code/issues/73)) ([91cb192](https://github.com/emil-jacero/idea-to-code/commit/91cb192bda8f0823f963c60c70da0e649bbdd4d9))
* **inbox:** mark a waiting gate as stopped on you ([#70](https://github.com/emil-jacero/idea-to-code/issues/70)) ([facfa64](https://github.com/emil-jacero/idea-to-code/commit/facfa64be0ea7bd9848bbcc5d80a00a0e4e51f38))
* **skills:** apply the answers of the skills prompt audit ([#79](https://github.com/emil-jacero/idea-to-code/issues/79)) ([be35bfb](https://github.com/emil-jacero/idea-to-code/commit/be35bfb0594ea54fed9dc3bdbd88daf7db620b47))

## [0.13.0](https://github.com/emil-jacero/idea-to-code/compare/v0.12.0...v0.13.0) (2026-12-17)


### Features

* **debt:** add a skill to tidy, sort and pick up the debt log ([#71](https://github.com/emil-jacero/idea-to-code/issues/71)) ([3e2ec9f](https://github.com/emil-jacero/idea-to-code/commit/3e2ec9f820aa46b233695fe30bbbfad2c93e00be))
* **inbox:** give a run a short name and name its thread in each pr ([#67](https://github.com/emil-jacero/idea-to-code/issues/67)) ([013faa9](https://github.com/emil-jacero/idea-to-code/commit/013faa900aface59d7619a0ae35361fe1c1c4fad))
* **ship:** add the ship command and the final review at ship ([#72](https://github.com/emil-jacero/idea-to-code/issues/72)) ([9099c47](https://github.com/emil-jacero/idea-to-code/commit/9099c470f6e3b9bd871a7cf264364e8229b424ee))
* **verify:** scope later passes, record findings and log debt ([#68](https://github.com/emil-jacero/idea-to-code/issues/68)) ([3e83f74](https://github.com/emil-jacero/idea-to-code/commit/3e83f74c8ccceed13bc3fcb1c7b28058354e32b2))

## [0.12.0](https://github.com/emil-jacero/idea-to-code/compare/v0.11.0...v0.12.0) (2026-12-13)


### Features

* **build:** build text-only slices with no word tests ([#64](https://github.com/emil-jacero/idea-to-code/issues/64)) ([4c61e4c](https://github.com/emil-jacero/idea-to-code/commit/4c61e4c74a62516ab37ad86746488400d57f9100))
* **build:** give each slice a test list and time every command ([#62](https://github.com/emil-jacero/idea-to-code/issues/62)) ([84e30c5](https://github.com/emil-jacero/idea-to-code/commit/84e30c5e65c7b182c02271590a784a7c3cf68ee5))
* **tracking:** track work of several repos in one issue ([#63](https://github.com/emil-jacero/idea-to-code/issues/63)) ([e0a62f2](https://github.com/emil-jacero/idea-to-code/commit/e0a62f25adc719f13cb884a5d48edebca58df665))

## [0.11.0](https://github.com/emil-jacero/idea-to-code/compare/v0.10.0...v0.11.0) (2026-12-12)


### Features

* **idea:** settle each unknown and hand the evidence to the writers ([#45](https://github.com/emil-jacero/idea-to-code/issues/45)) ([98992e8](https://github.com/emil-jacero/idea-to-code/commit/98992e8276624dc74d4153e8f839ad2858f820ee))
* **setup:** give a workspace its own path, store key and cleanup ([#55](https://github.com/emil-jacero/idea-to-code/issues/55)) ([b8f4dc5](https://github.com/emil-jacero/idea-to-code/commit/b8f4dc5753f98a6dd23b3f9241c13a6fae6da14c))

## [0.10.0](https://github.com/emil-jacero/idea-to-code/compare/v0.9.0...v0.10.0) (2026-12-11)


### Features

* **idea:** settle seams, interfaces and libraries in the plan ([#49](https://github.com/emil-jacero/idea-to-code/issues/49)) ([2d4ebf2](https://github.com/emil-jacero/idea-to-code/commit/2d4ebf266e662d3bead5c9c969f21e2c99739823))

## [0.9.0](https://github.com/emil-jacero/idea-to-code/compare/v0.8.0...v0.9.0) (2026-12-10)


### ⚠ BREAKING CHANGES

* **config:** i2c.yaml has a new form. It holds a version, the block global, and one of the blocks repo and workspace. The blocks parts, gates, commands, rules and agents are refused. Run /idea-to-code:setup once in each repo that is set up: it migrates the file and asks only what it cannot know.

### Features

* **config:** give the config file a version and kind blocks ([#48](https://github.com/emil-jacero/idea-to-code/issues/48)) ([ae86f7a](https://github.com/emil-jacero/idea-to-code/commit/ae86f7a10d4472f99571d4b1c885518b2b48b0e8))

## [0.8.0](https://github.com/emil-jacero/idea-to-code/compare/v0.7.0...v0.8.0) (2026-12-10)


### ⚠ BREAKING CHANGES

* **idea:** ledger.py choice, and ask with no --replaces, refuse a call with no --opened-by; pass the id of the entry that opened the new one, or the word idea. choice refuses more than one option with no --con for each option that was not picked. The slice block of a plan gets a fifth field, May affect. A repo keeps four fields until its owner copies the new rule of examples/openspec-config.yaml into its openspec/config.yaml. A ledger written before stays valid.

### Features

* **idea:** run the idea phase in eight stages with a linked ledger ([#46](https://github.com/emil-jacero/idea-to-code/issues/46)) ([d76e56c](https://github.com/emil-jacero/idea-to-code/commit/d76e56c7290ee766fcb681b67a1274c624f2272f))

## [0.7.0](https://github.com/emil-jacero/idea-to-code/compare/v0.6.0...v0.7.0) (2026-12-08)


### ⚠ BREAKING CHANGES

* **idea:** /idea-to-code:explore and /idea-to-code:propose are removed. Use /idea-to-code:idea.

### Features

* **hooks:** keep the state of a session across a compaction ([#41](https://github.com/emil-jacero/idea-to-code/issues/41)) ([8af5774](https://github.com/emil-jacero/idea-to-code/commit/8af57745a584feb0f4a1388f744d3ea641c3b580))
* **idea:** merge explore and propose into one idea phase ([#43](https://github.com/emil-jacero/idea-to-code/issues/43)) ([456779d](https://github.com/emil-jacero/idea-to-code/commit/456779de09acc0f95d64029143dd5b89d772212a))

## [0.6.0](https://github.com/emil-jacero/idea-to-code/compare/v0.5.0...v0.6.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* **autonomy:** parts.review_tool and workspace.review_tool are replaced by parts.plannotator and workspace.plannotator, each on or off. parts.chief_of_staff is replaced by agents.autonomy: chief. The check script refuses the old keys, and every step command stops there. Run /idea-to-code:setup in the repo: it mends the old keys. The old Review page is gone from every skill: a gate is a guided review in the Inbox.

### Features

* **autonomy:** add the autonomy ladder and the inbox skill ([#39](https://github.com/emil-jacero/idea-to-code/issues/39)) ([28d641a](https://github.com/emil-jacero/idea-to-code/commit/28d641a974df94138578bcc69922b99185601fb6))

## [0.5.0](https://github.com/emil-jacero/idea-to-code/compare/v0.4.0...v0.5.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* **chief-of-staff:** add the chief of staff and its worker sessions ([#30](https://github.com/emil-jacero/idea-to-code/issues/30))

### Features

* **chief-of-staff:** add the chief of staff and its worker sessions ([#30](https://github.com/emil-jacero/idea-to-code/issues/30)) ([1ecebd2](https://github.com/emil-jacero/idea-to-code/commit/1ecebd2ed98aefbcdad1d00d1bc56bf3b71b8dbb))

## [0.4.0](https://github.com/emil-jacero/idea-to-code/compare/v0.3.0...v0.4.0) (2026-12-06)


### Features

* **ledger:** add a tool that writes and checks the question ledger ([#22](https://github.com/emil-jacero/idea-to-code/issues/22)) ([67c372c](https://github.com/emil-jacero/idea-to-code/commit/67c372cd1dfbabbd126fe54f3ab8a036d6d2a5be))

## [0.3.0](https://github.com/emil-jacero/idea-to-code/compare/v0.2.0...v0.3.0) (2026-12-06)


### ⚠ BREAKING CHANGES

* **config:** put project settings in i2c.yaml and add a setup command ([#19](https://github.com/emil-jacero/idea-to-code/issues/19))

### Features

* **config:** put project settings in i2c.yaml and add a setup command ([#19](https://github.com/emil-jacero/idea-to-code/issues/19)) ([0af8d4d](https://github.com/emil-jacero/idea-to-code/commit/0af8d4df9b30a9911d395806d1d711865458ef76))

## [0.2.0](https://github.com/emil-jacero/idea-to-code/compare/v0.1.0...v0.2.0) (2026-12-06)


### ⚠ BREAKING CHANGES

* **release:** release with release-please and install from stable ([#12](https://github.com/emil-jacero/idea-to-code/issues/12))
* **workflow-docs:** workflow.html is a walkthrough of one change and no longer mirrors docs/reference/. The ids of its old sections and tabs are gone, so an old link into the page lands at its top. maintainer/check_page.py no longer checks pointers into the reference, inline copies of the figures or their captions, and its word limit is 2,500 instead of 4,900. For a rule of the flow, link to a document of docs/reference/.
* **workflow-docs:** replace WORKFLOW.md with the reference documents ([#10](https://github.com/emil-jacero/idea-to-code/issues/10))
* **skills:** the ledger of a run starts at .i2c/runs/<name>/questions.yaml, not at openspec/explore/<name>/questions.yaml. A side step of a run writes into the run folder or the change folder, not under /tmp. Move the ledger of an open run with the mv line in README.md, at the root of the main checkout. No skill reads the old path.

### Features

* add the idea-to-code plugin ([361b04a](https://github.com/emil-jacero/idea-to-code/commit/361b04abc640d8fcd135f735f1ee825e60e36a55))
* **domain-modeling:** offer an ADR only for an architectural decision ([#4](https://github.com/emil-jacero/idea-to-code/issues/4)) ([2ccf043](https://github.com/emil-jacero/idea-to-code/commit/2ccf04379f463e3ab9a611a203d379a5d0232a53))
* **plugin:** support the Google Antigravity CLI ([#5](https://github.com/emil-jacero/idea-to-code/issues/5)) ([b755f80](https://github.com/emil-jacero/idea-to-code/commit/b755f80488f3f057704d074ca8f2885ccd48cb6b))
* **release:** release with release-please and install from stable ([#12](https://github.com/emil-jacero/idea-to-code/issues/12)) ([0d08518](https://github.com/emil-jacero/idea-to-code/commit/0d0851866758873fcc85d8813e46faf2820bc430))
* **skills:** allow a build in words and settle four flow rules ([eada4bf](https://github.com/emil-jacero/idea-to-code/commit/eada4bfd286c3203dc72bf63b21f3357ffa0bbd6))
* **skills:** give each run a run folder for its ledger and side steps ([#7](https://github.com/emil-jacero/idea-to-code/issues/7)) ([4b3ac61](https://github.com/emil-jacero/idea-to-code/commit/4b3ac6194d981f4a0af105a94b949819b8ec51c5))
* **skills:** record questions and choices in a ledger ([acc5ec2](https://github.com/emil-jacero/idea-to-code/commit/acc5ec2b98a1f3164d4e2c567c4a5619d2405bd1))


### Bug Fixes

* **explore:** check the claims of an issue before the first question ([9040d36](https://github.com/emil-jacero/idea-to-code/commit/9040d36e83cd7d93d107d3eeba82ede84a0188ee))
* **grilling:** look up each fact that a question rests on ([0360e70](https://github.com/emil-jacero/idea-to-code/commit/0360e707c7b66c97730c8b5bf9b6b2ee69e37264))
* **grilling:** quote each text value of the ledger ([737df64](https://github.com/emil-jacero/idea-to-code/commit/737df64bbe501760648a635a6b053bbf9bb0c062))
* **plugin:** drop the version so each commit on main is an update ([27b563d](https://github.com/emil-jacero/idea-to-code/commit/27b563d8a7efeec15c38800caf4d9f21db97dced))
* **skills:** ask in the chat, and load the grill in a build ([e2f2b61](https://github.com/emil-jacero/idea-to-code/commit/e2f2b61242df580a4e5a886e3d4987ca1d86a2ef))
* **skills:** check a fresh base, search every spec and name the test seam ([1c9e855](https://github.com/emil-jacero/idea-to-code/commit/1c9e8554b4b70c2623a5feb54c8c22cb69ec15a4))
* **skills:** check tests-only slices by breaking the covered code ([efc8c20](https://github.com/emil-jacero/idea-to-code/commit/efc8c200149977359322f5ec2b703dfaa70944a1))
* **skills:** close five gaps that the ledger trial showed ([118e805](https://github.com/emil-jacero/idea-to-code/commit/118e805b80ce71c3c7316e3052cdecb1562b03b5))
* **skills:** record a build answer that replaces a ledger entry ([4a12b96](https://github.com/emil-jacero/idea-to-code/commit/4a12b9686b7f9a3b4031a89ced8a36f017038f7a))
* **skills:** record base failures, fix whole classes, allow guards ([d6e0530](https://github.com/emil-jacero/idea-to-code/commit/d6e05304a2ac49d301bafb00ee64b76fb993eec9))
* **skills:** review commit messages and offer only keep or stop on a past commit ([bcb83a5](https://github.com/emil-jacero/idea-to-code/commit/bcb83a5e3ff0d5dde223eb85d82de0dc8e1b2cfb))
* **slice-build:** run the commands first, name a checkout failure ([20b5576](https://github.com/emil-jacero/idea-to-code/commit/20b5576449a72cf238298e9b80cbdcf15f984930))
* **workflow-docs:** allow CHANGELOG.md to name the old flow file ([#15](https://github.com/emil-jacero/idea-to-code/issues/15)) ([3dbc7ae](https://github.com/emil-jacero/idea-to-code/commit/3dbc7ae6796942e61a7640c31dcad58110c56452))


### Documentation

* **workflow-docs:** make workflow.html a walkthrough of one change ([#11](https://github.com/emil-jacero/idea-to-code/issues/11)) ([427f16d](https://github.com/emil-jacero/idea-to-code/commit/427f16d604a3ce25acce4b7a95c0e74ae7746361))
* **workflow-docs:** replace WORKFLOW.md with the reference documents ([#10](https://github.com/emil-jacero/idea-to-code/issues/10)) ([2923a21](https://github.com/emil-jacero/idea-to-code/commit/2923a2100ebc53313cb06350e8483736d9a9779f))

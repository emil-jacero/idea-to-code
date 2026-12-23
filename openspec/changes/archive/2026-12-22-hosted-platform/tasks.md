## 1. Start one run from the management UI

- [x] 1.1 Add tests for the scenarios The example config passes the check, A wrong call and The hub has no public Service, through `install.py check` and `install.py render` (`maintainer/test_platform_install.py`)
- [x] 1.2 Add `platform/config.example.yaml` and `platform/install.py` with `check`, `render` (hub manifests, Substrate worker pool, actor template and egress policy) and `apply`
- [x] 1.3 Add tests for the scenarios Each sandbox is named after its run, Before a start the server waits, After the last step the run is running, A missing field is refused with its name, A second start is refused, The UI and the Inboxes listen on loopback only (sandbox side) and Tokens come from the Secrets and are never logged (start-server side), with stand-ins for the outside tools (`maintainer/test_platform_start.py`)
- [x] 1.4 Add the start server `platform/sandbox/start.py`: `/readyz`, `/start`, `/status`, and the steps hostname, tailnet, inbox, link, clone and session
- [x] 1.5 Add tests for the scenarios The sandbox image reports the pinned versions and A session starts with no prompt, as a container test of the built image with a fake token
- [x] 1.6 Add `platform/sandbox/Dockerfile` with the pinned tools and the presets of the evidence check, and `platform/hub/Dockerfile`
- [x] 1.7 Add Go tests for the scenarios A run started in the UI reaches the hub Inbox, The UI and the Inboxes listen on loopback only (UI side) and Tokens come from the Secrets and are never logged (UI side), against fakes of Substrate's Control API, the router and the `plannotator` command, and a maintainer test file that runs `go test`
- [x] 1.8 Add the management UI in `platform/ui/`: the page, the start form and the calls to Substrate, the router and the hub Inbox

## 2. Build the cluster on Hetzner

- [x] 2.1 Add tests for the scenarios The machine configs validate for the cloud, The Substrate values point at the bucket and An outside tool fails
- [x] 2.2 Add to `install.py` the Talos machine configs, the hcloud user data, the Helm values of the hcloud cloud controller and storage driver and of Substrate's S3 backend, and the `cluster` subcommand

## 3. Web terminal for each run

- [x] 3.1 Add tests for the scenarios The terminal opens the run's sessions and The UI lists each sandbox with its links
- [x] 3.2 Add ttyd to the sandbox image, the step terminal to the start server, and the thread and terminal links to the UI's list

## 4. Model and effort of a run

- [x] 4.1 Add tests for the scenario The start form sets the model and effort
- [x] 4.2 Add the model and the effort to the start form, the start request and the session's start

## 5. Delete only on the typed name

- [x] 5.1 Add tests for the scenarios A delete without the typed name is refused and A delete with the typed name removes the sandbox
- [x] 5.2 Add the delete route and its confirmation to the UI

## 6. Guard the install files

- [x] 6.1 Add tests for the scenarios An unknown or a missing key fails with its name, No generated file holds a secret and A secrets file inside a git checkout is refused
- [x] 6.2 Add the key checks to `install.py check`, the secret scan of the rendered files, and the git-checkout refusal to `apply`

## 7. Publish the images with each release

- [x] 7.1 Add tests for the scenarios A pull request builds both images, A release pushes both images and A pull request that breaks an image, through the workflow files
- [x] 7.2 Add the image builds and the pinned Go toolchain and talosctl to `.github/workflows/ci.yml`, and the image push to `.github/workflows/release.yml`

## 8. A failed start leaves a clear state

- [x] 8.1 Add tests for the scenarios A taken name is refused, A refusal of Substrate leaves nothing behind, A failed step shows in the status and A failed start shows its step
- [x] 8.2 Add the name check, the link offer after CreateActor (none on a refusal), the `failed` status of the start server, and the failed row with its delete button to the UI

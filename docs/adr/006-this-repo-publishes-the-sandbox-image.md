# ADR-006: This repo publishes the sandbox image

Status: Accepted
Date: 2026-12-21

In the context of the sandbox image that every install runs, facing the want that Plannotator and the other tools are bound to one tested version, we decided for an image that this repo's release workflow builds and pushes to GitHub's container registry with the plugin's version and neglected an image that each person builds, to achieve one pinned, tested set of tools for every install, accepting a new public artifact that people rely on and a change to the release workflow.

## Context and Problem Statement

A sandbox runs an image that holds pinned versions of Claude Code, the idea-to-code plugin, Plannotator, OpenSpec, git, gh, Tailscale and the web terminal. Pinning Plannotator in the image is how the platform binds it to one version. Substrate requires images pinned by digest. Who builds and publishes that image?

## Decision Drivers

* Reproducibility: every install runs the same tested versions.
* Version binding of Plannotator to the plugin's release.
* The work a person must do to start an install.

## Considered Options

* Published by this repo
* Built by each person

## Decision Outcome

Chosen option: "Published by this repo", because the release that tags the plugin also builds the image, so one version names one tested set of tools. An image that each person builds needs only the Dockerfile in the repo, but every person then builds and hosts it, and their versions drift.

### Consequences

* Good, because an install pins one image digest that matches a plugin release.
* Good, because a broken Dockerfile shows on a pull request, where the workflow builds the image without pushing.
* Bad, because the repo now owns a public artifact in GitHub's container registry and its security updates.
* Bad, because the release workflow grows, and a failed image push can fail a release.

### Confirmation

The image test checks that `plannotator` and `claude` report the pinned versions, and the workflow builds the image on every pull request; a review checks that the release workflow tags the image with the plugin's version and passes that version to the build as the plugin version (`--build-arg PLUGIN_VERSION`), so the image installs the plugin of its own release.

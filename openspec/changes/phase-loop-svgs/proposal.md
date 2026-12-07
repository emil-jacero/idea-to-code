# Proposal

## Why

A reader of a phase document meets its stages as a list of links and then as long sections of text. Nothing shows the shape of the phase at a glance: which stages always run, which run only when needed, and where the phase loops back. The walkthrough has a small loop picture for each phase, but the reference documents have none.

## What Changes

- Five new SVG files under `diagrams/`, one per phase document: `explore-stages.svg`, `propose-stages.svg`, `build-stages.svg`, `verify-stages.svg` and `pull-request-and-archive-stages.svg`.
- Each SVG is a stage map: one box per stage of its document, top to bottom, a dashed box for a stage that runs only when needed, and the loops of the phase as back arrows.
- Each phase document under `docs/reference/` shows its stage map directly under its list of stages.
- A new test file checks the five documents and the five SVGs on the real repo.

Out of scope: the walkthrough's own loop diagrams stay as they are. The links from the walkthrough to the reference are a separate change.

## User stories

- As a reader of a phase document, I want a picture of its stages and loops at the top, so that I see the shape of the phase before I read the detail.
- As a reader of the site, I want the same picture on the page, so that the site and GitHub show one document.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-docs`: each phase document shows a stage map of its phase.

## Impact

- `diagrams/`: five new SVG files.
- `docs/reference/`: the five phase documents each gain one image line.
- `maintainer/`: one new test file.
- The site build copies every SVG of `diagrams/` already, so the site shows the maps with no change to the build.

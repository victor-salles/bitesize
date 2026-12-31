<!-- PR title: Conventional Commits, e.g. `feat(dashboard): add run digest button`. A squash merge turns it into the commit. -->

## Summary

<!-- Why this change exists, then what it does. 1-3 sentences. -->

## Changes Made

-

## Why This Approach?

<!-- Only when a reviewer would ask "why not X?". Delete otherwise. -->

## How to Test

<!-- Manual steps only, numbered. Delete if there are none. -->

## Edition visual comparison (required for every PR)

<!-- Generate the actual EPUB before (base) and after (head) using the same deterministic synthetic fixture, date, model outputs, settings and fixed rendering viewport. Attach before/after screenshots of comparable pages; for changes with no visual impact, show the unchanged output and note how you verified it. No subscriber content or live delivery. -->

| Before | After |
| --- | --- |
| <!-- screenshot --> | <!-- screenshot --> |

Fixture, generation/render commands and viewport:

## Related Issues

<!-- Closes #123 / Relates to #456. Delete if none. -->

## Release impact

Tick everything that applies. `/personal-release` reads these boxes to suggest the version and write the release notes.

- [ ] **Breaking:** removes or renames something a user or caller relies on, or changes its meaning. Say what breaks on the line below.
- [ ] **Adds** a feature, command, endpoint, setting or option
- [ ] **Data migration:** changes stored data or its schema. Say what it does to existing data.
- [ ] **Config change:** adds, removes or renames an environment variable or config key. Name each one.
- [ ] **Infrastructure change:** CI, Dockerfile, deploy or scheduling files

## Notes for Reviewers

<!-- Post-merge steps, known remaining work. Delete if none. -->

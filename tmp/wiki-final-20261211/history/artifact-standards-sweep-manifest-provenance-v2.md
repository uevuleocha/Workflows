---
type: history
title: "Artifact Standards Sweep Manifest - Provenance V2, Feedback Sections and Contract Opt-In (HTML)"
created: 2026-08-20
updated: 2026-08-20
status: historical
tags: [history, manifests]
sources:
  - Archive/Historical/Manifests/Skills/3.) Artifact Standards Sweep - Provenance V2, Feedback Sections and Contract Opt-In.html
---

# Artifact Standards Sweep Manifest - Provenance V2, Feedback Sections and Contract Opt-In (HTML)

**Date:** 2026-08-11
**Source:** `Archive/Historical/Manifests/Skills/3.) Artifact Standards Sweep - Provenance V2, Feedback Sections and Contract Opt-In.html`
**Treatment:** mine-and-fold + light history (mandatory default)

## Key decisions and outcomes

- Manifest of record for the six-subject artifact-standards sweep that
  established Provenance V2 (the five-row schema), Feedback Sections, and
  contract opt-in. Manifests are historical from creation; no lifecycle.
- Provenance note carried in the artifact itself: the original draft used a
  four-row provenance table because the `html-this` helper validated exactly
  those rows and rejected anything else twice during authoring (Finding F-3,
  demonstrated rather than asserted). After Phase B patched the helper, the
  gate enforced the five-row schema in both directions against the very
  document that proposed it -- the strongest evidence Phase B landed.
- Reconstruction notice: the document was rebuilt on 2026-08-11 after the
  authoring agent destroyed it (recorded in its Feedback 1).

## What worked and what failed

- What worked: validators enforcing the standard bidirectionally caught their
  own former shape as non-compliant.
- Failure lesson: a helper that hard-validates an old schema shape actively
  blocks the standard it pre-dates.

## Related

- [Artifact Integrity Standards](../patterns/artifact-integrity-standards.md)
- [Artifact Standards Sweep](artifact-standards-sweep-contract-alignment-and-five-platform-sync-9d9d6476.md)

*Light history provenance page; the manifest lives at the source path.*

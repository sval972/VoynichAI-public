_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E012 design brief: recover a source-faithful historical comparator

Created after the E011 numerical run, 2026-09-19. Draft, not frozen or executed; first finish E011 verification, report and commit.

## Plain-language explanation

The models now need a better reality check. We have historical comparison texts, but several are flattened exports that have lost the original line and page boundaries. That makes them unsuitable for confidently comparing a manuscript's neighboring tokens or testing what abbreviations change. The next task is to recover a structured scholarly source where we can trace the text back to its pages and distinguish original writing from editorial expansion.

## Bounded source and readiness audit

First preserve the E011 result; do not add more model context. The E004b audit already records collapsed historical exports, combining/private-use signs, and unresolved representation labels. Do not reinterpret those files as physical lines or silently clean them.


Before acquiring/processing data, freeze a small readiness protocol: one structured work/source snapshot at a time, no full-archive crawl or cloud resource; preserve raw bytes, XML namespaces, original identifiers, source boundaries, uncertainty and editorial levels. Initial goal is a verifiable source-to-record mapping and eligibility inventory, not a new numerical Voynich comparison. Download only public research material needed for this audit, within a declared size cap.

Proposed pass requirements: identifiable scholarly edition and stable file provenance; explicitly documented representation levels; recoverable physical page/folio or document grouping, with no invented joins; direct token/segment alignment for original-versus-expanded readings if an abbreviation comparison is proposed; unsupported glyph/markup/uncertainty flagged rather than silently collapsed. Editorial line breaks must be distinguished from physical manuscript line breaks. A source can be useful for some tasks but fail the boundary or abbreviation gate. Keep all failures and unresolved cases.

Build a parser and synthetic integrity tests only after reading the actual format. Save full inclusion/exclusion counts, anchors and transformation ledger. Verify reconstruction independently. Do not report a language/abbreviation effect before a separate frozen matched experiment specifies its units, sampling and clustering. Do not recruit the Voynich holdout for this source audit.

## Research purpose and next decision

This improves the ability to distinguish ordinary linguistic behavior, scribal abbreviation and artificial production rules. A successful predictor is still not a translation. Publication needs source-valid comparisons and novelty review; existing edge-coupling findings are prior art. If no suitable primary export is available, record the concrete access/structure gap and choose a different documented control rather than force a flattened file into the design. Azure/GPU should not be needed; discuss any change before provisioning.

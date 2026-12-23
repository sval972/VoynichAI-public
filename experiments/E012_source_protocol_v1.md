_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E012: historical structured-source readiness audit, v1

Frozen before new source acquisition/processing, 2026-09-19. E011 is completed and committed. Original E012 design brief preserved.

## Plain-language explanation

A comparison text is useful only if we know what its writing, spaces and editorial changes represent. This audit looks for a structured scholarly source whose tokens can be traced to actual pages and whose original and expanded forms are explicitly linked. It prepares a fair future comparison; it does not measure a new Voynich-versus-language effect.

## Scope and source selection


Bound this round to one selected structured work/source version, at most two corpus/source files and eight documentary/schema files, no archive crawl. Each downloaded file at most 20 MB and total downloaded bytes at most 60 MB. Network requests have finite timeouts and at most two retries per URL; preserve errors and resolved URLs. Public primary documents may be inspected with search/browser tools to find links without downloading every page. Follow lawful public access; no account/protected download circumvention or publication. If neither candidate is suitable, complete a failed-readiness report with concrete reasons; do not invent source boundaries or silently substitute another language.

Pin raw bytes locally under data/raw/E012_sources (ignored), URLs, retrieval times, byte counts and SHA-256 in a versioned manifest. Record primary edition, dating statements, depositor/version identifiers and rights at the source level; display availability alone is not a redistribution license. No blanket republication of third-party source text. Keep source excerpts in reports minimal; analytical provenance tables may reference anchors rather than reproducing whole texts.

## Prospective readiness gates

R1 provenance/access: an identifiable scholarly edition, public source file and direct institutional/catalogue chain to that file, reproducible hash/version record. Failure is blocking for every comparison.

R2 representation: editorial documentation and in-file schema/markup identify what original/facsimile, diplomatic, normalized or expanded levels mean. Source labels must not be equated with isolated abbreviation interventions without evidence. Unknown/private-use entities and editorial additions remain visible.

R3 physical grouping: page/folio/document anchors recoverable from source, explicitly distinguish physical from editorial divisions and line breaks. A physical-line analysis requires genuine physical line anchors, not merely newline characters or paragraph tags. Contiguity across page/document/uncertain spans must never be invented.

R4 alignment for abbreviation work: exact source-linked original/expanded token or segment alignment available in markup. Pairing may pass as editorial-level alignment while a causal abbreviation-only interpretation still fails. Reject unsupported assumptions that all differences are abbreviations.

R5 bounded parse/integrity: complete parse with no silent omissions, stable record anchors and preserved raw spellings/markup/uncertainty; enumerate every element/entity class and unsupported case. Do not enable external-entity network resolution. If the format needs external definitions, acquire and hash explicit primary definitions within the declared caps or keep unresolved entity names and mark the affected analysis ineligible. No generic stripping, Unicode normalization or silent joins.

Report separate pass/partial/fail/not-assessed for each gate and for source-traceable token, physical-line and abbreviation-only use. Passing a source-readiness gate does not establish enough independent material for a future model. No post-outcome thresholds, p-values, model fitting or actual Voynich/historical entropy/edge comparisons in this audit.

## Implementation and checks

Only implement the parser after inspecting the actual source format and documentation. Preserve namespaces, source identifiers, page/column/line state, original fragments or traceable paths, representation alternatives, boundaries and uncertainty. Save an inventory before any downstream normalization. Tests must cover boundary resets, mixed content, editorial alternatives, unknown markup/entities and duplicate/missing anchors. Independently reconstruct inventory totals and a source-to-record correspondence; checksum raw bytes and prior sealed experiments. No main-holdout text is needed or inspected.

Outputs: acquisition/search ledger, source manifest, readiness decisions with evidence, parser/tests if supported, complete inclusion/exclusion/schema inventory, independent verification and plain-language report. Keep failed access and negative readiness results. Prepare a separate frozen experiment for any later numerical comparison; no baseline context expansion follows this audit.

Expected local CPU seconds/minutes; no GPU, Azure or new long compute. Notify if requirements become long-running. All artifacts and caches remain inside VoynichAI; preserve a clean report/verification/commit milestone before proceeding and check usage.

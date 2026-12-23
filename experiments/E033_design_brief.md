# E033 design brief: source and manuscript-image audit of the r/m prediction signal

2026-09-20. Design only, not frozen or run. E032 passed its bounded development criteria. It shows recurring spelling/layout predictability, not allograph identity. Do not extend the model family or retune E032 smoothing on these outcomes.

## Plain-language explanation

The model does a little better when it knows a word is last on a line. Before interpreting that as two shapes of one letter, we should inspect actual manuscript examples. Are the two transcriptions reading the same marks? Are word and line endings clear? Do the marks look like ordinary letters, extended strokes or possible abbreviations? Images can clarify those questions; appearance alone cannot assign a sound or identify Hebrew.

## Proposed bounded audit

Use only physical training groups and E032's preserved source-locus records. Audit the image-access/folio-coordinate metadata first. Freeze an explicit small case-selection algorithm and case list before inspecting new images. Include both favorable and unfavorable predictive examples, matched r/m examples sharing a literal base where available, both line positions, and neutral/source-disagreement controls. No E031 outcome-selected stratum filter as a representative sample. The display should retain entire original token and enough line context to judge segmentation. Preserve exact source spellings, coordinates and unresolved readings.

The consistently negative physical group f24 is a mandatory failure-review stratum; do not silently drop it, alter eligibility or relabel endings. A score-ranked case panel is an ascertainment-biased diagnostic, not an unbiased prevalence sample. Include a separately deterministic score-independent comparison panel with its sampling frame explicitly frozen. Selection size and coverage gates should be set after metadata-only inventory, before new image inspection. Do not substitute easier cases if selected loci cannot be localized; report those failures.

Confirm source-image provenance and permissible reuse before copying or distributing images. Reuse project-pinned Yale metadata and existing local cache where applicable; store new source bytes/checksums/crops only inside VoynichAI. Record resolution and crop transformations; no AI-reconstructed characters or sharpened shapes treated as original evidence. Whole-page observations must remain within training pages. No validation/test source text analysis and no hidden holdout reassignment.

Assess source agreement, visible token separation, line-end status, canonical-unit ambiguity, damage/overlap and whether a confident visual reading is possible. Distinguish observation from tentative glyph interpretation. We already know E032 scores; do not call this blinded adjudication. Independent paleographic review would remain necessary for a shared-letter or abbreviation claim. Botanical identities and sound assignments are out of scope.

## Decision and preservation

If image/source ambiguity explains selected failures or successes, register a new transcription-sensitivity experiment with original data retained. If the source readings are clear, retain that evidence and plan a separately registered mechanism comparison (including line-end abbreviation/flourish and distinct-sign alternatives). Neither outcome grants a language reading. A global line rule on previously unseen bases is also untested by E032 and must be treated as a new study, not an unreported model revision.

Freeze E033 only after the image metadata and case-selection feasibility audit; do not launch an open-ended manual decipherment search. Expected small local work and bounded image downloads, no model training, GPU or Azure. Notify if actual acquisition/runtime materially exceeds a short session. E029 generator lineage remains preserved/deferred; H010/H011 remain separate gated branches. Prior results and the E032 development folds remain discovery material, not independent confirmation.

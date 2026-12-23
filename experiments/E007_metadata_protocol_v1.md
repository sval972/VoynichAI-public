# E007: training metadata provenance and comparison support

Version 1.0, frozen 2026-09-19 before support outcomes. Local prospective protocol, not external preregistration. Source-definition inspection has occurred; no E007 cross-tab or residual outcomes have been inspected.

## Plain-language explanation

We will check how pages are labeled and how much independent material each label combination contains. A hundred lines from one leaf are not a hundred separate examples of a writing hand. We will look for comparisons in which one label changes while the others stay the same, and explicitly report combinations that are too small or absent. This audits what we can ask of the data; it does not test a translation or explain why a label predicts text.

## Sources and scope

Use the five pinned native source files and existing JSONL. Filter to the original main-train partition before metadata aggregation. Audit metadata for all five witnesses; character/token support only for the six unchanged E003 ZL/IT eligible policies. Do not inspect E006 token losses, refit models, tune parameters or inspect validation/test outcomes. Existing numerical files may be read for hashes and registered coverage totals only.

Primary source definitions: pinned IVTFF document 2.0.2, table 6 and sections 5.8/6.3/6.8; source headers. H denotes Davis hand attribution, C the distinct Currier hand attribution, L Currier A/B classification, and I illustration category. Preserve codes and treat these as attributed annotations, not language or topic identities. I values A/B/C/H/P/S/T/Z mean astronomical/biological/cosmological/herbal/pharmaceutical/marginal-stars/text-only/zodiac categories. Source variables not in this focus remain preserved in the raw audit.

Independently replay page declarations and actual text tags in training loci from original source bytes. Compare all resulting page/effective dictionaries with the existing parser. Preserve per-field origin (page declaration, current/prior locus tag, absent, or unresolved @). Page headers reset state. A text tag applies from its own locus until replaced/end of page. Skip free-text comments when recognizing text tags. Flag conflicting duplicate declarations/tags, invalid overrides and undocumented effective values; do not silently correct the corpus.

## Outputs

1. All-five-witness metadata-only locus inventory with source hash, original source line, page/folio/fold, raw page declarations, effective values, known/missing/unset/undocumented state and origin. No manuscript text export is necessary. Preserve raw page headers and replay discrepancies. Stop interpretation on a replay discrepancy.
2. Source coverage and per-field known/missing/unset/undocumented support, counting loci, unique pages and physical-folio groups. Export annotation changes and mixed-label pages/folios. A folio may occur in multiple cells; cell counts are not independent and must not be summed as unique folios.
3. All 10 witness pairs: shared-page declaration equality and equality of observed effective-value sets, plus shared-locus effective-value agreement for H/C/L/I. Include agreement denominators and all discrepancies. Effective-set differences can reflect unequal locus coverage, not conflicting annotation decisions. Metadata agreement can arise from shared standardization; witnesses are not independent label validators.
4. All six eligible views: every locus's eligibility/exclusion reasons and token/character counts for eligible loci. Build the H × L × I cube, including all 80 documented combinations plus any actually observed unknown states. Record unique pages, physical folios, fold group lists, loci, tokens and codepoint counts. Summarize eligible coverage by field and group. Keep C separate as a supplementary attribution variable, not a replacement for H.
5. Enumerate every documented comparison varying exactly one of H/L/I while holding the other two fixed: 480 per view. Remove groups shared between the two cells from both arms before assessing support. A pair passes the descriptive gate only if each remaining arm has at least five distinct folio groups represented in at least three of the five development folds. Save all group identities, shared-group removals and fold counts; report empty cells and failed gates. This is a planning rule, not a power calculation, independence guarantee, causal identification or permission to open holdouts.

Report all passing pairs, including whether the exact comparison passes each witness/policy. No pair is selected using residuals, effect sizes or significance. No classifiers, conditional loss tables, p-values, merged unknown categories, hierarchy changes or post-outcome threshold changes.

## Correctness, preservation and resource plan

Tests: page resets, inherited/current tags, unresolved and explicitly cleared values, free-comment isolation, duplicate/conflicting override handling, refusal of nontrain input, multiple records on one folio count once, unknown-state separation, complete empty cells, shared-folio removal and exact five-group/three-fold gate edge cases. Verify tables independently from saved row inventories, all coverage totals against E005/E006 support, original source/protocol/code/result/report hashes, and matching IT views.

CPU target under one minute, expected outputs below 30 MB. No GPU/Azure or extended machine-bound job. Refuse overwriting result directories. Keep existing parser/experiments/reports unchanged; stop if source replay disagrees, preserve the diagnostic and version any necessary repair separately.

## Representation inventory and decision

Create a source-linked qualitative inventory of EVA codepoints, native Currier/v101, and STA1 as candidate units. No corpus conversion, token merging, outcome comparison or claim of true glyph identity in E007. Record atomic-tokenization and round-trip requirements before future implementations; family coarsening loses distinctions and cannot be described as a bijection. Do not ingest another full-corpus transcription here.

Complete the bounded support audit and write a report with a plain-language explanation, source definitions, conflicts/missingness, exact supported/unsupported comparisons, limits and next decision. A separate frozen protocol is required before residual stratification. Independent glyph/boundary annotation, historical prediction benchmarking and primary-literature novelty review remain open. No causal hand/language inference or decipherment claim.

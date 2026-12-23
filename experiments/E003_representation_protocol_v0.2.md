# E003: representation and spacing robustness, prospective plan v0.2

Created 2026-09-19 after the E002 training pilot. Status: frozen before E003 numeric results. Supersedes v0.1 prospectively; original file preserved. This is a follow-up motivated by observed selection differences, not a preregistration made before E002.

Question: how much of the edge-length estimate depends on apparent-space policy and witness selection?

Use only the frozen training split. ZL and IT remain separate. Retain raw data and all E002 exclusions except that uncertain spaces alone may be resolved under an explicitly named sensitivity. Continue to exclude alternative readings, illegibility, ligatures/rare codes, drawing interruptions, truncation, linked fragments, and non-P0/P1 loci. Do not remove individual tokens or silently select the first listed reading.

Views, all reported:

1. `strict-v1`: exactly E002 eligibility and tokenization.
2. `uncertain-split-v1`: convert every uncertain space to a token boundary after annotation parsing; require >=3 resulting complete tokens.
3. `uncertain-join-v1`: remove every uncertain space after annotation parsing; require >=3 resulting complete tokens.

Validate split/join transformations with synthetic fixtures containing uncertain spaces adjacent to annotations. Flag any ambiguous implementation case instead of guessing. No other source symbols may change.

For every view/witness report retained/excluded loci, pages/groups, tokens, mean first/interior/last length, and both line-weighted contrasts. Report estimates on each view's eligible set and on the common intersection of loci across all three policies; this separates coverage effects from resegmentation effects. Also use the ZL/IT shared-locus intersection without pooling witnesses. Report per-locus effect changes and full distributions of changes rather than selected examples. Do not compute per-locus significance.

Use 2,000 folio bootstrap resamples with fixed seed 20260923 for descriptive paired differences between policies on common loci. Retain repeated sampled groups with multiplicity. Report sparse strata and absent paragraph markers as unknown role. No confirmatory p-value family is specified: this is a measurement sensitivity analysis, and new significance tests require an amended plan before viewing those results.

Interpretation rules: persistent signs on common loci support measurement robustness within these views; attenuation/sign changes narrow the claim. Differences on unmatched sets alone may be coverage artifacts. Any finding still measures EVA codepoints, not recovered glyphs, sounds, or semantics. A sourced alternative unit mapping is a separate follow-up, not an ad-hoc way to improve agreement.

Image audit plan: select a reproducible sample of training loci with large policy or witness disagreements plus randomly chosen agreement controls. Selection can use training measurements only. Verify canvas-to-folio mappings before obtaining page images/crops. Save original images, provenance, coordinates, and competing annotations. Do not train a vision model until this small manual audit establishes useful labels.

Outputs: versioned protocol and code hashes, eligibility/line CSV, result JSON, concise interpretation, and explicit next decision. CPU budget: target minutes, no GPU/Azure. Notify the user before any unexpectedly prolonged run. Preserve E002 results unchanged.

## Prospective clarification before execution (2026-09-19)

The strict policy excludes every uncertain space. Consequently, the intersection of all three policies contains no uncertain spaces, and its within-witness policy differences must be exactly zero. Report this as a transformation control, not empirical evidence of insensitivity. The informative paired spacing estimate is split minus join on the intersection of those two policies (also separately on its subset with at least one uncertain boundary). Report all three-policy common-set means as originally planned, plus this informative two-policy comparison.

For each policy, report paired IT-minus-ZL differences on common eligible loci, without merging witnesses. Bootstrap the line-weighted paired mean using 2,000 whole-folio resamples, seed 20260923; report per-locus deltas and quantiles. Bootstrap intervals describe resampling stability, not a causal effect or manuscript-wide inference. All comparisons are descriptive with no p-values.

Strict-v1 must reproduce E002 eligibility and both observed effects to numerical tolerance before any new result is interpreted. Keep E002 data, code, protocol and result hashes unchanged. Derive new tokens from the parser's explicit segments/boundaries; recheck supported symbols and >=3 tokens after transformation. Do not clear non-spacing exclusions when recalculating dependent eligibility flags.

For an initial image-audit queue, select the ten largest maximum absolute endpoint split/join changes in ZL (ties by locus ID), the ten largest ZL/IT strict shared-locus differences, and ten strict shared-locus exact-text agreement controls sampled with seed 20260924. Selection is intentionally enriched for discrepancies and cannot estimate error prevalence. Save every selected raw reading and ranking reason. Image acquisition is a separate audited stage; the queue alone is not validation.

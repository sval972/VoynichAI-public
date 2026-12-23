# E014: abbreviation variant placement conditional on word identity, v1

Frozen 2026-09-19 after E013 commit d4aa96d, before inspecting conditional-cell support or randomization outcomes. E014 draft remains preserved.

## Plain-language explanation

The historical abbreviation control shows stronger neighboring-edge association before expansion. Perhaps ordinary word sequences plus their usual abbreviated forms explain that effect. Keep every expanded word in its original position, and move abbreviated variants only between occurrences of that same expanded word. Compare the observed edge association with these reassigned versions. Repeat with moves restricted to the same original page occurrence.

## Fixed data and two reference schemes

Use E013's 59,158 accepted source records in source order, their 11,347 runs and 47,811 adjacent pairs. No new parsing policy, eligibility change, source download, model, Voynich text or holdout access. Preserve E013's exact resolved Unicode codepoints and source page-event paths.

W: cells group by exact expanded token string across the selected work.
WP: cells group by exact expanded token string and original page-event occurrence, not merely printed page label.

Order cells lexicographically by (SHA-256 of expanded UTF-8 string, page-event path or empty string). Check that distinct expanded strings have distinct hashes. Within cells preserve original source-order occurrence indices. A full-variant mutable cell has at least two distinct abbreviated token strings. Endpoint-mutable cells have at least two distinct (first,last) codepoint pairs. Save both inventories, all immutable/singleton cells and original counts; do not drop cells from the analyzed text.

Prospective per-scheme support gate: at least 100 endpoint-mutable cells, 1,000 occurrences in those cells, and 1,000 original adjacent pairs whose relevant left-final or right-initial endpoint can vary in its cell. If a scheme fails, preserve the full support inventory and omit its randomizations; do not relax the gate or replace it. Gates establish practical perturbation support, not independent historical samples.

## Assignment and endpoint

For each passing scheme generate exactly 200 references, indices 0..199. RNG is seeded('E014-variant-v1', pinned E012 XML SHA-256, scheme, reference index). Visit full-variant mutable cells in the fixed order; shuffle their complete donor occurrence-index list with Fisher-Yates and assign donor facs tokens to recipients in original order. Immutable cells retain their own values and consume no RNG draws. Retain whole tokens, not independently sampled endpoints. Store donor indices for every mutable recipient, enough to reconstruct the entire assignment.

This preserves exact expanded sequence, global abbreviated token frequencies, and all source-cell abbreviated form counts. WP additionally preserves each page occurrence's token multiset. It intentionally changes associations with neighboring tokens and line/word positions inside each cell. Original run boundaries and eligibility remain fixed. Distinct marker locations or codepoint lengths travel with the complete donor word; no new word is generated.

Primary endpoint: raw plugin MI between final abbreviated codepoint and next initial abbreviated codepoint over the fixed 47,811 pairs. Expanded MI is constant and must reproduce E013's 0.056457852760539835; observed abbreviated MI must reproduce E013's 0.08460865416512726. Do not substitute E013's separately corrected endpoint. Save every reference joint table, raw MI, MI-minus-constant-expanded value, and complete reconstructable assignments.

Report mean, sample SD, MC standard error of reference mean, minimum/maximum and linearly interpolated 2.5/97.5 reference percentiles. Report observed minus reference mean and observed-minus-expanded versus mean-reference-minus-expanded. Reference percentiles are not population confidence intervals. No p-value or multiple-testing claim. Direction is not preregistered; this is an exploratory mechanism diagnostic with a frozen computation. No seed, statistic or scheme selection by results.

Interpretation: resemblance to the references would show that this endpoint alone does not require context-specific variant placement beyond the conditioning scheme. A residual difference could reflect placement, position, length, unmodeled source structure or editorial choices; it would not identify grammar or a causal historical mechanism. W leaves page-level variation uncontrolled; WP leaves line-level/positional variation uncontrolled. Neither tests semantic content, generalizes to all abbreviation systems or compares directly to Voynich.

## Checks and operations

Tests cover deterministic donor permutations, exact cell/vocabulary preservation, full-token dependence, immutable cells, distinct page occurrences despite equal printed labels, relevant endpoint support, empty/one-word runs, entropy identities and reference quantiles. Independent verification reconstructs grouping/support from saved E013 data, uses indexed shuffle replay and a separate MI entropy identity, checks every assignment/table/reference and prior artifact hashes. Preserve any failure before changing a numerical result.

Expected CPU a few minutes plus verification; no GPU or Azure. Save compact binary donor indices with explicit little-endian format and recipient-order manifest, plus source-cell inventories and tables; expected tens of MB. Do not start background training. Complete accessible report, preservation seal, live state and local commit before another experiment or budget stop.

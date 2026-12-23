# E1360 — Shared word counts at supplied glyph lengths

Cycle 57 block 5. Freeze before opening numerical endpoints for this comparison.

## Bounded decision

1. Test E1129's fixed shared versus independent word counts conditional on the full vector of glyph lengths. This distinguishes a dependence advantage carried by the length vector from a gain in predicting word counts at those lengths. Selected.
2. Refit physical-group extent or compare sharing strengths. E1129 and E1160 already constrain within-group versus fold sharing; leave their scopes closed and park tuning.
3. Test word-wrap using measured page widths. E1145 used typed lengths; a new physical test needs justified geometry and exposure checks. Park for this block.

## Conditional score

Reuse E1129: excess X = K − 3 has a Poisson rate with Gamma(shape 2, rate 2/mean) prior. INDEPENDENT redraws the rate per line. SHARED draws it once per manuscript group. Both reuse the identical conditional glyph-length law given X. For each supplied N, E1358's WORD curve is Q(X | N) under INDEPENDENT. Bayes' rule gives the line likelihood factor Q(X | N)/NB2(X), proportional to the frozen likelihood of N given X. Multiply these factors by the respective joint X prior. To integrate the shared denominator, convolve the finite vectors Q(X | N)/[NB2(X) X!] in log space and apply Gamma moments with rate updated by the number of lines. The result is the exact SHARED/INDEPENDENT likelihood ratio for the length vector. Subtract its log from the E1129 joint count gain to obtain the conditional word-count gain. Retain all compatible X from zero to N−3. This uses the lengths of the whole group at prediction time.

Primary summary is equal-group bits per line, 2,000 paired group bootstrap draws with seeds 1360000 and 1360001. Retain singleton groups with exact zero. Label SHARED_CONDITIONAL_ADVANTAGE if both conditional means exceed .05 and both lower endpoints exceed zero. Mirror for INDEPENDENT_CONDITIONAL_ADVANTAGE. Label CONDITIONAL_GAIN_SMALL only if both ranges lie inside [−.05,.05]. Otherwise UNRESOLVED. Separately report marginal length and complete joint gains and retain sign disagreements. A positive conditional gain supports residual dependence under this pair of laws. It does not establish word boundaries as linguistic units, nor exclude a physical cause beyond the supplied length.

## Inputs and verification

Bind two E1129 group summaries, ten E1128 fit packets, and the separate E1358 numeric curve outputs (producer uses producer, auditor uses auditor). These 14 previously sealed files admit 13 verified reads per phase. Check exact line indices against folds and group membership, per-group line/glyph totals and per-group E1129 joint scores. No historic verifier reruns. Numerator audit uses the closed Gamma factorial formula versus producer sequential predictive NB; denominator audit uses the E1180 balanced polynomial implementation versus the E1180 sequential implementation. Verify by exhaustive rational probabilities on invented two-line support and exact singleton cancellation. No fits, generated lines, source retrieval, page reading, raw texts or protected data. Phase cap 60 seconds and 16 MiB per decoded input, with exclusive start, journal, result and receipt. Retain partials and retire remaining passes after failure.

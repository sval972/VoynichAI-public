# E1373 — Can one sharing strength match two pair moments?

Cycle 60 block 3. Freeze before archive or derived TRAIN reads.

## Decision

E1372's fixed edit-family generator overproduced literal repeats and excess concentration. A smaller mixture weight might address both, or the frozen substitution kernel might tie literal repetition and substitution together at an incompatible ratio. Test a necessary condition that distinguishes these cases across all strengths. Park a parameter sweep, another simulation, and changing the kernel before the decision.

## Frozen calculation

Use E1372's exact projection, slots, known masks, vocabulary fits and group weights. For each pair of known slots, let P0 be the vector of literal equality and one-substitution probabilities under two independent base words. Let P1 be the same vector when both words come from a common anchor through the frozen E1371 reversible kernel. Stationarity makes either mixed draw (one base, one kernel) have P0. At strength rho, the expected vector is P0 + rho squared times (P1 minus P0). Multiply by the number of known pairs and divide by all tail pairs, then average groups equally. There is one common strength across the lines and folds of a witness. Every strength maps onto one line segment.

Compare with E1372's observed raw repeat and substitution rates using two glyph-pair events per 1,000 tail pairs as the practical margin for each coordinate. Compute both strength intervals and the smallest possible maximum absolute discrepancy over the entire segment, using endpoints and intersections of signed affine errors. No strength is adopted. Quantify sensitivity by recomputing the minimum discrepancy for 2,000 paired group resamples per view, seeds 1373000/1, with fitted kernels fixed. BOTH_INCOMPATIBLE requires the point minimum and lower resampling endpoint above two in both views. BOTH_WITHIN_MARGIN requires both point minima and upper endpoints at most two. Otherwise UNRESOLVED. Report point interval overlap separately. An overlap would be necessary for matching these means, with no implication for concentration, cohort calibration, predictive score or the original E1372 generation decision.

## Inputs and audit

One pass per phase over each exact E1165 TRAIN frame and the matching E1372 numeric output. Verify projected identities through fixed original membership and reproduce observed group counts. Rebuild the frozen kernel independently, test moments by exhaustive rational enumeration on invented examples, and audit the segment solver by feasibility bisection and the resampling independently. Reuse the original fit code with the same outside-fold boundaries. No new spelling model, generated cohorts, raw/protected text, old verifier replay, external retrieval, images or page reading. Retain group endpoint coefficients without spellings. Cap phases at 60 seconds and combined output at 8 MiB. Preserve failures and retire unused slots on error.

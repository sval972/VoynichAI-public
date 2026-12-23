# E1389 — Predict the next opening glyph without a supplied choice

Cycle 63 block 4. Freeze before new reads of the sealed TRAIN numeric ledgers.

## Bounded decision

1. Test whether the equal-count B interaction helps predict a full-alphabet
   opening glyph, beyond an equally budgeted shared interaction and a receiving
   marginal baseline. Select. This is a different predictive target from the
   fixed two-glyph choices of E1387 and E1388.
2. Park new donor matching grids on the original choice endpoint.
3. Park a new holdout. The receiving annotation and input scopes are TRAIN.

E128 established a compact boundary prediction. E1317 considered sharing whole
spelling profiles, and E1323 fit class sign weights at broad boundary roles in
a different complete-line model. The comparison here gives every rival the
same B ending and opening marginals, preserves the E1388 interaction samples,
and withholds the identity and candidate set of the opening glyph.

## Frozen probability laws

Use the original E1387 literal alphabet, line roles and held-out folds. Score
every within-line boundary in known Currier B groups, including boundaries
without an eligible E1387 swap. Supply the previous ending and receiving role.
For each fold and role compute B ending and opening frequency vectors on all
out-of-fold B donor boundaries, with half-count smoothing per glyph. These
vectors are identical in every law and no test-fold counts enter them.

Reconstruct the 32 equal role budgets and samples of E1388. Verify every
sample digest before its fit. Interaction weights in OWN and OTHER are the
sampled B and A count tables, respectively, plus one half per cell. SHARED
uses the arithmetic mean of the two count tables plus one half per cell,
with the same total weight and both cohorts contributing. For each interaction
table find the positive joint table obtained by multiplicative row and column
scaling to the common B marginals. The resulting row conditional predicts
the opening glyph. MARGINAL uses the common B opening frequencies for every
ending. Fit no strengths. Use iterative scaling to a maximum relative margin
error of 1e-11, with at most 2,000 cycles. Verify unchanged cross-product odds
and normalized predictions independently. Average log scores across the 32
fixed donor samples, not their probabilities.

## Gates and outcomes

Before fitting either view require all five folds, at least 1,000 B boundaries
in ten B groups, and the original E1388 donor minimum in each role and fold.
Primary contrasts are OWN minus SHARED and OWN minus MARGINAL in bits per
boundary, equal physical-group weights. Use 2,000 paired group resamples with
seeds 1389000/1. OWN_ADVANTAGE requires both contrasts >.01 with lower bounds
above zero in both views. SHARED_SUFFICIENT requires both OWN minus SHARED
ranges within [-.01,.01] and both SHARED minus MARGINAL gains >.01 with lower
bounds above zero. SHARED_ADVANTAGE uses the mirrored OWN-versus-SHARED result
and positive SHARED minus MARGINAL. Otherwise UNRESOLVED. Keep all contrasts,
including OTHER against MARGINAL. For OWN versus SHARED split the gain into
predicting the q flag and predicting the actual glyph conditional on that flag.
This is diagnostic and supplies no q flag to the primary models.

## Scope and verification

Four passes total, one on each corresponding phase-specific E1387 and E1388
derived numeric archive per phase. Preserve identities through existing sealed
sources, scoring denominators, fit and sample digests, and group sums. Producer
scales the table directly. Auditor solves for column weights with conditional
row normalization and verifies every calibrated joint table by its margins
and odds. Source-free fixtures verify marginal equality, uniform dependence,
row/column invariance, normalization and the flag decomposition. CPU cap 90
seconds per phase and 4 MiB per decoded file and output. Preserve failures and
retire unused passes. No original frames, raw, protected, images, retrieval,
publication or older verifier runs. No historical or language attribution.

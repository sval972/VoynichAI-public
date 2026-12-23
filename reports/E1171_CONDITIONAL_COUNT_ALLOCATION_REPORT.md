# E1171 — No robust conditional count-allocation mismatch

31 October2026 cycle17block4. COMPLETE/NO_SAME_DIRECTION_ALLOCATION_MISMATCH;
independent count-tally/dispersion/RNG audit PASS. Adaptive TRAIN only.

## Plain-language account

**Question.** Does the previously useful shared leaf-rate model distribute the
leaf's word total among its lines with the right amount of variation? **Approach.**
Give the unchanged model each leaf's actual number of lines and total excess
word count. Generate its conditional allocations, retaining all original leaves
and count limits. Compare actual variation with a frozen reference envelope and
practical margin in both transcriptions. **Finding.** Neither view is flagged.
IT lies within its envelope. ZL is slightly above its envelope but misses the
required practical gap. **Why it matters.** The old relative count advantage
does not meet an absolute-fit obstruction from this diagnostic. The homogeneous
count component remains a viable bounded baseline; no rate or prior was retuned.
**Limitations.** Compatibility is not model acceptance, equivalence or proof of
physical word events. Related transcriptions, adaptive use, supplied totals and
strict selection remain. The test does not settle layout, language or meaning.
No certified intermediate breakthrough. **Next step.** Do not spend reserved
data or tune count dispersion after this non-flag. Return to a distinct word-
production question: check whether a current word's initial glyph predicts
later internal glyphs beyond matched recent-context memory, including unfamiliar
spellings. Check completed word/position/prefix/part tests before registration.

## What was tested

[Protocol](../experiments/E1171_CONDITIONAL_COUNT_ALLOCATION_PROTOCOL.md), packet
b9f9d1acc2. Existing X=K−3 independent Poisson events with a shared leaf rate
imply a multinomial allocation given the leaf total S and line opportunities N.
Every prior or mixture on that rate cancels. The additional selected upper bound
K<=64 was imposed by exact rejection conditioning. This tests the unchanged
law's common consequence, not a new count family, reset scope or strength.
Unknown selection effects beyond those count bounds are not modeled.

For nondegenerate leaves Q=(N sumX²−S²)/(S(N−1)); T is the equally weighted
mean of Q−1 over all original leaves. Singleton/zero-total leaves contribute0
in both original and reference, remain in all denominators, and are labeled.
Untruncated homogeneous allocations have expected Q=1. The actual capped
conditional reference, rather than that approximation, determines the envelope.

|View|All groups/lines|Nondegenerate groups/lines|Observed T|Reference median|2.5–97.5% envelope|Observed−median|Flag|
|---|---|---|---:|---:|---|---:|---|
|ZL_EVA|43/682|42/681|0.182588375|−0.003906331|[−0.157346539,0.177061646]|0.186494705|NOT_FLAGGED|
|IT_EVA|45/1575|44/1574|−0.012020006|−0.002911252|[−0.112044806,0.123433793]|−0.009108755|NOT_FLAGGED|

ZL is **outside** the upper envelope, not inside or shown equivalent. Its gap
0.186495 is below the frozen0.20 threshold, so the conjunction fails. IT is
inside and has a small negative gap. No change to the margin, source, count
offset, weight or favorable-view criterion follows. Degenerate groups are
ZLf23 and ITf38; their single lines and zero residual convention remain.

## Verification, resources and exposure

Six scientific checks pass: exact tiny allocation probabilities and cap
conditioning; exhaustive integer-label tallies and expected residual0; balanced,
burst and degenerate cases; rational quantile/margin/conjunction boundaries;
group/fold/source/TRAIN restrictions; real exclusive-marker and metadata checks.
Independent arithmetic centers every count using Fractions rather than the
producer's integer sum-of-squares formula. Counter tallies replace bincount.
All accepted count vectors, exact scores, rejected-proposal ledgers and final
PCG64states agree. Shared NumPy PRNG is explicit, not independent historical
evidence. All3998cohorts/175912leaf allocations/4511743line counts checked.
Native cap rejections0; no censor, skipped group, restart, changed seed or repair.

Producer24.423s/auditor36.598s, below300s/128MiB. Two new minimal E1155TRAIN
frame passes per phase, four total, consumed and closed0. One compressed read/
hash/decompression per source/phase; no closure third source hash. Only scalar K
and original identity/split fields used; length arrays did not enter features.
Old E1155/E1163/E1170passes remain closed. Known-SHA history UNKNOWN plus manual
completed review does not establish first use. All2257lines/88groups/folds and
separate witnesses remain, no new fit, raw teacher, original E007/E030, image,
protected VAL/FINAL/providerTEST, STA, external request, cloud or contact.

E1129/E1160/E1161relative gains, E1162failed segmentation robustness,
E1115negative ordering and E1143spelling-generation failures remain unchanged.
This allocation endpoint/cohort/offset/statistic/margin grid is CLOSED; no
further count-family, page/reset, variance, weighting or threshold rescue. No
claim that the whole text generator now fits. Continue the research objective.

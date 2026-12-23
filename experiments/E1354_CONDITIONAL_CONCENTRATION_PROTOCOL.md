# E1354 — Does supplied local composition retain line repeat concentration?

4 November 2026. Cycle 56 block 4. Freeze before new input passes.

E1347 found a within-line concentration deficit in two free
generators. E1350 found an excess in matched Voynich TRAIN lines.
E1353 left transport to reused groups unresolved. E1137 measured
cross-line exact word recurrence under supplied local composition,
and E1173 measured repeated phrases across lines. This study asks
whether those same conditional surrogates also retain the excess
of exact repeats within individual lines after accounting for
group vocabulary and length. This separates sufficiency of the
supplied short transition counts from a residual requirement for
this observable. It does not predict the transition counts.

Use the exact two E1165 TRAIN frames and all 390 E1137 sealed
checkpoints from E1173. Verify all admitted identities, original
first glyphs, character totals, word counts and exact order-two
local transition counts for every archived line. No resampling or
new model fit. Omit the first word from each observed and surrogate
line. Keep all remaining unordered within-line word pairs.
The first word can change under the reference, so the tail glyph
counts may differ even though total line glyph counts agree.

For each group and observed or surrogate cohort, pool its own tail
words by exact codepoint length. The expected repeat count for a
same-length pair is the match probability under two draws without
replacement from that group's pool. Unequal lengths contribute zero.
Record same-length opportunity counts and use all unordered tail
pairs as the denominator. It is fixed by the supplied word counts.
Use equal physical-group weighting of observed, expected, and
observed-minus-expected rates per 1,000 pairs. No exclusion of
deterministic or single-line groups.

Require at least ten groups with a varying concentration residual
across the 39 saved cohorts and at least 1,000 tail pair
opportunities in those groups per reading. Otherwise report
support only. Use the fixed central 95% cohort interval and median.
First require a positive observed concentration above one per
1,000 pairs in both readings. Flag a surrogate shortfall if both
observed residuals exceed their envelopes and medians by more than
one per 1,000. Flag overproduction symmetrically. If both observed
residuals are inside their envelopes and within one per 1,000 of
their medians, report consistency with this conditional reference.
Otherwise unresolved. Raw and expected counts are descriptive.
The finite interval does not establish equivalence, model adequacy
or an independent manuscript confirmation.

One checksum-verified pass per frame and generated checkpoint
per phase, 392 exact passes per phase. Both literal frame histories
were unknown within coverage and reconciled with E1165 and E1173.
The checkpoint hashes come from the unchanged E1173 inventory.
No old sampler, nested verification, raw, protected, image,
historical or external input. Save numeric aggregates and source
read journals. Local CPU, expected under 60 seconds per phase,
300-second and 32 MiB caps, retain original failures and retire
unused passes. No seed, cap, subset or threshold rescue.

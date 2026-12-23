_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1605 — Forecast cross-witness disagreement without knowing an edit occurs

E1604's positive neighbor-context component is conditional on being told
one edit occurred. The new endpoint is whether the counterpart word has
any different literal spelling at a previously certified span. A productive
sign-level difference can generalize to source words never seen in paired
fitting. A word-specific propensity can help familiar forms. A shared
length/role baseline controls major observed differences.

Read the exact phase-matched E1603 result and E008 conversion once per
phase. Their recorded source histories and authored E008/E1588/E1603
closures establish identical derived TRAIN scope. Preserve all exact
source and group identities and revalidate every saved universal
correspondence from its candidate count and line fingerprint. No old
external source or protected access. Use all 4,855 universal spans,
including 4,665 unchanged, 169 one-edit and 21 multi-edit positions.
Literal spelling must use the common fixed lowercase alphabet. Preserve
each witness's own role, literal and grouped lengths. The prediction is
conditional on certified correspondence, which itself depends on both
recordings. It does not identify a word division or inspect raw ink.

## Matched forecasts

Predict CHANGED versus UNCHANGED in both directions, supplying the source
spelling, its role among retained tail words, and its literal and grouped
lengths. Train every value outside the query physical fold. SHAPE gives
binary probabilities in the exact role and length triple, with eight
pseudo-events from the half-count-smoothed pooled rate. WORD uses the
observed whole-source-type change frequency with eight SHAPE pseudo-events.
Unseen word types fall back exactly to SHAPE.

PROFILE starts with SHAPE. For each outcome multiply by a product of
single-letter weights conditioned on the outcome and the same shape,
separately by first/body/last/only positions within the word. Estimate the
letter probabilities with eight pseudo-events from each outcome's pooled
slot-role table, with a half count per alphabet symbol. Normalize the
two resulting weights exactly. This is a discriminative source-sign
profile with an explicit conditional product assumption. It need not
generate a source spelling with a supplied grouped length. All models
predict a complete binary event and use the same underlying cohorts.
Multiple edits contribute to CHANGED. The target spelling and edit size,
type or position are never forecast or supplied.

## Gates and decisions

Both directions require at least 70 changed positions in 15 groups and
30 changed positions with off-fold unseen source spellings in 10 groups.
Unseen here means absent from all paired fitting positions, including
unchanged ones. On nonpass preserve support and all paired identities
without fits or score effects. On pass compare held-fold log2 probability
of the actual event in ALL, CHANGED and NOVEL_CHANGED. UNCHANGED is a
separate diagnostic. Use equal physical-group weighting and 2,000 fixed
group resamples, seed 1605000 plus ten times direction index plus channel
index. PRODUCTIVE requires PROFILE over both alternatives in all three
primary channels and both directions with mean gains greater than .005,
.03 and .03 bits respectively, and all lower endpoints above 1e-10.
WORD_LOOKUP requires WORD over both alternatives on ALL and CHANGED by
the same rule in both directions and an upper PROFILE−SHAPE endpoint
at most .03 on NOVEL_CHANGED in both. Else unresolved. Related source
directions and adaptive TRAIN use do not constitute independent replication.

Verify exact binary normalization and absent-type equality with SHAPE,
actual two compressed formats, all span counts, role conservation,
fold isolation, known-answer transfer and full saved audit candidate.
Expected below one minute per phase. Hard caps 180 seconds, 512 MiB,
16 MiB result and 4 MiB progress. Four exact derived TRAIN passes. No
native retry, retuning, one-direction rescue or language inference.

# E1237 — Cross-score two recorded masks on the same glyph string

Cycle 33 block 5. See
[the decision packet](20261104_CYCLE33_PAIRED_CUT_DECISION.md).
Freeze before opening the study inputs.

Retain the E1182 source exclusions and codebook. Join admitted
lines on exact page and locus, requiring matching physical group
and fold and identical full grouped glyph sequences after removing
spaces. Preserve source identities, exclusions and all dispositions.
No fuzzy matching, correction or renumbering. Keep same-mask lines
for fitting and restrict scored query pairs to different recorded
masks. The two training sets contain the same physical lines,
grouped strings and folds, with only their recorded cuts different.

Before fitting require 30 disputed pairs in at least 10 groups
and at least 100 matched pairs and 20 disputed pairs in every
off-fold training set. Otherwise UNASSESSABLE_PAIRED_SUPPORT and
no scoring. Keep the complete join ledger in either outcome.

Fit the same pooled forward law, half-count and common opening
rule separately to each witness's masks, holding out physical
groups. Score both query masks given the same glyph string, each
conditional on its own recorded count. Count-conditioned placement
scores can be contrasted even when counts differ. They are not
odds between alternatives in one probability space. The primary
contrast is the ZL-fitted preference for the ZL over IT mask
minus the same preference under the IT fit, in bits per pair.
Use equal group weight and 2,000 draws with seed 1237000. A mean
above .10 and positive lower limit gives SOURCE_FIT_INTERACTION.
Below −.10 with negative upper limit gives CROSSED_FIT_INTERACTION.
An interval within ±.05 gives PRACTICALLY_EQUIVALENT. Otherwise
UNRESOLVED. Report each fit's relative scores and both counts.

Use one pass per phase on each exact E1165 derived TRAIN frame.
No archive payload other than those frames. Their hash lookups
missed the bounded index, reconciled manually from E1182, E1205
and E1236. Require qualification of exact join, source retention,
support refusal and numeric cross-score agreement. Forecast
under 45 seconds and 16 MiB per phase, caps 300 seconds and
32 MiB. No raw, image, protected or external input and no
reopening. Preserve partial results and retire unused passes
on failure. No finding selects a physical break or identifies
a reading direction, language, or meaning.

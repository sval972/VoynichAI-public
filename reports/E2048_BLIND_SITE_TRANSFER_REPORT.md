# E2048 — Blind replacement cues lose to whole-word probabilities in IT

## In plain language

We tested a method that helped find documented edit sites in a
readable historical edition. In Voynich, we supplied the shorter
word, the widths and the fact that the longer word differs by a
single local replacement. All methods predicted the location
of that relationship. The baseline already knew the probabilities
of possible longer words. The replacement cue made forecasts worse
in both IT readings, and both ZL readings remain uncertain.
Next give the historical comparison a whole-word baseline too.

## Frozen findings

All four comparisons have enough genuinely different sites.
The original 30,633 ZL and 220,169 IT opportunities reconcile,
with 699, 1,043, 4,712 and 6,694 actual replacement-only events.
The respective multiple-word counts are 680, 1,037, 4,677 and
6,677. Several candidate longer words can give one site. The
table keeps only the registered multiple-site cohort.

| Witness and units | Cases / groups | Replacement minus baseline | Insertion minus baseline | Replacement minus insertion |
|---|---:|---:|---:|---:|
| ZL typed | 542 / 25 | −0.012 [−0.032, +0.007] | −0.006 [−0.049, +0.038] | −0.006 [−0.049, +0.037] |
| ZL canonical | 733 / 26 | +0.009 [−0.017, +0.043] | −0.009 [−0.044, +0.024] | +0.018 [−0.025, +0.064] |
| IT typed | 3,847 / 39 | −0.034 [−0.051, −0.016] | −0.018 [−0.048, +0.013] | −0.016 [−0.055, +0.024] |
| IT canonical | 5,336 / 41 | −0.036 [−0.078, −0.011] | +0.009 [−0.028, +0.047] | −0.045 [−0.124, +0.010] |

Values are equal-group bits per multiple-site case, with fixed
95% ranges. Every comparison meets coverage. Replacement
loses to BASE in both IT maps, with all deletion ranges below
−.01 and upper resampling limits below zero. Both ZL comparisons
with BASE stay open. No foil comparison is directional.
The registered outcome is **OPEN** across four panels.

The baseline sums candidate longer-word probabilities by site.
Every model uses the same conditional word law within a site.
A joint (site, spelling) log contrast therefore equals the
same site contrast. The cues use other-fold distinct written
types, subtract the query's contributions, and share the role,
width and donor information in the packed baseline. This exam
supplies the relation between two different observed words.
Their relationship does not establish an actual abbreviation.

## Verification and scope

Both archives agree exactly at
`a69ac54c9814f8d71ab621e897e46ed2e949e114cd25d85b351151c2ad70540d`
under freeze `3199c231fa88bfcc1a83561685d2fb87f15d8aad`.
Independent probability aggregation and the output-only check
verify every original denominator, responsive case, physical
group, deletion and resampling decision. Production and audit
took 22.23 and 265.78 s, both below 133 MiB. The actual run
met the prospective caps. Both exact E008 strict TRAIN passes
close. No protected data, old body, raw transcription, image
or external source entered.

E2046 uses known same-occurrence labels and a rarity baseline.
The current conditional prediction uses native separate
occurrences and a full word baseline. A matched historical
whole-word comparison can test whether the baseline difference
accounts for part of their apparent contrast. No reading or
independently confirmed intermediate breakthrough is established.

[Protocol](../experiments/E2048_BLIND_SITE_TRANSFER_PROTOCOL.md) |
Closure

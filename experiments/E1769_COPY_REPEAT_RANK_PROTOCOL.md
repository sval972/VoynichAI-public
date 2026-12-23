# E1769 — Do disjoint copies repeat the spellings their word law predicts?

## Bounded decision

1. Select the frequency spectrum of repeated spellings.
   E1760 establishes that valid arrangements of disjoint
   copying links can reach observed pair and triple rates.
   E1768 leaves an outer envelope open on four-line rates.
   Word-independent activation still predicts a specific
   mixture for the identities of repeated words. Geometry
   changes the amount of that mixture. A selective reuse
   mechanism can favor different parts of the word spectrum
   even when total recurrence is matched.
2. Park narrower fourth-order tolerances and more link
   geometries. The prior fourth-order ranges stay open at
   their frozen margins. A new statistic must change which
   mechanism can explain the observations.
3. Keep an ordinary-language comparison complementary.
   E1339 tests adjacent exact repetition and E1694 tests
   novelty in a known historical edition. Neither calibrates
   this cross-line spectrum. First establish whether the
   TRAIN endpoint discriminates within the manuscript.

## Exact scope and expectations

One pass per phase over E008 derived TRAIN. SHA history
UNKNOWN within index coverage, manually reconciled with
E008, E1697, E1756–61 and E1768. No historical, protected,
raw, image, outside or older outcome payload. Reuse the
exact common familiar aligned roster and E1761 off-fold
word probabilities conditioned within page, line role and
internal-i class. Keep views separate.

Quantize the off-fold probabilities to integers at 1e−12
resolution and normalize the integer weights. Give every
word a probability-mass rank from zero to one. The rank is
the total probability of words with strictly smaller
individual probability plus half the mass of its own tie
class. Under one draw from p, the expected rank is exactly
one half. Under independent draws, matching has probability
sum(p²), and its rank contribution is sum(p² times rank).

For a cross-line pair linked by copying, matching has
probability one and its expected rank contribution is one
half. Allow each page cell any number of active links
from zero up to the maximum disjoint cross-line matching,
including mixtures. The orientation and placement of
individual links cannot change these expected contributions
when activation is word-independent and all word draws
outside a link are independent. Match the total recurrence
rate within .002 and bound the expected mean rank of a
matching spelling. Use equal-group total match and
rank-weighted match rates before taking their ratio.

## Decisions and verification

Require at least 20 groups, 10,000 eligible pairs and 100
matches. Calculate a sharp fractional hull for the aggregate
copy-count relaxation. Its objective is a ratio of two affine
functions, monotone on each boundary segment, so only band
endpoints and included breakpoints need checking. Independently
certify the conditional weighted totals by the exact linear
dual at the chosen extrema. Report no-link results, all
full/deletion bounds and the signed difference from observed.

An obstruction requires the same direction in both views
and every single-group deletion, with the observed rank more
than .05 outside the attainable interval and pair capacity.
Guard both margins by ±1e−9. A joint pair-capacity failure
is separate. An interval overlap allows this rank statistic
and supplies no simultaneous fit to earlier moments. Related
transcriptions, adaptive TRAIN and the assumed off-fold
word laws limit the inference. No meaning or language
conclusion. Preserve all numeric and support failures.

Qualify exact tie masses, copy rank and paired rank sums,
linear-fractional extrema, hard line-cap geometry, and the
complete invented dual audit before freezing native execution.
Expected under one minute per phase, hard 180 s/512 MiB,
16 MiB result and 4 MiB progress. No retry.

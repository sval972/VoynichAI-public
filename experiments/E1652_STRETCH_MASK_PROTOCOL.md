# E1652 — Forecast complete stretch geometry at matched adjacent marginals

## Input and prediction event

Use only pinned E008 strict derived TRAIN once per phase.
The checksum history search is UNKNOWN. E008, E1624, E1628,
E1643 and E1651 document prior identity and scopes. Keep
original line identities, physical folds and witnesses
separate. Omit actual word one. No prior output payload,
raw, protected, images or outside access.

For each retained word, a binary mask marks literal
positions occupied by either i or e. The prediction gets
only its literal length and role. All stretch positions
and counts are outcomes. The individual i/e labels and
other letters are outside this prediction event.

PIECE uses the exact E1628 ordered width prior and E1624
JOINT complete piece law learned off-fold. Project each
complete piece law to binary occupancy. Its empirical
component counts binary masks and its positive product
background projects each letter distribution to a
Bernoulli probability. Multiply across pieces and sum
over all width plans with their original positive weights.

PAIR uses PIECE's exact position marginals and exact
adjacent joint marginals after summing over width plans.
Use the first marginal and successive conditional pair
probabilities. The first-order chain reproduces those
marginals exactly. RESET uses independent positions with
the same one-position marginals. The laws are positive
on every mask of the supplied length. PAIR and PIECE
therefore have identical expected occupied count and
mean stretch count. They can differ in full-mask
probability and zero, one and multiple stretch rates.

## Frozen decisions

Use the E1628 ALL and NOVEL literal spelling cohorts.
Require 200 words in 20 groups and 80 in 15, respectively,
with length at least three and a positive width plan
containing a multi-sign piece in each view. After
support, score all retained words. NOVEL means the full
literal spelling is absent in fitting folds, even if its
mask is familiar. A winner must exceed both rivals by
.02 bits per complete mask and have both paired lower
endpoints above 1e-10, in both views and cohorts.
Use 2,000 draws at 1652000+10*view+cohort.

Compute exact probabilities for zero, one and at least
two maximal occupied stretches. For PIECE combine the
distribution of each chunk's first and last bits and
number of stretches capped at two. Merge a stretch at
the cut if both adjacent bits are occupied. For PAIR
and RESET propagate the corresponding bit laws.
Check expected mean stretch counts separately from the
capped classification. Give each physical group equal
weight after normalizing by its retained words.
Require all three category rates and mean stretch count
within five per 1,000 words in both views to pass the
rate panel. These are conditional expected geometry rates,
not i/e identity, whole word spelling or free generation.

Qualify complete binary mask normalization, matched one-
and adjacent two-position marginals, capped stretch counts
against exhaustive invented masks, held folds, actual gzip
JSON Lines, support refusal and complete audit retention.
Expected under one minute per phase. Hard caps 180 s,
512 MiB, 16 MiB final and 4 MiB progress. Two exact TRAIN
passes. Keep first failures and retire unused passes. No
retry, changed cells or source expansion. No physical
unit or meaning claim.

# E1643 — Expected literal run windows under arbitrary piece dependence

## Scope

Use the pinned E008 strict derived TRAIN conversion once
per phase. The bounded checksum search is UNKNOWN.
E008, E1622, E1624 and E1628 document prior use and scopes.
E1642's cost closure has no manuscript pass. This is a new
analytic family test, with no E1642 replay, old payload,
raw, images, protected or outside access.

Keep both separate EVA recordings, exact line identities,
roles and widths in the fitting data, and physical folds.
Omit actual manuscript word one. Use E1628's unchanged
off-fold width-vector prior at each literal length and
role and E1624's unchanged JOINT complete spelling law
for each piece shape. For a query, its actual widths,
spelling and other words are not supplied to the law.
Retain actual widths only in the original projection
identity and support accounting. All eligible words
remain in scope, including familiar and unfamiliar forms.

## Necessary envelope

For each declared width vector and word slot, consider
every within-word window of k consecutive i or e signs,
for k=1,2,3,4. Let p_j be the exact JOINT marginal
probability that the part of that window in piece j
contains only the requested sign. Compute it from the
empirical complete chunk counts and the unchanged
positive product background. The chance of the complete
window under any dependence between pieces lies between
max(0,sum(p_j)-(number of pieces-1)) and min(p_j).
For a single-piece window the limits coincide.
The independent RESET comparator has probability equal
to the product of the p_j.

Sum these window limits and average with the common width
probabilities. By linearity this gives an outer envelope
on each expected count, even with arbitrary dependence
among windows and between words. Each bound is valid
separately. Simultaneous attainability is not assumed.
Compare native counts of overlapping within-word windows
with the expected rate bounds. For a maximal run of
length n, k-windows contribute max(0,n-k+1). This links
the rates to duration, while the primary statistic is
the absolute ii rate per retained word, not a run ratio.

## Frozen decision

Use the original E1628 multi-sign-plan support threshold
of 200 words in 20 groups in both witnesses. The support
diagnostics retain all words and actual plan presence.
Give each physical group equal weight after normalizing
by its own retained word count. Compare the observed ii
rate with the exact lower and upper expectations per
1,000 words. Require a gap in the same direction greater
than five per 1,000 and the paired group-resample lower
endpoint above 1e-10 in both views. Use 2,000 draws at
1643000 plus view index, with the same group draws for
the two directions. The bounds concern expected rates,
and the ranges are descriptive across recorded groups.
All other lengths and e are descriptive. A result inside
the envelope does not accept any joint generator.

Verify exact margins and width normalization, include
one- and multi-piece cases, independently index window
intersections and recover observed window counts from
runs as an audit. Test extreme invented couplings,
complete candidate retention, gzip JSON Lines and support
refusal. Expected under one minute per phase. Hard caps
180 s, 512 MiB, 16 MiB final and 4 MiB progress. Two exact
TRAIN passes. Preserve first failure and retire unused
passes. No retry or width-prior, role, source or threshold
change. No physical unit, language or meaning inference.

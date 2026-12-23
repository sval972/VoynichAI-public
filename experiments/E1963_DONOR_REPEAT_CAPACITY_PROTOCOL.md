# E1963 - Repeat ceilings for independent mixes of page donor laws

## Question

E1962 improves complete familiar spellings using other lines on a
page, and still underpredicts exact repeats. That trial used one fixed
mixture weight. Is its remaining failure recoverable by changing
mixture weights, or do some repeats require a change in probabilities
or dependence beyond the four supplied independent word laws?
Test total exact repeats and the subset whose complete spelling
is absent from the opposite-parity donor lines. The latter separates
the available repertoire explanation from repetition of identities
unseen by its page-memory component. E1952 bounds a different
finite family with actual halves and no local donor stock. E1957
allows dependence at the fixed marginal. Neither bounds this family.

## Frozen E008 TRAIN scope

One producer and one auditor pass on the established strict typed E008
TRAIN archive with SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE, manually reconciled against
E008 and completed E1952, E1955, E1957 and E1962. All historical passes
remain closed. The only new source is this derived TRAIN archive.
No copied result payload is used in fitting. No compiled grammar,
other witnesses, external source, raw text, image or protected data.

Preserve E1962's complete-word cohort and source order, original
literal page and indexed roles. Split by transcribed line-ordinal
parity with two eligible lines per side. Each side is held once and
uses the opposite side as donors. Fit on other physical-group folds,
separately in ZL and IT. Individual predictions receive true width,
indexed role, target familiar status and the entire opposite donor
repertoire. Only familiar exact matches across distinct lines of the
same held side enter. All widths count in the denominator, with zero
match probability across unequal widths.

## Exact bound

For a width and role use the convex hull of up to four complete-word
laws. JOIN and FACTOR are the E1962 off-fold probabilities with and
without learned joining odds. BROAD is the normalized empirical
fitting repertoire at width and role, falling back to that width
pooled over roles. LOCAL is the normalized count of familiar
same-cell opposite-parity donors, present only when counts are
nonempty. Models may use entirely separate weight vectors for every
page, held parity, width and role. The weights can be chosen to make
repeats as numerous as possible. Every target in a cell shares the
chosen law, with independent draws. E1962's complete-word laws lie
inside the hull.

Let A be the known word identities absent from all opposite-parity
donors, even allowing donors from other roles. Pair contributions
are the product of the two probability vectors restricted to A
for donor-absent matches, and unrestricted for total matches.
Donor-present is a diagnostic using its complement. Sum over
actual compatible role pairs on separate lines. For a single role
with other laws held fixed, the expression is a nonnegative
multiple of a squared norm plus a linear form. It is convex in
that role. A maximum can be achieved at a vertex. Successively
choose a maximizing vertex for each role, so it suffices to
evaluate the finite vertex combinations, at most 4 to the third
power for each width and held side. This includes all continuous
mixtures without sampling weights. Maxima for separate metrics
need not be simultaneously attainable. Store maximizing vertices
by digest and use exact fractions for each moment and maximization.
Compute the original E1962 LOCAL expectation on the same pairs,
partitioned by donor absence, as an anchor.

## Decision and limits

Require at least 200 same-width candidate pairs in 25 physical
groups per witness for which a donor-absent identity could repeat.
Apply no selection on the observed match
identity before counting support. At each metric compute equal-group
observed minus maximum per thousand all familiar pairs. An exclusion
requires greater than 1.000001 at the point and all single-group
deletions, with positive lower 95% fixed resampling endpoint.
The guard is wider than the error from storing rounded page moments.
Use 2,000 group draws, seed 1963000 plus witness and metric offsets.
Report BOTH_EXCLUDED, ABSENT_EXCLUDED, TOTAL_EXCLUDED, OPEN or
UNASSESSABLE according to the joint witness outcomes in the two
registered primary metrics. Donor-present results are diagnostic.
A ceiling above the observed rate merely leaves capacity open.

An exclusion for absent identities would show why concentrating
the observed donor stock cannot recreate all repeats in this fixed
family. An exclusion for total only would implicate a broader
capacity problem. These are forecasts conditional on supplied
structure, dependent transcription views and adaptive TRAIN.
Absence in the donor lines does not identify a word's first
historical use. The models leave untested changes in the marginal
inventory, target-line dependence, and alternative inputs.

## Qualification and execution

Verify exact same and cross-role pair products, continuous test
mixtures within the finite max, and both invented paths recovering
a donor-absent shortage where total capacity is available. Native
phases are each capped at 480 seconds, 512 MiB peak, 4 MiB result
and 1 MiB progress, with group checkpoints. Journal exact source
identity before each pass, preserve original partials, retire
remaining passes after failure, and do not retry or backfill.

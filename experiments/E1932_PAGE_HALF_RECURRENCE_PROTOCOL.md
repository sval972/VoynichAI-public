# E1932 - Exact within-page recombination and whole-form recurrence

## Decision

E1929's stronger spelling generator underproduces exact repeats even
with its own word boundaries known. E1928's two weak added lexical
components compared fitted full signs and supplied no target-page
stock. E1165 uses every cut and learns its recombination law on other
groups. E1754 and E1757–E1764 bound recurrence using whole-word laws.
The new question is whether the exact stocks of both recorded halves
on the target page explain exact repetition through exchangeable
recombination. Supply more information than a generator gets and
hold almost all geometry and counts fixed. The exchangeability law
can still fail because of how the constituents are paired or where
their co-occurrences lie. The diagnostic is not a refit, a proposed
decoding or a causal copy-rate measurement.

## Frozen scope and distribution

Use E008 validation-excluded strict EVA TRAIN only, with original
682/1,575 retained loci and 43/45 physical groups. The literal hash
history is UNKNOWN in the bounded index. Manually reconcile E008,
E1165, E1754–60, E1928 and E1929. The exact archive is reused.
Permit one producer and one auditor pass. No raw, images, external,
protected, other witness, historical payload or rerun.

Split each word after floor(width/2) signs as in E1928. Define a
cell by literal page, full word width, position (first, interior
or last) and the observed two signs meeting at that divide.
One-sign words are immutable, in cells by their sign and role.
Fix each slot and all recorded widths and endpoints of the join.
Condition on exact head and tail inventories within the cell.
HEAD_FIXED retains every left half at its observed slot and
uniformly permutes right-half occurrences only within that cell.
TAIL_FIXED is its separately specified mirror. Treat duplicates as
separate occurrences. Within a fixed half equality class, two
slots in the same cell draw their other halves without replacement,
using sum m(m−1)/(n(n−1)). Different cells draw independently, using
sum m1*m2/(n1*n2). Slots with unequal fixed halves cannot match.
This preserves all per-page role-specific whole sign inventories
and within-word bigram inventories, including each join's identities.
It can change which line contains the moved half.

## Frozen support, endpoints and outcome

A movable cell contains at least two distinct heads and two distinct
tails. Require ≥200 slots in such cells and ≥25 contributing groups
with at least one such cell spanning distinct lines in both views.
Compute support before recurrence. Score all retained words including
one-sign and fixed cells. Divide matching pairs by all unordered word
pair opportunities, including different widths. Compare within literal
pages. Use the same group denominators for observed and both expected
rates. The cross-line panel excludes pairs on the same line. The
within-line panel is descriptive. The all-page counts equal cross-
plus within-line counts. The same manuscript geometry, words and cuts
are used for both orientations, with no historical chronology implied.
As a separate integrity check reconcile cross-line recurrence across
the entire physical group with E1929's recorded reference using the
new pass's actual words. Keep that group-wide quantity outside the
literal-page decision.

The jointly required positive result is observed minus expected above
1 per thousand pairs at mean and every deletion, with a positive
paired interval, for HEAD_FIXED and TAIL_FIXED on both cross-line and
all-page recurrence in both witnesses. A pure within-page allocation
difference cannot alone explain an all-page excess under these exact
controls. Joint equivalence requires all primary points, deletions and
intervals within ±1. Otherwise open with directional partials reported.
Use 2,000 fixed paired group resamples, base seed 1932000 with 100
per witness, ten per endpoint and the alternative index. These ranges
summarize physical-group variability for fixed conditional expectations.
No randomization p-value, independent confirmation or historical cause
is implied. Adaptive TRAIN and related transcriptions remain explicit.

## Qualification and bounds

Check exact finite permutation enumeration with duplicate fragments,
both within- and cross-cell dependence, both directions, preservation
of known bridge/stock identities, fixed one-sign exclusion from the
mobile gate and an independently counted full paired fixture. Cap each
phase at 300 seconds, 512 MiB and 4 MiB result. Expected below one
minute per phase on the local CPU. Checkpoint literal-page support
and every physical-group result. Preserve failures and retire unused
passes on stop. No retries or changes to the registered analysis.

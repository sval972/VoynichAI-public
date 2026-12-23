# E1975 - Shared edit activation at agreeing targets and donor lines

## Question

E1974 finds that the wider reversible pair family can fit all three
rates when each witness chooses its own activation. The two full
witness intervals do not overlap. Five ZL deletions change that.
The full obstruction already follows from the sum of the three
rates. Does it persist at identical target word locations and
values? If so, does making the donor lines identical remove it?
The alternatives separate sensitivity to target selection and
donor observation from differences in separately fitted marginals.

## Source

Use one producer and one auditor pass of E008 strict typed TRAIN
at SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE, manually reconciled
against E008, E1964/E1965, E1971, E1972 and E1974. The prior
aggregate reports are known references. No archive reopened from
any earlier trial. No raw material, graph artifact, image, outside
source, historical writing or protected data.

Use E1964's common literal page frames and full agreeing target
lines. A line must have the same locus and entire token sequence
in both witnesses. Retain only jointly familiar target words in
their original roles and positions. Both opposite-parity target
sets are held independently. Count exact, substitution-one and
insertion/deletion-one target pairs between distinct lines.
Both witnesses must agree on every observed count. The true
target widths stay hidden in all word probabilities.

## Two donor scopes and the summed constraint

Train E1971 BOTH_LOCAL's probabilities on other physical folds
separately in each witness, with their original fitted vocabularies.
Under FULL_DONORS use that witness's original E1974 opposite-parity
donors and own off-fold familiar status. Under AGREEING_DONORS
retain only opposite-parity lines having the same locus and whole
sequence in both views, and choose the jointly familiar positions
in them. Their actual donor tokens and counts then agree exactly.
The separately fitted support and other-fold probabilities can
still differ. Empty matched donor sets fall back to the original
off-fold law. Preserve both kinds of input and all dispositions.

At any role the reversible one-edit endpoint puts all of its
mass in the combined relation of exact, substitution or indel.
Only same-role pairs can receive it. For each matched panel compute
the summed independent moment B, its same-role part b and eligible
same-role opportunity total N. The combined expected rate for
activation gamma is B plus gamma times (N minus b), after the same
equal-group averaging. The target tolerance for this sum is ±3
per thousand because the three original separate tolerances were
±1. Use integer outward moment bounds and exact rational interval
intersection for gamma in [0,1]. Test full views and every
one-group deletion without changing the other physical groups.

## Outcome and limits

Require 200 same-role opportunities and 25 physical groups.
A common inward interval establishes overlap for the summed rates.
An empty outward interval proves disjointness under that scope.
Report TARGET_MATCH_SUFFICES if matched targets alone leave overlap.
If full donors remain disjoint and agreeing donors overlap, report
DONOR_MATCH_SUFFICES. If both remain disjoint report PERSISTS.
Otherwise use OPEN or UNASSESSABLE. These labels refer only to
the original necessary obstruction. They do not establish
simultaneous fit to individual rates or a coherent page law.

Qualify both full invented phases and exact paired line and interval
fixtures. Native per-phase limits 600 seconds, 512 MiB, 4 MiB
result and 1 MiB progress. Checkpoint by physical group. Preserve
original failure and unused pass closures with no retry or backfill.
No language or historical mechanism follows from a coverage result.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2148. Whole-word direction under alternative recorded readings

## Research decision

E2133 finds that a directed two-unit continuation
improves complete spelling over a matched reversible
law. E2134 retains the direction in the exact exposed
reused page scope with a separate fit per witness.
These comparisons do not say how the gain behaves
under matched original lines where the two records
differ. E1515, E1571, E2070 and E2076 bound discrete
reading alternatives for other observables.

This study makes the corresponding exact numerical
bound for the same directed-versus-reversible complete
word laws. If direction depends on a particular
recorded variant, a less favorable choice can remove
or weaken the apparent gain. Stable prediction should
remain positive under both separately fitted libraries
and even when only changed words affect the score.
An open or sparse result stays unresolved.

## Exact common roster and folds

Only `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer pass and one independent auditor pass.
Reuse the original strict derived TRAIN policy,
5,000/12,676 noninitial slots, original physical groups
and E005 folds. Keep ZL_EVA and IT_EVA separate.
Require exact common original locus, page, group,
fold, role sequence, noninitial count and every
original typed word width. Retain unmatched and
count-/width-mismatch censuses. No resegmentation
or canonical-width equality is imposed. Parsed
unit differences are separate from typed changes.
A typed change means the complete typed word differs
at a retained original slot.

Use the literal lookup
and manual reconciliation against E1902, E1515/E1571,
E2070/E2076, E2133/E2134 and the latest E2147 closure.
A lookup miss supplies no independence or permission.
Both older witness libraries and archived outcomes
remain closed, including every reused/protected pass.
The actual two new fits are on only this common strict
roster. No separate source or reference page is read.

## Model and uncertainty bound

For each original fold, fit E2133's directed and
reversible balanced cyclic two-unit alternatives,
noncyclic benchmarks, TYPED2 and CAL_CLOCK, with
cap 48, once for each witness. Fits use the identical
set of matched other-fold original loci. Each fit uses
only the corresponding archived word and grouped span
sequence. Starts, stop factors and full typed width and
familiarity budget matching stay exactly as in E2133.
Score both held word readings using each separate fit.
Preserve source and alignment digests separately.
No fit pools or chooses between training transcriptions.

For a given contrast, sum the bit differences across
the eligible slots in one complete reading of a line.
The primary lower estimate selects the smaller line
sum out of the two intact readings. Keep both pure
sums and the upper estimate. Because the denominator
is common and fixed for a physical group, summing the
per-line minima gives the exact attainable lower
estimate over every independent intact choice within
that group. The auditor computes it from the first
reading and the negative part of each difference.
Also record the looser choice family allowing an
independent numeric option at each word position.
That minimum cannot exceed the intact-line minimum.
None of these operations outputs a merged transcription.
The minimizing side for one contrast may differ from
the side for another.

FULL sums all retained noninitial positions.
CHANGED_ONLY sums only typed-disagreeing word slots,
still with one choice of intact reading per line.
DISAGREEING_LINES sums every slot on those same lines,
including unchanged positions. The wordwise floor and
the two pure witness/fit combinations are diagnostics.
The paired reading envelope is for fixed trained laws.
It does not bound arbitrary refitting, unknown readings
or shared errors.

## Frozen outcome and support

FULL requires 1,500 slots, 25 groups and 200 lines.
CHANGED_ONLY requires 80 changed positions, 15 groups
and 30 lines. DISAGREEING_LINES requires 250 slots,
15 groups and 30 lines. The primary direction contrast
is DIR_CYCLE2 over REV_CYCLE2 at the intact-line floor.
A robust result requires POSITIVE for FULL and
CHANGED_ONLY with both fits, and DIR_CYCLE2 over
CAL_CLOCK must also pass POSITIVE at the FULL floor
for both fits. Equivalence or loss throughout the
same four relative direction comparisons gives
DIRECTION_NOT_RETAINED_AFTER_READING_FLOOR.
Keep other supported results OPEN_OR_MIXED.
If a primary scope lacks support, preserve that
scope and report UNASSESSABLE_CHANGED_READING_SCOPE.

Use equal physical groups, 2,000 paired resamples,
every deletion and the .02-bit margin. Seeds 2148000
plus 1,000 for fit view, 100 per panel, ten per
contrast and one per level. The contrast order is
DIR_CYCLE2 over REV_CYCLE2, CAL_CLOCK and TYPED2,
then noncyclic DIR_GROUP2 over DIR_CYCLE2. Level
order is pure ZL, pure IT, intact minimum, intact
maximum, position minimum. Bounds are numeric
sensitivity to the observed alternatives, with fixed
fits and correlated adaptive TRAIN. No new historical
meaning or reading is inferred.

Qualify exact whole-line versus position minima,
width/role and alignment checks, and both full paired
invented paths with actual disagreement coverage.
Run 84 targeted regressions. Hard cap 240 seconds
encoded result under 8 MiB. Checkpoint per fit and
physical group. Both exact passes close after the
run. Preserve originals and retire the unused pass
in case of failure. No rerun, expansion or backfill.

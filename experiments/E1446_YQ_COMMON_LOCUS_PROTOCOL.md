# E1446 — Does common locus coverage account for the witness gap?

Cycle 75 block 2. E1445 found similar pooled complement gains
but different equal-group gains, with uncertainty in ZL.
Different manuscript coverage and different within-locus
scores are rival explanations. E1444's exact agreement set
is distinct. Park further changes to the original alignment
or forecasts.

Read only the two phase-specific sealed E1445 numeric archives,
one per phase. Recompute its exact supported target counts and
published equal-group and pooled means. Keep native word indices
separate. Join supported records only at identical locus, page,
physical group and fold, with the same alignment-exclusion
reason. Require supported records in both witnesses. A join
does not imply any correspondence between individual words.

For each witness and each physical group with at least one
common supported locus, calculate three means. GROUP uses all
supported targets in that group. LOCUS uses only its common
loci, with native target weights. EQUAL averages the mean for
each common locus with equal locus weights. All stages then
weight physical groups equally. Report IT minus ZL at each
stage, GROUP minus LOCUS and LOCUS minus EQUAL for the gaps,
and their sum. Also report original full gap minus GROUP
gap descriptively. The components telescope. Their allocation
depends on the fixed sequence of reweighting.

Require >=75 common supported loci in >=15 groups and >=150
supported targets per witness there. Paired group resampling,
2,000 draws with seed 1446000 used for every contrast.
Apply E1416 near-zero rule. COVERAGE_ATTENUATION requires
GROUP gap minus EQUAL gap > .01 with positive lower endpoint
and the EQUAL gap interval inside [−.02,.02].
IT_RESIDUAL requires EQUAL gap > .02 and positive lower
endpoint. ZL_RESIDUAL mirrors it. SMALL_MATCHED_GAP requires
the same equivalence band without a qualifying reduction.
Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT at a gate
failure. Report both witnesses' EQUAL gains with intervals
for interpretation, with no separate transport claim.

This is attribution of a score difference in an adaptive
TRAIN subset. It cannot settle transcription accuracy,
historical origin of the cue or individual word correspondence.
Matching loci can still leave different native targets.

Two numeric archive passes total, no frame, text, image,
annotation, external or protected access and no prior verifier.
Audit separate rational accumulation of saved scores,
independent group resampling, original score denominators
and a telescoping identity. Owned examples verify matching,
fixed group weights, unequal target counts and negative gaps.
90 seconds per phase, 4 MiB per archive. Preserve original
failures and retire unused passes.

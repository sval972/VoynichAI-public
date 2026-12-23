# E2079 — Sequence prediction and matched-marginal generation

## Input and common probability law

Use one producer and one auditor pass of the exact
derived strict E008 TRAIN archive. Separate the two
EVA readings and retain E1716's noninitial positions,
pages, source order, and body/final roles. E1740's
frozen fit procedure gives CAL_CLOCK fresh whole-word
probabilities Q and one memory rate eta from original
strict rows outside each assessment physical fold.
Reuse the existing spelling, width, i-run and stock
calibration. Role is supplied. No first word, width,
marker, span or target spelling is supplied at
generation. Score complete typed words. No canonical
readings of new forms are inferred.

Reset independently from the same Q with probability
one minus eta on every slot with a previous generated
same-role word on the same literal page. The first
such slot draws Q. The same single previous occurrence
is the memory donor in all dependent models.
FRESH always resets. COPY repeats that donor exactly.
BEGINNING and ENDING attempt a substitution at a
single uniformly selected position among the first
or last two units (or the only unit at width one).
Propose a uniform new alphabet letter, including the
named letter itself. A proposal changing literal
initial-q or terminal-y status stays at the donor.
Otherwise accept a different proposal with probability
min(1,Q(proposal)/Q(donor)); failed proposals, repeats
of the same glyph and rejections stay at the donor.

Every valid different proposal has the same reverse
proposal probability. Detailed balance preserves Q
in the mutation arms; an identity transition also
preserves it. By induction all four have the same
unconditional single-position Q for each supplied role
on the fixed layout. Competing mechanisms can still
differ in actual recurrence or placement of variants.
Exact computation of the self mass subtracts all
accepted different-proposal probabilities. Audit with
explicit valid and rejected position-letter moves,
honoring all alphabet multiplicities.

## Held prediction and joint generation

For held likelihood comparison, give
every model the same actual preceding same-role words.
Score every eligible typed word, including first in its
page-role stream, out-of-fold familiar and unfamiliar,
all widths and exact copies. At least 500 active
positions and 20 physical groups per view. Compare the
two productive arms separately against FRESH, COPY
and the other mirror. Equal physical-group mean, 2,000
paired group resamples, all single-group deletions, and
a .02 bit margin with 10^−9 numerical guard. Positive
gain needs the point and deletion minimum to clear
the margin and the lower range to be positive. Results
on off-fold unfamiliar observed words are descriptive.

Generate 39 fixed-seed words tapes per law through
original slots, with no supplied past words. Use the
same reset draws and uniforms across alternatives
when their distributions allow it. All four are scored
on the same five measurement families. Weight physical
groups equally after pooling their page counts.
Retain the actual and all generated values:

- Off-fold unfamiliar fraction, allowed median gap .05.
- Exact match to the previous same-role word on the
  page, median gap .01.
- Beginning-only and ending-only one-substitution
  variants at that distance, each allowed .005. Count
  both widths at least five and unchanged q/y flags.
  The denominator includes all positions with a
  predecessor. The two edge windows are then disjoint.
- Near-variant rate at one step minus two steps back
  among positions with both same-role predecessors,
  using the union of the previous two variant events
  separately at each distance. Allowed median gap .005.

Each target must lie within the range of all 39 draws
and inside the median tolerance. Require at least 500
actual comparable predecessor positions across 20
groups at each distance and 35 actual union events in
at least 10 groups before judging the generated panel.
Require comparable group and denominator coverage in
each law, since layouts and roles are fixed. Novelty
is a consequence of complete word generation. Copy
versus mutation is conditional on fixed roles and
layout. The fitted fresh law is common to all models.

A named productive winner needs its joint predictive
margins and every absolute generated check in each
view. If nobody passes all generated checks, record
JOINT_GENERATION_MISMATCH even if prediction improves.
If a specified refit or richer process is needed, its
parameters remain outside this experiment. This is a
sequence discriminator for explicit laws, with no
claim of historical authorship or meaning.

## Qualification and custody

Use exact small stationary controls, mass conservation,
rejection and mirror fixtures, and owned data with the
full volume of assessed positions and realistic word
variety. For a scope approaching the hard bound, park
after the allowed preparation rather than sample actual
results to tune runtime. Local CPU only. At most 480 s,
768 MiB, one MiB progress and eight MiB encoded result
per phase. Notify before the long owned and native runs.
Check actual allowance before both. Preserve failure
progress, retire unused phases, no retry, code/threshold
adjustment or scope expansion after actual access.
Both exact passes close. No raw, image, external or
protected material.

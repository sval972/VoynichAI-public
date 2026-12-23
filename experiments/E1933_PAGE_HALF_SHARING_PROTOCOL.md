# E1933 - Predict fragment sharing without the target page inventory

## Bounded decision

E1932 preserved aggregate recurrence when the manuscript page's
own observed halves were supplied. E1929's generator stayed below
half the recorded group-wide rate. E1754 independently shows
cross-role excess for its fitted whole-word probabilities. Test a
different law that predicts the two halves in a slot and can share
their distributions across lines and word roles. Park a new
copy-rate grid and an extra randomization of the E1932 stocks.

All models receive the geometry already present in E1932. They
must predict fragment identities with no actual half inventories
from the evaluated page. A page law that links compatible fragment
distributions could reproduce recurrence with the same individual
word marginals as an independent-line law. If adding that linkage
is beneficial for composite prediction and gives calibrated
recurrence, it addresses this particular withheld input. If even
the exact maximum shared-base linkage falls short, that specific
way of sharing fragments has a capacity limit. If it has capacity
and the fixed law misses, leave the rest of its family open.

## Scope and fit

Use one producer and one auditor pass of the same SHA-bound E008
strict EVA TRAIN source. The history lookup is UNKNOWN and E008,
E1754, E1928, E1929 and E1932 reconcile identities. Strict witness
stocks, original five folds and 682/1,575 lines stay separate.
No actual held stock enters any base distributions. No scope
expansion, retry, images, raw, alternative witness, protected
material, external input or reopened exact historical pass.

E1932's width, midpoint bridge and role define each word slot.
The observed one-sign word is fixed by its bridge. For each half
side and slot cell use its off-fold fragment frequencies with one
unit of uniform prior mass on the finite compatible strings over
the frozen alphabet. A missing role row falls back to the pooled
same-width-and-bridge row. If the condition is absent, use uniform.
These positive categorical laws P_r are the same one-slot means in
all the models. Halves are independent of one another given role and
bridge, with separate latent random distributions for each side.

- LINE. Separate Dirichlet draws for each line, cell and side, of
  concentration 20 around the same P_r. For the cross-line target
  tested here the two slots' fragment distributions are independent.
- PAGE_ROLE. Share the distribution between lines at the same
  literal page and role. Each side and cell has Dirichlet mean P_r,
  concentration 20. Different roles have independent distributions.
- PAGE_COMMON. For each width, bridge and side let B be the pointwise
  minimum of the three P_r. This is the maximum common mass held
  identically in all three category distributions. Let u be its
  total and D=B/u. Use a single literal-page Dirichlet draw Z of
  mean D and concentration 20 shared by all roles. For role r
  predict with P_r−B+u Z. The two half-side draws are independent.
  Thus the conditional distributions stay nonnegative and each
  role's one-slot mean is exactly P_r.

No parameter search. The analytic ceiling is PAGE_COMMON at the
limit of concentration zero (a shared categorical atom). It is a
capacity witness for this decomposition and this endpoint, with
no score competition. Exact fragment-match probability at two
slots is the independent cross-product dot h plus covariance.
PAGE_ROLE adds (1−h)/21 only within role. PAGE_COMMON adds
(u²−dot(B,B))/21 for every compatible pair on the same page.
Different widths or bridge signs cannot match. Multiply separate
head and tail match probabilities for complete-form equality.

## Frozen readouts

Every possible cross-line unordered pair on the same literal
page enters recurrence. A compatible opportunity has the same
width and bridge. First require at least 200 compatible pair opportunities
with at least one half allowed to vary by geometry (width >2), in
at least 25 groups for each same-role and cross-role panel in
both views. This geometry gate is independent of full identity
equality. Check original E1932 counts and preserve all groups.

Assess proper Bernoulli composite log score for the equality
event on compatible opportunities, giving equal weight to each
physical group and equal pair weights within it. Incompatible
cases are certain mismatches. Co-primaries are PAGE_ROLE−LINE on
same-role and PAGE_COMMON−PAGE_ROLE on cross-role. Both need
more than .005 bits per compatible pair at means and deletions
and a positive 95% paired group interval in both views.
Absolute recurrence includes incompatible opportunities in the
denominator. Compare each law with observed rates for all,
same-role and cross-role pairs. Strict calibration needs the
entire interval and deletions inside ±1 match per thousand in
both views for all three panels. Separately report whether even
PAGE_COMMON's ceiling is robustly short by that margin on
cross-role pairs. Use 2,000 whole-group resamples, seed 1933000
plus 100 per view, registered comparator and panel offsets.
Composite scores overlap and are not complete page density.
No orthography, ink boundary, causal reuse, language or stable
word-unit claim follows. This is adaptive TRAIN.

## Qualification and caps

Check normalization and nonnegative roles, exact shared moments,
one-sign and incompatible cases, independently counted pair cells
and finite full-size invented replay. Check positivity with a
known shared-half challenge. Observe held estimates with locally
bounded per-group checkpoints. Expected under one minute per phase,
hard 300 seconds and 512 MiB, 4 MiB uncompressed output per phase.
Preserve any failed phase and retire unused passes. No rerun.

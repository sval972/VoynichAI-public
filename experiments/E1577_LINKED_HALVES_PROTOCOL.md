_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1577 — Hidden pairs in complete visible word sequences

## Question and authority

Can two written words plausibly be emitted as two parts of one source spelling?
Compare that specific link with independently drawn halves that have identical
spelling and scaffold marginals at each potential block start. A role-sensitive
productive page spelling law supplies a third comparison. The decision packet
reconciles E1178, E1275 and E1382/83. E1574's U2/U3 source and every prior access
closure remain intact. This is a distinct TRAIN mechanism study after the user's
Goal reactivation and instruction to continue to 1% remaining.

Use exactly the two previously prepared E1165 TRAIN witnesses, the E1142
identity/role join and the E1570 canonical count rule bundle. One new pass per
file per phase, with the exact digests in the registration. Verify TRAIN/fold
membership, join identity and fixed coverage. Keep ZL and IT separate. No raw
transcription, image, protected text, external source, code execution from a
words, line and page grouping and causal preceding tails are the supplied
information. Actual target words, both lengths, q/y marks, observed spellings
and their sequence are predicted. The observed written divisions define the
prediction target. Neither the model nor the audit treats them as known source
word divisions. Prior TRAIN exposure makes the evidence adaptive.

## Normalized laws and estimation

Use the E1575 BASE role-sensitive q probability, two E1480 productive class
profiles and page filter exactly. Fit all stock, class profiles, role rates and
the pair rate on the other four folds, with no target role label. Reset page
class weights at page starts. Between and within lines, update on each earlier
word using the common BASE likelihood. This deterministic filter applies even
to words emitted as a pair. The omission of word one applies to fitting, scoring
and generation. The last remaining slot always draws a single word. Elsewhere
a block is a pair with common probability pi and a single otherwise. BASE has
pi zero. All positive-rate models have the open-vocabulary single branch.

Construct two class-specific off-fold split catalogues. Every interior cut in an
EVA spelling of length n has mass count/(n-1), scaled to exact integer weights
by the LCM of all eligible denominators. Retain the discarded weight from cuts
with unmappable halves. Each ordered pair of cells records literal and canonical
grouped lengths and the leading-q and trailing-y flags for each half. At pair
start choose class and initial q with the same causal rule as for singles. Within
that q condition, sample the cell pair by its total mass. LINK then draws one
actual observed-source split pair. UNLINK independently draws its two halves
from the same within-cell side marginals. Complete side spellings and the cell
pair distribution match exactly conditional on the same prefix and block start.
Aggregate path distributions can differ because the spellings change later
prefixes and posterior placement. The second word uses the chosen pair kernel.

Score every visible prefix by summing all placements of latent blocks. If a
prefix ends before the final slot, include a possible open pair at its last word
using the left marginal. The final prefix contains only closed blocks. Use
per-word prefix log differences, with no chosen segmentation or floor. Fit one
shared pi per outer fold from 0, .01, .025, .05, .10, .20, .40 by maximizing the
sum of other-fold log likelihoods of the equal LINK/UNLINK complete-line mixture.
Report likelihoods relative to BASE per line, summed over fitting lines. Select
the smallest grid rate within 1e-10 natural-log units of the maximum, an absolute
tolerance fixed after the recorded owned zero-rate tie exposed roundoff. Pi zero
turns both alternatives into BASE for that fold. No rate override.

## Admission, outcomes and checks

Retain all 682/1575 rows, 5000/12676 tail words and 43/45 groups. Before scoring
either view, require every observed grouping to map, at least 15 groups with
within-page cross-line opportunities, and the established E1480 novel and fit
support. Each fold's class catalogues must support both q states. At least 30
lines in 15 groups per view must have an adjacent observed scaffold pair whose
cell in either class lacks a Cartesian combination of its observed halves. This
checks opportunity without selecting an actual linked or unlinked spelling pair.
If any gate fails, report UNASSESSABLE_PAIR_SUPPORT and all gate counts.

The primary contrast is LINK minus UNLINK in complete visible word log score,
with both compared to BASE on the same rows. A single winner must beat both
rivals by more than .01 bits per tail word with positive lower central 95%
endpoints in both views. Use 2000 fixed-score paired group bootstrap draws with
view seeds 1577000 and 1677000. Report all contrasts for all and unfamiliar words.
SUPPORTED also requires unfamiliar lower endpoints above -.01 against both
rivals and a pass on every generation diagnostic in both views. Otherwise report
PREDICTIVE_ONLY. Without a winner report UNRESOLVED_DISCRIMINATION, with joint
adequacy reported separately. No post hoc subset, cap, model or gate rescue.

Generate 19 cohorts per law/view using view seed + 10000*fold + cohort index.
Use the unchanged E1575 five measures, exact E1504 reference for order, rates,
denominators, and screen (inside simulated range and absolute mean gap within
20, 2, 2, 2, 5 respectively). Keep ungroupable generated words and use grouped
length zero only in that diagnostic. Report fixed-fit/adaptive limitations and
that tail counts and layout remain supplied. Neither a score nor a generation
pass is a decipherment or physical cut confirmation.

Owned controls passed normalized complete laws and 2000 exact rational prefix
comparisons, paired cell marginals, q-support refusal and zero-rate tie. Each
generating law wins its 5100-word same-scaffold known-answer test at a strong
pair rate. Both miss the deliberately out-of-family page-constant recurrence.
Actual productive fitting, scoring, generation and output finalizers also ran
on a small invented corpus, including refusal of insufficient support. Native
forward placement and independent backward prefix recursion, alternative profile
fit construction, group encoding, reference expectation and bootstrap are
checked separately. Catalogue and sampler primitives are shared. Require exact
nonfloat agreement and 1e-10 absolute tolerance for floats.

Local CPU, about 2–8 minutes per phase with a hard 900-second and 1 GiB ceiling.
Decoded input caps 16/8 MiB, output cap 32 MiB per phase plus 16 MiB progress.
Exclusive started and source journals, fold and cohort progress, same freeze
commit for both phases. Preserve failed and partial artifacts. No native rerun.
One verification-only serialization correction may inspect retained complete
outputs if necessary, with no new input access or scientific/tolerance change.
Close all consumed or retired passes, report, commit locally and continue the
active research goal subject to the measured account limit.

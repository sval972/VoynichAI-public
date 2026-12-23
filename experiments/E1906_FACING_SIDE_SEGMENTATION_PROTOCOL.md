# E1906 - Can either sign facing a cut explain whole-line segmentation?

## Decision

E1876 shows strong cut classification from product marginals
when the two candidate widths are matched. E1900 moves to
complete segmentation and finds a strong edge gain over widths.
E1903 excludes a q/y-only account under the tested model; its
partition by sign category can combine evidence from both sides.
E1905 finds that the facing-sign model loses to spelling on two
known prose controls. To understand the Voynich cue before
attributing it to a script or an editing mechanism, check
whether it can be reduced to the last sign of the preceding
word or to the first sign of the following word. A single-sided
account predicts no material loss upon dropping the other
factor. A complementary account predicts that both partial
models are informative and both leave substantial room for
the product. Contrast this with another tuned combination of
edge and spelling, which would leave this distinction unresolved.

## Inputs and scoring

Use the exact E008 derived TRAIN archive under a new one
producer and one auditor pass. The exact-hash history reports
UNKNOWN. Reconcile its identity and exposures with E008,
E128, E1444/E1446, E1876 and E1900–03. The same strict
literal lines and development folds as E1903 remain separate
by witness. No raw, image, historical, protected, validation
or test input. Earlier scope closures hold and no retry or
backfill is permitted.

Reuse E1903's candidate graph, three-word minimum, fitted
count continuation, width priors, original E1876 paired
opportunities, smoothed marginals and full normalized
partition scoring. Every model sees the same unspaced
literal string. BEFORE adds the odds from the sign immediately
before a candidate cut. AFTER adds the same form of odds
from the sign immediately after it. BOTH takes their product.
WIDTH uses neither. Include q and y in their original places
and vary no strength. BOTH and WIDTH must reconcile to
E1903's FULL and WIDTH by physical group at closure. Use
its committed numerical result for that verification only.

## Frozen evidence rule

Primary score is the complete recorded-partition log probability
in bits per original word. Report exact maximum-path recovery
and marginal boundary error separately. Require 200 lines
and 25 groups per view plus 500 paired opportunities per
fold's fit. Group estimates receive equal weight. Use all
single-group deletions and 2,000 fixed group resamples
using seeds 1906000 and 1906100 plus contrast offsets.

- Complementary score evidence requires BEFORE and AFTER over
  WIDTH and BOTH over BEFORE and AFTER, each by more than
  .025 bits at the point and all deletions, with positive
  interval lower endpoints in both witnesses. Call BOTH_SIDES
  if BOTH also beats both partial models by one percentage
  point at the point and all deletions, with positive intervals.
  Otherwise call BOTH_SCORE_ONLY.
- A sufficient single side must clearly outperform WIDTH on
  the same score criteria. BOTH minus that side must fit
  inside ±.025 bits and ±.03 exact proportion at the points,
  all deletions and both intervals. Report BEFORE_SUFFICIENT,
  AFTER_SUFFICIENT or EITHER_SUFFICIENT as warranted.
- Other supported results remain OPEN. Insufficient group
  or fitting support is UNASSESSABLE.

Check the odds factorization against the audited joint
marginal product, a control with one neutral side, the exact
partition oracle and two full-size invented phases. Expected
under three minutes per phase with a 300-second and 512 MiB
hard cap. Record fold checkpoints and the numeric cause of
resource failure. Results are capped at 4 MiB per phase.
The side contrast concerns recorded breaks with these priors.
It does not authenticate physical boundaries, markers,
allography, language or meanings.

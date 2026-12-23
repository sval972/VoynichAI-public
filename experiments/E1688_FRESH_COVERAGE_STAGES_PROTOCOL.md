_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1688 — Does a separate rule for first appearances improve vocabulary coverage?

## Bounded decision

1. Select a complete fresh-draw calibration comparison. E1687 shows
   Q generates too much unfamiliar vocabulary on first same-shape
   page opportunities alone. E1674's simpler removal estimators
   score better at binary novelty and miss its absolute rate.
   E1684 proposed replacing the complete model's membership mass
   after copying and stopped before native access. This study fits
   the probability of familiarity for fresh draws inside the same
   explicit copying mixture, with or without a first-appearance
   state. A shared gate explains the mismatch if it closes the
   seed gap and predicts as well as the separate stages. A stage
   win supports a separate coverage prediction in the fresh branch.
2. Park larger same-shape copy history. The arbitrary-policy
   page and physical-group bounds failed with the frozen Q.
3. Park further reordering, singleton support and external sources.

## Exact source and common process

Pinned E008 derived TRAIN once per phase. Bounded SHA history UNKNOWN,
manually reconciled against E008, E1588, E1620, E1670–75, E1683,
E1684 and E1687. Keep both views, 3,047/7,704 admitted and
816/1,850 off-fold unfamiliar occurrences. Supply layout, role,
literal endpoints and length. Use past same-page shape history,
original offsets, first actual word omitted. No previous result

All models draw a fresh spelling with probability 7/(7+n) and
otherwise copy a uniformly selected earlier compatible occurrence.
RAW uses E1683's Q. SHARED and STAGE first choose membership on
the fresh branch only, then draw Q conditioned on that membership.
Their complete next-word law integrates fresh and copy branches.
They receive no actual target membership. A first-appearance slot
has n=0. Later slots have n>0. n is fixed by the admitted layout.

## Fitting without query labels

For each outer fold, form four inner folds from its fitting rows.
For each inner query fold, withhold both it and the outer fold from
the stock. Apply the same length/endpoint and at-least-two-stock
admission, original page order and first-word omission. Score the
observed inner unfamiliar label from its inner stock and preserve
the earlier admitted same-page history. If h earlier words are
unfamiliar, the forecast under fresh unfamiliar chance theta is
(7*theta+h)/(7+n). Fit theta by maximizing Bernoulli log likelihood
with fixed fractional pseudo-event log terms. Use 48 bisections of
the strictly decreasing derivative, retaining fits and input counts.

SHARED fits one global gate with one pseudo-event of each class,
then role-length and role-shape gates with eight inherited events.
STAGE fits a global gate for each stage with eight events inherited
from the shared global gate, then role-length and role-shape gates
with eight inherited stage events at each level. Missing cells use
their parent. This uses the same training rows with extra explicit
stage flexibility. Inner stock uses three original folds and outer
stock four; the mismatch is retained. Preserve exact fitting identity
digests. No outer membership contributes to the calibration.

## Frozen assessment

Require 300 first and 300 later slots in 20 groups for each stage
per view and at least 100 inner fitting events per stage per outer
fold. Primary complete all-word STAGE minus SHARED must exceed
.02 bits per word with positive lower endpoint in both views.
Report RAW comparisons and first/later score contrasts separately.
Use 2,000 paired group draws at 1688000 plus three times view index
plus cohort index. Report exact conditional seed novelty and its
observed rate. A seed rate passes within five per 1,000 in both.

Generate 49 assignments per law/view at seed 1688100 + 10000*view
index + 100*law index + replicate. Copies must come from generated
histories. Use E1672's unchanged joint diagnostic panel and margin.
As before, a conditional Q draw on the familiar branch samples the
finite exact stock with Q weights. The unfamiliar branch rejects
familiar spellings from Q, with a 65,536-attempt safety stop.
No score, gate rate or generated rate substitutes for another.

Qualify derivative against independent probability formulas,
full normalization, outer isolation, slot histories, the native
metadata loader and full-size invented exact scope/audit. Expected
under two minutes per phase, hard 180 s, 512 MiB, 16 MiB final and
4 MiB progress. Preserve failures and retire unused passes.
No native retries, source or threshold change. No history, script,
language or meaning claim follows from a conditional score.

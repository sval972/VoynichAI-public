_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1674 — Forecast unfamiliar words by leaving out an occurrence or a physical group

## Bounded candidate decision

1. Select calibration with a distinct coverage premise. E1672's
   frozen word generators predict far too many novel forms.
   E1673's page-vocabulary reference leaves the order residual
   unresolved. E1671 calculated lexical membership probabilities
   from complete spelling laws, without estimating how the
   training vocabulary covers new manuscript groups. E1554–55
   tested innovation bounds under specified available stocks.
   A token-exchangeable premise predicts novelty from words with
   only one training occurrence. Group-specific vocabulary
   predicts that types repeated inside one group can still be
   unseen in a different group. These produce competing forecasts
   at the same known shape and fitting budget.
2. Park a serial edited-copy model until vocabulary prediction
   improves or the order residual is better constrained.
3. Park the physical and inscription routes under existing
   support and source restrictions.

## Exact scope and rivals

Use pinned E008 strict derived TRAIN once per phase. Bounded
SHA history UNKNOWN, reconciled against E008, E1588, E1620
and E1670–73. Use the exact E1670 cohort and count admissions.
Keep both witnesses, roles, literal lengths and endpoints,
physical groups and folds. Omit the actual first word.
No earlier result payload, raw, protected, images, outside

For each held-out fold build the usual distinct-type stock from
the other folds. In fitting data only, mark each occurrence as
unseen under one of two rules:

- OCCURRENCE removes that occurrence. It marks spellings seen
  once in the fitting vocabulary.
- GROUP removes its entire physical group. It marks every
  occurrence of spellings confined to one fitting group.

Use all eligible training occurrences, across roles, to define
type membership. Use the same fitting counts by role and shape
for both predictors. Smooth the global novelty fraction with
one novel and one familiar pseudo-event. The role-and-length
fraction takes eight pseudo-events from the global estimate.
The exact role-and-shape fraction takes eight pseudo-events
from the role-and-length estimate. No fitted query labels.
The query's true novelty is absence from its actual off-fold
stock. The estimators are coverage forecasts, with no claim
that their deletion units represent independent textual events.

Compare E1671's exact BASE and SPLICE stock membership mass
complements as frozen rivals. Compute all four positive binary
forecast probabilities. Preserve original query and fitting
rosters, exact singleton counts, forecasts and labels.

## Frozen decision

Require at least 100 observed words in each membership class
and 20 physical groups per view. Equal-group binary log score
is primary. Use 2,000 paired group resamples at 1674000 plus
view index. A winner must beat all three rivals by >.02 bits
with positive lower endpoints in both views. Independently
report Brier loss and expected novelty per 1,000. A rate
passes within five per 1,000 in both views. No complete
spelling, recurrence, generation, causality or meaning claim.

Qualify single-occurrence versus single-group labels by
independent counting, exact shrinkage, fold isolation, the
original membership comparator and full-size 17,676-word
owned gzip and retained audit. Expected under 60 s per phase.
Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
No retry, fitted threshold change or scope expansion.

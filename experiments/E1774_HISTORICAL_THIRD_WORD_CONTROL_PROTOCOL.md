_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1774 — Does the focused-anchor failure also occur in known historical writing?

## Bounded decision

1. Select a known-writing control. E1772 finds that a single
   focused anchor predicts far too many third matches after
   an equal context, at the same complete pair law as copies
   and diffuse anchors. E1773 finds no joint score winner on
   unequal contexts. E1339 calibrated a different adjacent
   repeat effect and E1694 calibrated a novelty constraint
   three-line mechanism. If focused anchors fail similarly
   in the control, the failure is compatible with ordinary
   historical writing under this architecture. A difference
   is a limited control contrast.
2. Park new fitted geometry and anchor strength menus.
3. Park protected and outside access. Use existing
   aligned TRAIN and paired historical derived records.

## Inputs and common representation

One E008 derived TRAIN and one E013 paired aligned record
archive pass per phase. Both SHA histories UNKNOWN within
index coverage, reconciled with E008, E013, E1339, E1602,
E1694, E1756, E1761–62 and E1772–73. No original XML, raw
transcription, protected, images, external or older outcome
payload. Keep literal historical facsimile and diplomatic
strings, spans, original record/line/page identities and
exclusions. Keep the E1756 exact Voynich joins. Omit actual
first words, and retain positions with length 5–12 in both
readings, without casefolding, merging or normalization.
Historical page events are groups, unlike the physical
groups of Voynich. Use the E1694 five-fold page hash.

Use one role-neutral empirical word law per corpus, reading
and fit fold. Add one to each admitted fitting word's count
and normalize over that stock. At query time retain a paired
position only if both readings are familiar in their own
stocks. Sample up to 64 retained positions per page by an
exact hash of its identity and the paired position identity,
independent of spelling after eligibility. Keep original
line boundaries. Give all models the same known status,
line geometry and visible context.

## Fitting and conditional forecasts

Use E1772's IID, COPY, FOCUSED and DIFFUSE equations. Learn
the common copy strength for each corpus and outer fold
from all other folds, using the E1761 paired moment ratio.
For each pseudo-target fold build both word laws excluding
the outer and pseudo-target folds. Compute unprojected pair
rates and copy capacity in triple-bearing page cells. Give
readings equal weight, groups equal weight within reading,
and pairs equal weight within group. Clip the strength to
[0,.5]. Freeze it to 1e−12 precision. Qualify an outer fit
only if each fitting reading has at least 20 groups, 10,000
pairs and 100 matches. Unqualified fits predict IID and are
reported, with at least four qualified fits required.

Rebuild each held word law outside its outer fold. Use
E1772's exact forecasts for one withheld word given two
equal spellings from different lines. Each candidate has
the same full two-word law as the other dependent rivals.
Keep the equal-context endpoint and E1772's proper score
and finite rate diagnostics. Report held pair calibration
over the same admitted triple-bearing page cells separately.

## Decision and verification

Require 20 active held groups, 1,000 equal contexts and 25
matching third words per reading. Require held pair rate
errors within .005 in all four full readings and each
one-group deletion before assessing specificity. A focused
failure needs observed minus expected rate below −.015 in
full and every deletion, and COPY or DIFFUSE beating
FOCUSED by more than .005 conditional bits with positive
paired lower endpoints in both readings of that corpus.
A shared failure needs this in both corpora. A limited
contrast needs failure in Voynich and focused-rate gaps
within .015 in both historical readings and all deletions.
Other supported outcomes are unresolved. The single
historical edition, role-neutral law, cap, cohort and genre
limit interpretation. No language identity follows.

Qualify literal paired extraction, no first-word recovery
from exclusions, paired hash selection, exact nested fitting
and full invented audit. Expected under one minute per phase,
hard 180 s/512 MiB, 16 MiB result and 4 MiB progress.
Preserve failures and close unused passes. No retry.

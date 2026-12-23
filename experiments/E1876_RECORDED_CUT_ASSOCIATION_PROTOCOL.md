# E1876 - Calibrate the two-sign association against recorded cuts

## Decision

E1875 uses two maps of the touching signs to forecast latent
fragment joins. A separate test can ask whether those maps
actually distinguish recorded between-word cuts from cuts
inside a word, at equal left and right widths. Edge-sign
frequencies could distinguish the classes by themselves.
The decisive comparison is whether the specific association
map adds score after giving those marginal frequencies to
both forecasts.

Select this direct recorded-label test. Park more fitting
of latent joins and any claim about physical truth. E1275-76
compares alternative masks with no known truth, a separate
problem. Reconcile the E008 exact SHA history miss with E008,
E1275-76 and E1875. Two derived E008 TRAIN passes, one per phase.
No protected, raw, historical, image, outside or old payload
access. Preserve strict witnesses and no retry.

## Matched assignments

For each strict TRAIN line, collect the cut between successive
noninitial words when both widths are at least two. Also
collect every internal cut of a noninitial word with both
piece widths at least two. Use literal EVA signs throughout.
Within each physical page and exact ordered pair of widths,
sort each class by SHA256 of locus and index, with identities
as tie breaks. Pair by rank up to the smaller class count.
Retain all unused dispositions. Each assignment asks which of
two sign pairs came from the recorded between-word cut. Supply
only the signs beside the cuts and the matched opportunity.
No full word, signs elsewhere or original physical gap is used.

Fit E1875's paired within and across count maps outside each
held fold. Smooth each full sign-pair cell with 0.5, including
the open unknown sign. MARG uses the ratio of the products of
the two smoothed one-sign marginals. FULL uses the ratio of
smoothed joint cell probabilities. H uses the ratio of the
two association odds from the unchanged E1875 h maps.
H_AUG multiplies MARG by H. For each law use the difference
of candidate log ratios as the two-way assignment log odds.
CHANCE assigns equal odds. No held signs train or select models.
The widths are a matching control and do not train separate maps.

## Decision

Primary H_AUG minus MARG complete binary log score. Require
20 groups and 200 matched assignments per witness and 500
paired fitting opportunities in every fold. Average matched
assignments within page, then pages within group. Use 2,000
equal-group resamples and all group deletions. Seeds 1876000
plus 100 times witness index plus contrast offsets. Require
H_AUG gains above .025 bits over MARG and CHANCE at full
point and every deletion, with positive lower endpoints
in both witnesses. Also report FULL minus MARG, H alone,
MARG minus CHANCE, all assignment accuracies and tie rates.
If full joint counts help but H_AUG does not, separate
map form from lack of any sign-pair association. If both
gain intervals are inside +/-.025, report the narrow
null result. Otherwise OPEN or UNASSESSABLE.

Check matching and orientations, disjoint held fitting,
normalized assignment probabilities, independent direct
counts and known association-only and marginal-only
controls. Both full invented phases must pass before
TRAIN. Hard 180 s, 512 MiB and 16 MiB output per phase.
Expected under 45 seconds. Checkpoint each fold. This
tests labels in two strict transcriptions, without
assigning physical gaps, original spaces or language.

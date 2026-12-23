# E1887 - Adjacent edit pairing at fixed mixed spelling marginals

## Decision and source

E1886 supplies exact familiarity and still finds too few
neighboring one-edit pairs under two independent spelling laws.
E1862's centered coupling improves its older final-only fusion
law slightly but misses the held score threshold and adjacency
calibration. Test the same coupling at E1885's stronger,
role-neutral mixed marginal. A local term adds value only if
the paired MIX improves over both the independent version and
paired BASE and reproduces the observed local edit rate.

Other immediate candidates are another page-inventory allocation
test and a change to familiarity frequency. Park the former
because E1786 and E1821 already used exact page inventories for
related allocation questions. E1886 removes the latter as an
explanation for the local deficit in these two spelling laws.

The E008 SHA lookup returns UNKNOWN within bounded coverage.
Reconcile with the registered E008 conversion and E1752, E1862
and E1885-86. Exact E008 derived TRAIN archive only, one producer
and one auditor pass. Other results supply design decisions, not
new input. No raw, protected, historical, image or outside
access. No retry. Check account allowance before actual intake.

## Frozen comparison

Use strict lines and supplied widths, recorded roles and
geometry from E1885. Compare IID_MIX, PAIRED_MIX and PAIRED_BASE.
Fit the E1870 role-neutral mixture with its existing nested
group-fold weights. Reuse E1862's centered adjacent one-edit
kernel over the familiar noninitial fit stock at each width.
Its centered feature gives the same slot marginals. Apply the
same equal mixture of even and odd nonoverlapping pairings.
Pairs with either member outside the noninitial fit stock retain
independence. For overall familiarity diagnostics include all
representable outside-fold words, including openings as vetoes.

Select each law's strength on the next cyclic calibration fold
from 0, .125, .25, .5, .75 and .95. Fit the provisional mixed
spelling law outside both held and calibration folds. Refit
spelling on all outer-fit groups before the held score. Use
normalized full-line scores reported per noninitial slot, then
equal physical groups, 2,000 draws and all single-group
deletions. Require 400 words, 20 groups and 100 known adjacent
pairs in each witness. Both MIX contrasts must exceed .015 bits
at the point and after every deletion, with a positive range.

Generate 19 matched cohorts. Require the observed one-edit
adjacency inside the paired MIX cohort range and within .005 of
its median in both witnesses. Record cross-line exact repeats
as a separate check. With matched RNGs, paired MIX must exactly
preserve body/final novelty and the complete-cut rate among
unfamiliar finals in every cohort. A local improvement alone
would leave any prior novelty failure and would establish no
complete production mechanism or meaning.

Verify both marginals at full coupling, exact width and label
invariance, inherited kernel checks and both full-size invented
phases. Expect about 90 s per phase, hard 300 s, 512 MiB working
set and 16 MiB result per phase. Checkpoint each fold and cohort.

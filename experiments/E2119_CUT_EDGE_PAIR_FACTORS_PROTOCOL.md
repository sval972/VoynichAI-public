# E2119 — Attribute the first-order cut score to edges and within-word pairs

## Inputs and comparisons

Give all models the same unspaced concatenation of two
original adjacent strict noninitial INTERIOR words.
Supply the exact unordered distinct lengths, both at
least two. The only target is which of the two cuts
matches the recorded gap. Preserve positions, groups,
widths, eligibility and both distinct transcriptions
from the E2116 setup. The model sees no original cut
label, fit-stock indicator or held frequency at scoring.
Check stock separately using the same count of known
complete words across the two possible cuts.

Fit the same E2089 first-order transition law on
off-fold same-role words, with identical starting law
P0. Let S(x) be the probability of stopping just after
x and C(y|x) the probability of emitting y conditional
on continuing. M(y) is the pooled frequency of y
strictly after the first sign on those same fitting
INTERIOR words, with one uniform pseudo-observation
on the fixed typed alphabet. Refit those quantities
within each of the five frozen E005 folds. No tuning.

At a proposed cut with signs x, y on its two sides,
the following log base two terms add.

- STOP is log(S(x)/(1-S(x))).
- ONSET is log(P0(y)/M(y)).
- PAIR is log(M(y)/C(y|x)).
- EDGES sums STOP and ONSET.
- FULL sums all three and is exactly E2116 ONE.
- FAIR has zero log odds and gives each cut half.

Subtract the alternate cut's weight and normalize over
the two candidates with equal prior. The pooled law
cancels inside FULL. The complete two stopped-word
products reduce to the same odds because all terms
except the cut transition, new start and left stop
cancel. Both width orders also have the same product
under any common positive same-role width mass.
The common tape does not itself tell the models
the true width order. EDGES corresponds to the
same stop and onset probabilities with pooled,
predecessor-independent continued sign choice.

## Primary and companions

Primary FULL_OVER_EDGES tests the value of
predecessor-dependent within-word sign choice after
both single-sign edges are supplied. If positive in
both views and FULL_OVER_FAIR also positive in both,
record WITHIN_WORD_PAIR_INCREMENT. If negative in
both with EDGES_OVER_FAIR positive in both, record
SINGLE_EDGE_LAW_FAVORED. Equivalence in both with
EDGES_OVER_FAIR positive gives SINGLE_EDGE_SUFFICIENCY.
Report inconclusive and unassessable outcomes separately.
No reduction properties outside the two-cut event
are assumed. The decomposition is defined relative
to this pooled choice reference.

Full support is 300 pairs and 20 physical groups. Each
companion needs 150 and 15. SAME_LEFT cancels STOP by
sharing the left sign at both options. SAME_RIGHT
cancels ONSET by sharing the right sign. Keep
STOCK_MATCHED and DISJOINT from E2116. All contrasts
are scored on identical pairs within a panel. Report
the singleton and edge increments, FULL over PAIR and
FAIR baselines. No companion rescues the primary.
Use the existing .02 bit point and all-deletion rule
and 2,000 paired group draws, physical groups weighted
equally. Seeds are 2119000 plus 1000 per view, 100
per panel in protocol order FULL, SAME_LEFT,
SAME_RIGHT, STOCK_MATCHED, DISJOINT, and contrast
index in code order. Scores are bits per assignment.
Accuracy ties get half credit with a 10^-10 bit guard.

## Custody and checks

One new producer pass and one independent auditor
pass only on the exact derived strict E008 TRAIN
archive. The literal SHA query and manual history
reconciliation precede registration. Old passes stay
closed. No raw corpus, images, VAL, FINAL, provider
TEST, historical corpus or external source access.
Independently compute the full stopped-word products
and verify against both the direct seam and the
factorized odds. Qualify independent-continue and
dependent-continue fixtures, proper binary
normalization, exact equal-sign cancellation and
both full invented paths. Verify FULL against E2116's
published roster and full point after execution.
Stop after each capped pass, 240 seconds, 768 MiB
working set and up to 1 MiB progress and 8 MiB encoded
primary result. Checkpoint per physical group. On
failure retain the original partial and close the
pass with any unused phase retired, subject to
separate documented reopening authority.

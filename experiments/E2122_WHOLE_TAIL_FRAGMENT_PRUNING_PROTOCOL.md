# E2122 — Minimum sign fragments as a constraint on whole unspaced tails

## Question and matched inputs

Does the minimum number of sign fragments rule out
possible cuts without ruling out the recorded complete
partition? E2121 finds zero extra fragments at every
observed two-choice cut, while about one in four
alternatives costs extra. The new task hides all
spaces in the available noninitial line text jointly.
Use each strict line's noninitial words in original
order. It is given where the noninitial tail begins
and ends. Supply no internal cuts, individual word
lengths, count, labels or placement roles to the
two decision rules. Every position between signs
of the visible string is eligible. As a companion,
test the entire contiguous original INTERIOR run
with its outside endpoints supplied. Keep all
widths within that run. Model fitting is the same.

Use E2121's per-view fitting-only fragment inventory
from exact checked canonical E008 spans in off-fold
INTERIOR words and every typed single sign as fallback.
For any tape t, let G(t) be the minimum number of
complete fragment spellings that exactly cover t.
A cut c is forbidden if G(t[:c]) + G(t[c:]) > G(t).
The full recorded partition is logically incompatible
if the sum of G for all recorded words exceeds G(t).
All its individual cuts can be admitted and the
whole partition can still fail if their respective
optimal covers are incompatible. Report both checks
and retain every exceptional line's identity, exact
token offsets, required extra count and forbidden
recorded cuts. No target labels enter the set of
forbidden sites.

The comparator uses the strongest E2119 first-order
seam score, proportional to S(x)P0(y)/T(y|x).
It fits the identical role, alphabets, off-fold
training words and transition prior as E2119.
Use exact rational ranks after dropping a common
positive normalization. If the cover rule would
forbid K positions on a tape, forbid the K lowest
seam scores. Ties use the exact expected omission
under uniformly choosing the positions needed
from the tied score block. This comparator gets
the same tape and K, a function of the tape and
fit. It gets no true word count or widths.
K cannot by itself require or locate any cut.

## Frozen assessment

ALL_TAIL is primary and INTERIOR_RUN descriptive.
Require at least 200 lines containing true cuts
in 20 contributing physical groups per panel.
The hard necessary-rule branch survives only
if the complete recorded partition is compatible
for every tested line in both views. One violation
contradicts that exact rule on that scope.

Assess practical pruning separately. Primary score
is first-order comparator's recorded-cut loss minus
the fragment rule's recorded-cut loss divided by
all recorded cuts pooled within each group. Positive
both views beyond .005 at the point and all
deletions, with positive 2,000 paired draw ranges.
Additionally require the fragment rule to omit at
least 10% of possible sites and lose no more than
1% of true cuts in both views at point and every
deletion. The two descriptive fractions are pooled
inside physical groups, weighted equally across
groups with observed cuts. Census retains offered
lines with no observed cuts and all empty interior
runs, and therefore can be weighted differently.
Paired resampling holds fitted weights fixed.
Seeds 2122000 plus 1000 per view, 100 per panel
and 0/1/2 for contrasts RETENTION, PRUNED_SHARE,
GENUINE_LOSS. Record exact rational comparator
loss, coverage, false omissions, conditional rank
gain and surviving whole-mask scope distinctly.
No companion rescues an unassessable primary.

## Verification, custody and stop

One new producer pass and one independent auditor
pass on exact eligible strict derived E008 only.
The SHA history is reconciled to authored source
and closed experiments. No raw, images, outside,
historical, reused or protected role. Retain all
split and witness boundaries. Verify every prefix
and suffix minimum through different recurrences,
all-cut partition enumeration on small known tapes,
one individually compatible but jointly failing
control, exact rank equivalence and fractional ties.
Run both full invented paths including fit rotation
and complete outputs before native. Hard 240 s,
768 MiB, 1 MiB per-phase checkpoint and 8 MiB
result. Checkpoint by physical group. On failure
preserve original partial and retire unused pass.
No fitted threshold, altered rule, or repeated exact
source pass after observing the result.

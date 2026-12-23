# E1903 - Is the complete editorial edge cue mostly q and y?

## Decision

E1900 finds strong facing-sign information when every break
is hidden. E1902 shows similar log scores across two edge fits
on the agreed held cohort. E1444 and E1446 establish a narrower
q/y cue at aligned junctions and its sensitivity to coverage.
Two explanations remain. The complete partition gain might
follow mainly from where q and y occur. Or the identity of
other signs might predict spaces even when their category is
held fixed. A binary removal of those letters would alter the
unspaced strings or lose information that they are absent.
This test leaves every letter in place and factors the fitted
likelihood odds into a category term and an identity term.

## Scope and information budget

One producer and one auditor pass of the exact E008 derived
TRAIN archive, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history returns UNKNOWN. Reconcile with E008,
E1444 and E1446, E1876 and E1900–02. Earlier scopes remain
closed. No raw, historical, protected, outside or image input
and no retry. Use the same complete strict TRAIN lines, fold
roles and original literal surface as E1900. Keep the two
transcriptions separate. Do not adjudicate any recorded
alternative or select by a disputed space.

Every model sees the continuous string and three-word minimum,
with E1900's smoothed width priors by role and common count
continuation. Word count, widths, and every recorded break are
hidden. Use exactly the E1876 paired training counts and additive
smoothing at the level of the original sign pairs. For each
of the two facing positions, split that position's likelihood
ratio into two terms. MARK gives its category, q, y, or other,
with actual probability of the other category. DETAIL uses
the conditional identity among other signs and gives a unit
factor on q and y. FULL is the original marginal odds.
MARK times DETAIL equals FULL exactly before numerical rounding.
WIDTH uses neither. Vary no strength or fit procedure.

## Outcomes and qualification

Use the same exact forward/backward posterior and top segment
path as E1900. Require 25 groups and 200 lines per witness
and 500 paired opportunities per fold. Reconcile WIDTH and
FULL to E1900's WIDTH and EDGE, respectively, at closure.
Use 2,000 paired group resamples and all single-group deletions
with seeds 1903000 and 1903100 plus fixed contrast offsets.
Weight physical groups equally. A meaningful gain requires
more than .025 bits per original word or 1 percentage point
exact recovery on its respective endpoint, at the point and
every deletion, with positive paired intervals in both views.

Additional identity evidence requires FULL over MARK on both
endpoints and DETAIL over WIDTH in score. Report the separate
score-only outcome if both score screens pass and the exact
screen fails. A marker-sufficient result would require MARK
to beat WIDTH in score and FULL minus MARK to fit entirely
inside .025 bits and .03 exact recovery, at the point, all
deletions and across both group intervals. Report Brier error,
break precision, and recall. The naturally marker-free lines
are a diagnostic with the same support gate and no rescue.
This concerns prediction of recorded cuts with shared source
material, not the historical alphabet or physical boundaries.

Verify the finite sign-category factorization and the exact
partition oracle on invented cases, then complete the full
invented producer and auditor. Expected under 160 seconds
per phase. Hard 300 seconds, 512 MiB and 16 MiB. Checkpoint by
fold, preserving original failures.

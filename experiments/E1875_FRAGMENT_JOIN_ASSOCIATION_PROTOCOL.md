# E1875 - Are fragment joins more like inside words or between them?

## Decision

E1867 finds that a fusion gain can occur with recorded spaces left
intact. E1868 and E1874 separate useful proper edges and orientation.
E1752 tests edits between complete adjacent words and E1862 combines
that dependence with final spelling. Here compare the actual signs
at a hypothetical internal join. A within-word association and a
between-word association make different predictions when cut widths,
fragment identities and their individual marginals stay fixed.
E1440 concerns between-line resemblance, a different observation.

Select this matched association test. Park another orientation
mixture and any native boundary inference. Exact E008 SHA history
misses bounded coverage, reconciled with E008, E1752, E1868, E1871
and E1874. One exact derived E008 TRAIN pass per phase. No raw,
protected, historical, images, outside or older payload access.
No retry. Reused outcomes remain outside this design.

## Forecasts and exact controls

Use E1868's literal width and cut law, BASE spelling and NORMAL
prefix and suffix marginals. Build two association maps on exactly
the same noninitial recorded adjacent-word opportunities outside the
held fold. Both words must have at least two signs. ACROSS uses
the final sign of the left word and the first sign of the right.
WITHIN uses one adjacent sign pair sampled from the union of the
two words' internal pairs, using a stable SHA256 choice of the
fitting locus and left index. Each training opportunity contributes
one pair to each map. Do not interpret individual sampled joins.

At each map cell, let O be its count and E the count expected
from its two independent marginals. Use h = (O+1)/(O+E+2).
At each candidate cut, compute row and column means r and c
and overall mean m under NORMAL's two fragment edge-sign
marginals. Multiply the independent probability by
D = 1 + .75(h-r-c+m)/(max(r)+max(c)-m).
Use D=1 if the denominator is zero. Apply the factor to the
two touching signs only. This preserves both complete
fragment marginals and total probability for every cut.
Use the same whole-word fallback as NORMAL when proper
edge tables are absent, and BASE for unsupported widths.

Compare BASE, NORMAL, WITHIN and ACROSS. The two associated
branches use the same fixed strength and one fitted BASE
mixture rate each, as does NORMAL. Use E1859's grid and
E1870's nested equal role and equal group tuning. First words
only veto novelty. The observed test word's decomposition
and recorded role cannot select the branch.

## Decision

Report novel final and novel body independently. Require
25 groups, 200 novel words and 100 proper-edge supported
widths per role and witness. Also require at least 500 map
opportunities in every relevant fitting fold, and nonidentical
maps. A score winner requires .025 bits over BASE, NORMAL
and the other associated model in the full point and all
deletions with positive lower endpoints in both witnesses.
Require the all-word role mean against NORMAL and the other
map to be at least -.025 in both views. Report OPEN and
UNASSESSABLE separately. Equal physical group means, 2,000
resamples, seeds 1875000 plus 100 times witness index and
the fixed panel and contrast offsets.

Generate 19 final-word cohorts at observed widths. Report
novel-final frequency, complete split among novel finals,
and the mean WITHIN-minus-ACROSS association over the
observable adjacent signs in each complete final word.
Use equal physical-group averages. Require observed values
inside simulated extremes and within .05 for each frequency
and .02 for the association diagnostic. Keep generation
separate from the score decision. A joining preference is
conditional spelling evidence rather than observed historical
spacing or a translation.

Verify normalization and both marginals by exhaustive
owned examples, paired map construction, separable synthetic
join controls, sampler, folds and both full-size owned
phases. Hard 300 s, 512 MiB and 16 MiB output per phase,
expected under two minutes. Checkpoint each fold and cohort.

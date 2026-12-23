# E1872 - Joint width and spelling from short whole words and edges

## Decision

E1866 fixes the width summaries by drawing component lengths
from a short-biased independent law, but misses novel-final
frequency. E1869 improves whole-ending spelling by mixing
complete words and proper edges at supplied widths. Test whether
these complementary components can predict both width and spelling
when width must come from the component draws. E1870 shows that
the spelling benefit is present elsewhere. The target here remains
the final role, where E1866 and E1869 defined the adequacy gap.

Park another fitted component proportion or short cutoff. Use
the exact E1866 IID component width law and E1869 equal branch
choice. E1871 addresses parent provenance at given widths and
does not enter this orthogonal width protocol. Exact E008 SHA
history misses bounded coverage, reconciled with E008, E1863,
E1866 and E1868-70. One new exact derived TRAIN pass per phase.
No protected, raw, historical, images, outside or older payload
access. No native retry.

## Equal width law

Give all models the known final role without the word's width,
body words or total line extent. BASE uses E1863's fitted role
width and shared spelling. The three forward branches choose
the two component widths independently under the E1866 mixture
of empirical complete widths and widths restricted to one or
two signs. At any pair of chosen widths use the E1868 full-word
or proper prefix and suffix laws, including the same per-cut
whole-word fallback. WHOLE and EDGE use those branches alone.
MIX chooses them with equal odds before observing the output.
All three therefore have exactly the same complete width law.

COND uses the identical MIX spelling conditional on total width
with BASE's fitted width. It is also a joint width-and-spelling
forecast and receives no true word width. At widths unsupported
by the forward component, its branch falls back to BASE.
Each model mixes its branch with BASE. The three forward models
share one rate selected by the mean of their three inner-fold
equal-group final scores on E1859's grid. COND tunes its own
one rate on the same grid. Retain all inner scores. No held
group, novelty or whole-cut label enters fitting.

## Decision

Require 25 groups and 200 novel finals per witness, with the
short stock present in every inner and outer fit. Equal-group
complete novel-final score is primary. Report all-final complete,
width-only and spelling conditional on width, and exact factorization.
Use 2,000 group draws, every group deletion, seeds 1872000 plus
100 times witness index and fixed panel/contrast offsets.
MIX must beat BASE, WHOLE and EDGE by .025 bits on novel finals
in the point and all deletions with positive lower endpoints in
both views. Compare against COND with a -.05 noninferiority
margin for complete novel-final and all-final width-only score,
including full point, all deletions and lower endpoint.

Generate 19 cohorts per law at the supplied final roles, without
providing widths. Require MIX to match mean width, short and long
width tails, novel-final rate and the rate of a complete two-word
split among novel finals. Use E1866's width and novelty thresholds
and E1869's split threshold with the same observed-inside-extremes
rule. Only the prespecified score and calibration conjunction
meets the complete test. Report partial wins and all failures.

Check exact normalization, equal forward width marginals after
mixing, width fallback, nested split isolation, known counts,
the sampler, and both full-size invented phases. Hard 300 s,
512 MiB and 16 MiB output per phase, expected under two minutes.
Checkpoint each fold and cohort. Retain original failures.
This comparison does not identify actual cuts or language.

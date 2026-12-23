# E1874 - Do reusable fragments retain their position in the parent word?

## Decision and quarantine

Execute the independent TRAIN preselection frozen before E1873.
E1868 finds a proper-edge forecast gain, and E1870 shows a gain
away from final positions. E1165 tested intact-versus-recombined
cuts without a common cut-width distribution. E1871 compares
one versus two parent identities at matched marginals. None
tests whether the two outer positions matter once the source
words and piece lengths are fixed. A general sign stock might
make any arrangement adequate. Or useful fragments may retain
which end of a word they can occupy.

Park a native inverse and another mixture retune. Exact E008
SHA history misses bounded coverage, reconciled with E008,
E1165, E1868 and E1870-71. Use one exact derived E008 TRAIN pass
per phase. The E1873 reused outcome may not enter any choice,
interpretation or fitting. No protected, raw, historical,
image, outside or old result payload. No retry.

## Models

Give each complete noninitial query its literal width only.
Use the E1868 common distribution over cut widths and shared
BASE spelling. At a supported cut, all components draw proper
edges with empirical occurrence weights. NORMAL takes a prefix
on the left and a suffix on the right. SWAP takes a suffix on
the left and a prefix on the right. POOL independently chooses
either orientation with equal odds for each component. Each
fitting parent contributes once by occurrence to each edge
table for each supported component width. Therefore the pooled
stock uses the exact same directional inventories and width
law. When proper edges are absent at a cut, all three use the
same complete-word fallback. With no cut use BASE.

Mix each branch with BASE with one rate tuned on E1859's grid
and E1870's nested equal role and physical-group scores. No
target role, spelling or novelty label influences the chosen
held forecast. First words only veto novelty. Keep the two
witnesses and both roles separate in evaluation.

## Decision and generation

Test novel-final and novel-body scores separately. Require
25 groups, 200 novel words and 100 widths with proper edge
support per view and tested role. Equal physical-group means
and every group deletion, plus 2,000 group resamples. Seeds
1874000 plus 100 times witness index and the panel/contrast
offsets. A role winner requires gain above .025 bits per
novel word over BASE and both other branch rivals at the
full point and every deletion, with positive lower endpoints
in both witnesses. Also require the complete all-word role
mean at least -.025 relative to both branch rivals. Report
the separate body and final decisions, including OPEN.

Generate 19 final-word cohorts with observed widths. Report
novel-final frequency and the frequencies among novel finals
with proper fragment support only in NORMAL or only in SWAP.
Compute that support independently of any fallback term.
Require the observed rate inside simulated extremes and within
.05 of the median for novelty and .03 for each exclusive rate.
Keep final generation separate from forecast selection.

Check exact shared cut weights, both orientation tables,
pooled arithmetic, no proper support at fallback cuts,
held folds, normalization, known directional examples,
conditional sampling and both full-size invented phases.
Hard 300 seconds, 512 MiB and 16 MiB per local phase, expected
under 90 seconds. Checkpoint each fold and cohort. Preserve
original failures. This direction constraint cannot identify
a word boundary, grammatical fragment or language.

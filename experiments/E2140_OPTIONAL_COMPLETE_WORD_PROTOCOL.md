# E2140 — Complete word models predict the other transcription's optional spaces

## Candidates

Use the exact E2129 original derived E008 TRAIN projection. Require
matching ZL split/join identity and full visible tape, with the
strict IT word mask nested between common and optional ZL cuts.
Preserve all previous unmatched or inactive cases. Additionally
require a shared first word boundary that is the earliest cut in
both ZL alternatives. The nested IT mask then fixes the same first
word, which is outside the predicted tail. Exclude and count a line
whose first boundary can change. Preserve shared and optional cuts
and the original IT selections on the noninitial tape. Every allowed
mask keeps all shared cuts and decides which optional cuts to keep.
At most 48 typed signs between consecutive mandatory boundaries
including the two supplied tail endpoints. Count larger blocks as
invalid geometry before scoring. The same scope applies to all laws.

The predictors know the entire tape, shared cuts, optional positions
and the total number selected by IT in each physical group. They
receive neither the selected positions nor any per-line choice count.
For each possible mask assign original line roles based on the
candidate word order, using the E2129 noninitial convention.
No held spelling, latent word split, width or familiarity is supplied
to the fitted word law. All candidate spellings are evaluated as
complete words under that law.

## Matched forecasts

Fit only original off-fold strict ZL on all five development folds.
Reuse the E2139 documented DOC, frequency FREQ and boundary-trained
AWARE inventories and shortest-path fits. Also keep TYPED2, the
original two-sign complete word reference. Word probabilities have
the same exact typed-width and familiarity budgets as E2139.
A fixed table horizon of 48 covers every eligible word on the lattice.
The log weight for a mask is the sum of the complete word scores
that it creates in its identified roles. All word law shapes and
off-fold data are kept. AWARE being identical to FREQ in an owned
fit does not alter the primary contrast.

LOCAL uses the exact E2129 FULL local cut weight for each selected
position. FAIR gives every mask equal raw weight. For every model
sum the finite weights of all masks with the observed total optional
cut count for the physical group. At each line, dynamic programming
tracks candidate end positions and selected optional counts without
allowing an edge to skip a mandatory cut. Convolve the line count
tables within the group, and normalize the observed joint choice
from the coefficient of the common count. Degenerate all-kept or
all-omitted groups have exact zero bits under all laws. Group count
is supplied. The study does not assess unconditional spacing or
the number of words written.

## Decision and scope

Primary DOC minus LOCAL on informative groups, with DOC over FAIR
as an absolute gate. Positive both supports complete-word choice.
Negative or equivalent primary with positive LOCAL over FAIR supports
local superiority or sufficiency. Otherwise report open or mixed.
Require at least 120 optional sites, 15 informative physical groups
and 30 retained and 30 omitted choices there, as in E2129. Keep
AWARE/FREQ/TYPED2 relative to DOC and absolute comparisons as
diagnostics. A separate companion keeps only multi-option lines,
at 100 sites, 15 groups and 20 of each choice. It uses its own common
group total and cannot rescue the primary.

Equal physical-group bits per optional site, .02-bit margin at the
point and every deletion, 2,000 paired fixed-fit draws and original
numerical guard. Seeds 2140000 plus 100 per panel and contrast index.
The selected target is a related transcription, with no validated
physical spacing or language inference.

Run independent forward/backward partition sums, exhaustive invented
path and group-product checks, full invented launchers and 84
regressions. One exact derived E008 producer and auditor phase,
including original strict, uncertain split and uncertain join only
as previously documented for TRAIN. Keep source hashes, closure
history, mismatch identities and both exact input receipts.
No protected, raw, image, older result payload or outside access.
Each phase limited to 240 seconds, 768 MiB, 1 MiB fit checkpoints
and 8 MiB result. Expected total local CPU less than two minutes.
Preserve original partials and retire unused passes after failure.

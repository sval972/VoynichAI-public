# E2089 — Complete surface forecasts from typed or grouped sign histories

## Common observable

One strict derived E008 TRAIN pass per phase.
Preserve E2086's original roles, positions, physical
folds and 5,000/12,676 noninitial observations.
Each candidate assigns a probability to the same
complete original typed word. All use the existing
E2086 CAL_CLOCK marginal of typed widths per role
and fitting fold. No predictor receives a held
word's width, grouped-unit count, canonical unit
path, familiarity, prior word, or original page
distributions. The fitted width law is multiplied
by conditional spelling probability at each
candidate word's own width.

Retain unchanged typed BIGRAM, typed TRIGRAM and
CAL_CLOCK from E2086. Add unit order one and order
two. Off-fold strict noninitial E008 spans provide
only the fit's mappings and canonical training paths.
Keep ZL and IT maps separate. Fit mappings over all
roles in each fitting fold, then the probabilities
within roles. Require consistent, reversible unit
expansions and retain the exact mapping hash,
training groups and any typed singleton fallbacks.
For a typed letter that lacks a fitting singleton,
supply the fixed abstract one-letter escape atom.
This preserves full support while adding no held
unit identities. No external mapping table is read.
Original strict checks and span reconstruction
can make separate in-memory traversals of the bytes
from the one exact file read.

Fit count smoothing and start/stop treatment as
in E1716 and E2085 at each history order. Include
every raw unit sequence that spells the candidate
typed word, even when a different unit sequence
was the original archive's canonical conversion.
Compute the exact output-width mass by a weighted
finite-state recurrence with variable emission
lengths and explicit stop. For each word sum all
compatible complete unit paths, then divide that
sum by the matching whole-law raw output-width
mass and multiply by the common CAL_CLOCK mass.
Positive singleton coverage and stop transitions
yield proper unrestricted laws. No part of model
fitting uses held spans or complete word spellings.

## Frozen inference

Primary comparisons are grouped order two over
grouped order one and grouped order one over typed
order two. Use E2086's equal physical-group
weights and support gates, .02-bit practical margin,
10^−9 arithmetic guard, 2,000 group resamples and
all deletions.
Longer grouped history persists if the former
comparison is positive in both witnesses. The
tested grouping is sufficient if grouped order
two and one are equivalent in both and grouped
order one beats or is equivalent to typed order
two in both. Otherwise retain mixed, open and
unassessable findings. Report grouped order two
against typed order two, typed order two against
one, and all longer grouped benchmarks against
CAL_CLOCK. Repeat the relative statistics on
observationally unfamiliar words. Reuse original
absolute unfamiliar and same-role repeat checks
for each complete law. Compute familiarity from
original typed training identities. No outcomes
choose the model or change the tested scope.

Report how many held words allow two or more
paths under their fitted map, how many canonical
paths are expressible there, and the canonical
mass share where expressible. These diagnostics
use held path labels only after scoring and give
no evidence of physical correctness. Summaries
use hashes and separate typed witnesses. Fixed
seeds 2089000 plus 1000 per witness, 100 per
endpoint and an index per contrast.

## Qualification and closure

Prior to native reading, qualify all-path word
and width normalization on exact enumerable
small alphabets with conflicting segmentations,
singleton reduction, noncanonical contributions,
novel typed letters and intentional no support.
Compare forward and backward exact width
recurrences and independent all-path word
calculations. Exercise both full-size invented
phase contracts and E2086 endpoint reproduction
from authored reference means at verification.
Local CPU, 240 s and 768 MiB, one MiB progress
and eight MiB decoded result cap per phase.
Preserve original partials and retire any remaining
phase on native failure. No retries or old result
body, raw, image, protected or outside access.

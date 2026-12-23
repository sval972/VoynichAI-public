# E2096 — Same adjacent echo, different span of predictive memory

## Splits and information

One strict derived E008 TRAIN pass per phase.
Use E2090's stationary grouped order-two
complete typed spelling law Q at exact role-wise
width/familiarity matching to its CAL_CLOCK
reference. Fit maps, probabilities and finite
vocabulary on three physical development folds.
For each assessment fold choose the next fold in
cyclic order as the calibration fold, using the
existing five fold labels. Fit neither Q nor the
rate on the assessment fold. Fit no other model
parameters. The original noninitial role and
literal page define separate word streams.
Other lines, actual current width, familiarity
and first words are not donated to forecasts.
Both dependent models see exactly the same
causally available past words in the stream.

In calibration, compare equal-group observed
exact repeats R to the average of Q(previous)
at the same repeat opportunities B. Use the
common rate h=max(0,(R-B)/(1-B)). Require 300
opportunities in six physical groups per fit.
Record original ratios and all support, including
clipping to independence. If a fit is missing
support or has a degenerate h=1, retain the
unassessable result and never substitute a
different calibration fold or rate.

## Complete forecasts and pair identity

FRESH uses Q. LAST uses Q at the first slot
then (1-h)Q+h times a point mass on the last
word. PAGE draws a shared random distribution
with concentration (1-h)/h and base Q for each
literal page and role. With t prior observed words
and the count n(w) of the candidate word, its
probability is ((1-h)Q(w)+h n(w))/(1-h+h t).
At h=0 PAGE and LAST both reduce to FRESH.
All laws are normalized over all typed words.
Keep every earlier word with its original order
and evaluate one step at a time.

Marginalizing any other words, LAST and PAGE
have the same first-order kernel for adjacent
pairs with Q as their stationary marginal. For
lag k conditional on only the actual earlier
anchor, LAST's effective copy probability is
h^k and PAGE's is h. This predicts distinct
lag-three repeat rates without a known earlier
inventory. Use the same held targets for lag
one and lag three, requiring at least three
earlier words. Other words are marginalized for
this diagnostic only. Their context still enters
the proper sequential probabilities above.

## Assessments

Report complete bits per held word for PAGE
against LAST and FRESH and for LAST against
FRESH. The decision requires one pooled model
to beat the other two in both witnesses by the
.02-bit point and all deletion margin with a
positive lower group range. Full support is
1,000 words in 20 groups. Report a realized
off-fold unfamiliar score companion requiring
150 words in 15 groups. Each model forecasts
the same complete probabilities on both sets.
All mixed and insufficient comparisons remain.

Use an independent absolute panel with observed
minus expected lag-one and lag-three repeats
on the same target roster, predicted width equal
to the immediate previous width without exact
equality, and overall unfamiliar mass. Width and
familiarity use the complete causal model's
mixture. Add a replacement companion anchored
only on a previous fitting-known typed word.
Its event is a different fitting-known spelling
of equal typed width, the same q/y flags, and
exactly one substituted typed sign. Sum the exact
finite candidate probabilities and observed past
counts. The candidate set and eligibility are known
before the current word. All selectors independent
of the eventual result remain fixed.

Use .005 absolute margins for the two exact
repeats and the replacement check, .02 for the
same-width nonexact rate, and .05 for unfamiliar
mass. Each absolute comparison requires 500
eligible words in 20 groups. Replacement also
requires 20 realized events in eight groups.
Report calibration separately from the predictive
winner. These absolute checks condition on previous
anchors or observed histories. They do not certify
unrestricted text generation.

Use equal physical-group rates, 2,000 paired
group resamples, all deletions and 10^−9
arithmetic guard. Seeds 2096000 plus 1000
per witness, 100 per ordered endpoint and an
addition per contrast. Endpoint order is full,
unfamiliar subset, lag one, lag three, width,
absolute unfamiliarity, then replacement. Original scope and every
support disposition remain archived.

## Verification and limits

Verify shared adjacent joint probabilities by
exact finite probability enumeration, PAGE
exchangeability, different lag-three conditional
kernels, prediction of unseen candidates,
rate/fit separation, monotonic causal history
and finite replacement sums. Exercise both
complete invented phase routes and confirm
independent literal counts and numerical-only
final reconstruction. 240 s and 768 MiB, 1 MiB
progress, 8 MiB decoded result per local phase.
Preserve original technical partials and retire
unopened passes after any native failure. Both
fixed passes close after use. No raw, external,
images, protected or older result-body reads.
No native retry.

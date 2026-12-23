# E2095 — Complete positional grouped spelling at common widths and familiarity

## Common outcome and fit

Use one exact strict derived E008 TRAIN pass per
phase. Test the same complete typed noninitial
words and original roles and physical folds as
E2089/E2090. All grouped alternatives sum over
every compatible atom sequence. The atom mapping
and singleton fallbacks come from the exact
off-fold E2089 fitting spans. Keep each witness
separate.

Keep stationary grouped order one, stationary
grouped order two, and CAL_CLOCK. Add positional
grouped order one and two. Draw a typed width n from
the common fitted CAL_CLOCK law. At each candidate
atom's decoded offset i, use E009's capped remaining
width at noninitial offsets. Use a separate stop
bucket at i=n. The common first atom distribution
stays E2089's start law. Four buckets indicate
remaining widths zero, one, two, or at least
three. No actual held width or position from a
held unit path is supplied. Position is evaluated
within each hypothesized path of each candidate
word after its width is accounted for.

For each role, fit observed transition counts
at those decoded positions in the canonical
fitting spans. Position order one uses its
same-role stationary order-one row with a
strength of 20. Position order two uses the
already fitted position order-one row with
strength 20. Conditional transition rows
include an explicit stop option. Compute the
exact total probability of a spelling path that
stops at decoded length n under those position
rules. Divide each word's summed path probability
by the law's exact mass at its candidate width.
The two implementations use suffix completion
and independently propagated prefix masses.
Every nonempty length has positive support
through the singleton fallbacks.

Give all five forecasts the exact same width and
familiarity marginal using E2090's per-role
CAL_CLOCK fractions and the exact finite fitting
stock. For each possible typed word, use its
own width and fitting-stock membership to index
that fixed joint law. Every word is a complete
forecast, including unfamiliar words. No target
cue is supplied. All paths, states, data and
original input identities remain distinct.

## Frozen comparisons

Use E2090's equal physical-group scores, 2,000
paired group resamples, all deletions, .02-bit
practical margin and 10^−9 arithmetic guard.
Primary comparisons use 1,000 complete observations
in 20 groups per witness. POSITION2 minus
POSITION1 positive in both yields
POSITION_MATCHED_CONTEXT_ADVANTAGE. If that
contrast is equivalent in both and POSITION1
is positive or equivalent against STATIONARY2
in both, report POSITIONAL_FIRST_ORDER_SUFFICIENT.
Otherwise report OPEN, or UNASSESSABLE if
primary support fails. Those labels apply to
these fixed bins and smoothers.

Report POSITION1 over STATIONARY1, POSITION2
over STATIONARY2 and over CAL_CLOCK, and the
stationary order contrast. Report the same
comparisons on the independently identified
off-fold unfamiliar outcomes with at least
150 in 15 groups. Preserve absolute shared
unfamiliar mass and exact independent same-role
repeat checks under .05/.005 margins and at
least 500 in 20 groups. Use seed 2095000 plus
1000 per view, 100 per ordered panel and one
per comparison.

## Verification and custody

Verify position-count reconstruction, E009
bucket consistency, positional smoothing,
and summed all-path mass by exhaustive
enumeration including alternative encodings
and early stops. Check well-supported positive
context and position-only cases at identical
width law. Exercise the full invented grammar
and both launch paths, and reproduce E2090's
stationary adjusted contrast from its authored
means without opening its result archive.
Local CPU 240 seconds and 768 MiB per phase,
1 MiB progress and 8 MiB decoded output.
Preserve original technical partials and close
unused scope after native failure. No native
retry, raw, image, protected, prior result body
or outside access.

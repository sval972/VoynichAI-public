# E2091 — Surface word exchanges at forced grouped-state cuts

## Frozen alternatives

Use one strict E008 derived TRAIN pass per phase.
Use original E2089 typed noninitial positions and
fits outside entire physical groups. Learn the
source-specific atom inventory, including singleton
fallbacks, only from the original grouped spans in
each actual fit. Never supply a held unit path.

Within each literal page, form type blocks carrying
all occurrences of one typed word on that page.
Match two blocks on typed widths, initial q and
final y, and the entire E1716 role multiplicity
vector. Require at least five typed signs. Use
exactly the two central integral decoded cuts
(floor and ceiling of half the length, with the
coincident even cut used once). Swap right parts
at each cut. Record unchanged assignments, whole
type relabels that conserve the product by
themselves, within-page collisions, and duplicate
alternatives separately. Disallow changes to the
recorded exact-repeat positions within the page.
Correlated alternatives share physical groups in
uncertainty analysis.

Require that no unit expansion from the fit can
span the cut in any of the four visible strings.
Then all compatible grouped paths split at that
same decoded offset, with singleton coverage in
each part. Require either the same single possible
last atom for both left parts or the same single
possible first atom for both right parts. There is
no restriction on ambiguity elsewhere in either
part. Left and right checks use possible paths,
independent of the recorded canonical conversion.

## Equal odds under first order

For one role and literal page, write a visible word
as left part L followed by right part R. If every
left path ends in the same atom u, its summed
spelling probability factors into the probability
mass reaching u through L and the summed continuation
from u through R. If every right path starts with
the same u, instead factor through u just after the
first right atom. In either case the product of
two word probabilities is exactly invariant when
right parts exchange. The same true statement
holds for any first-order grouped transitions that
can depend on literal page, the role, typed word
width, matched q/y flags and current decoded offset,
with a fitting-fixed atom inventory and independent
word draws. This proof matches all possible spelling
paths, including noncanonical ones. It permits no
dependence on unseen path length in atom units or
slot-specific states not held in the design.

Multiply the probabilities by each common role
multiplicity and normalize between the two exact
alternatives. The first-order tie does not require
fitting a particular positional law. Verify all
cases by the E2089 stationary GROUP1 score within
10^−9, and small exact positive position-specific
models with path enumeration. Also record the
nested subset preserving the number of known
fitting spellings in the alternatives. In that
subset any common multiplicative adjustment to
familiarity at the same width and role cancels,
as in E2090. Its support is separate.

## Comparison and verification

Use the E2089 GROUP2, TYPED2 and CAL_CLOCK
ordered bits. The models use the same offered pair
and held roles. Score the recorded alternative
against equal odds. Compare GROUP2 with TYPED2
and CAL_CLOCK as companion results. Primary
GROUP2 versus fair needs at least 100 legal
choices in 12 groups, with at least 40 nonzero
GROUP2 odds in 10 groups. The nested matched-stock
support requires 40 in 10, with 20 nonzero odds in
8 groups. Two-sided .02-bit practical margin and
10^−9 arithmetic guard, 2,000 paired group
resamples and all group deletions. Equal-weight
physical groups after within-group averaging.
Seed 2091000 plus 1000 per witness, 100 per subset,
one addition per contrast. The primary result is
POSITIONAL_FIRST_ORDER_INADEQUATE if the
GROUP2-fair score is positive in both witnesses,
UNASSESSABLE if support fails, and OPEN otherwise.
All legal ties and remaining score dispositions
stay in the report.

Check independent crossing detection and possible
edge atoms, exact asymmetric and null likelihood
fixtures with alternative segmentations, collision
and stock invariances, full-size invented routing,
and literal scope/order reconstruction. Preserve
all closed prior scopes. Local CPU cap 240 seconds
and 768 MiB, one MiB progress, eight MiB decoded
result per phase. A native failure keeps original
partials and retires unread passes. No actual retry
or old result, raw, image, protected or outside read.

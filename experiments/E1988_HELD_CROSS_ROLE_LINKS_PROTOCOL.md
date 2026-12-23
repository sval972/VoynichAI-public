# E1988 - Held cross-role copy and edit links at the same equality probability

## Question

E1986 finds excess exact matches and one-sign variants across
line roles at the local width-unsupplied marginals. E1987
excludes centrally symmetric role states at these marginals.
Can a normalized direct link predict actual held words across
roles, and does explicitly supporting edits help over copying?
E1777/E1780 score a narrower aligned same-role frame. E1783
tests rate capacity for maximal equality with residual edits
on a separate, smaller cross-role scope. Neither charges the
joint words under these full width-unsupplied marginal laws.

## Frozen sources and frame

Only E008 strict derived TRAIN, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor. Literal SHA history
UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008, E1777, E1780,
E1783, E1971, E1972 and E1984–87. Leave all exact earlier
scopes closed. No old result payload, raw, protected,
historical, images or outside source.

Rebuild E1972's whole-line held parity and original three roles.
Both witnesses retain their own E1971 BOTH_LOCAL fitted word
probabilities. The model receives actual roles, familiar
status, and same-page opposite-parity donors. Target widths
and spellings are absent from the probabilities and partner
placement. A forecast covers all familiar slots of the held
part, including slots with no proposed partner.

## Shared geometry and pair kernels

Use original line/slot identifiers only. First find an exact
maximum bipartite matching from interior occurrences to
first or final occurrences on other lines. Then match
remaining first to remaining final on other lines. Both
stages use sorted identifiers and a fixed augmenting path
order. The combined result is a predetermined two-stage
placement with no slot reuse. It need not maximize across
all joint role allocations. Use the same placement for
COPY and EDIT. IID independently draws all words.

For roles r and s, let q_r,q_s denote exact marginals.
Both active kernels assign diagonal equality mass
d(w)=min(q_r(w),q_s(w)). The remaining two word stocks
have disjoint supports. COPY couples the residuals
independently, normalized by their common residual mass.
EDIT enumerates every directed one-substitution or one-indel
edge between the two positive residual supports. A flow on
each allowed edge is the lesser of its available left mass
divided by outgoing degree and available right mass divided
by incoming degree. Draw the remaining residual mass
independently after subtracting that certified flow. This
is a finite normalized word-pair law, with the same exact
equality as COPY. It is a fixed constructive edit law,
rather than an optimized upper envelope.

Inactive matched links and every singleton are independent.
All blocks are drawn independently conditional on the
supplied information. Both active models use the same
strength in each witness/fold. For an outer held fold,
each inner calibration fold builds its marginal and stock
using only the other groups outside both folds. The other
outer folds therefore provide the matched geometry, observed
cross-role exact incidence, independent rate and maximum
exact-coupling slope. With equal group weights solve the
one-parameter exact-rate equation, constrained to
[0,M/(M+1)], where M is the number of calibration links.
The upper bound retains enough independence for finite
held log scores. Use midpoint certified product bounds,
round strength to 1e-9 and constrain again. Apply this same
strength to COPY and EDIT without any held fit.

## Held decisions and checks

Score complete conditional familiar word vectors. Log
probability is the independent score plus a joint score
increment for each disjoint link. Average bits per held
familiar slot within each physical group, then equally
across groups. Require the held panel to have 200 matched
edges in 25 groups per witness. Require 100 edges in 20
groups for each positive-slope calibration fold. Preserve
failed support and zero edits. No fallback fit.

Use fixed 2,000 group intervals, seeds 1988000 and
1988100 and offsets 0–2 for COPY-IID, EDIT-IID and
EDIT-COPY. A score winner needs both advantages above
.005 bits per slot at point and all deletions with positive
group ranges in both witnesses. Otherwise OPEN. The sign
test for COPY over EDIT uses the symmetric rule.
Compute separate exact, substitution and indel expected
rates on every distinct-line cross-role pair. Use outward
product enclosures and the same three practical ±1 per
thousand tolerances in both views, all group deletions and
group ranges. Offsets 10–18, by IID/COPY/EDIT and event.
Report classification of the score and calibration separately.

Verify held counts against the published E1972/E1986
anchors, correct fold isolation, exact pair and marginal
normalization, independent match construction and checks,
opposite score illustrations, and both invented phases.
Source-free dispatch. Local estimate up to eight minutes
per phase, hard 900 seconds, 512 MiB, 4 MiB result and
1 MiB progress. Checkpoint calibration folds and held
groups. Preserve original failures and retire unused
passes. No native retry/backfill. A model can fail because
of chosen placement or fixed marginals. No role pairing,
historical meaning or language is determined.

# E2061 — Forecast which supplied endings pair with which starts

## Frozen observable

Use the exact E008 archive identified in the registration. The
established strict parser retains eligible TRAIN lines with neither
source decoration nor uncertain token/unit content. Preserve ZL and IT
separately, original token boundaries and role (first, body, last).
Fix each word's typed and canonical widths jointly, requiring both
widths at least two to separate the first and last slots. Within each
literal page and role/width cell, order tokens by original locus key
and original token index. Pair the first half with the last half in
order, dropping the middle token in an odd cell. Each word enters at
most one query in a witness. Skip a pair on the same original line,
a cell with no word on other pages of the physical group, or a pair
with tied starts or tied endings in either map. These selections
do not depend on which start receives which ending. Score the same
queries in the two maps. The only challenge is the actual pairing versus
the exchanged endings, conditioned on both starts, both endings,
role, widths, geometry and donor eligibility. Word interiors are unused.

## Rival forecasts

GLOBAL fits all strict words outside the entire physical development
fold. For each of the four endpoint combinations use the stratum count
plus 16 times the pooled outside-fold pair mass, with add-one smoothing
on the observed endpoint alphabet plus an unknown entry. An out-of-fit
pair gets the add-one mass. The diagonal product divided by the
off-diagonal product gives odds o for the lexically ordered endpoints.
The 2-choice probability is o/(1+o). COIN is the independent endpoint
law on this target, where row and column factors cancel.

Let the alternative group odds be o times one of 1/4, 1 or 4 with
frozen prior weights 1/4, 1/2 and 1/4. UNUPDATED mixes the three
proper probabilities with these weights. COMPANION updates the same
prior from actual joint counts, restricted to the same two starts
and same two endings, same role/width cell, pooled over all other
literal pages of the held physical group. Condition exactly on the
four donor row and column sums. For row sums r0,r1 and column sum c0,
an upper-left count x has weight choose(r0,x) choose(r1,c0−x) times
(shift times o) to the power x. Normalize over all feasible x.
An immobile table has likelihood 1 for every shift and supplies no
association update. Target counts outside the two markers and all
other target-page words are unused in model fitting. The two maps
may have different donor table mobility. The fixed shift mixture is
a small rival, with no claim to cover all forms of association.

## Decision, checks and resource bounds

Primary scores are equal physical-group mean bits per paired choice,
with paired group resampling and every group deletion. Supply full
mean scores, COMPANION minus UNUPDATED, COMPANION minus GLOBAL and
diagnostic GLOBAL minus COIN. Each contrast requires 100 pairs in 15
groups plus 40 pairs in 12 groups with differing predictions (for
both primary contrasts, these responsive pairs must have mobile
donor tables). Group means use every scored pair, with zero changes
retained. The practical margin is 0.01 bits per paired choice.
Positive, negative or equivalent requires the frozen interval and
every deletion to pass the corresponding 0.01 boundary. All eight
primary tests must be positive for COMPANION_ASSOCIATION. Any
unassessable primary yields UNASSESSABLE. Otherwise the joint status
is OPEN. Report individual qualified results, including negatives.
The diagnostic cannot decide the primary joint outcome.

Compute probabilities exactly and record on a nearest 10^30 grid.
Audit via outside-fold subtraction, physical-group minus page
subtraction and direct binomial weights rather than recurrence.
Owned controls check exact normalization, reversed alternatives,
fixed margins, neutral immobile tables and same-versus-crossed
observed associations. Independent roster and source-count checks
use original strict line counts. Preserve started journals, group
progress and receipts. One new producer and one auditor pass on
the exact archive. Regressions and preflight precede both. Fixed
240 s and 768 MiB per phase. One MiB progress and four MiB encoded
result per phase. Stop on failure or cap, preserve original partial,
retire any unused phase. No protected or raw reading. This is
adaptively reused TRAIN, with correlated maps and witnesses.

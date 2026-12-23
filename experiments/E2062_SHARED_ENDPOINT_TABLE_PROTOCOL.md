# E2062 — A joint cross-page endpoint law with fixed page marginals

## Selection and inputs

Read one exact E008 strict derived TRAIN archive per phase. Retain
separate ZL and IT, original literal pages and physical groups,
original tokens and role. For each word require at least two units
in both maps. Fix the cell (first, body or last role, typed width,
canonical width). Represent the first and last unit in the scored
map. Fit the catalog separately by view and map outside the entire
physical development fold. Pick exactly the two most frequent starts
and two most frequent ends, sorted lexically for order and ties,
at each role/width cell. No held data affects which markers are used.
Filter each page's cell to words with both endpoints in its catalog.
Record the diagonal and crossed counts, including zeros. Condition
on the two restricted start and two restricted end counts. Tables
with no legal variation are immobile and give likelihood 1 to each
law. The tested unit is one physical group and role/width cell with
at least two different mobile literal pages. Other mobile tables
cannot measure sharing and remain counted. Cohorts may differ by map
because each map projects its own markers. No word interior or
protected material enters the fit.

## Rival laws with identical single-page marginals

Use E2061's exact outside-fold odds from the four cell weights.
Each cell weight is its stratum count plus 16 times its add-one
outside-fold pooled pair mass. For the lexically ordered markers,
o is the diagonal product divided by the crossed product. The three
possible association odds are o times 1/4, 1, or 4, with fixed
weights 1/4, 1/2, and 1/4. Each page distribution at given odds
normalizes the conditional hypergeometric weights
choose(r0,x) choose(r1,c0−x) odds^x for all feasible upper-left
counts x given both row totals and the first column total.
The laws both use exactly these probabilities and weights.

SHARED draws one odds multiplier per tested group/role/width cell.
It mixes the products of the pages' probabilities. SEPARATE redraws
for every literal page and multiplies the marginal mixtures.
Therefore a single-page probability is identical in the two laws.
Both condition on all pages' endpoint margins. They leave their
generation, whole word spellings and length distribution outside
the comparison. In the diagnostic scale from zero to one across
feasible counts for each page, compare the observed cross-page
covariance about the unupdated marginal mean with zero under
SEPARATE and the conditional expected covariance under SHARED.
The conditional expected covariance is nonnegative because each
page's expected count increases with the same odds multiplier.

## Frozen decisions and resources

Use the complete joint log probability ratio, in bits per
supported mobile table per group. Weight physical groups equally.
Require at least 45 supported group/cell combinations, 15 groups
and 90 mobile tables, plus at least 30 differing joint probabilities
in 12 groups. A group enters only if it has a supported cell.
The practical margin is 0.01 bits per table. Apply the existing
paired group range, all deletion decisions and arithmetic bounds.
The secondary covariance diagnostic uses an absolute margin of
0.001. It cannot decide the score comparison. Score signs,
equivalence and coverage are separately reported. All four maps
must pass a common decision to establish the corresponding joint
outcome. Otherwise report OPEN or UNASSESSABLE. No effect has the
status of independent confirmation in adaptively reused TRAIN.

Producer uses integer binomial weights and a direct mixture of
products. Auditor reconstructs the fit table by subtraction, uses
adjacent probability ratios and verifies the mixture by sequential
posterior integration. Verify one-page equality, exact reflection,
known opposite and same associations, and full end-to-end invented
recovery in both views and maps. Store cell scores and covariance
on the nearest 10^12 grid. Ordered log subtraction accepts at most
2^20 binary digits per exact ratio component and group rates are
enclosed by an additional 10^-8 guard before decisions. Keep exact
counts, hashed fits, original progress and any failures. One CPU
producer and one auditor pass, 240 s and 768 MiB each, one MiB
progress and four MiB encoded output. No retry, retuning or
backfill after a native failure. No raw source, image or network.

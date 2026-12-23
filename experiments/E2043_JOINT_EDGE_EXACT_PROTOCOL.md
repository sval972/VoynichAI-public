# E2043 — Joint capacity for edge replacements and exact repeats

## Fixed roster and alternatives

Use one producer and one auditor pass on the E008 strict derived
TRAIN archive with SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Resolve the literal history lookup with authored E008, E1997,
E2010, E2025, E2029, E2030, E2041 and E2042 dispositions. No old
input pass or result body is reopened. Keep the same separate
witnesses, typed and canonical units, held physical folds, supplied
familiar slots and original different-line/different-role pair
opportunities. E2041 observed edge counts and E2029 geometry and
total replacement counts must reconcile, as must E2025's published
exact-lift values within its rounding precision.

Define X as the lift for exact word matches and Y as the lift
for unique first/last replacement-only pairs above the independent
product of the same packed word marginals. Scale to per thousand
original pair opportunities. Both predictions supply page parities,
line roles, familiar positions and the common other-fold-and-donor
word law. Actual widths and words remain withheld in the prediction.

- **Template family.** Reuse the two E2042 whole-word laws with
  independent activity and optimal legal cap at each part. Either
  edge variant or the independent law can be chosen with arbitrary
  part-specific probabilities. The conditional covariance at an
  arbitrary activity scales with its second moment. Thus the
  attainable pair rates for the part are the convex hull of IID
  and both maximal-activity vectors. A paired equality word can
  share more than one projected key. Sum all shared-key terms
  before subtracting the centering term. Include both edge sites
  with their same-mode correction.
- **Isolated family.** Fix E1988's disjoint geometry-only placement
  and use the E2029 greedy product-residual law with opportunities
  restricted to the edge-replacement-only graph. Choose directed
  edges by decreasing minimum of available word masses before
  allocation, then literal ties. Allocate each cell once and fill
  the remaining equal row and column mass with its normalized
  product. This preserves both slot marginals. Only the fixed
  matched actual positions have a direct altered joint law.
  Mix that constructed whole-part law with IID at arbitrary
  part-specific probabilities. The returned convex segment refers
  to this one construction. A failed segment does not exclude
  all disjoint assignments or all possible pair laws.

## One-sided joint capacity

For each witness and map, denote observed lifts above IID by
`(Xobs,Yobs)`. Pool parts by original opportunities within a physical
group and weight physical groups equally. Compute the minimum over
model mixtures of

```
rho = max(X - Xobs, Yobs - Y)
```

A positive rho means the model must overpredict exact recurrence
or underpredict edge recurrence by at least rho. The selective
criterion does not require an exact calibration in both directions.
A negative rho is simultaneous one-sided room.

Enumerate each part's at most three vectors. Discard dominated points,
form its upper concave frontier in increasing X, and add all weighted
frontier segments in decreasing slope. The function above is minimized
where X+Y=Xobs+Yobs, or at the appropriate frontier endpoint. Independently
certify each answer by a dual lower bound over the original vectors.
The dual weight on the first violation is slope/(1+slope) at an interior
crossing, and 1 or 0 at the relevant left or right endpoint. Every
part's contribution is the minimum of the dual weighted coordinates
over its original unsimplified vertices.

Use exact integer role law products with denominator Q squared.
Round template shifts outward for each directed word pair at that
denominator. Keep isolated shifts rational through each part total
and then round outward once. The
optimistic frontier takes every X lower endpoint and Y upper endpoint.
The pessimistic frontier reverses that selection. Optimize both and
maintain exact common group scales. Recompute the frontier for each
full physical group deletion and each of 2,000 group resamples.
Fixed seeds 2043000 for ZL typed, +10 for canonical, +100 for IT.
Use group percentile endpoints at sorted indices 50 and 1949.

Both events require at least 50 hits across 15 physical groups, with
5,000 pair opportunities and 25 physical groups shared. EXCLUDED
requires optimistic full and every deletion above +1 per thousand
and a positive resample lower endpoint. ROOM requires pessimistic
full and every deletion below −1 and a negative resample upper
endpoint. Otherwise retain OPEN or UNASSESSABLE. The across-panel
verdict requires all four panels in the same state, otherwise OPEN
or UNASSESSABLE. Report both alternatives on identical opportunities.
Any exclusion is conditional on the supplied marginals and geometry.

## Phase controls

Known answers must show a marginal-preserving law, both full rate
calculations against direct conditional probabilities, and a case in
which the separate edge rate can be reached but the joint template
criterion fails while a matched disjoint law has room. Check
frontier optimization against unsimplified dual numerics and exercise
both complete invented archive paths and actual receipt shape. Use
local CPU. Limits are 1,080 s and 768 MiB per phase, 4 MiB decoded result
and 1 MiB progress. Checkpoint each fold and group. Preserve consumed
passes, original technical failures, and any partials. Retire unused
passes if a native phase fails. No native retry.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1027 — A new centered isotropic map: domain and continuity

22 October 2026. Source-free mathematical control; no source history lookup is
needed because no retrieval, cached source coordinates, pixels or labels are read.
E1017's original per-axis map/results/None forecasts/eight absent score artifacts
remain unchanged. This new map differs on nondegenerate inputs too: it is not an
extension, selected limit, epsilon patch or zero-axis fallback for the old map.

## Question and frozen map

Can one positive shared extent define a centered map when exactly one coordinate
column is constant? For an ordered finite nonempty point list P, let minima l_j,
maxima h_j, ranges r_j=h_j-l_j, midpoints m_j=(h_j+l_j)/2 and D=max(r_0,r_1).
For D>0 define U_j=1/2+(p_j-m_j)/D, then orientation4=(U_0,1-U_1).
For D=0 return UNSUPPORTED_POINT_CLOUD, with no coordinate or score fallback.
This centers the shorter extent, retains coordinate aspect ratio and uses one
formula throughout its positive-D domain. Coordinate aspect ratio need not be
physical aspect ratio: field meanings/units are still unverified.

PRIMARY forecast True: all 729 ordered triples over the nine integer grid points
{(-1,-1),(-1,0),..., (1,1)} yield exactly 720 supported and nine all-identical
unsupported cases, with bounded outputs, centered collapsed columns and all fixed
equivariance checks passing. No source sample or fitted parameter is involved.

SECONDARY forecast True: the finite complete certificate satisfies the explicit
stability bound below, alongside a separate analytic proof on every D>0 input.
Finite results corroborate the proof; they do not prove universal continuity.

## Full fixed ledger and independent computation

Enumerate triples lexicographically, including repeated points and all nine
unsupported triples. A uses Fraction/min/max; B uses reduced integer pairs,
cross-products, manual extrema and rational operations. Store all source triples,
domain status, spans, D, normalized rows and every transformed result exactly.
Compare entire canonical ledgers and reconstruct both summary projections.

For each supported triple test translations (0,0) and (7,-3), crossed with uniform
positive scales 1,2,1/3. Test first-axis reflection and coordinate interchange,
using their explicitly transformed orientation4 outputs, not axis tuning. Test
the reverse point order gives exactly reversed normalized output. A constant
coordinate must normalize to 1/2. Test all outputs lie in [0,1]. All-identical
triples must remain unsupported under these transforms; retain them in ledger.

For every supported triple define Q by moving only its first point by
(1/7,-1/11), delta=1/7. Record Q and both full normalized point lists, D(P),D(Q),
their maximum normalized-coordinate difference and 3*delta/min(D(P),D(Q)).
Both D values must be positive; every difference must be at most that bound.
No finer grid, adaptive perturbation, source rescue or larger cohort this scope.

Analytic certificate: if corresponding points differ by at most delta, extrema
and midpoints differ by at most delta, D differs by at most 2*delta, and each
centered coordinate has magnitude <=D/2. Subtracting a/D and b/E gives
|a/D-b/E| <= 2*delta/D + (E/2)*2*delta/(D*E) = 3*delta/D,
hence the conservative bound with min(D,E). Min/max and arithmetic are continuous
where D>0. Reflection preserves absolute differences. This proves continuity
there, including exactly one collapsed axis, while making no claim at D=0.

Any missing case, malformed output, unsupported unexpected input, over-bound,
process failure or ledger disagreement makes scientific outcomes None, with no
partial success count or selected subset. No scores/images/physical comparison.

## Release and correctness

Register and commit before implementation/evaluation. Qualify strict reduced
rationals, booleans versus integers, zero/negative denominators, malformed/empty
point lists, extremes, tiny positive extents, unsupported repeated points, known
unit-square/vertical/horizontal outputs, translation/scale/reflection/swap/order
controls and a deliberately aspect-distorted negative control. Both-position
failure/missing/deadline/disagreement/missing-mutated-truncated ledger controls.
Use owned fixtures distinct from the actual grid enumeration. Freeze code/config/
runtime and commit qualified release; completed launch before actual enumeration.
4MiB reserve, full ledger <=4MiB, v6 owned-tree guard. Notify before longer work.
One complete authored ASCII aggregate <=4096 bytes, once-only original return.

## Interpretation and preservation

Report question/approach/findings/limitations/next step in plain language. A
positive establishes a mathematical domain/stability property of a new formula,
not physical coordinates, ink, pen width, stroke segmentation, letter identity,
writer independence, historical comparability, native units or decipherment.
No source/corpus/validation/test/holdout read or actual model score is authorized
by this protocol. Any cached full-cohort use needs its own prospective scope and
must report development exposure and model change, without reinterpreting E1017.
Preserve raw/checksums/uncertainty/separate witnesses/frozen results/27 original
partials/closed views/LFS/local commit map/splits/exposures; update state/session/
seal/checkpoint, commit locally. No push/publish/contact/cloud/provision/reset.

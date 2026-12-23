_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1645 — Bound the width-frequency change needed to match i and ii

## Inputs and scope

Use the E1644 producer archive once in the producer phase
and its byte-identical complete auditor archive once in
the auditor phase. Verify exact pinned SHA256 and full
source outcome. The bounded history lookup is reconciled
through E1644 and its closure. Use its exact group totals,
role/length/fold strata, width-plan frequencies and exact
within-plan i and ii expectation intervals. Verify their
fixed-prior and unrestricted summaries. E1644 native passes
stay closed. No raw, E008, protected, image, outside access

Let the width departure be the equal-physical-group mean
of within-group mean total variation between the original
and replacement width distributions for each word slot.
Keep each slot's original allowed plans and complete piece
marginals. A slot-specific choice can depend on arbitrary
context. Arbitrary coupling is free within each width plan.
The pooled stratum mixture can realize any attainable
group-weighted expectations at no greater cost, by convexity
of total variation.

## Exact lower and feasible upper bounds

For each view use outward facet normals from both exact
E1644 chains, and all nonzero integer directions with
coordinates from -3 to +3. Normalize each to L1 norm one
and deduplicate. The upper and lower chain slopes, vertical
limits and each added direction are decided without selecting
from native agreement outcomes.

For a direction, choose the ii interval endpoint favored
by its signed coefficient. For a stratum, transferring mass
from an original plan to a plan with maximum directional
value gives the greatest gain available from that mass.
A plan atom has capacity equal to its original probability
times the stratum's group-balanced slot weight. Sort moves by
their gain per unit transferred. Fractional greedy allocation
is exact for that direction, by the exchange argument. The
least cost in that direction is a lower bound on the joint
minimum. Use the maximum lower bound across the fixed normals.
Compute it for the observed point and for the closed radius-five
rate box. In the latter, subtract five from the projected
observed value. Rate units are per 1,000 retained words.
Express cost as probability mass divided by 1,000.

Start the feasible upper certificate with the smallest
common mixture amount between the original fitted-width region
and the free-width region that admits the exact observed point.
The original region is a vertical interval. Every inequality
of the mixed polygon uses a facet normal of the free region or
the horizontal axis. Verify the amount using exact membership.
Any such mixture moves no more mass than that amount.

To tighten the upper bound, allow six fixed bisection steps
between the exact point lower and the feasible upper. At each
cost cap, construct feasible points by greedy transfers in
the declared directions and take their inner convex hull.
If the exact target is inside, keep that cap as an improved
upper certificate. Otherwise advance the search bracket only.
Failure to obtain an inner witness does not increase the
rigorous lower bound. Preserve exact support and witness
calculations, deterministic ties and all six step outcomes.

## Frozen decision

Declare a substantial necessary change only if both full
radius-five lower bounds exceed .05 and each remains above
.05 after every one-group deletion at the full view's
selected maximizing box direction. Deletion changes evaluation
weights and rates only. Declare a modest feasible change if
both certified exact-point upper bounds are at most .05.
Otherwise retain the rigorous bracket without a joint size
decision. The threshold concerns one twentieth of probability
mass per slot, not historical plausibility. No predictive fit,
physical interpretation, or test of other signs or word order.

Check the greedy lower bound against exhaustive tiny integral
and fractional transfer cases, exact feasibility and inner
hull construction, point versus box, deterministic ties,
boundary abstention and phase-matched archive framing.
Expected under one minute each. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. One exact derived archive
pass per phase. Keep first failure and retire unused passes.
No retry, source expansion or third certificate search.

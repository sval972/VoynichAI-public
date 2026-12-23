# E1693 — Both coherent ZL spacing policies retain the novelty floor

## In plain language

We tested two actual ways to resolve the recorded spaces, keeping all
disputed cuts or joining across all of them. For each layout we gave
the two models the same vocabulary and amount of fitting text.
One learned spelling counts from the original strict lines. The
other learned from the chosen layout.

Neither layout removes the excess unfamiliar words required by
first draws. The gap survives even when we let the model choose
the most favorable starting role. The refit made first-position
forecasts worse in both layouts. This narrows the issue to the
tested fresh spelling law and its empty-start premise under these
recorded policies. Next ask whether the same kind of mismatch
also occurs in a known historical text.

## Frozen evidence

ALL_COHERENT_FLOORS_VIOLATED, AUDIT_PASS 1.137e-13.
Freeze f757673e08473008c84833a15c812301f3207a58.
JOIN has 5,452 admitted slots and 2,271 starts, SPLIT 5,439 and
2,205. Both cover 45 groups. No strict fit needs to discard any
eligible word to match its group's budget. The two model variants
use identical coherent stock membership and strict splice proposals.

| Layout and law | Favorable actual-role gap per 1,000 [group range] | Any-role gap [group range] |
| --- | --- | --- |
| JOIN FROZEN | +81.499 [45.949,117.650] | +46.116 [17.232,74.608] |
| JOIN REFIT | +90.465 [55.402,126.876] | +53.423 [23.820,82.517] |
| SPLIT FROZEN | +99.061 [64.777,135.296] | +63.123 [33.492,91.367] |
| SPLIT REFIT | +101.490 [66.773,138.485] | +63.863 [34.798,92.411] |

All conditional tail upper bounds are below .01, including the
weaker any-role comparison. For actual first positions, observed
novelty per 1,000 is 390.762 in JOIN and 362.556 in SPLIT.
FROZEN forecasts 634.054 and 623.888, REFIT 647.588 and 628.065.
REFIT minus FROZEN is −.04260 [−.05586,−.03045] bits in JOIN
and −.02144 [−.03381,−.01014] in SPLIT. Neither fits the
absolute seed rates. These are matched training budgets and
one matched stock per policy. The refit changes the spelling
count tables while retaining the strict splice term.

The fixed all-join and all-split policies do not cover every
mixed choice. E1692's broader simultaneous envelope remains
unresolved. Results concern literal units and an adaptive TRAIN
cohort. They give no independent confirmation, historical
writing sequence, physical alphabet, language or semantic result.

Two exact derived E008 TRAIN passes closed with both declared
projections. Both phases under 20 s and 199 MB. No prior result
payload, protected roles, raw, images, outside input or retry.

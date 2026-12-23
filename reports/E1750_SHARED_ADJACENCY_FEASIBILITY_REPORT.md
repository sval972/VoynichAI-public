# E1750 — A shared mixture can reproduce both familiar adjacent rates

## In plain language

We checked whether one set of weights can give both editorial
views their observed rates of identical neighbors and one-edit
neighbors, while keeping each word position's spelling
probabilities fixed. A combination of the two local preferences
can match both rates. Either preference by itself, or independent
spelling choices, fails within this model. The same combination
can still work if any one physical group is left out.

The calculation used the observed rates to find what is possible.
It gives no evidence that those weights predict unseen pairs.
The next study will learn a combined law from separate training
groups and test it against both single-preference models.

## Exact feasibility

COMMON_MIX_ROBUST. The source is E1749's audited coefficient
archive, not its fitted weights. The 2,495 ZL and 7,303 IT
pairs cover 42 and 45 physical groups. Both full views and
87 single-group-deletion panels give 356 half-plane constraints.
Within the fixed simplex, the following coordinate projections
are nonempty for MIX. Every pure and zero option is infeasible
even within each view alone.

| Panels required | Edit weight | Repeat weight |
| --- | ---: | ---: |
| ZL full | .393742–.500099 | .153181–.199442 |
| IT full | .360049–.476543 | .132043–.181249 |
| Both full | .393742–.476543 | .153181–.181249 |
| Both full and all single deletions | .418641–.436121 | .162030–.168747 |

The ranges are projections of a common feasible region, and
their endpoints need not be attainable together. The margins
were .005 for the edit rate and .002 for the repeat rate.
Contracting or expanding the margins by 1e−9 leaves every
feasibility verdict unchanged. The verdict concerns expected
rates on the supplied familiar-word cohort. Leave-one-group
sensitivity and related witness agreement do not provide
independent confirmation.

The rational clipping and variable-elimination artifacts
are byte-identical. Producer 0.89 s, auditor 4.87 s, under
86 MB. Two exact authored coefficient passes closed, with
zero E008 or protected reads. E1749's under-supported
forecast remains unchanged. No language or intermediate
breakthrough.
[Protocol](../experiments/E1750_SHARED_ADJACENCY_FEASIBILITY_PROTOCOL.md)
and closure.

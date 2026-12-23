# E1758 — Arbitrary independent anchors still predict too many triples

## In plain language

The previous study tested one favored spelling and four.
This study allows any number of independent favored spellings,
unequal weights and different weights for each physical group.
It gives the mechanism extra freedom and calculates the
lowest triple rate consistent with the observed pair rate.

Even that favorable lower bound is more than twice the
observed rate in both transcriptions. It stays too high after
every single-group deletion. The evidence therefore constrains
the specified mechanism, rather than just its tested number of
anchors. A different process might link isolated pairs across
lines without establishing a persistent page-wide favorite.
The next test examines that possibility at the same marginals.

## Conditional bound

GROUP_ADAPTIVE_ANCHOR_OBSTRUCTION. Use the exact E1757 aligned
counts for 36 groups per view. The observed triple rate is
.00068403. The table shows rates conditional on meeting the
favorable lower pair target at the .002 tolerance.

| View | Common lower bound | Group-adaptive lower bound | Smallest adaptive gap over full and deletion panels |
| --- | ---: | ---: | ---: |
| ZL | .00149601 | .00149337 | .00043492 |
| IT | .00152341 | .00151985 | .00046179 |

All 74 scenarios have pair capacity. Every adaptive gap
exceeds the .00025 triple margin and is stable to the
declared tolerance guard. The bound allows total anchor
mass up to one and drops the upper pair constraint.
The rational certificate minimizes a relaxation, so it
gives the mechanism more freedom than a realizable
independent-anchor page law.

The result concerns nonnegative independent anchor weights
that are fixed within each physical group, the given reference
anchor distribution and the supplied aligned slot cells.
It leaves page-varying or dependent anchor processes open.
The observed aligned slots are identical across witnesses.
No language or certified intermediate breakthrough.

Producer and auditor artifacts are byte-identical. The exact
primal cost equals the exact dual lower bound in every panel.
Producer 12.90 s and auditor 39.50 s, each under 49 MB.
Two exact authored coefficient passes closed. Zero original
manuscript, protected or outside reads.
[Protocol](../experiments/E1758_ARBITRARY_PAGE_ANCHOR_BOUND_PROTOCOL.md)
and closure.

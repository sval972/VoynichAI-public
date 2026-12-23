# E1763 — Cross-role copy capacity differs between fitted witnesses

## In plain language

We allowed copy links between different line roles while
keeping each role's own spelling probabilities. A linked
pair can share a spelling only as often as its two word
distributions overlap. We compared one copy rate for all
pairs with separate rates for same-role and cross-role pairs.

Each transcription can match its full rates with one
setting. The settings disagree, and even two shared rates
cannot fit both. Neither view keeps a feasible setting
under every single-group deletion. The next study removes
the fitted word probabilities entirely and tests a general
pair-versus-triple constraint on static page vocabularies.

## Evidence

SEPARATE_VIEWS_ONLY, with all support passed. The aligned
views have identical observations: 68,600 same-role pairs
with 1,696 matches and 40,843 cross-role pairs with 697.
The fitted conditional marginals remain separate.

| View | Neutral full-view rate | Separate same-role rate | Separate cross-role rate |
| --- | ---: | ---: | ---: |
| ZL | .20630–.21162 | .16992–.21162 | .20630–.28285 |
| IT | .14492–.18669 | .14492–.18673 | .12234–.18669 |

The cross-role intervals do not overlap, so relaxing the
neutral constraint is insufficient to give one common
setting. The allowed rates are realizable by disjoint
matchings and maximal coupling. The intervals describe
capacity at the supplied familiar slots and marginals,
rather than estimated copy rates or independent forecasts.

Byte-identical AUDIT_PASS. Producer 11.53 s and auditor
11.14 s, both under 114 MB. Two exact TRAIN passes closed.
No protected access, language or certified intermediate
breakthrough.
[Protocol](../experiments/E1763_CROSS_ROLE_COPY_CAPACITY_PROTOCOL.md)
and closure.

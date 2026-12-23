# E2113 — Grouped and literal histories remain unresolved at identical sign inventories

## In plain language

Two kinds of spelling models tried to arrange a known
inventory of signs in a word's middle. One looked back
through the individual signs. The other learned documented
sign groups, then considered every way a candidate
spelling could have been made from them. The second model
had to predict the spelling without seeing how the actual
word was grouped. Both knew the same signs, length,
outer pairs and whether the word had been seen in fitting.

For unfamiliar words, a model looking back one group
had a small lead in ZL over the two-sign literal model,
and a small loss in IT. Neither result cleared its
uncertainty rule. A two-group model improves on the
literal comparison on unfamiliar ZL words, while that
comparison stays open in IT. The next test will keep
the literal models and ask how much their extra history
helps within possible groups and across their boundaries.
These results leave the writer's units and meaning open.

## Frozen decisions

**OPEN_OR_MIXED.** The primary compares GROUP1 over
TYPED2 on unfamiliar normalized ordering, with the same
fitting folds, exact width, two signs at each end,
role, interior inventory, vocabulary membership and
fitted position preferences. The four alternatives
were evaluated on the same candidate set. The literal
weights use the E2108 longer continuation and either
short or long choice history. The grouped laws retain
their own latent starts and stops because multiple
different group paths can emit the same literal edges.
Measured held grouped annotations are absent from
those scores. The prior fit uses them.

The primary has 791/1,642 words across 41/45 physical
groups. ZL has +.06578 with [.03629,.07923] after all
deletions but a full paired interval crossing zero.
IT has −.07620 with [−.09443,−.06559] after all deletions
but its paired range also crosses zero. Deeper group
history is OPEN on unfamiliar words in both, positive
on the full IT and familiar ZL companions. TYPED2 versus
TYPED1 reproduces the same E2109 point estimates and
familiarity counts. Units and uncertainty are equal-group
bits per informative word and fixed-fit 2,000 paired
draws, with the .02-bit point and all-deletion rule.

| Roster | Contrast | ZL [range] | IT [range] |
| --- | --- | ---: | ---: |
| UNFAMILIAR | GROUP1_OVER_TYPED2 | 0.06578 [-0.00948, 0.15096] OPEN | -0.07620 [-0.14813, 0.00086] OPEN |
| UNFAMILIAR | GROUP2_OVER_GROUP1 | -0.00050 [-0.08189, 0.07076] OPEN | 0.05896 [-0.02697, 0.15532] OPEN |
| UNFAMILIAR | GROUP2_OVER_TYPED2 | 0.06528 [0.00724, 0.14069] POSITIVE | -0.01724 [-0.09137, 0.06727] OPEN |
| UNFAMILIAR | TYPED2_OVER_TYPED1 | 0.13119 [0.01578, 0.23735] POSITIVE | 0.28722 [0.16248, 0.41104] POSITIVE |
| FULL | GROUP1_OVER_TYPED2 | 0.02217 [-0.05250, 0.09499] OPEN | -0.06832 [-0.13411, 0.00575] OPEN |
| FULL | GROUP2_OVER_GROUP1 | 0.04095 [-0.02506, 0.11150] OPEN | 0.08788 [0.00016, 0.18440] POSITIVE |
| FULL | GROUP2_OVER_TYPED2 | 0.06311 [0.00465, 0.13634] POSITIVE | 0.01956 [-0.04953, 0.09843] OPEN |
| FULL | TYPED2_OVER_TYPED1 | 0.10933 [-0.07290, 0.25506] OPEN | 0.26543 [0.12691, 0.40280] POSITIVE |
| FAMILIAR | GROUP1_OVER_TYPED2 | -0.06335 [-0.18694, 0.04386] OPEN | 0.01176 [-0.08939, 0.10538] OPEN |
| FAMILIAR | GROUP2_OVER_GROUP1 | 0.16138 [0.02557, 0.32249] POSITIVE | 0.10613 [-0.01053, 0.23251] OPEN |
| FAMILIAR | GROUP2_OVER_TYPED2 | 0.09803 [-0.00075, 0.21736] OPEN | 0.11790 [0.02334, 0.22396] POSITIVE |
| FAMILIAR | TYPED2_OVER_TYPED1 | 0.33601 [-0.34997, 0.90666] OPEN | 0.34097 [-0.10118, 0.75189] OPEN |
| WITHOUT_FREE_I_E | GROUP1_OVER_TYPED2 | 0.05507 [-0.03430, 0.15366] OPEN | 0.06931 [-0.01127, 0.15055] OPEN |
| WITHOUT_FREE_I_E | GROUP2_OVER_GROUP1 | -0.00151 [-0.09005, 0.07975] OPEN | -0.00718 [-0.10200, 0.08625] OPEN |
| WITHOUT_FREE_I_E | GROUP2_OVER_TYPED2 | 0.05356 [-0.00649, 0.12066] OPEN | 0.06212 [-0.02339, 0.15294] OPEN |
| WITHOUT_FREE_I_E | TYPED2_OVER_TYPED1 | 0.09380 [-0.12899, 0.29537] OPEN | 0.23224 [0.01969, 0.44064] POSITIVE |

All four cohorts pass their support gates. Full support
947/2,126, familiar 156/484, and no free i/e 343/897.
Capped 7/8 prior to vocabulary membership. Unequal
differences from E2106 at the broader fixed-ends score
can reflect inventory, model conditioning and eligibility.
This score does not determine a physical sign alphabet.
The manuscript material is adaptive TRAIN and the
witnesses are correlated. No certified intermediate
breakthrough or established reading.

## Verification and source closure

Exact independent enumeration covers both fitted laws,
latent paths across supplied edges, unrestricted
and membership-filtered permutation classes.
Source-free witness volume and 84 regressions pass.
Producer/auditor 17.895/19.221 s, 83,518
encoded bytes. Native max score difference 5.684e−14.
The independent output-only check verifies source
and result hashes, disjoint held folds, stock and group
inventories, exact score margins and the original typed
counts and points. Both strict derived E008 passes
consumed and closed. No native repair, image, raw,
external, historical or protected source read.

[Protocol](../experiments/E2113_GROUPED_LITERAL_INVENTORY_PROTOCOL.md) |
Closure |
[Strategy review](RESEARCH_REVIEW_20261117_INTACT_GROUPS_AND_GROUPED_LAWS_CYCLE.md)

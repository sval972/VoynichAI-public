# Does holding out a leaf also hold out its parchment sheet?

**For 15 of 27 eligible VAL leaves the answer is no.** Their conjugates are in TRAIN. Within eligible material, 27 physical sheets have both leaves present: 15 TRAIN/VAL, 10 TRAIN/TRAIN and 2 VAL/VAL. One TRAIN/TRAIN sheet, ff.85/86, was already one combined split group. The two VAL/VAL sheets are ff.44/45 and 107/112. Shared parchment is therefore a real dependency in the sampling design. Its effect on lexical performance remains unmeasured. Full eligible roster and controls

The physical pairs come from Layfield and Davis, *Digital Medievalist* 19 (2026), §32, Table 5, including gaps. We used the physical conjugates only. The published order optimized from page vocabulary supplies no independent label here. We counted each folded panel with its numbered physical leaf, preserved the original split of its group, and restricted the inventory to the 47 TRAIN and 27 VAL groups available after exclusions. These 74 groups contain 75 numbered leaves. Of 58 sheet positions in the published collation, 27 have two eligible leaves, 21 have one and ten have none. Those last two counts include losses and closed or excluded material. E2368’s eleven competing page turns address a different question. [Table 5](https://doi.org/10.4000/16k0a) · [Accessible copy of the published table](https://ic.unicamp.br/~stolfi/EXPORT/papers/by-tag/papers/voynich/general/projects/voynich/docs/2026-layfield-davis-2331.pdf#page=12) · [E2368 decision](E2368_FACING_EDGE_CONTINUITY_DECISION.md)

A matched comparison fixes the query leaf and substitutes a wrong partner for its conjugate. All three leaves must have the same single recorded hand, Currier A/B and section across their eligible panels; missing or mixed records are excluded. These are the labels in Allen’s dated page index. They are working strata, not newly adjudicated hands. The wrong partner must be in the same quire and same original split as the true partner. Exactly 22 of the 27 sheets meet the metadata condition before matching a foil. The remaining five are listed with the underlying labels in the roster. Folio distance is the absolute difference between original folio numbers. The primary narrow comparison permits a difference of one folio in that distance. Exact distance and preserving direction provide sensitivity checks. [Metadata source and credit](https://ryanallen.com/voynich/glyph-map.html)

| Comparison | Anchored offers | True sheets | Quires | Maximum trials using mutually disjoint sheets |
|---|---:|---:|---:|---:|
| All development, exact distance | 7 | 6 | 6 | 6 |
| All development, within one folio | 32 | 18 | 10 | 12 |
| All development, within one and same direction | 16 | 12 | 7 | 7 |
| Original VAL query, TRAIN partner and foil, exact distance | 3 | 3 | 3 | 3 |
| Original VAL query, TRAIN partner and foil, within one | 12 | 9 | 6 | 7 |
| Original VAL query, TRAIN partner and foil, within one and same direction | 5 | 5 | 3 | 3 |

An anchored offer counts one choice of query, mate and foil. Across all development there are 30 distinct wrong unordered pairs in the 32 offers. The disjoint bound forbids reuse of the sheet containing a foil as well as reuse of the true sheet. At exact distance the only possible different leaf lies on the opposite side of the anchor. Matching exact distance and direction therefore gives zero comparisons.

| VAL leaf | TRAIN conjugate | Eligible TRAIN foils within one folio of the original distance |
|---|---|---|
| f4 | f5 | f2 |
| f17 | f24 | f23 |
| f19 | f22 | f23 |
| f21 | f20 | f22, f23 |
| f30 | f27 | f28, f32 |
| f37 | f36 | f38 |
| f79 | f80 | f77, f78 |
| f113 | f106 | f105 |
| f114 | f105 | f106 |

**Decision for evaluations.** A project result described as generalizing to unseen parchment should keep both conjugates out of training. Original split labels and earlier verdicts stand. For a prospective development sensitivity check, hold each eligible VAL query fixed, hold all other training data fixed, and compare removing the TRAIN mate with removing a matched TRAIN foil of comparable training volume. Use a predeclared lexical endpoint and weighting, with repeated offers counted once per query and reported by quire. Training volume, text availability, and matched-foil independence would still need verification before a score.

The nine supported original queries yield at most seven mutually sheet-disjoint contrasts in six quires. Even if every quire moved in the same direction, the smallest one-sided fair-sign probability would be 1/64. With exact distance, or with preserved direction under the one-folio allowance, the limit is three quires and 1/8. Under an optimistic independent-quire binomial model, six wins out of six have a one-sided 95% lower bound of 0.607; three out of three give 0.368. These are best-case resolution limits. The roster supports a bounded development sensitivity comparison and a sheet-disjoint evaluation design. It cannot quantify bias in existing scores, establish manuscript-wide lexical dependence, or identify reading order. No words, lexical statistics or E2368 edge outcomes were used for this inventory. [Reproduce counts](../tools/conjugate_evaluation_inventory.py) · Independent packing check

**Exposure, 30 November.** Public literature previews identified a hand change on sealed f.115 and discussed mixed bifolia including f.66. Published comparison and example pages were visible as literature metadata. Those examples, quotations and derivative predictions are excluded from future FINAL credit. Neither example informed the rules or supplied an eligible comparison. No protected manuscript files or images were opened.

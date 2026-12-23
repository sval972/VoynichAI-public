# E1580 — Repeated lexical pairs lack informative order support

## Plain-language account

**Question.** When the same two words occur with other words between them,
does their order carry information beyond where each word typically appears?

**Approach.** Compare exact directions allowed by each line's word inventory,
both lengths, edge marks and endpoints. Fit each word's tendency to occur
earlier or later in other physical groups. The second model can learn a
specific pair's departure from these individual tendencies. It requires
examples of that pair in more than one fitting group.

**Finding.** The scaffold allowed both directions for 724 ZL and 2,629 IT
occurrences. Of those, zero ZL and sixteen IT occurrences had the required
training examples for a pair-specific comparison. Neither witness reached the
frozen minimum. The study stopped before testing prediction gains.

**Limit.** The finding is about coverage under the chosen conditioning and
literal word identities. It leaves both individual and pair-specific order
effects unresolved, including any syntactic interpretation. The two witnesses
are related and the word inventory was supplied.

**Next step.** Retire this exact order comparison. Sparse lexical support in
E1578 and E1580 favors a study with broader support or an independent known
historical mechanism, without loosening either completed selection rule.

## Frozen result and closure

`UNASSESSABLE_NONADJACENT_SUPPORT`, exact `AUDIT_PASS`, freeze `85ecd6afd5`.
All 2,257 rows, 17,676 tail words and 43/45 groups retained, with full
grouped-count coverage. Occurrences are labeled combinations of different
eligible interior spellings, separated by at least one intervening slot.

| Quantity | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Nonadjacent occurrences | 6,950 | 20,981 |
| Adjacent occurrences outside the direction event | 2,817 | 7,584 |
| Scaffold-mutable nonadjacent occurrences | 724 | 2,629 |
| With repeated fitting-pair support | 0 | 16 |
| Groups / distinct pairs with repeated fitting support | 0 / 0 | 11 / 7 |
| Required occurrences / groups / pairs | 100 / 15 / 20 | 100 / 15 / 20 |

The main comparison and secondary all-mutable scores were retired for both
witnesses. The audit saved its complete candidate before comparison. The
producer and audited candidate are byte-identical, with SHA256
`5e3bff7b2bb87aa49b9b8b5bb0a6023ddc378f8587faf47df91f67fd5b77d1b4`.
Producer 1.015 s / 53,870,592 bytes peak; auditor 1.023 s / 53,653,504 bytes.
The six exact TRAIN or rule passes are consumed and closed. No raw,
protected, image, external access, cap failure or retry. No intermediate
breakthrough. [Protocol](../experiments/E1580_NONADJACENT_ORDER_PROTOCOL.md)
and closure.

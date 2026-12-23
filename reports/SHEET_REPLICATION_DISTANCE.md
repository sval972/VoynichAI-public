_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# No second gathering for the five-pair proposal


## Replication ceiling

The roster verifies the two pinned metadata objects, positive development membership and collation. Use all its exclusions. Grant every permitted leaf represented on at least one side, even granting both numbered leaves of a combined group where represented. Subpanels and multiple sides do not create extra leaves. Of the 19 other collation spans, only two even have room on paper for five pairs. **Zero** have ten admitted leaves. Even arbitrary disjoint pairing, which drops the nested geometry, gives at most four pairs. Requiring both ends of the recorded nested sheet gives at most four as well. Counting either by reflection in the span midpoint or by enumerating the pairs gives the same result.

The maximum remains four with one common recorded hand, section and variety represented on every participating leaf. This last calculation unions positive labels across admitted sides of each leaf and takes the maximum for a single label triple in a single gathering. Label provenance requires an agreed metadata combination at some locus plus the hand attribution, even when the text would be unusable. Missing labels grant no evidence. This is an optimistic metadata ceiling for that restricted comparison. It does not count usable words or prove scribal uniformity. The unrestricted ceiling already settles the stop. See also the [earlier, different exact-distance design](CONJUGACY_DISTANCE_STOP.md).

## Would monotonically declining repetition favor the other pairs?

Only under stated conditions. Use the ten retained leaves in current order. Compare four outer mates with all 40 pairs from different sheets. The inner mate never enters as a positive pair. Its leaves remain in the comparison pool. Each distribution is separately normalized, either equally per pair or with mass proportional to the product of the two retained token totals. Use rank difference on the original ten positions or original folio-number difference. Never close up gaps after an omission.

Let F and G be the resulting proportions within distance d for outer mates and nonmates respectively. For any common nonincreasing match probability p(d), the expected outer rate minus the comparison rate is

    sum over d of [p(d) − p(d+1)] [F(d) − G(d)].

This follows by writing each value as a common terminal value plus its successive drops. Thus F ≤ G everywhere is necessary and sufficient for the prediction to hold weakly for every such law. Larger mean separation alone is insufficient. The identity concerns expected rates at the specified weights, without requiring independent pairs.

| Scale and weights | Full | Drop one outer pair, keep 40 controls | Drop its sheet from both, 24 controls |
|---|---|---:|---:|
| Rank, equal | Ordered | 3 of 4 ordered | 4 of 4 ordered |
| Rank, products | Ordered | 3 of 4 ordered | 4 of 4 ordered |
| Folio, equal | Ordered | 3 of 4 ordered | 4 of 4 ordered |
| Folio, products | Ordered | 2 of 4 ordered | 3 of 4 ordered |

Every other case **crosses**. For explicit invented counterexamples give a token pair probability 0.006 through a fixed distance and 0.003 beyond it. With controls fixed, cutoff 7 reverses the expected contrast in one rank omission under each weighting. Cutoff 9 does so in one folio omission under each weighting, and 7 in a second product-weighted folio omission. With both pools reduced, folio cutoff 7 still reverses one product-weighted omission. The sign is exactly the sign of F minus G at the specified cutoff. An arbitrarily small strictly decreasing perturbation preserves a strict reversal. These are mathematical examples, with no measured probabilities supplied.

The full ordering constrains only a common response to this particular distance. Current order may differ from writing order. Varying baselines, topics or local gap laws need not obey the comparison. Shared leaves and uneven token counts prevent treating the controls as independent replicates. Dominance supplies no randomization law or evidence of binding practice. The [same-page alternative](SAME_PAGE_ALTERNATIVE.md) stays open.

**Verification.** Local arithmetic ran with `python -I -B -S tools/sheet_distance_limits.py` and in turn `test`, `replicate`, `distance`. On inventions it checked missing labels and missing leaves and all 10,000 ordered combinations of two two-point pools with distances 1–5 and masses 1–2, checking every step law. The distance input used the previous geometry checks on the approved E2394 numeric object only. Integer histograms and direct complementary weighted sums agreed at every integer cutoff, and the integrated gaps reproduced the reverse difference in weighted means. No addresses, capacities or individual assignments exported. No word, incidence or score reads, study or change to earlier holds.

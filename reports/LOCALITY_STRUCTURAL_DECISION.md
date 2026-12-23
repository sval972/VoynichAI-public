_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Paragraph comparison parked · separate page comparison remains unproved

18 December 2026 · **The two-reading paragraph design stops.** On the approved December representation, one reading has no surviving side even when every remaining strict word slot is allowed to help. This is a feasibility result. No choice was graded.

## Single structural attempt

The [authorized command](../experiments/LOCALITY_STRUCTURAL_LAUNCH.md) at 11ac4ad0db passed preflight under the supervisory decision at f593e9dd80. One clean exit, complete markers and exact aggregate schema. The [guard](LOCALITY_STRUCTURAL_CUSTODIAN.md) keeps original paragraph markers while denying suppliers on all protected rows, including every possible four-line directional window in either reading. These are the only released quantities from the attempt.

| Reading | Position among eligible sites, sides / sheets | Position among all recorded words, sides / sheets |
|---|---:|---:|
| IT | 15 / 7 | 15 / 7 |
| ZL | 0 / 0 | 0 / 0 |

Each convention permits a first slot on every strict supplier. The [layout calculation](LOCALITY_LAYOUT_CEILING.md) grants enough independent word families wherever space permits them. Even the IT ceiling can fall when exact templates, family independence and position must actually coincide. The conservative union can remove real comparisons. Zero therefore concerns this restricted design alone. It cannot establish absence of paragraph variation, describe the earlier less restricted population or validate an alternative mechanism. No attempt remains. Do not read it again.

## Separate question about pages


**Overall upper bound — 24 physical sheets.** Metadata-only checker used just the two pinned objects in roster.py. It never intersects these sheets with the paragraph result. Apply the original development scope and [physical mapping](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md). Require different physical leaf groups, definite equal Davis hands and the same single admitted Currier A/B, hand and section triple on each side. Use the recorded joint stratum, which can include text-ineligible loci. Exclude the unresolved combined foldout. Numbered panels stay on their documented leaves. No assumption of common split beyond development. Count one sheet if any pair qualifies. Grouping leaves by sheet and triple agreed with enumerating side pairs by the page table's sheet identifiers. This gives no word or family availability, eligible pair selection, repeated independent observations or permission to inspect any choices.

## Invented matched-family calibration

One independent pair on every sheet at the ceiling. Each of two halves has k disjoint families, one site per family per side matched on masked template, role and position. A family never recurs in another half or sheet. Each side independently chooses p or q from .16 and .68 with equal probability, once for both halves. Bits are independent conditional on these rates.

For a half let D be the first side's positive count minus the second's. Conditional on p,q, subtract independent Binomial(k,p) and Binomial(k,q) variables. Write u and v for the probabilities D is positive and negative. The sheet sign is the sign of the product of the two differences. Conditional probabilities are u²+v² for positive and 2uv for negative. **Average these probabilities over the four rate pairs only after taking products.** Call the resulting masses P and M. The rest are ties.

Under the null require joint invariance to swapping a whole half's two sides independently on every sheet, given the matching and selection. Each swap changes one product's sign and preserves its magnitude and tie status. Every sign pattern on the m nonzeros is therefore equally likely. Use the inclusive upper binomial tail at 1/20. Under the invented alternative integrate over m distributed as Binomial(24,P+M), with positive count conditional on m distributed as Binomial(m,P/(P+M)). No randomization at the cutoff.

| k per half | Positive | Negative | Tie | Power |
|---:|---:|---:|---:|---:|
| 1 | .19715 | .06195 | .74090 | 20.06% |
| 2 | .35386 | .09728 | .54886 | 48.43% |
| 4 | .51507 | .12491 | .36002 | 74.55% |
| 8 | .62392 | .14767 | .22841 | 84.28% |
| 16 | .67048 | .17177 | .15776 | 84.07% |
| Limit | .75000 | .25000 | 0 | 76.62% |

With different rates, both halves eventually favor the higher rate with probability tending to one. With equal rates the count differences remain symmetric and the tie probability tends to zero (bounded by the largest binomial point mass). Their independent random signs agree half the time. The limit of the finite-k test therefore requires ≥17 positive sheets out of 24 at positive probability 3/4, giving exactly 215667300714075 / 281474976710656. Replacing equal-rate sheets by permanent ties would give a different answer. At moderate k, ties preferentially remove equal-rate noise. The discrete rejection cutoff also varies with m. More sites need not increase power.

[Exact arithmetic](../tools/locality_matched_power.py) with `python -I -B -S tools/locality_matched_power.py` agreed with an independent integer count-difference walk and sheet convolution in every row. Small bit enumerations and all half flips through six sheets verified the laws. The k=1 row reproduces [the four-site calculation](LOCALITY_FOUR_SITE_POWER.md). Its earlier 95-block illustration supplies no sheet requirement here.


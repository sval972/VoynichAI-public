_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E276 — Ranking pair similarities discards order information

2026-10-04. Scientific audit PASS; all five registered generated-control predictions PASS. This is an exact information-loss control on artificial page counts, not a native experiment, chronology estimate, or reproduction of an unread published figure.

## Frozen generated examples and observation

GRADIENT uses six two-type count vectors (6-i,1+i), i0..5. TWO_TOPIC uses three vectors(11+i,1) and three(1,11+i), local i0..2. Labels are opaque generated payload IDs, not meanings or languages. All720permutations of each corpus are retained. For nonnegative nonzero vectors, squared cosine is dot²/(norm² norm²); it preserves ordinary nonnegative cosine rank, but it is a different numerical score. All reports/figure axes use **squared cosine** explicitly.

The sorted global list contains all15unordered off-diagonal similarities and discards pair labels and order. Every permutation preserves its own corpus's exact list. This is because a permutation only reindexes the same pairs. The sum over five adjacent pairs can change, because adjacency selects a different subset. All1440orders and their reversals have identical adjacent sums; an adjacency objective alone cannot choose temporal direction.

| Corpus | Complete orders | Distinct global profiles | Minimum adjacent mean | Maximum adjacent mean | Maximizing orders |
|---|---:|---:|---:|---:|---:|
| GRADIENT | 720 | 1 | 0.412157 | 0.939019 | 2 |
| TWO_TOPIC | 720 | 1 | 0.026730 | 0.806465 | 2 |

Both maximizers occur as a reversal pair in each corpus; all maximizer and minimizer orders are retained. For TWO_TOPIC, the frozen reference has one known topic switch and mean adjacent squared cosine0.8055156452631929. The alternating order has five switches and mean0.027712794204338535. Their global ranked similarity profiles are **exactly identical**. These values concern artificial counts and known topic labels, not a natural-language corpus or manuscript-wide effect.


## Inference and limits

A global ranked pair-similarity curve by itself cannot distinguish these page sequences or reveal their temporal transitions, even though an order-sensitive statistic can distinguish them. The result does not assert that either generated curve is smooth, linear, or shaped like a particular published curve. It does not reconstruct the unread2024estimator, rule out the complete LR021copying hypothesis, recover historical composition order or determine semantic content. Identical ranks do not imply identical order-labeled similarity matrices.

Optimization of adjacency remains a model choice with reversal symmetry. It can give an order on artificial examples, but neither its maximum nor its direction is automatically a true historical or semantic sequence. Independent physical/codicological evidence, order-specific controls and model validation remain necessary. E224fixed-rule drift and E252nonsemantic similarity controls stay distinct; no native theory is adopted.

## Correctness and operations

All16scientific fixtures pass, covering exact hand probabilities, orthogonal/identical/scaled vectors, invalid inputs, permutation invariance, reversal, adjacency and topic-switch distinctions. Independent audit imports no production mathematical kernel for expected values and reconstructs72matrix entries,30unordered pairs,1440orders,7200adjacent terms and1440reversals. It checks every rational score, sorted fingerprint, optimizer tie, known-label count and prediction. Previous seals unchanged; displayed float values are rounded views of retained Fractions. Figure is descriptive and visually inspected.


## Decision and next evidence

Retain this necessary information-loss distinction. Further copying/source comparisons require the actual cited empirical estimators and matched controls; do not tune artificial vectors to a preferred published curve. Independent material/paleographic evidence remains a parallel priority. Next bounded primary methods/material-source review, then select a discriminator that uses information absent from global shape alone.

## Plain-language explanation

**Question.** Can a sorted list of page similarities show the order in which pages were written?

**Approach.** We made small pages with known contents and tested every possible order. We compared the sorted similarity list with a measure that actually looks at neighboring pages.

**Findings.** Sorting gives the same list for every order. A sequence that changes topic once and one that changes five times have identical lists, while their neighboring-page scores differ greatly. Reversing an order also leaves the neighbor score unchanged.

**Limitations.** These are artificial pages, not a reconstruction of Voynich or a replication of the paper's figures. The result shows what this summary loses; it does not tell us whether the manuscript has meaning.

**Next step.** Require order-specific tests and independent evidence before treating similarity as a historical sequence.

[Protocol](../experiments/E276_ranked_similarity_order_protocol_v1.md), [exact summary](../results/E276/v1/summary.json), [independent audit](../results/E276/v1/validation.json), [source review](LR021_DYNAMIC_COPYING_METHODS_REVIEW.md).

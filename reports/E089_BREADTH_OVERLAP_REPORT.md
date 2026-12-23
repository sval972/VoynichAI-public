# E089 — Fitting breadth and exact phrase overlap

Completed 2026-09-27, America/Chicago. Exploratory analysis of the already exposed E088 queries; no independent confirmation or decipherment claim.

## Plain-language explanation

We kept the training budget at20,000 words but spread it across more parts of each source. This helped Latin considerably: correct answers rose from969 to1,160 out of1,750. English improved only slightly, from1,820 to1,828 out of1,950, and some entries got worse.

We also checked whether the test passages reuse phrases from the fitting text. The English herbal often does. With the broader fitting selection,408 test words belong to an exact shared five-word phrase. The model reads all408 correctly, and these words account for12 of its19 extra correct answers from context. Latin has no shared five-word windows under this check.

Repeated phrasing helps explain part of the English result, but not all of it: most query words are outside those exact matches, and the English model still reads many of them correctly. The next test should check passage position. The beginning of a plant entry may contain easier, repeated descriptions, while its middle and ending may behave differently.

## Registered diagnostic

The [protocol](../experiments/E089_breadth_overlap_protocol_v1.md) fixes one new BALANCED model per language. Round-robin selection takes source-order prefixes from every E087 fitting group, with no duplicates, until20,000 words are selected. Selected words return to original order for paragraph/gap/32-word context segmentation. Latin allocates909 or910 words to each of22 books; English45–103 to each of196 entries. The short entry is exhausted, not padded.

All query rows, model parameters and nine order-reference permutations are unchanged. E088 NEW is called PREFIX below. BIBLE results remain preserved references. This design changes both source-group breadth and the distribution of positions within fitting groups; it does not isolate a purely causal “breadth” effect.

| Query / model | Fitting word types | Target present | Frequency correct | Context correct | Context wrong | Abstained |
|---|---:|---:|---:|---:|---:|---:|
| Latin / PREFIX | 8,577 | 986 | 967 | 969 | 73 | 708 |
| Latin / BALANCED | 8,745 | 1,189 | 1,158 | 1,160 | 67 | 523 |
| English / PREFIX | 2,408 | 1,828 | 1,797 | 1,820 | 15 | 115 |
| English / BALANCED | 2,193 | 1,839 | 1,809 | 1,828 | 16 | 106 |

Latin BALANCED improves context-correct counts in all7 groups. English improves22, loses15 and ties28 of65 groups; its aggregate improvement is only8 words, with one additional wrong prediction. More fitting word types are not automatically better: English BALANCED has fewer types but slightly better coverage of these prefixes. This is a descriptive observation, not a vocabulary optimization rule.

BALANCED actual-order net context gains are+2 Latin and+19 English. The nine shuffled gains are Latin[-2,-1,-4,-1,-2,-3,0,-4,-1] and English[+2,-4,-7,-4,-2,0,0,+2,-2]. Both actual gains exceed their own references, but the Latin absolute effect is small and no statistical calibration is claimed.

## Exact phrase overlap

Windows cannot cross paragraph, excluded-word or32-word boundaries. Counts below are the union of query tokens covered by at least one matching fitting window, avoiding double-counting overlapping windows.

| Query / fitting model | Covered by3-word match | Covered by5-word match | Covered by10-word match |
|---|---:|---:|---:|
| Latin / BIBLE | 3 | 0 | 0 |
| Latin / PREFIX | 12 | 0 | 0 |
| Latin / BALANCED | 36 | 0 | 0 |
| English / BIBLE | 61 | 0 | 0 |
| English / PREFIX | 800 | 284 | 0 |
| English / BALANCED | 1,007 | 408 | 75 |

English BALANCED has189 matching5-word windows covering408 unique token positions, and21 matching10-word windows covering75 positions. Every matching window has an exact fitting occurrence witness. These are shared normalized phrases, not proven copying, leakage, independent observations or evidence about Voynich.

For BALANCED English, all408 five-word-covered tokens are context-correct; context gains12 and loses0 there. Among the other1,542 tokens it gets1,420 correct, with10 gains and3 regressions (net+7). PREFIX similarly gets all284 covered tokens correct, with+11 context gain there and+12 outside. Coverage is partly selected for familiar vocabulary by definition, so this stratification cannot establish a causal effect of memorization. No exact5-word Latin overlap does not exclude shorter formulas or semantic similarities.

## Verification and next decision

Independent rank-based allocation, source ordering, fitting counts/transitions, count-vector candidates, exact full-path decoding and a separate tuple-window construction verify37,000 predictions,1,590 exact paths and26,439 query windows. Eleven tests and4,370 prior unique hashes pass. [Validation](../results/E089/v1/validation.json).

Calibration groups and native holdouts remain closed. A [registered next test](../experiments/E090_design_brief.md) should compare prefix, middle and tail positions with frozen models, explicitly checking overlap and preserving limitations from reused works and electronic editions.

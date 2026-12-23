_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E172: Known-script reader with a literal punctuation-preserving practice corpus

## Fixed question and corpus

Can a separately fitted literal32class reader meet practice and generated-background readiness across all four existing FIT groups? The [protocol](../experiments/E172_literal_reader_protocol_v1.md), [registration](../data/metadata/E172_preregistration.json) and exposure freeze the experiment before source features or updates. E170's documentary view and E171's exact numerical controls precede fitting.

All 176 qualified whole lines enter, including the exact original92 and 84 additions. The literal alphabet appends apostrophe/colon to the old30class order; no old weights are reinterpreted. No mark is stripped, normalized or expanded. Original source boxes, supplied masks, gray32px views, aspect, RTL direction, two-pixel time steps and five contexts are retained. Coarse uses41inputs/64hidden/4,704parameters; fine81inputs/41hidden/4,665parameters. Both correctly paired and mispaired arms are included without choosing a winner from E169.

A wrong donor is the first subsequent cyclic row in the same source with a different literal target and a feasible target at the recipient time length. Every row has a donor; none is omitted or replaced. Shared fresh seed172003 within architecture, equal-source8draws per round, fixed600rounds, fixedemptyweight4 and clipped Adam give153,600totalupdates/38,400perarm, with4,800real draws per source. No best checkpoint or background-selected threshold is chosen.

## Full practice endpoint, beam32

| Model | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact lines |
|---|---|---|---|---|---|---|
| paired_coarse | 43.5552% | 57.4574% | 56.5972% | 28.3843% | 46.4985% | 1 |
| mispaired_coarse | 82.3926% | 79.7585% | 81.1343% | 76.8559% | 80.0353% | 0 |
| paired_fine | 46.9250% | 53.6222% | 55.9028% | 29.9127% | 46.5907% | 1 |
| mispaired_fine | 81.8871% | 81.8892% | 81.0185% | 77.9476% | 80.6856% | 0 |

CER counts edits per reference character and can exceed100%. Equal-source CER averages the four source rates. These are practice scores. Wrong-target models test correspondence under the frozen assignment, not universal chance accuracy. Distinct documentary groups do not certify independent scribes.

## Original and added practice subsets

| Model | Subset | Lines | Reference characters | Edits | Pooled CER | Exact lines |
|---|---|---|---|---|---|---|
| paired_coarse | original92 | 92 | 1816 | 836 | 46.0352% | 0 |
| paired_coarse | added | 84 | 2101 | 1109 | 52.7844% | 1 |
| mispaired_coarse | original92 | 92 | 1816 | 1465 | 80.6718% | 0 |
| mispaired_coarse | added | 84 | 2101 | 1689 | 80.3903% | 0 |
| paired_fine | original92 | 92 | 1816 | 835 | 45.9802% | 0 |
| paired_fine | added | 84 | 2101 | 1097 | 52.2132% | 1 |
| mispaired_fine | original92 | 92 | 1816 | 1460 | 80.3965% | 0 |
| mispaired_fine | added | 84 | 2101 | 1722 | 81.9610% | 0 |

Subset CER here pools reference characters; it differs from the equal-source primary summary. Both subsets are exposed training material, not independent evaluation. Enlarged alphabet, membership, initialization and optimization exposure jointly differ from earlier models; these comparisons cannot isolate a causal punctuation benefit.

## Generated-background refusal

| Model | Decoder | Reused false /64 | Reused insertions | New-noise false /16 | New-noise insertions |
|---|---|---|---|---|---|
| paired_coarse | greedy | 0 | 0 | 1 | 1 |
| paired_coarse | beam32 | 0 | 0 | 1 | 1 |
| mispaired_coarse | greedy | 0 | 0 | 0 | 0 |
| mispaired_coarse | beam32 | 0 | 0 | 0 | 0 |
| paired_fine | greedy | 1 | 1 | 2 | 2 |
| paired_fine | beam32 | 1 | 1 | 2 | 2 |
| mispaired_fine | greedy | 0 | 0 | 0 | 0 |
| mispaired_fine | beam32 | 0 | 0 | 0 | 0 |

All80constructions remain. Four prospective whites duplicate old rasters;12nonwhite cases use the fixed new seed172000+10000*T+A. These are synthetic writing-free controls rather than a natural-paper failure population. Empty-reference CER is undefined; false-output and insertion counts are retained.

## Registered predictions and verification

- Paired correspondence in each source, both architectures: **PASS**.
- Every paired source beamCER<=50%, both architectures: **FAIL**.
- Both paired architectures/decoders empty on every background: **FAIL**.
- Joint engineering readiness: **FAIL**.

Allfixed work completed. 131 scientific fixtures pass. Independent verification reconstructs194literal qualifications, 352 scalar source feature blocks, all600sampling rounds/153,600updates, 31 fulloptimizer checkpoints, 2048 outputs,48primary/64subsetmetrics, 4096 exactgraph probabilities and 32768 beam bounds. All 11363 prior sealed paths pass. [Validation](../results/E172/v1/validation.json), [summary](../results/E172/v1/summary.json), metrics, subsets and endpoint preserve the result.


## Next step

A separate frozen diagnostic can explain the finer-reader practice/refusal tradeoff without changing weights or selecting a threshold. Genuinely unseen-source reading still requires a distinct frozen data/evaluation contract and documented source policies. No practice success authorizes a Voynich translation.

## Plain-language explanation

We trained new readers on 176 known-script practice lines, keeping documented colon and apostrophe marks instead of dropping them. We tested both ordinary and finer image detail, with the same fixed training budget, and included deliberately mismatched-answer readers as controls.

The correctly paired coarse reader needs about 46.5 character corrections per100reference characters; the finer reader needs about 46.6, weighting manuscripts equally. The practice readiness check failed, and the strict no-invented-text check failed. Every model and failed case remains in the tables.

Adding practice data also changes the task, so we cannot attribute a difference from earlier readers only to punctuation. We have checked numerical correctness and fixed training results; we have not proved that every label matches a physical glyph or that the reader works on a new manuscript. No Voynich language or translation has been established.

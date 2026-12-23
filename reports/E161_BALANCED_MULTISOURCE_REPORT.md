_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._


2026-10-03. [Frozen protocol](../experiments/E161_balanced_fit_protocol_v1.md), [summary](../results/E161/v1/summary.json), [independent replay](../results/E161/v1/validation.json), final freeze.

All four arms completed 200 rounds, 12,800 updates each (51,200 total), and all 1,248 planned evaluations. The registered four-source reading criterion **FAIL**; varied-input refusal criterion **FAIL**; joint engineering prediction **FAIL**. This is training-only evidence, not an unseen-source evaluation or Voynich reading.

## Fixed comparison


All 92 qualified E160 rows remain FIT, including both eight-row groups. E160's original minimum-ten prediction remains failed. No manuscript substitution, target cleanup, feature change or CAL/FINAL acquisition occurred.

## Same-source reading

Beam32 character error rate (CER) counts minimum insertions, deletions and substitutions divided by reference characters. It does not report percent of passages understood or a calibrated correctness probability.

| FIT source | Qualified rows | Reference characters | Paired white CER | Paired varied CER | Mispaired white CER | Mispaired varied CER |
|---|---:|---:|---:|---:|---:|---:|
| BnF héb. 1 | 47 | 749 | 52.47% | 51.94% | 79.84% | 76.90% |
| BnF héb. 102 | 8 | 225 | 62.67% | 63.11% | 79.11% | 78.67% |
| BnF héb. 103 | 29 | 589 | 65.53% | 67.40% | 80.31% | 78.61% |
| BnF héb. 104 | 8 | 253 | 30.04% | 33.99% | 78.66% | 77.87% |

Equal-source macro CER: paired white 52.68%; paired varied 54.11%; mispaired white 79.48%; mispaired varied 78.01%. This weights the four source CERs equally; it is distinct from pooling all reference characters. Exact-line and greedy scores remain in the linked metrics.


The sampler gives each source 1,600 positive draws. Per-row exposure is 34–35 in fit01, 200 in fit02, 55–56 in fit03 and 200 in fit04. Every qualified row was sampled. Equal source weight does not mean equal exposure per row. These figures can motivate a separately registered budget test; they do not establish that insufficient training caused any failure. E153 used a different one-page dataset and objective, so its result is not a matched causal comparison with E161.

## Letter-free background outputs

The unchanged E156 grid contains 64 construction cases, including 16 repeated white cases and 52 distinct rasters. These controls were already known to the project; varied training covers the same background families/amplitudes with different noise seeds and source-matched lengths.

| Arm | Greedy nonempty / 64 | Greedy inserted characters | Beam32 nonempty / 64 | Beam32 inserted characters |
|---|---:|---:|---:|---:|
| paired white | 20 | 115 | 22 | 179 |
| paired varied | 1 | 1 | 1 | 1 |
| mispaired white | 27 | 37 | 28 | 110 |
| mispaired varied | 0 | 0 | 0 | 0 |

The paired varied arm emits one unsupported medial nun (U+05E0) on Gaussian noise at T=160, amplitude64, in both decoders. Every other paired varied construction case is empty; the strict zero-output prediction still fails. The mispaired varied arm is empty on all64cases, which does not make it a reader.

Empty-reference CER is undefined. Nonempty output and inserted-character counts measure false text on this finite constructed grid. Passing this grid would not establish refusal on real paper, drawings, unknown glyphs or unseen background families; failing it cannot estimate ordinary-paper prevalence.

## Interpretation and verification

**Observations:** the tables describe the fixed four-arm experiment and its registered failures or passes. No new source generalization was tested. The paired/white contrast and paired/varied contrast are finite engineering controls with one initialization and schedule.


**Unresolved hypotheses:** optimization budget, input resolution, model capacity, source variation and export/image support may contribute to remaining reading errors. This experiment does not isolate those explanations. Catalogue identities do not certify independent scribes, and overlapping supplied contours are not physical glyph labels. Hebrew-letter exports may include Hebrew/Aramaic; no per-line language audit or Voynich language inference occurred. Historical allograph policy and rights remain qualified/unknown.

63 scientific fixtures pass. Independent sampler reconstruction, all 6,400 training raster hashes, separate chain-rule/Adam replay of 51,200 updates and 11 checkpoints pass. 130 scalar feature checks have maximum difference 1.11e-16. All 1,248 output scores, 40 aggregates, 2,496 exact graph probabilities and 19,968 pruned-prefix lower bounds are checked. Mathematical CTC correctness is inherited from exhaustive/derivative fixtures; replay does not certify historical labels or glyph interpretation. Prior sealed hashes pass. No GPU/Azure, publication or researcher contact.

## Plain-language explanation

**Question:** Can a small image reader learn from several manuscript pictures and avoid inventing writing on blank-looking backgrounds?

**Approach:** We trained four matched versions. Two received the correct line labels and two deliberately received shuffled labels. Within each pair, one saw only white empty examples while the other also saw generated gray, shaded and noisy examples. Each manuscript group received equal training attention.

**Findings:** With varied-background training, the practice pictures still need between 34 and 67 character corrections per 100 reference characters. That model invented text in 1 of 64 background construction cases with the probability decoder, compared with 22 for white-only training. The joint goal passes only if every practice group meets the reading threshold and the varied-background model stays silent on every generated background, with both decoding methods. Here the joint result is fail.

**Limitations:** These are practice pictures and backgrounds whose general types were already known. We have not tested an unseen manuscript with this model. Equal attention per manuscript also means fewer repetitions per line in the larger groups. A good score here would still not identify Voynich's language or translate its symbols.

**Next step:** Use the verified failures to select one separately registered change, keeping unseen calibration and final manuscript groups closed until the reader and evaluation rules are frozen.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E162: Matched training-budget continuation

2026-10-03. [Original scientific protocol](../experiments/E162_budget_continuation_protocol_v1.md), [execution amendment](../experiments/E162_execution_amendment_v2.md), [summary](../results/E162/v2/summary.json), [independent replay](../results/E162/v2/validation.json), budget contrasts.

The amended execution reached cumulative round 600 with 11,520 new updates per arm in v2 and 1,248 final outputs. The verified v1 prefix contributes another 14,080 new updates per arm: together 25,600 per arm since round200. Full planned completion: True. Registered reading criterion **PASS**, background-refusal criterion **FAIL**, joint engineering prediction **FAIL**. The separately registered paired-arm macro-improvement prediction **PASS**. Earlier E160/E161 failures remain intact.

## Preserved interruption and resumption

Execution v1 stopped while writing round440; the incomplete archive and all earlier files remain unchanged. Its full-budget prediction could not pass and no final evaluation started. Independent replay verifies the saved prefix through420. Execution v2 resumes that latest verified state, including optimizer moments and sample counts, and repeats the unsaved tail with the original schedule. Only checkpoint serialization changed to buffered, CRC/array/hash-verified output and same-folder rename. The cause of the write failure remains unknown; passing bounded IO probes does not certify the filesystem. The timing cap restarts for the amended execution, while endpoint600 and mathematical/update budgets remain fixed.

## What changed scientifically

Only the optimization budget: resume the same four models at immutable E161 round200, including Adam moments/steps, then continue the identical balanced sample stream and empty-example recipe to the sole planned endpoint600. No feature, architecture, source, label, target donor, optimizer or decoding change. No injection of the previously failing noise raster. No calibration, final, author-test or native text/pixels acquired.

The corpus remains 92 complete qualified line exports/1,816 reference characters across four documentary groups. Every group retains its role and all rows. This is an adaptive FIT continuation chosen after E161failed; it is not a fresh source test or an independent repetition of the earlier trial.

## Same-source reading and budget contrast

| FIT source | Reference characters | Round200 paired varied CER | New paired varied CER | New paired white CER | New mispaired varied CER |
|---|---:|---:|---:|---:|---:|
| BnF héb. 1 | 749 | 51.94% | 34.98% | 31.64% | 79.84% |
| BnF héb. 102 | 225 | 63.11% | 24.44% | 18.22% | 77.78% |
| BnF héb. 103 | 589 | 67.40% | 46.18% | 41.77% | 82.51% |
| BnF héb. 104 | 253 | 33.99% | 17.79% | 10.67% | 78.26% |

Paired beam32 equal-source macro CER: paired white 52.68% → 25.58%; paired varied 54.11% → 30.85%. CER is edit count divided by reference characters, not a measure of understood meaning. Source-pooling and equal-source averaging differ. The fixed secondary improvement criterion does not replace the stronger joint criterion.

Cumulative real-example repetitions per row: fit01 102–103; fit02 600–600; fit03 165–166; fit04 600–600. Each source has 4,800 positive draws. Additional training still gives unequal repetitions per row because source group sizes differ; no population comparison or causal dataset-size claim follows.


## Letter-free background refusal

All counts below use the unchanged 64-case E156 constructed grid (52 unique rasters; 16 repeated white cases). No writing was inserted. The family/amplitude grid was already known; noise samples used for training have distinct seeds and source-matched lengths.

| Arm | Old greedy nonempty | New greedy nonempty | Old beam32 nonempty | New beam32 nonempty | New beam32 inserted characters |
|---|---:|---:|---:|---:|---:|
| paired white | 20 | 32 | 22 | 32 | 177 |
| paired varied | 1 | 2 | 1 | 3 | 3 |
| mispaired white | 27 | 32 | 28 | 32 | 320 |
| mispaired varied | 0 | 0 | 0 | 0 | 0 |

The paired varied arm emits tav (U+05EA) on the T40horizontal ramp at amplitude64, and medial nun (U+05E0) on the T160Gaussian-noise case, in both decoders. Beam32 additionally emits medial nun on T320Gaussian noiseA64 while greedy stays empty there. Thus improved FIT reading coincides with worse refusal on this grid: one case per decoder at round200 becomes two greedy and three beam cases at round600. These are one-character outputs, not an identified word or sound.

Empty-reference CER remains undefined. A low false-text count can improve while the exact zero-output gate remains failed. Even a full pass on this grid would not certify behavior on real paper, drawings, unknown symbols or unseen nuisance families. Any new failed cases remain in the complete output file; no confidence cutoff or subset was selected from their outcomes.

## Interpretation, limitations and verification

**Observation:** the displayed contrast compares immutable round200 weights with one predeclared continuation endpoint. All other registered choices stay fixed. Reading and generated-background refusal remain separate criteria.

**Inference:** a positive macro gain supports additional-budget benefit in this particular run. It does not establish that budget was the only earlier limitation, that the frontend is sufficient, or that the improvement transfers to another manuscript. A failure of the joint criterion remains a failure even when average practice error improves.

**Unresolved hypotheses:** information loss in the pooled image features, model capacity, source/editorial support and script variation remain plausible limitations. Four literal documentary keys are not certified independent scribes. Supplied contours overlap and do not provide physical glyph truth. Hebrew-letter exports may include Hebrew/Aramaic; no per-line language audit or Voynich sound mapping occurred. Allograph policy, source rights and independent expert review remain open.

70 scientific fixtures pass, including exact uninterrupted-versus-restored model/Adam updates and sampler/empty-occurrence continuation. Independent verification reconstructs 180 new sampling rounds, 5,760 empty raster hashes, 46,080 new updates and 10 checkpoints. It checks all 1,248 outputs, 40 aggregates, eight budget contrasts, 2,496 graph probabilities and 19,968 prefix lower bounds. Scalar feature difference is at most 1.11e-16. The v1prefix separately verifies 56,320 updates and12checkpoints; combined with v2, 102,400 new updates since round200 are independently replayed. Parent checkpoint, source pins and prior sealed hashes pass. Live fitting/evaluation took 9.56 minutes on CPU; artifacts 8.04 MB before report/figure. No GPU/Azure, publication or contact.

## Plain-language explanation

**Question:** Is the reader still making many mistakes partly because we stopped its training too early?

**Approach:** We saved every part of the existing training state and gave the same four readers more practice. The pictures, correct and shuffled labels, background rules and decoding stayed the same. We chose the stopping point before running it.

**Findings:** The varied-background reader now needs about 18–46 character corrections per 100 reference characters across its practice pictures. It invents text on 3 of the 64 background construction cases with the probability decoder. The joint target is fail, while the separate average-improvement test is pass.

**Limitations:** More practice on the same pictures can improve memorization. We have not yet checked this model on an unseen manuscript, and our generated backgrounds do not represent every real scan. None of these results translates Voynich or identifies its language.

**Next step:** Freeze a focused probability/length diagnosis of the remaining false text, including the case where considering more transcript possibilities emits a letter while greedy decoding stays silent. Keep unseen manuscript groups closed; no new confidence cutoff or noise-case injection is selected.

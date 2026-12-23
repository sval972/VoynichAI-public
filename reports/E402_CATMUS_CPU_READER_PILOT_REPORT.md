_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E402 — First real medieval TRAIN-only CPU reader pilot

## Result

**S1 FAIL, S2/S3/S4 PASS.** All16 fitting updates were finite and reproduced exactly; fitting loss decreased. The model nevertheless decoded empty strings at the endpoint and has **no useful recognition result**. One of32 nominal TRAIN cases is infeasible under the frozen temporal geometry. All cases and failures remain retained; no protected research values or native data informed fitting.

The fixed CNN/bidirectional-GRU model has **79,924 parameters** and **51 nonblank raw-codepoint labels**, derived only from the32 permitted TRAIN strings. No normalization, expansion, lexicon, language model or pretrained model was used. Sixteen batch-one Adam updates fit the first four nominal lines. All32 remain TRAIN diagnostic material, so neither the fitting cases nor the other TRAIN cases establish held-out generalization.

| TRAIN diagnostic | Initialization | Endpoint |
|---|---:|---:|
| Nominal lines | 32 | 32 |
| Geometry-ready lines | 31 | 31 |
| Raw target codepoints in ready lines | 4,337 | 4,337 |
| Greedy edit errors in ready lines | 4,332 | 4,337 |
| Conditional TRAIN CER | 99.885% | 100% |
| Exact ready lines | 0 | 0 |
| Mean normalized CTC loss, four fitted lines | 7.6603 | 3.2167 |

The CER denominator excludes the one infeasible case and is explicitly conditional, not a32-line recognition claim. Lower CTC objective does not imply useful decoding or recovered letters; early blank collapse remains observed. No best checkpoint was selected.

## Feasibility failure

Immutable TRAIN row **16** has **109 codepoints**, requiring at least **110 CTC positions** including its adjacent repetition. Its raw embedded image is3396x526; the frozen whole-image view is207x32, providing103 positions after horizontal pooling. Width-cap compression did not cause this case. This is a necessary alignment-length failure in this model, not a source word deletion, a glyph-boundary discovery or evidence against a language. Its original image, target and failure are retained. The first four fitting cases were ready, so no replacement was made.

## Scientific checks and provenance

Nine selector/model fixtures pass. Five synthetic CPU float64 CTC losses/gradients match the qualified NumPy core within1e-10; an expected-infeasible fixture preserves infinity/refusal rather than masking the loss. The independent source audit checks all32 raw images, full-image view pixels, unchanged targets, alphabet and role bindings. The model audit replays all16 updates and all five model checkpoints exactly; initialization/endpoint logits have maximum difference0, and independent float64 CTC cost differs by at most **2.087e-6 per target**. This is an internal computational audit, not external replication or full certification of neural-library backprop. Optimizer states are retained and checksummed; the audit's exact checkpoint claim concerns model parameters.



## Protected exposure boundary

The mixed Parquet row group's codec internally processes80 slots per extraction/audit pass. Only frozen TRAIN indices are selected before materialization into Python research values. Two passes mean160 internal slot occurrences and64 TRAIN materialization occurrences, representing32 unique TRAIN rows. The ten protected research values were never materialized, inspected, used in alphabet/features/fitting or aggregated. No pristine internal byte-decoding claim is made. This technical boundary is retained in explicit logs. Manual image views and native exposure remain zero; protected evaluation still requires a frozen model and documented event.

## Next experiment

Separately qualify a model with finer horizontal timing on synthetic controls and unchanged TRAIN views; do not regrade S1. It may address the demonstrated length limit without changing source targets. Before any longer GPU learning, prospectively fix paired/mispaired controls, update budget, endpoint selection, stopping/checkpoint policy and held-out evaluation. Recognition on familiar historical writing still cannot supply a Voynich key, language or meaning.

## Plain-language explanation

**Question.** Can a small model begin learning from real medieval handwriting while keeping evaluation answers out of its training?

**Approach.** It received four fixed lines for16 updates. I checked its calculations, images and checkpoints independently, using only the permitted training records.

**Findings.** Its fitting score improved, but it still predicted nothing. One longer line also needs more prediction positions than the current image-to-sequence model provides.

**Limitations.** This is an early training test, not successful reading, held-out accuracy or decipherment. Some internal file decoding includes protected buffers, but protected values are excluded before research use, and that limitation is documented.

**Next step.** Test finer prediction spacing under a new protocol, then conduct longer controlled learning if that qualifies. Keep the blank-decoding and geometry failures as part of the evidence.

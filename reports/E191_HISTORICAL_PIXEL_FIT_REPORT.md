_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E191 — Pixel practice reader improves; overall readiness still fails

2026-10-04. Adaptive known-script FIT practice, no unseen-source or native evaluation.

## Question and frozen comparison

Following the invented-symbol geometry result, E191 compared fresh coarse and pixel readers using the same176existing labelled practice lines from four historical known-script FIT sources. Original92lines and84added literal-punctuation lines, boxes, masks,32classes and raw JPEG/XML inputs remain unchanged. Each line has original/shrink/expand views; original coarse values match E172. Width coverage rotates by a fixed round schedule. No CAL/FINAL/unselected/author-test/native/validation/test material was acquired or used for selection.

Four arms paired_coarse,mispaired_coarse,paired_pixel,mispaired_pixel share equalized parameter budgets7697/7696 and paired/mispaired architecture-specific starting states, seed191003. Incorrect labels are frozen feasible distinct-line donors within each source. Each reader completes38,400updates/600rounds;153,600total, matched generated empty-image practice, fixedAdam.001, GPUfloat32 forward/backprop and CPUdoubleCTC. There is no language model, recurrence, pretrained weight or checkpoint selection. Endpoint scores use correct literal labels for all arms, including wrong-label controls. Labels remain documentary annotations; verification does not establish physical glyph truth.

## Complete source endpoint results

CER counts insertions/deletions/substitutions per reference codepoint; exact lines require the complete sequence correct.

| Arm | Decoder | Source | Lines | Reference codepoints | Edit errors | CER % | Exact lines |
|---|---|---|---:|---:|---:|---:|---:|
| paired_coarse | greedy | fit01 | 73 | 1187 | 762 | 64.195451 | 0 |
| paired_coarse | greedy | fit02 | 48 | 1408 | 1112 | 78.977273 | 0 |
| paired_coarse | greedy | fit03 | 41 | 864 | 661 | 76.504630 | 0 |
| paired_coarse | greedy | fit04 | 14 | 458 | 245 | 53.493450 | 0 |
| paired_coarse | beam32 | fit01 | 73 | 1187 | 739 | 62.257793 | 0 |
| paired_coarse | beam32 | fit02 | 48 | 1408 | 1067 | 75.781250 | 0 |
| paired_coarse | beam32 | fit03 | 41 | 864 | 643 | 74.421296 | 0 |
| paired_coarse | beam32 | fit04 | 14 | 458 | 230 | 50.218341 | 0 |
| mispaired_coarse | greedy | fit01 | 73 | 1187 | 1009 | 85.004212 | 0 |
| mispaired_coarse | greedy | fit02 | 48 | 1408 | 1301 | 92.400568 | 0 |
| mispaired_coarse | greedy | fit03 | 41 | 864 | 753 | 87.152778 | 0 |
| mispaired_coarse | greedy | fit04 | 14 | 458 | 397 | 86.681223 | 0 |
| mispaired_coarse | beam32 | fit01 | 73 | 1187 | 962 | 81.044650 | 0 |
| mispaired_coarse | beam32 | fit02 | 48 | 1408 | 1162 | 82.528409 | 0 |
| mispaired_coarse | beam32 | fit03 | 41 | 864 | 718 | 83.101852 | 0 |
| mispaired_coarse | beam32 | fit04 | 14 | 458 | 374 | 81.659389 | 0 |
| paired_pixel | greedy | fit01 | 73 | 1187 | 537 | 45.240101 | 0 |
| paired_pixel | greedy | fit02 | 48 | 1408 | 748 | 53.125000 | 0 |
| paired_pixel | greedy | fit03 | 41 | 864 | 453 | 52.430556 | 0 |
| paired_pixel | greedy | fit04 | 14 | 458 | 120 | 26.200873 | 0 |
| paired_pixel | beam32 | fit01 | 73 | 1187 | 518 | 43.639427 | 1 |
| paired_pixel | beam32 | fit02 | 48 | 1408 | 716 | 50.852273 | 0 |
| paired_pixel | beam32 | fit03 | 41 | 864 | 438 | 50.694444 | 0 |
| paired_pixel | beam32 | fit04 | 14 | 458 | 110 | 24.017467 | 0 |
| mispaired_pixel | greedy | fit01 | 73 | 1187 | 1017 | 85.678180 | 0 |
| mispaired_pixel | greedy | fit02 | 48 | 1408 | 1150 | 81.676136 | 0 |
| mispaired_pixel | greedy | fit03 | 41 | 864 | 729 | 84.375000 | 0 |
| mispaired_pixel | greedy | fit04 | 14 | 458 | 356 | 77.729258 | 0 |
| mispaired_pixel | beam32 | fit01 | 73 | 1187 | 971 | 81.802864 | 0 |
| mispaired_pixel | beam32 | fit02 | 48 | 1408 | 1117 | 79.332386 | 0 |
| mispaired_pixel | beam32 | fit03 | 41 | 864 | 700 | 81.018519 | 0 |
| mispaired_pixel | beam32 | fit04 | 14 | 458 | 346 | 75.545852 | 0 |

## Equal-source means and generated backgrounds

| Arm | Decoder | Equal-source CER % | Nonempty generated-background outputs outof80 | Decoded background codepoints |
|---|---|---:|---:|---:|
| paired_coarse | greedy | 68.292701 | 0 | 0 |
| paired_coarse | beam32 | 65.669670 | 0 | 0 |
| mispaired_coarse | greedy | 87.809695 | 0 | 0 |
| mispaired_coarse | beam32 | 82.083575 | 0 | 0 |
| paired_pixel | greedy | 44.249133 | 3 | 6 |
| paired_pixel | beam32 | 42.300903 | 5 | 8 |
| mispaired_pixel | greedy | 82.364644 | 0 | 0 |
| mispaired_pixel | beam32 | 79.424905 | 0 | 0 |

The primary correspondence predicate PASS: both paired beam readers have strictly lower CER than their own wrong-label controls on every source. Source-fit FAIL: both paired readers do not reach at most50%CER on every source. Strict generated-background refusal FAIL: pairedpixel produces text on3/80greedy and5/80beam cases; pairedcoarse gives0/80for both. Joint engineering readiness therefore FAIL. All backgrounds are reused generated cases, not natural blank paper; E175's zero qualified natural-blank denominator remains unresolved.

The pairedpixel beam equal-source error rate is42.300903%, compared with pairedcoarse65.669670%. Earlier E172 beam rates were46.4985%coarse and46.5907%fine. Pixel's lower error than those earlier readers is descriptive: architecture, parameter budget, initialization, learning rate, GPU float arithmetic/backend, memory-layout contract and width coverage change together. This is not an isolated pixel or augmentation causal effect. Coarse's worse result is retained; no rate or architecture winner was selected on CAL.

**Observation:** local pixel training learns more useful correspondence than its deliberately mismatched labels and yields a modestly improved practice endpoint relative to the earlier fine reader. **Inference:** direct image features remain a useful engineering path. **Unresolved:** background false text, accuracy on every practice source, physical annotation fidelity, unseen handwriting and Voynich glyph units. Nothing here assigns sounds to Voynich or supports a language/cipher family.

## Independent verification and resources

All45scientific fixtures pass. Independent raw-source/view/sampling reconstruction verifies176literal targets,528views,176unchanged original feature arrays and19,200generated training rasters. A separately written functional execution replays all153,600update records and31full parameter/Adam checkpoints bit-exactly. All1,024endpoint emissions match exactly. All2,048decodes,4,096independent CTC graph probabilities, complete beam probability lowerbounds,48source/background metrics,64original/added subset metrics and8macros/background totals are verified. Torch primitives/Adam/seed initialization and the qualified beam recursion are shared; graph probability calculations and orchestration are separate, not a second autograd or beam library.


## Plain-language explanation

**Question.** Does reading directly from image pixels help on real historical handwriting after practicing on different widths?

**Approach.** Two kinds of reader practiced on existing known-script images. For each, an otherwise matching reader was deliberately given labels from the wrong line. We kept all four results and tested both text reading and returning no text on generated backgrounds.

**Findings.** Correct labels helped both kinds of reader on every practice source. The pixel reader made about42errors per100reference characters on average, better than the earlier fine reader's roughly47; insertions are included in that count. But source-by-source accuracy and strict background refusal still failed. The coarse reader became worse under this particular set of changes.

**Limits.** These are practice images whose labels were available during training. Better practice scores do not show reliable reading of unseen handwriting, and certainly do not decipher Voynich. Some generated backgrounds still trigger invented text; actual blank-paper performance is unknown.

**Next step.** Retain this endpoint and register a bounded diagnosis of errors/character support and background failures using only existing FIT outputs. Prioritize whether the literal annotations and image geometry support the intended glyph distinctions before another long training run or any unseen-source/native transfer. Continue the separate language/source and manuscript-structure research lanes as well.

[Protocol](../experiments/E191_pixel_FIT_protocol_v1.md), full source/background metrics, original/added subsets, [all predictions](../results/E191/v1/summary.json), validation, [earlier reader](E172_LITERAL_READER_REPORT.md).

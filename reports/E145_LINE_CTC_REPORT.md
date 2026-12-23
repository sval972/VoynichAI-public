_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E145: A weak image-dependent result with poor recognition

2026-10-02. [Frozen protocol](../experiments/E145_line_ctc_protocol_v1.md), source views, training, all outputs, summary, [verification](../results/E145/v1/validation.json).

## Result

Both fixed linear-emission CTC arms complete 60 balanced epochs, 1,140 updates each, with equal initialization, images and row order. The paired arm has 329 development edit errors out of 359 original target codepoints, versus 333 for cyclically mispaired labels and 343 for paired-model blank-image ablation. Paired fit errors fall from initialization 588 to 274 out of 312 targets. The frozen narrow image-dependence prediction passes, but only by four errors against mispaired labels.

| Frozen final view | Errors / original targets | Codepoint error | Exact lines |
|---|---:|---:|---:|
| Paired fit | 274 / 312 | 87.82% | 0 / 19 |
| Mispaired fit, scored on original targets | 283 / 312 | 90.71% | 0 / 19 |
| Paired development | 329 / 359 | 91.64% | 0 / 23 |
| Mispaired development | 333 / 359 | 92.76% | 0 / 23 |
| Paired blank development | 343 / 359 | 95.54% | 0 / 23 |
| Mispaired blank development | 338 / 359 | 94.15% | 0 / 23 |

CER includes spaces and insertion/deletion/substitution costs and can exceed 100%. Initial fit/development rates are 188.46%/194.43%; these are edit rates, not negative accuracy. No complete line is correct at the final checkpoint. This is not a usable reader, a population effect estimate, or a handwriting/decipherment breakthrough.


## What this establishes and what it does not

The experiment establishes a verified whole-line learning/evaluation pipeline with correct pairing, wrong pairing and blank-image controls. The small observed advantage is compatible with some image dependence. It does not establish meaningful character-order recognition, a reliable character map or unique alignments. Only one seed and one previously exposed page were used. Component separation prevents shared annotated pixels, but both groups share manuscript/page/scribe and prior exposure. The mispairing is a fixed cyclic control, not an independent manuscript or a statistical null distribution.

Targets remain the supplied editorial export. Source masks overlap within groups; baseline mismatches and historical allograph/rights gates remain. RTL processing is a declared transform for this known-script control only. No Voynich direction, sound, language, final-form frequency or physical glyph truth was inferred. No language model, lexicon, beam search or tuning was used.

## Verification and preservation

Thirty-six fixtures pass. Independent preprocessing reconstructs 42 source views/features; a separate optimizer replay checks all 2,280 updates and 13 balanced model/optimizer checkpoints. All 172 initial/final outputs and original target links are checked, with 9,333 prior hashes preserved. Verification was extended to initial aggregate and intermediate fit scores; its first successful version and validation are retained separately rather than silently replaced.

The CPU run took 17.31 seconds, comfortably below the ten-minute cap and the notified 1-5 minute estimate. Initial execution artifacts were about 1.12MB, below 20MB. The machine-bound process is finished. No dependency installation, GPU, Azure or new native data was used; final 26 native test groups remain closed.

Next test the frozen final models on order/mean-preserving feature counterfactuals before increasing capacity or training duration. A model that mainly shortens its output can improve edit rate without reading most characters. [Next design](../experiments/E146_design_brief.md).

## Plain-language explanation

We trained a small practice model on known-script lines and trained an identical model with deliberately wrong line answers. The correctly paired model did a little better, and blank pictures did worse. But it still made roughly 92 edits for every 100 answer characters and did not read a single full line correctly.

That small comparison win is useful for checking the research tools, not for claiming that we can read the manuscript. The model might be using only coarse image cues or producing a few common characters.

Next we will scramble or reverse the order of its image features without retraining. If it reads character order, the correctly ordered input should clearly help. This will tell us more about the failure before spending time on a larger model.

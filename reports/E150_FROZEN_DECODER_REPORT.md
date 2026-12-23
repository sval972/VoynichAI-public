_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E150: Probability aggregation helps output, but blank features produce text

2026-10-02. [Protocol](../experiments/E150_frozen_decoder_protocol_v1.md), all 321 outputs, all metrics, summary, blank interpretation, [verification](../results/E150/v1/validation.json).

## Frozen-weight diagnostic

The registered exploratory audit completes every fixed beam1/8/32 task with unchanged E145weights/features and source targets. With beam32, paired development output rises from greedy47to93codepoints for359targets; edits fall329to295(82.17%CER). All23development rows have higher exact complete-sequence probability than their greedy output. Both diagnostic predictions pass. There is still no complete line correct, so this is not a usable reader or a decipherment result.

| Development view | Beam | Decoded codepoints | Errors /359targets | CER | Exact lines |
|---|---:|---:|---:|---:|---:|
| Paired actual |1|45|330|91.92%|0|
| Mispaired actual |1|41|334|93.04%|0|
| Paired blank |1|23|343|95.54%|0|
| Paired actual |8|71|309|86.07%|0|
| Mispaired actual |8|81|310|86.35%|0|
| Paired blank |8|633|604|168.25%|0|
| Paired actual |32|93|295|82.17%|0|
| Mispaired actual |32|93|302|84.12%|0|
| Paired blank |32|633|604|168.25%|0|

Paired fit errors at beams1/8/32are276/253/236outof312; mispaired fit285/262/253. Every width and failure is retained; no extra width or best-development selection was used. Earlier E145/E146readiness results remain unchanged. This is adaptive analysis of one already exposed page, not independent generalization.


## Important null-input limitation

All23beam32blank-feature rows produce nonempty output, totaling633codepoints. The blank ablation has zero ink features and unchanged time/bias; it contains no character information by construction. Its correct empty-input response would be empty. Reported blank CER compares outputs with the original source targets solely for image ablation; it is not accuracy against a real blank-page transcription.

Blank outputs gain complete-sequence probability too. This shows that more probability under the model is not evidence of a supported reading. The decoder is exposing learned output preferences and time-length effects on an information-free input. Pruned stored masses are lower bounds, not calibrated confidence; even exact model probability would not establish image truth, language or translation.

## Correctness, limits and next action

Twenty-eight fixtures pass. Independent forward-state-graph calculations verify3,793cached complete-sequence probabilities and4,387retained-hypothesis bounds, together with all321outputs/15metrics and9,534prior hashes. Forty-four tiny exact decoder probabilities are rechecked. Preflight work9,711,752branches stays below40million. The CPU diagnostic takes62.09seconds, initial artifacts0.60MB; the process is finished. No fit, new image/text, GPU or Azure occurred; final26native test remains closed.

Decoder approximation contributed to under-complete greedy output, but the small linear source model remains poor and does not refuse blank inputs. Same beam/epoch tuning is closed. Next audit exact source2identity and paired-image acquisition readiness before a richer known-script recognition experiment with explicit empty-input training/controls. Supplied editorial exports, source masks, historical allograph policy and rights gates remain qualified. [Next design](../experiments/E151_design_brief.md).

## Plain-language explanation

Combining alternative guesses helps: the unchanged model now produces93characters instead of47and makes fewer errors. But the answers contain359characters, and no whole line is right.

A more striking warning comes from blank input. The decoder produces633characters even though the image features contain no writing. Those answers can be more probable according to the model and still be unsupported by any ink.

We therefore need both better practice data/model capacity and a way to refuse information-free input. Next we will verify the second source's exact picture-text identity and plan those controls, keeping all old failures intact. Nothing here translates Voynich.

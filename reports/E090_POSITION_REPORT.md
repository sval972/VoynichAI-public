_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E090 — Passage-position diagnostics with frozen models

Completed 2026-09-27, America/Chicago. Newly opened modern source groups; known key and supplied language. Native holdouts remain closed.

## Plain-language explanation

We tested beginnings, middles and endings of new groups of passages without changing any model. This challenged our suspicion that English plant-entry beginnings might simply be easier.

The answer is more subtle. The model trained on the first20,000 fitting words reads the English middle passages best. The model trained on short beginnings from many entries does better at beginnings, then loses ground toward endings. Spreading fitting material broadly helps Latin at every tested position.

So the choice of fitting material matters both by subject and by where in a passage it comes from. A high success rate on one selection cannot be treated as a general ability to decipher text. We now have enough evidence to stop tweaking vocabulary selection and test a different question: can an order-sensitive score distinguish coherent passages from the same words put into a disrupted order?

## Registered evaluation and exposure

The [protocol](../experiments/E090_position_protocol_v1.md) froze code and all three existing20,000-word models before opening E087 calibration-group features. Seven Latin books and65 English entries supply prefix/middle/tail windows of250/30 eligible words each. Selection depends only on source order and group length. All groups meet their quota; the three windows are disjoint in every group. There are5,250 unique Latin and5,850 unique English query tokens across positions.

The evaluation exposes all558 assigned Latin paragraphs (67,641 word spans,67,598 eligible) and290 English paragraphs (24,831 word spans,24,823 eligible). The43/8 unsupported spans remain stored and break context. E087 calibration groups are now explicitly consumed by this frozen diagnostic; they must not subsequently be described as untouched. The E088 evaluation exposure log is unchanged. No native text was accessed.

## Recovery by position

Counts are context-correct words. Each Latin cell has denominator1,750; each English cell1,950. PREFIX fitting means E088 NEW; BALANCED means E089 source-group-balanced prefixes. It does not mean position-balanced fitting.

| Query language / fitting model | Beginning | Middle | Ending |
|---|---:|---:|---:|
| Latin / PREFIX | 950 | 811 | 842 |
| Latin / BALANCED | 1,161 | 1,025 | 1,098 |
| Latin / BIBLE | 707 | 653 | 676 |
| English / PREFIX | 1,797 | 1,844 | 1,801 |
| English / BALANCED | 1,816 | 1,789 | 1,671 |
| English / BIBLE | 1,310 | 1,361 | 1,289 |


Observation: both new-source models exceed BIBLE at all three aggregate positions in each language. Latin BALANCED exceeds PREFIX by211/214/256 words. English BALANCED gains19 words at beginnings but loses55 in middles and130 at endings relative to PREFIX.

Inference: fitting selection interacts with query position; there is no universally superior new-source selection here. The hypothesis that beginnings are inherently easiest is not supported as a general statement: PREFIX-trained English peaks in the middle. The balanced model's beginning-heavy fitting and changing passage content are plausible contributors, not separately identified causal mechanisms.

Wrong contextual predictions persist: Latin models produce53–88 errors per position/model and English8–43. Missing candidates create further abstentions. Context gains over frequency range from-2 to+3 Latin; English gains depend on model/position, including BALANCED+21/0/+3 and PREFIX+18/+5/-1. No new shuffle comparison was registered here, so earlier order-reference results are not silently extended to these positions.

## Exact phrase sharing

For English, unique query tokens covered by a matching five-word fitting window are:

| Fitting model | Beginning | Middle | Ending |
|---|---:|---:|---:|
| PREFIX | 255 | 264 | 145 |
| BALANCED | 401 | 183 | 76 |
| BIBLE | 5 | 0 | 0 |

Latin PREFIX and BALANCED each cover five beginning-query tokens and none in middle/tail; BIBLE covers none. All3/5/10-word windows, first fitting witnesses, covered-token unions and source-group summaries are retained. The model with the most exact phrase overlap is not automatically best on every position. Shared phrases are descriptive overlap, not proof of leakage, copying or causal memorization.

## Verification and limits

Independent character scanning, source-group membership, length-based intervals, pairwise overlap, fit isolation, fitting states, count-vector candidates, full rational paths and phrase witnesses pass. Totals:33,300 predictions,1,371 exact paths,80,034 query windows,25 scientific tests and4,481 prior sealed unique hashes. [Validation](../results/E090/v1/validation.json). The figure was visually reviewed and uses the verified summaries directly.

These are new groups within the same two electronic works, not new authors or languages. Position windows are paired within groups; equal denominators do not create independent replication. No confidence interval, rejection threshold, translation reliability or Voynich language ranking is claimed.

## Next step

Close the current fitting-selection adjustment loop. Register an order-sensitive, truth-free score on fixed candidate sets and matched word-order controls. Its purpose is to test a necessary diagnostic absent from dictionary matching, while retaining the distinction between conditional order evidence and decipherment.

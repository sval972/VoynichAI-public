# E098 - Order scores on optimized redistributed-letter controls

Completed 2026-09-27. Adaptive reuse of sealed synthetic controls and frozen models; no new native text or decipherment claim.

## Plain-language explanation

We asked whether the word-order check still looks promising when letters have been scrambled across words and a solver has already searched for the best-looking key. These controls keep the original word lengths but have no assigned translation. We reused the same scoring method without changing it to favor the result.

The real-text controls consistently beat their shuffled comparisons. Most redistributed controls did not. However, one Latin control also got the best rank when shuffling was unrestricted, despite dictionary matches in only54 of500 slots. That rank weakened from1/100 to4/100 when the comparison preserved each word length. No redistributed block reached1/100 under the length-preserving comparison.

This is an encouraging distinction for these particular tests, with a clear warning attached: favorable-looking order evidence can arise on an input made by a nonsemantic construction. One extreme rank among many comparisons is not proof of a broken statistical test, nor does the absence of such ranks in one small control family give a reliable translation detector. The next step is independent historical evidence about how Hebrew manuscript transcriptions preserve or normalize letter forms.

## Frozen design

[Protocol](../experiments/E098_redistributed_order_protocol_v1.md). NATURAL is E076's previously exposed evaluation interval with its U selected key. NULL0/NULL1 are E082's two redistributed evaluation inputs per view, each with its own previously optimized key. The NULL labels refer only to these constructed inputs. The unchanged E079 expanded-vocabulary models are supplied the language. Neither fitting nor key search is rerun.

Each input has2,000 slots, grouped into four500-slot book/block units and segmented at the original verse boundaries. Slot IDs, book/block metadata, lengths and global character totals match the natural source. Redistributed rows have no target fields. The original natural words are never assigned as their plaintext truth. Candidate requests use ciphertext-derived candidates only.

The E082 selected keys were frozen before its synthetic evaluation generation. We reconstruct selection from the four saved start outputs, including tie handling. E082 already verified equal search effort per control; two controls per view double the pooled effort, and shared seeds do not create independent replications. The expanded vocabulary is a later frozen change from E082's earlier dictionary; resulting candidate rates need not equal the original E082 report.

ALL references shuffle records within segments. LENGTH restricts moves to equal-length slots. Both use99 references, conservative ties and a rank denominator100. Arrays are identical across NATURAL/NULL0/NULL1 because their slot structures and lengths match. We retain all ranks, rather than selecting the best input or a threshold.

## Results

| View / input | Known candidates / 2,000 | Best ALL ranks / 4 | Best LENGTH ranks / 4 | ALL ranks | LENGTH ranks |
|---|---:|---:|---:|---|---|
| AR_LETTERS/NATURAL | 1475 | 4 | 4 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 |
| AR_LETTERS/NULL0 | 222 | 0 | 0 | 78 / 67 / 51 / 5 | 88 / 35 / 41 / 5 |
| AR_LETTERS/NULL1 | 215 | 0 | 0 | 37 / 17 / 6 / 60 | 52 / 2 / 8 / 59 |
| EN_LETTERS/NATURAL | 1777 | 4 | 4 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 |
| EN_LETTERS/NULL0 | 190 | 0 | 0 | 24 / 30 / 100 / 48 | 26 / 41 / 100 / 24 |
| EN_LETTERS/NULL1 | 155 | 0 | 0 | 18 / 100 / 35 / 100 | 20 / 100 / 47 / 100 |
| HE_FINAL/NATURAL | 1602 | 4 | 4 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 |
| HE_FINAL/NULL0 | 532 | 0 | 0 | 72 / 30 / 85 / 17 | 57 / 46 / 67 / 7 |
| HE_FINAL/NULL1 | 534 | 0 | 0 | 73 / 100 / 98 / 52 | 88 / 100 / 83 / 51 |
| LA_EXPANDED/NATURAL | 1606 | 4 | 4 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 |
| LA_EXPANDED/NULL0 | 193 | 1 | 0 | 1 / 12 / 72 / 28 | 4 / 24 / 85 / 18 |
| LA_EXPANDED/NULL1 | 202 | 0 | 0 | 28 / 30 / 93 / 24 | 5 / 44 / 93 / 13 |

Rank order in each row is DEU block12, DEU block13, NUM block12, NUM block13. Every rank has denominator100. Known means at least one dictionary candidate; it is not correct translation. Each group count is out of four related passages, not independent works.

All16 natural groups have rank1/100 under both reference families. Of32 redistributed groups, one has rank1/100 under ALL and none under LENGTH. These are descriptive counts; do not infer a population error rate or fit a pass/fail threshold to them. The exceptional Latin NULL0 DEU block12 has54 known and446 unknown slots, unrestricted rank1/100 and length-conditioned rank4/100. Length conditioning changes the question and does not guarantee a weaker rank for every group.

The full natural-only accuracy audit is retained in natural accuracy. No accuracy value is assigned to synthetic output. Input-specific key optimization produces many dictionary candidates but does not generally restore the order signal of the natural source in this finite family. Word-level repetition patterns are not preserved by redistribution; more plausible generated/copying mechanisms remain untested by this result.

## Verification and limits

[Independent validation](../results/E098/v1/validation.json) checks 291,600 exact paths, 4,800,000 prediction positions, 9,600 group products and 96 ranks across 24 configurations. 21 tests passed before preparation and 5,579 prior unique hashes passed. All source slots, count-vector candidates, model states, reference permutations and path scores were reconstructed separately. Reference orders match across input arms.

This is an adaptive follow-up using modern related Bible texts, supplied language, already exposed passages and two fixed disruptions per view. The inheritance of natural lengths and segment boundaries can leave structural cues. A finite rank measures the specified comparison only. No evidence establishes a Voynich language, glyph identity, sound value, cipher family or translation. No native holdout, GPU or Azure resource was used.

## Next step

The [E099 design](../experiments/E099_design_brief.md) targets the missing primary transcription-policy document from the historical readiness audit. Close further tuning of these same score/control comparisons pending new evidence. Preserve both the useful separation and its exception.

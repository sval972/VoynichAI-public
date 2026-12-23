# E103 Broader source controls for neighboring word prediction

Completed 2026-09-30. The frozen preceding-ending predictor loses to its length/position baseline on both new source controls, while the sealed Voynich training means remain positive. This extends a specific developmental source contrast, not a language or cipher diagnosis.

## Plain-language explanation

We asked a narrow question: after knowing roughly how long two neighboring words are, does the first word's last letter help predict the next word's first letter? We used the same small prediction method and the same amount of fitting text for every comparison.

Earlier Voynich samples benefited from that extra clue. The newly tested Latin and English source texts did not benefit on average. However, a model can get worse when it tries to learn too many combinations from limited examples. So the result does not show that normal language has no connections between words, or that Voynich cannot be normal language. Next we will keep the observed length patterns and letter frequencies but shuffle the target labels, to measure how this specific predictor behaves when the added connection is disrupted.

## Sources and frozen scope

[Protocol](../experiments/E103_source_boundary_protocol_v1.md), [registration](../data/metadata/E103_preregistration.json). Only E087 fitting groups were used: 22 Latin books from the pinned Pliny edition and 196 English herbal entries from the pinned later Culpeper edition. These are editorial/printed-text controls, not certified medieval handwritten transcriptions. Their normalization and source attribution remain in [E085](E085_TEXT_FAMILY_READINESS_REPORT.md), [E086](E086_TRACEABLE_EXTRACTION_REPORT.md), and [E087](E087_SOURCE_VIEWS_REPORT.md).

The exact E087 views were retained, including hyphen-adjacent eligible spans. Ineligible words break runs; paragraphs also reset them. Other punctuation inside paragraphs does not reset the run, so windows can cross sentence punctuation or extracted line breaks. No spelling repair, vocabulary filter or historical glyph claim was introduced. No E087 calibration/evaluation group, new native text, or main holdout was opened.

| Window inventory | Latin | English |
|---|---:|---:|
| Fitting paragraphs | 1,779 | 807 |
| Eligible words | 230,221 | 75,618 |
| Ineligible word breaks | 100 | 18 |
| Eligible hyphen-adjacent spans | 900 | 849 |
| Disjoint four-word windows | 56,874 | 18,606 |
| Incomplete-tail words omitted | 2,725 | 1,194 |

All five source-group folds pass the fixed support requirements. Fitting and evaluation groups are disjoint within each draw; books/entries are not independent works or physical folios. Every pool row retains its source token IDs. The 80 draws per source and budget reuse text and must not be treated as 80 independent manuscripts.

## Fixed prediction and complete means

The E017 U, CTX and EDGE predictors are unchanged. CTX uses both word lengths capped at three codepoints and position in the four-word window. EDGE additionally uses the previous final codepoint. Vocabulary is fitted only on fitting outcomes, with an explicit unknown bucket. Each evaluation draw has 64 windows or 192 boundaries; 128 fitting windows are nested inside the 512-window fitting sample.

Primary gain is CTX loss minus EDGE loss, in bits per boundary. Positive means adding the ending helps. It is a finite-model predictive gain, not automatically conditional mutual information.

| Source | Gain at 128 windows | Gain at 512 windows | Known-only gain at 512 | Unknown targets at 512 |
|---|---:|---:|---:|---:|
| Latin | -0.106774 | -0.117727 | -0.117068 | 0.0716% |
| English | -0.046090 | -0.052555 | -0.052555 | 0% |

Every fold mean is negative for both sources at both budgets. Individual English draws can be positive; the 512-window range is -0.189754 to +0.029015. Latin's corresponding range is -0.223776 to -0.015208. These ranges describe reused development draws, not population uncertainty intervals.

At 512 windows, mean losses U/CTX/EDGE are 4.095592/3.988533/4.106260 for Latin and 4.029408/3.754165/3.806720 for English. English EDGE still improves over U; its negative primary gain means it loses to the stronger CTX comparator. Alphabet sizes, context occupancy and unknown/edge-context counts are preserved in every model snapshot and the [source summaries](../results/E103/v1/summary.json). Different alphabets make absolute loss unsuitable as a language ranking. At512 windows the mean fitted alphabet sizes including unknown are22.975 (Latin) and25.0125 (English), with nominal additional EDGE parameter counts2,958.41 and3,915.64. Unseen edge contexts occur in2.4089% and2.5781% of repeated evaluation boundaries. These are occupancy diagnostics, not effective degrees of freedom.

## Comparison with saved Voynich results

All 48 mean contrasts—12 native representation/spacing configurations, two controls, two budgets—are positive, ranging +0.047169 to +0.218396 bits per boundary. [Full contrasts](../results/E103/v1/contrasts.json) reuse sealed E017 native means; there is no new native computation. Identical IT spacing policies are retained bookkeeping alternatives, not independent replications.

The registered direction is supported for these sources. This does not isolate a cause. Units, alphabets, editorial spelling, genres, lengths, source groups and occupied contexts differ. The earlier E017 synthetic controls already showed negative gains under independence and substantial alphabet-size penalties. Those controls cannot be subtracted as an unbiased correction here. A negative gain is not evidence of zero underlying dependence.

## Verification and decision

[Validation](../results/E103/v1/validation.json) passes 26 scientific tests, independent reconstruction of windows/folds/draws, all 320 fitted models, 61,440 boundary predictions, 184,320 probabilities, 48 contrasts and 6,182 prior hashes. Integer-rational reference calculations reproduce the floating predictor outputs within the established tolerance. No protocol change or failed scientific run occurred.

[E104 design](../experiments/E104_design_brief.md) freezes a conditional label-permutation diagnostic to investigate model penalties using these saved sufficient statistics. It will not tune the predictors, call the references realistic manuscript generators, or convert a source contrast into a language conclusion. Native main holdouts remain closed. Local CPU only; no GPU/Azure resources.

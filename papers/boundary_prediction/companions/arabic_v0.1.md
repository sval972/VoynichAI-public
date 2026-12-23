_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Arabic electronic-text companion to the boundary methods manuscript

Internal additive companion v0.1,2026-10-01. The [original manuscript v0.1](../v0.1/manuscript.md) remains unchanged. This companion records E114-E118 results acquired afterward. It is not submitted, peer reviewed, or a language/decipherment claim. Broad boundary dependence remains prior art credited in the original manuscript.

## Abstract

A separately acquired primary Arabic medical edition provides explicit book structure but unresolved editorial conventions. Two frozen electronic-text views test finite boundary predictors under documented qualification rather than historical glyph certification. Increasing fitting budget128 to512 fails the registered relative-gain prediction in both views, although absolute losses improve. A fixed conditional-reference test supports only the inclusive sample. A subsequent fixed learning curve passes four registered absolute-loss inequalities and shows relative-gain recovery at8192 windows. These results reinforce the separation of model performance, finite conditional comparison, source treatment and linguistic interpretation. No native holdout is exposed.

## Source qualification and exposure

The Canon XML0.4.0 is separate from the older OpenITI conversion0.2.0. Preserve both; no implicit equivalence or merger. Its literal angle/square notation remains uninterpreted after a bounded primary audit. INCLUSIVE retains eligible paragraph text with uncertainty flags; UNMARKED_PARAGRAPHS selects entire paragraphs without those marks or explicit annotation nodes. Selection changes text/topic coverage substantially. Both use frozen source-whitespace chunks, explicit boundary punctuation stripping, NFC, narrowly named vowel-mark removal and no letter conflation. Unsupported chunks break adjacency; heads are excluded. Codepoints are not certified historical glyphs.

Book roles frozen before lexical construction: fitting books3,1,4; calibration book5; evaluation book2 remains closed. One work and author do not constitute independent book-level language replications. Sixteen draws overlap, and later diagnostics reuse exposed calibration data. Native physical-group holdouts remain closed; all previous developmental and public exposure records stand.

## Frozen128/512 prediction

U, CTX and EDGE remain those of the original manuscript. The registered claim was larger-budget mean CTX-minus-EDGE gain in each view. Both fail. Lower loss is better; positive gain favors EDGE. Each row aggregates3072 boundary occurrences across16 fixed draws. Delta repeats the view's512-minus128 gain difference; it is not a per-row new endpoint.

| View | Budget | CTX loss | EDGE loss | Gain | Budget gain delta | Positive draws |
|---|---:|---:|---:|---:|---:|---:|
| INCLUSIVE | 128 | 4.142408 | 4.214208 | -0.071800 | -0.052284 | 1 |
| INCLUSIVE | 512 | 3.999326 | 4.123410 | -0.124085 | -0.052284 | 0 |
| UNMARKED_PARAGRAPHS | 128 | 4.119322 | 4.199020 | -0.079698 | -0.060018 | 0 |
| UNMARKED_PARAGRAPHS | 512 | 3.955089 | 4.094805 | -0.139715 | -0.060018 | 0 |

Both absolute losses nevertheless improve. Do not say additional data worsens EDGE itself, or treat negative finite gain as absent population dependence.

## Fixed conditional comparison

Retain repetition0/budget512, actual plus99 independently seeded target-label shuffles within exact context c, in fitting and evaluation. Preserve x/c and c/y margins, vocabulary, U/CTX probabilities and their exact evaluation products. Rank1+#greater+#equal uses exact rational probability products. These are not coherent generated documents, source-population p-values, or the16-draw averages above.

| View | Actual gain | Reference mean | Conservative rank /100 |
|---|---:|---:|---:|
| INCLUSIVE | -0.080582 | -0.163613 | 3 |
| UNMARKED_PARAGRAPHS | -0.153011 | -0.148416 | 49 |

The registered actual-above-reference-mean prediction passes inclusive and fails unmarked. Different underlying text and unpaired draw selections prevent attributing the contrast to editorial marks. Neither result establishes absence or presence of a general Arabic property.

## Unchanged-model curve

Preserve each original evaluation draw and nested128/512 fitting sample, extending the same fitting RNG over remaining indices. Four new registered inequalities require CTX and EDGE absolute loss8192 below512 separately in both views; all pass. No sign or monotonicity prediction was made for gain. The original64 model/prediction/score rows reproduce exactly.

| View | Fit windows | CTX loss | EDGE loss | Gain | Positive draws /16 | Unknown occurrences /3072 |
|---|---:|---:|---:|---:|---:|---:|
| INCLUSIVE | 32 | 4.264111 | 4.288816 | -0.024705 | 1 | 337 |
| INCLUSIVE | 128 | 4.142408 | 4.214208 | -0.071800 | 1 | 22 |
| INCLUSIVE | 512 | 3.999326 | 4.123410 | -0.124085 | 0 | 1 |
| INCLUSIVE | 2048 | 3.915355 | 4.005708 | -0.090353 | 2 | 0 |
| INCLUSIVE | 8192 | 3.871503 | 3.834223 | 0.037280 | 9 | 0 |
| UNMARKED_PARAGRAPHS | 32 | 4.151293 | 4.178817 | -0.027524 | 0 | 277 |
| UNMARKED_PARAGRAPHS | 128 | 4.119322 | 4.199020 | -0.079698 | 0 | 12 |
| UNMARKED_PARAGRAPHS | 512 | 3.955089 | 4.094805 | -0.139715 | 0 | 1 |
| UNMARKED_PARAGRAPHS | 2048 | 3.848623 | 3.980472 | -0.131848 | 0 | 0 |
| UNMARKED_PARAGRAPHS | 8192 | 3.796281 | 3.802160 | -0.005879 | 8 | 0 |


Figure: independently verified descriptive means; panels have different scales and no confidence intervals. Fitted vocabulary changes across budgets. At32, many distinct unseen targets collapse into UNK, so this is not a clean fixed-alphabet curve. At512 only one occurrence per view is unknown; at2048/8192 none are. Source grouping and nominal parameter counts are documented in the E118 report, not treated as causal explanations.

## Consequences for the research program

Observation: the same frozen feature loses at small/intermediate budgets and can recover at a larger one; a raw negative gain can coexist with a reference advantage. Inference: finite gain, representation, fitting support, conditional margins and source shift must be named before drawing mechanistic conclusions. Hypotheses about language, spelling, grouping, editing and historical text generation remain unresolved. Speculation about a particular language is not supported here.

The source now supports explicitly qualified electronic-text diagnostics. It still fails historical manuscript-fidelity certification. Native-versus-Arabic comparisons at different fitting budgets would not be matched language tests. Neither failure nor recovery identifies the Voynich manuscript's language, sound values or text meaning. All original failed predictions remain intact; the curve is a subsequent registered diagnostic, not a revised success criterion for E116.

Close this Arabic reference/curve/model tuning lane. Higher information value now lies in independent evidence: a source-attested premodern name, a separately assessed botanical identity, glyph/word-boundary verification, and fixed cross-example predictions. A lexical occurrence alone cannot license a phonetic mapping or certify the plant. The proposed juniper clue remains conditional and must not cause reserved Canonbook2 drug names to be opened for exploration.

## Plain-language explanation

We added Arabic medical text to check whether our Voynich prediction tools behave sensibly on a known language. Making that text usable required careful rules because its edition contains marks we cannot yet interpret.

At first the extra information about the previous word's ending hurt prediction. A scrambled comparison sometimes still revealed a relationship. With much more fitting text, the extra feature recovered and became helpful in one view, while nearly tying in the other. These are different questions, and it would be misleading to call either result proof about Arabic or Voynich.

The useful outcome is a better understanding of what our measurements can establish. The two versions use different text, the repeated samples overlap, and the smallest fitting samples lump unknown letters together. We will preserve these limits and now investigate independent historical/semantic evidence, starting with the proposed juniper name, without assuming the drawing or proposed reading is correct.

## Evidence and reproducibility

[E114 editorial audit](../../../reports/E114_EDITORIAL_AUDIT_REPORT.md); [E115 source views](../../../reports/E115_ARABIC_VIEWS_REPORT.md); [E116 frozen prediction](../../../reports/E116_ARABIC_PREDICTION_REPORT.md); [E117 references](../../../reports/E117_ARABIC_REFERENCES_REPORT.md); [E118 curve](../../../reports/E118_ARABIC_CURVE_REPORT.md). The cell ledger stores exact source hashes/selectors/values and displayed rounding. [E119 protocol](../../../experiments/E119_synthesis_protocol_v1.md) froze table families before compilation. This companion makes no publication-novelty claim; the original prior-art audit and missing-article limitations remain applicable.

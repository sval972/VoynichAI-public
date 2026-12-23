_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E104 Conditional references for boundary prediction

Completed 2026-09-30. The English control loses to the simpler predictor yet exceeds all 99 matched conditional references in aggregate. Negative raw predictive gain therefore must not be read as absence of an ending/beginning association. Voynich configurations also exceed the references in aggregate, with weaker individual folds retained.

## Plain-language explanation

We kept each saved example's word-length conditions and preceding ending, then shuffled the beginnings being predicted only among examples with the same conditions. We repeated this separately in fitting and evaluation data, retraining the larger predictor each time. This lets us see how the same method behaves when a particular association is disrupted.

The English result is the important caution. Adding the ending still makes its raw average prediction worse, but the unshuffled data does better than every one of the 99 matched shuffled versions. The model can lose to a simpler method while retaining evidence of a useful pattern. Voynich's average pattern remains stronger in these chosen comparisons, but neither result identifies language, meaning or a historical writing mechanism.

Next we will locate which observed endings and beginnings contribute to the saved Voynich gain. We will keep that descriptive accounting separate from a causal explanation.

## Exact scope

[Protocol](../experiments/E104_conditional_targets_protocol_v1.md), [registration](../data/metadata/E104_preregistration.json). Six configurations: IT/ZL strict in EVA/STA, Latin and English. We used only the first 512-window draw from each of five saved development folds: 30 fixed cells, each with 1,536 fitting boundaries and 192 evaluation boundaries. These aggregate gains differ from E017/E103's 80-draw means because the scope is deliberately smaller. No favorable draw was selected.

Fitting rows were reconstructed from saved count snapshots; evaluation rows came from saved prediction records. There was no new corpus opening or native holdout computation. These are boundary-feature tables, not newly generated whole-word documents.

Targets were permuted within exact capped-length/position cells, separately for fitting and evaluation. Previous-ending/condition counts, target/condition marginals, fitting vocabulary, unknown counts and sample sizes remain fixed. EDGE was refitted for every reference. U and CTX fitted counts and their exact total evaluation probability products remain invariant. This gives a numerical correctness certificate while EDGE associations vary.

## Complete aggregate outcomes

Gain is CTX minus EDGE log loss, bits per boundary. Reference mean and actual-minus-reference are descriptive; the latter is not an unbiased estimate of linguistic information. Rank uses exact rational products and counts reference ties conservatively.

| Configuration | Actual gain | Reference mean | Actual minus reference mean | Rank out of 100 |
|---|---:|---:|---:|---:|
| IT EVA | +0.129462 | -0.047459 | +0.176920 | 1 |
| IT STA | +0.066656 | -0.062579 | +0.129235 | 1 |
| ZL EVA | +0.104924 | -0.049531 | +0.154455 | 1 |
| ZL STA | +0.073029 | -0.059764 | +0.132793 | 1 |
| Latin | -0.097707 | -0.119453 | +0.021746 | 18 |
| English | -0.066455 | -0.118736 | +0.052281 | 1 |


The bars show the full range of 99 conditional references, not confidence intervals. [Full aggregate records](../results/E104/v1/summary.json) retain every reference value and rational-product hash.

## Fold variation and movable support

| Configuration | Ranks in folds 0 through 4 |
|---|---|
| IT EVA | 1, 1, 1, 1, 1 |
| IT STA | 1, 1, 6, 1, 1 |
| ZL EVA | 1, 1, 17, 1, 1 |
| ZL STA | 1, 1, 23, 1, 1 |
| Latin | 69, 37, 13, 55, 8 |
| English | 35, 10, 36, 1, 1 |

The aggregate does not erase weaker folds. Folios, representations and reused draws are dependent; these are neither independent manuscript tests nor multiplicity-corrected significance statements.

Across the 30 cells, 1,507–1,535 of 1,536 fitting rows and 175–190 of 192 evaluation rows lie in condition cells with both multiple endings and multiple targets. The rest may be fixed under this reference. This is potential association support, not a claim every draw changes every label or every prediction. All actual changed-label counts and edge-table changes are retained per reference.

## Interpretation

The registered expectation of positive native aggregate reference-relative gain holds in both witnesses and unit systems. English demonstrates that negative raw gain does not certify absent dependence. Latin's smaller aggregate advantage lies within the reference range. Neither outcome supplies a universal language test.

The reference conditions on the chosen covariates and redistributes labels at boundary-table level. It does not preserve consistent whole words or lines, nor prove a population exchangeability assumption. The difference from E103 is a different diagnostic on a smaller frozen set of draws, not a correction or reversal of E103's raw results. E101/E102's limits on contextual evidence remain: a favorable score or rank does not establish a coherent reading.

Close reference-family adjustment for this endpoint. [E105 design](../experiments/E105_design_brief.md) will provide conserved loss attribution on the complete saved 512-window draws, with negative contributions and unknown targets kept visible. No new predictor, semantics or causal claim follows from that accounting.

## Verification and resources

[Validation](../results/E104/v1/validation.json) checks all 3,000 refits, 576,000 boundary predictions, 1,728,000 probabilities, 30 fold ranks, six aggregate ranks, 20 scientific tests and 6,229 prior hashes. A separate implementation reconstructs every target-index permutation, fitted count and integer-rational product; U/CTX invariance and original-loss agreement pass throughout.

The first plotting command used a Python runtime without matplotlib and failed before creating a figure. The same plotting script succeeded with the established analysis runtime; the final figure was visually inspected. Numerical results were unchanged and the environment note is preserved. No scientific failure or protocol change. Local CPU, about 44 MB of artifacts, no GPU/Azure or remaining process.

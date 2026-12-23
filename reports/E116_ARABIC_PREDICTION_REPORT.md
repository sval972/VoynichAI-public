# E116 Arabic calibration contradicts the registered gain prediction

Completed2026-10-01. Frozen calibration experiment on primary Canon0.4.0 electronic text. Both qualified views contradict the prediction that more fitting data would improve the added ending feature's gain.

## Plain-language explanation

We asked whether knowing how the previous word ends helps predict how the next begins in the Arabic comparison text. We fitted a simple baseline and a model with that extra feature, then evaluated them on a separate book chosen in advance.

The extra feature made prediction worse at the tested budgets. Giving both models more fitting data improved their absolute predictions, but the simpler baseline improved faster, so the extra feature's relative disadvantage grew. That is a useful failed prediction: more data does not guarantee that every added feature becomes more helpful.

This does not show that Arabic lacks relationships between neighboring words. It describes these finite models, this edited work and this source-book comparison. We will next compare the observed relationship with a precisely defined conditional shuffle, while keeping the final evaluation book closed.

## Frozen evaluation and exposure

[Protocol](../experiments/E116_arabic_prediction_protocol_v1.md) fixed U/CTX/EDGE, smoothing,128/512 fitting windows,64 calibration windows and16 draws per view before opening calibration book5. Source books3,1,4 supply fitting windows; book2 remains lexically closed. Native holdouts remain closed.

Calibration book5 yielded12,519 inclusive and4,930 unmarked four-word windows. Views have separate pools/selections, so a difference between them is not a paired editorial treatment effect. Uniform window sampling preserves source imbalance among fitting books. Repeated draws overlap and are not independent source replications. This design has three fitting books and one calibration book, unlike the earlier five-fold designs.

## Prediction and losses

Prediction was mean CTX-minus-EDGE gain512 > gain128 in each view. Positive gain favors EDGE. Loss is bits per next-initial target; lower is better. Each row pools3,072 scored occurrences from16 draws, with192 targets per draw.

| View | Fit windows | U loss | CTX loss | EDGE loss | CTX-minus-EDGE gain | Positive draws |
|---|---:|---:|---:|---:|---:|---:|
|INCLUSIVE|128|4.056849|4.142408|4.214208|-0.071800|1/16|
|INCLUSIVE|512|4.050633|3.999326|4.123410|-0.124085|0/16|
|UNMARKED_PARAGRAPHS|128|4.019147|4.119322|4.199020|-0.079698|0/16|
|UNMARKED_PARAGRAPHS|512|3.994035|3.955089|4.094805|-0.139715|0/16|

The registered prediction fails in both views: gain changes by-0.052284 and-0.060018 bits/target. Both CTX and EDGE absolute losses improve. It would be incorrect to report that more fitting data worsened EDGE itself.

Known-target gains preserve the direction: at512,-0.123904 inclusive and-0.139303 unmarked. Unknown-target fractions decline from0.716%/0.391% at128 to0.0326% in both512 cases. These are sensitivity/coverage diagnostics, not alternate primary endpoints. The registered raw-sign prediction was deliberately unspecified; negative means do not validate a predeclared negative-sign hypothesis.

## Interpretation and limits

**Observation:** the added previous-ending feature loses under the fixed finite predictor and source comparison in both views, even though absolute model predictions improve with more fitting data.

**Inference:** this strengthens the need to distinguish raw predictive gain from reference-relative association and to inspect complete loss curves. It does not identify whether sampling, sparse cells, source shift or a weak relation causes the disadvantage.

**Hypothesis:** a relation may still outperform conditional references, as earlier English controls did. That hypothesis is tested separately in E117, without changing features or smoothing to improve the score.

The source's editorial notation remains incompletely documented. Both views are qualified electronic readings. A medical text from one work cannot identify Voynich's language, and earlier native contrasts are not a matched causal comparison with this experiment.

## Verification and preservation

[Independent replay](../results/E116/v1/validation.json) checks all500 calibration paragraph fragments,51,024 chunks, both calibration pools, deterministic nested draws,64 fitted count tables,12,288 predictions and36,864 probabilities/losses using integer-rational arithmetic. Twenty-six fixtures pass and all6,934 prior unique artifact hashes are unchanged. Exposure log marks book5's frozen calibration use; book2 remains closed.

[Summary](../results/E116/v1/summary.json), [next design](../experiments/E117_design_brief.md).

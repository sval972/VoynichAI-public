# E107 distance localization of the fixed q/y predictor

2026-09-30. Reused development corpus; no independent confirmation or translation.

## Plain-language explanation

**Question.** Does a word beginning with the transcription symbol `q` relate mostly to the ending immediately before it, or also to an ending two words earlier?

**Approach.** We made the predictors compete on exactly the same words. One sees whether the immediately previous word ends in `y`; another sees whether the word two places back does; a third sees both. They otherwise use the same information and training budget.

**Finding.** The immediate neighbor is consistently more useful. The second-neighbor predictor has little benefit in these tests. Adding both neighbors slightly worsens average prediction, although some individual samples and folds improve.

**Limitations.** This does not prove that all useful structure stops at one word. The larger predictor needs more evidence to estimate its probabilities, and we only tested this particular q/y relationship. Word lengths are supplied to the models. Copying, spelling conventions, segmentation and meaningful language could all produce local patterns.

**Next step.** Keep the diagnostic fixed and apply it to the original and altered copying-generator texts already saved in the project. This tests a concrete alternative mechanism without searching for another favorable letter pair or generating a tuned replacement.

## Fixed scope and provenance

[Protocol](../experiments/E107_neighbor_distance_protocol_v1.md); [registration](../data/metadata/E107_preregistration.json); exposure record; [validation](../results/E107/v1/validation.json).

Reconstruct E017's strict IT/ZL four-word pools and all80 budget512 development draws. Every pool content hash and fingerprint matches E015. Every original E017 full fitting snapshot and evaluation example list matches. EVA and STA retain separate representations. Strict eligible pools cover45 IT and43 ZL physical folio groups within the47-group training split; main validation28/test26 remain closed.

Only target word indices2 and3 of each four-word window enter the new fits. Both have an immediately previous and a second-previous word in the same locus. Thus the fitting budget is1,024 target outcomes and evaluation128/draw, versus E106's1,536/192. A cross-experiment change in score is not a matched estimate.

All models see the same targets, vocabulary and c=(capped adjacent-previous length,capped target length,window boundary position). A uses adjacent y-ending flag, R uses the second-previous flag, AR uses their joint state. Each q-event probability backs off directly to the same CTX q probability with strength20. Non-q probabilities, including UNK, retain their CTX proportions. No future unit or target ending is supplied.

## Results

Each source contributes10,240 evaluation occurrences. Positive CTX-minus-model indicates improvement. Positive R-minus-A means the adjacent predictor is better; positive A-minus-AR means adding the second-neighbor flag is better.

|Source|CTX minus A|CTX minus R|R minus A|CTX minus AR|A minus AR|
|---|---:|---:|---:|---:|---:|
|IT EVA|0.053990|-0.000731|0.054721|0.049785|-0.004204|
|IT STA|0.048938|0.001017|0.047922|0.045013|-0.003926|
|ZL EVA|0.053031|0.003499|0.049532|0.050782|-0.002249|
|ZL STA|0.049773|0.004552|0.045221|0.047788|-0.001985|

Units: bits per target boundary. Both registered predictions hold for all four configuration means, and also for all20 source-fold means: A improves over CTX and beats R. A improves over CTX in78/80 draws in every configuration. It beats R in78,77,76,75 of80 draws respectively.

|Source|Five fold CTX-minus-A gains|Five fold R-minus-A gains|
|---|---|---|
|IT EVA|.043186, .067250, .027970, .081847, .049694|.044656, .064429, .025356, .085248, .053917|
|IT STA|.036916, .063510, .026901, .073996, .043369|.036506, .058779, .023190, .077939, .043194|
|ZL EVA|.058731, .069834, .025372, .064298, .046923|.054615, .066514, .019929, .060895, .045706|
|ZL STA|.051666, .068701, .022398, .061332, .044770|.044907, .061690, .018688, .057643, .043180|

The joint model AR improves over A in only19,22,30,28 of80 draws. Its fold-mean increment is negative throughout IT; positive in ZL folds0 and4 and negative in the other three. The small positive ZL remote-only gains are retained, not rounded into a claim of no dependence. All complete fold and draw scores are available in the [result summaries](../results/E107/v1/summary.json).

Known-only counts are10,228 IT EVA,10,209 IT STA,10,233 ZL EVA,10,215 ZL STA. Known-only CTX-minus-A gains are.053947,.048971,.052965,.049798; R-minus-A gains.054688,.047985,.049464,.045307. The primary pattern persists without unknown targets, with actual occurrence weighting.

No fit lacks q. Unseen evaluation cells out of10,240 for A/R/AR are77/75/146 IT EVA,64/72/138 IT STA,33/51/85 ZL EVA,48/57/102 ZL STA. AR has sparser support. Negative AR increments therefore cannot establish true conditional independence or zero longer-range information.

## Interpretation and boundary of the claim

The particular q-event prediction benefit is concentrated at the immediately preceding ending under these fixed model choices and budgets. This narrows the structural observation. It does not locate a sound, morpheme, word boundary in the historical writing system, or meaning. The remote word's length is not an additional control; comparisons answer the registered prediction question, not a fully adjusted causal question.

Both witnesses transcribe the same manuscript and the80 draws overlap. Development folds have been examined repeatedly. No significance threshold or independent replication claim is attached to their sign counts. No longer-lag sweep or new pair will be selected on these outcomes.

## Verification and decision

Thirty-three scientific tests passed, including a constructed second-neighbor-only signal that the remote predictor correctly exploits. Independent reconstruction checked8,280 representation-specific pool windows,320 original model/evaluation replays,320 new fits,40,960 target predictions,163,840 probabilities and6,402 complete distributions. Exact rational normalization and q-event identities hold. All6,580 prior unique hashes remain intact. No production or verification failure occurred.

Close native q/y predictor tuning. Carry the unchanged diagnostic to the pinned copying-generator controls. Treat whole generated trajectories as documents, never invent independent pages or align BASE/NO_SPECIAL tokens after their first divergence. A generator result can assess this configuration and these saved seeds; it cannot reject or establish the general copying family.

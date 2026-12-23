# E106 a fixed compact q/y predictor

2026-09-30. Adaptive development experiment on the four retained strict native configurations.

## Plain-language explanation

**Question.** Can a small spelling relationship account for a useful part of the larger prediction model's success?

**Approach.** The small model asks whether the previous word ends in the transcription symbol `y`, then adjusts only the chance that the next word begins with `q`. It leaves the relative chances of every other beginning unchanged. We tested this rule on the same development samples as before, with no search for a better letter pair.

**Finding.** The small model improves predictions in both transcriptions and both ways of grouping written units. Its improvement stays positive in every development fold. With grouped STA units, the larger model adds only a small average benefit beyond it, and sometimes performs worse. With EVA characters, the larger model generally adds more.

**Limitations.** This is a useful predictive regularity, not a sound value, translation or proof of a writing rule. We chose the restricted model after examining earlier development results. A different grouping of glyphs changes the amount of additional structure the model can exploit. The two transcriptions share a manuscript, and the samples repeat passages.

**Next step.** Check how local the relationship is: compare the immediately preceding ending with the ending two words back, on exactly the same target words. This can distinguish a short-range predictive pattern from a broader local tendency, within the limits of these predictors.

## Frozen model comparison

[Protocol](../experiments/E106_qy_compression_protocol_v1.md); [registration](../data/metadata/E106_preregistration.json); [validation](../results/E106/v1/validation.json).

Four sources,5 folds x16 repetitions,512 fitting windows and64 evaluation windows per draw. Reconstruct original1,536 fitting boundaries from saved E017 count tables. Keep original192 evaluation boundaries and fitted vocabulary+UNK. No new corpus text or main-holdout use. Resolve STA spellings y/q to A2/D1 through the retained source mapping, not a phonetic claim.

CTX is E017's smoothed initial-unit predictor conditioned on adjacent lengths capped at3 and position within a four-word window. EDGE adds the complete previous-ending category. YEND replaces that category with a binary y-ending flag. QY uses YEND's probability r for q and assigns each other outcome t probability (1-r) P_CTX(t)/(1-P_CTX(q)). Thus QY preserves all CTX relative probabilities among non-q outcomes, including UNK. Strength20, alpha1/2 and all other choices stay fixed. Absent fitted q falls back to CTX rather than treating UNK as q.

## Results

Positive CTX-minus-model means improved prediction. Positive QY-minus-EDGE means full EDGE improves on QY. Each source has15,360 evaluated occurrences, with repeated sampling.

|Source|CTX minus QY|CTX minus YEND|CTX minus EDGE|QY minus EDGE|QY minus YEND|
|---|---:|---:|---:|---:|---:|
|IT EVA|0.050811|0.068069|0.100670|0.049859|0.017258|
|IT STA|0.046512|0.032809|0.052349|0.005837|-0.013704|
|ZL EVA|0.056584|0.077266|0.096903|0.040319|0.020682|
|ZL STA|0.053659|0.045770|0.059232|0.005572|-0.007890|

Units: bits per evaluated boundary. The registered positive aggregate CTX-minus-QY prediction holds in all four sources. QY improves over CTX in76/80,77/80,78/80 and78/80 draws respectively; all20 source-fold means are positive. No claim of independent80-fold replication is intended.

|Source|Five fold means, CTX minus QY|Five fold means, QY minus EDGE|
|---|---|---|
|IT EVA|.034401, .066149, .030635, .075781, .047088|.031777, .044476, .051888, .044138, .077015|
|IT STA|.030649, .061826, .029351, .068882, .041853|-.004002, .003974, -.006282, -.009951, .045446|
|ZL EVA|.050511, .089546, .025780, .071966, .045118|.057576, .038592, -.001591, .056731, .050285|
|ZL STA|.045882, .087555, .022604, .068883, .043373|.021548, .006898, -.056064, .021026, .034453|

Full EDGE improves on QY in72/80,41/80,68/80 and50/80 draws. In ZL STA fold2, original EDGE loses to CTX by.033460 bits while QY improves by.022604. Allowing YEND to redistribute every initial unit helps more than QY on average in EVA, but less in STA. This is compatible with finite-sample capacity and representation effects; it does not establish that grouped units are historically correct.

Known-only CTX-minus-QY gains are.050800,.046524,.056552,.053681, with known counts15,353,15,334,15,355,15,342. The corresponding known-only QY-minus-EDGE differences are.050225,.007730,.041074,.007193. Unknown outcomes are retained in the primary analysis and never mapped to q.

No fit lacks q or y. Unseen binary (ending flag,context) evaluation occurrences are96,88,48,60 out of15,360 respectively; these back off exactly to CTX.

## Why a positive pair alone was insufficient

For IT EVA, the four joint-cell QY contributions are +.070628 (neither y nor q), -.043547 (not y then q), -.057058 (y then not q), +.080788 (y then q). Their sum is+.050811. For ZL EVA they are+.078041,-.046503,-.062946,+.087992, summing to+.056584. The complete STA panels have the same sign pattern and are retained with all other data in the [results](../results/E106/v1/summary.json).

The y/q contribution equals E105's full EDGE y/q contribution because the y-ending category is unchanged for this single q target. QY changes the pooled non-y category and the allocation to all non-q outcomes. Therefore the new model comparison does not equal subtracting one old attribution cell.

QY's pointwise gain is exactly a binary q-event log probability ratio. Successful whole-alphabet prediction by this restricted model can therefore arise from this narrow event partition. It supplies no lexical reading or long-range syntactic explanation. We do not report a percentage of decipherment or of the generating mechanism explained.

## Verification and decision

Independent integer tables and exact rational probabilities verified320 fits,61,440 boundary predictions,245,760 target probabilities and6,124 complete distributions. All normalize exactly in rational replay. Binary-factor identities, all original CTX/EDGE probabilities, all-target/known summaries, every fold, draw sign, joint-cell contribution and unit label agree. Twenty-two scientific tests passed;6,540 prior unique hashes remain intact. No production or verification failure occurred.

Retain compact QY as a fixed diagnostic. Do not tune its pair, strength or threshold. Register one matched distance experiment on already exposed training windows, preserving target identity and context across models. A larger model's small or negative extra benefit cannot by itself prove conditional independence or eliminate broader structure.

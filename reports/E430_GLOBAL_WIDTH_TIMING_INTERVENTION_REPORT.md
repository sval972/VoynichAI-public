# E430 — More horizontal timing does not improve the difficult line

S1/S4 PASS, S2/S3 FAIL, S5 PASS_EXACT_REPLAY_AND_METRICS; joint experimental success FALSE. The single preregistered global width multiplier5/4 changes source geometry at unchanged120pixel height, same pretrained weights, literal labels, strictcodec and greedydecoder. All32source and64background cases retained. No multiplier sweep or targeted repair.

| Fixed result | E428 proportional baseline | E430 width5/4 |
| --- | ---: | ---: |
| All32literal source edits /4,446 |336|523|
| Literal source CER |7.5574%|11.7634%|
| Exact source lines |0|0|
| Row16 edits /109 |86|87|
| Row16 actualT /minimum |100 /110|124 /110|
| Literal timing-feasible lines |31|32|
| Sameoutputs vsfixedoffset7mismatched labels |3,868errors /86.9996%|3,905errors /87.8318%|
| Validempty white +median backgrounds |64/64|64/64|

All32targets become feasible, but row16 gets one more error, not the required0.10absolute CER decrease. Overall CER rises by4.2060percentage points, exceeding the allowed1point degradation. The paired/mismatched gap remains76.0684points and every constant background remains empty. NFDsecondary523/4,446equals literal here; no primary substitution or label normalization. No unreadable/empty source output.

Observation: increasing the available timing budget is insufficient to recover this difficult line under the chosen geometry, and the global intervention degrades pooled recognition. Inference: lack of output slots was one exact-reading obstruction but does not by itself account for the observed poor recognition; other source/model factors remain unresolved. Horizontal stretching changes glyph shape and receptive support as well asT, so this is not a pure timing causal effect or a universal width-rejection result. Do not search further multipliers to rescue it. Preserve the baseline, all failures and the timing-infeasible row in the original primary score.

Independent audit reconstructs96pixel tensors, replays96full252class probability arrays exactly(maxdifference0), checks every strictdecoded path and literal/NFD timing labelsequence, computes all metrics with separate2DDP and verifies all34model arrays unchanged. Shared Pillow/codec remain explicit. Twelve scientificfixtures pass. Code/criteria/inputhashes frozen beforeinference; completed producer files bound beforeaudit. Producer106.64seconds/guard121.30seconds/44,425,774bytes, auditguard98.91seconds; both physicalguards clean. CPU1thread, zero modelupdates/GPUrequests/newrows/Parquetdecode/native/protectedvalues/Azure.

This same-dataset model may already have trained on these pages; no fresh generalization, certified glyph identity, native language/key/sounds/meaning or decipherment. The one global geometry change does not isolate smaller-reader collapse causes. Next E431 separately freezes a single full-original view of originalrow16 to document coarse source layout without newtranscription/crop/labelrescue. Further physical-unit/source constraints should guide work; the exact extraction-version and black-exterior function remainUNKNOWN.

## Plain-language explanation

**Question.** Would giving the reader more horizontal room fix the difficult line?

**Approach.** We widened every existing training image by25%, kept the height and answers unchanged, and repeated the blank and deliberately mismatched-answer checks.

**Findings.** Every answer now has enough output slots, but the difficult line remains very inaccurate. Overall the reader gets worse, from about7.6to11.8errors per100characters. Blank images still return nothing.

**Limitations.** Widening also changes letter shape. The result shows that this change does not solve the problem; it does not prove that timing never matters or identify all other causes. This is known-script practice, not a Voynich translation.

**Next step.** Preserve the failure and inspect the selected original image under a fixed view limit. Seek evidence about the source layout before another intervention.

[Protocol](../experiments/E430_GLOBAL_WIDTH_TIMING_INTERVENTION_PROTOCOL.md), metrics, audit.

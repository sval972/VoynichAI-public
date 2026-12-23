_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E895 — Separate retained-output recognition evaluation

20Oct2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; PRIMARY_PASS.
Technical readiness:True; original primary prediction:True.

## Plain-language explanation

**Question.** Do E893's exact existing model outputs meet the recognition test
fixed before they were calculated, once the two missing tokenizer constants
are supplied to the checker in a separately declared configuration?

**Approach.** E894 confirmed the first validator blocker was missing
tokenizer_BOS; tokenizer_EOS was also absent. This scope added only BOS49406
and EOS49407, already explicit in the earlier frozen E893protocol and pinned
BPE definition. Both original configuration bytes and E893's NOT_READY result
remain unchanged. Two independent completion implementations and an actual
production-schema check verified every old field stayed the same. Before any
score disclosure, the old code/config/artifact identities and process evidence
were rechecked. The unchanged validator then scored the same retained outputs,
with an additional independent LEF32 decoder/math.hypot float64 calculation.
No model was rerun, source image decoded, new control drawn or prompt selected.


Technical gates:{"BPE_same": true, "both_technical_ready": true, "cross_evaluator_numeric_agreement": true, "diagnostics_absent": true, "evaluations_complete": true, "no_new_model_or_pixels": true, "primary_decision_agreement": true, "schema_complete": true, "schema_same": true, "source_caches_empty": true, "source_identities_exact": true, "zero_denials": true}.
Counts:[{"F32_F64_maxabs": 8.794476069606816e-08, "F32_counts": {"MASKED": 4, "RAW": 4, "TEXT_ONLY": 3}, "F64_counts": {"MASKED": 4, "RAW": 4, "TEXT_ONLY": 3}, "original_model_role": "producer", "primary_pass": true, "valid": true}, {"F32_F64_maxabs": 8.794476069606816e-08, "F32_counts": {"MASKED": 4, "RAW": 4, "TEXT_ONLY": 3}, "F64_counts": {"MASKED": 4, "RAW": 4, "TEXT_ONLY": 3}, "original_model_role": "reference", "primary_pass": true, "valid": true}].
Alternate F64checks:[{"maxabs": 5.551115123125783e-17, "primary_decisions_agree": true, "valid": true}, {"maxabs": 5.551115123125783e-17, "primary_decisions_agree": true, "valid": true}].
Cross-evaluator errors:[{"alternate_F64": 0.0, "frozen_F64": 0.0}, {"alternate_F64": 0.0, "frozen_F64": 0.0}].

|Condition|Source plate|Top1 plate|F64 margin|F32 margin|F64/F32 correct|
|---|---:|---:|---:|---:|---|
|RAW|361|361|0.131375249961|0.131375253201|True/True|
|RAW|362|362|0.229691142832|0.229691155255|True/True|
|RAW|363|363|0.250255591421|0.25025549531|True/True|
|RAW|364|364|0.241530337856|0.241530310363|True/True|
|MASKED|361|361|0.0724688570558|0.0724688619375|True/True|
|MASKED|362|362|0.2108783173|0.210878275335|True/True|
|MASKED|363|363|0.235291663269|0.235291734338|True/True|
|MASKED|364|364|0.245417799849|0.245417784899|True/True|


The original scientific rule is unchanged: EACHRAW4 AND MASKED4 correct
Ties/borderlines/argmax disagreement fail; text-only/blank/secondary diagnostics
cannot rescue primary. Primary cosine vectors and diagnostic argmax/margins
are in this scope's one derived projection. Full matrices remain machine
artifacts; raw pixel/tensor/embedding/token values were not human-displayed.

**Why it matters toward decipherment.** A source control checks whether a
proposed recognition instrument deserves any later botanical interpretation.
It supplies no phonetic values, manuscript language, key or translated passage.
Completing checker metadata establishes a valid evaluation only where all
technical gates pass; it never makes the biological or linguistic claim true.

**Limitations.** This reuses the SAMEE893 model outputs and four already exposed
public same-book source attributions. It is not a new independent corpus,
fresh model execution, pristine holdout or a general accuracy estimate. E853's
original source-window negative and E854's exploratory expansion are preserved.
Historical printed names are not certified modern botanical truth. Public-image
memorization/pretraining overlap, modern taxonomy and plate364gray fidelity
remain unknown; source-aware masks may remove plantpixels and do not prove
metadata removal. Physical1797/VOLXI versusAPI1787/Vol3-1790 conflict and
wholebinding uncertainty remain. No extra book window/DPI/colour recovery.

Both original models and new evaluators share software/Pillow/FreeType/bicubic,
backend/OS and source evidence. New stdlib calculations are not external
scientific replication or an independent resampler/decoder. Exact candidate
ViT-B-16defaults/no forceQuickGELU are preserved; authors' numerical activation
equivalence is not established. Font provenance/coverage/terms/security and
complete training-data terms remain unestablished. No native plant/crib,
language/key/cipher family, word meaning or decipherment is established.

**Next step.** Assess a new concrete research hypothesis against the closed-approach registry. Any botanical/native use requires its own registered training-only design and independent semantic evidence; no generic species grid or automatic native/holdout admission follows from this control.

## Correctness, provenance and preserved originals

Original configuration SHA7f423e37df7393e817a2b4102a733b0063928ff8e33f0c0601af0cb7d85de5f1; new derivative
SHAa123deb88df1373e63465ef2182e18da4f3c0780ab84dff31d0f1734a1ec2d42. Removing only the two added keys gives the original
canonical configuration SHA7bba7eb9435a068ee04713d6ebed8b1ed8b46c73279c6634cc642df36b306dfa. BPE identities/
48894consumedpairs/49408slots/BOS49406/EOS49407 rederived before scoring; original
four exact prompts/default lowerclean/77/pad0 unchanged. Current configuration
schema requirements were tested directly, including rejection of the unchanged
original missing-key schema, rather than allowing fixture metadata to silently
fill production gaps. No original file, score, output or P0/P1 was overwritten.

Fresh qualification counts:{"release": 11, "schema_math": 21, "stages": 10};
five controller failure stages. Wrong/missing/bool/conflicting/extra schema
edits and changed old nested fields, nonfinite/zero/dimension/byte errors,
strict margin/ties/order, crossworker disagreement, technically agreed wrong
answer, alternateF64 and worst-case summary/taint/gates checked. Owned full-count
synthetic BPE and tiny embedding fixtures used; no actual BPEbody/role payload,
model or recognition scores used in qualification. E865/E893/E894 contracts
reused unchanged are not new experiments or new independent data.

Actual BASE3.13/BUNDLED3.12 -I-S-B/freshprefix/projectCACHE-TEMP/zero audit denials/
unownedprocesses/targetimports. Original model process provenance rechecked;
new actors only pure retained-data evaluation and exact current software
identity/metadata checks. Frozen main tolerances2e-6 F32/F64,1e-6 cross-original
rawembedding and2e-6cosine; additional alternateF64 agreement1e-12 and same primary
decisions. No numeric tolerance rescues a failed original primary decision.
Freeze2362bindings/32selected runtime
fingerprints; final2382bindings. Driver74.730694s/
guard80.419813s. One14773ASCII summary COMPLETE/exclusiveintent/
strictpairedreturn; all owned children ended.195closed scopes/15originalP0partials.

Raw/checksums/separate witnesses/uncertainty/frozen protocols/results/negatives/
missing originals/closed budgets/exposure-split logs/47TRAIN-28validation-26FINAL/
E847flags/LFS/commit mapping preserved. No nativebody/images/features/statistics/
calibration/training/holdout/role reassignment. No push/publish/contact/cloud/
reset. GoalACTIVEtargetaround1%remaining. Protocolexperiments/E895_RETAINED_CONTROL_SCHEMA_COMPLETION_PROTOCOL.md; original
final results/E895/v1/independent_audit.json; exposuredata/metadata/E895_exposure_log.json.

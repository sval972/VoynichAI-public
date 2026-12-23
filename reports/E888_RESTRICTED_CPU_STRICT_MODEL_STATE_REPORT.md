_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E888 — Restricted CPU loading and exact state fit

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE;RESTRICTED_CPU_LOAD_AND_STRICT_ARCHITECTURE_STATE_AGREE.

## Plain-language explanation

**Question.** Does the verified model file fit the fixed software architecture
without changing its parameter names, dimensions, data types or values?

the exact file with weights_only=True,map_location=cpu,mmap=False. Producer
checked source tensors against the newly constructed model. Reference used a
separately written analytic key/shape map and compared it to both the fresh
constructor and loaded file. Each required float32/CPU/contiguous/finite data,
strict=True,assign=False and empty incompatible-key lists, then hashed every
tensor through different byte-view/chunk code paths. Source tensors, resulting
model state and unchanged source-file identities were checked again. No model
forward pass, image input, text prompt, key remap, resize, dtype conversion,
unsafe global allowlist or loading fallback was permitted.

**Finding.** Both independently written checks agreed: the restricted-loaded direct tensor state matches the fresh fixed architecture exactly, including every retained tensor byte before and after strict loading. Prediction:True. The preregistered302tensors/
149620737elements were hypotheses, tested against the file rather than assumed.
```json
[
  {
    "role": "producer",
    "diagnostic": null,
    "root_type": "collections.OrderedDict",
    "model_type": "open_clip.model.CLIP",
    "state": {
      "key_count": 302,
      "total_numel": 149620737,
      "tensor_payload_bytes": 598482948,
      "schema_SHA256": "4ec98bf04aac8afb2b05538921a2cadaea02a5626287d2155952093877c7c14f",
      "source_tensor_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200",
      "loaded_model_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200",
      "source_after_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200"
    },
    "model_eval": true,
    "adapter_calls": 1,
    "adapter_restored": true,
    "audit_denials": 0,
    "selected_module_rows": 2248,
    "load_stage_entered": true
  },
  {
    "role": "reference",
    "diagnostic": null,
    "root_type": "collections.OrderedDict",
    "model_type": "open_clip.model.CLIP",
    "state": {
      "key_count": 302,
      "total_numel": 149620737,
      "tensor_payload_bytes": 598482948,
      "schema_SHA256": "4ec98bf04aac8afb2b05538921a2cadaea02a5626287d2155952093877c7c14f",
      "source_tensor_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200",
      "loaded_model_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200",
      "source_after_table_SHA256": "b19fbe69fa478923d863825c835d72e035e3b79caade759b36a5e7490dc25200"
    },
    "model_eval": true,
    "adapter_calls": 1,
    "adapter_restored": true,
    "audit_denials": 0,
    "selected_module_rows": 2248,
    "load_stage_entered": true
  }
]
```
Final gates:{"both_adapter_receipts_valid": true, "both_software_checks_valid": true, "both_state_receipts_valid": true, "fresh_weight_source_identity": true, "independent_complete_state_and_model_agreement": true, "no_forward_or_adaptation": true}. The retained
file still matches598599013B/SHA256
e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4.

same source. They provide independent checking logic and processes, not
independent deserializer/model implementations or external scientific witnesses.
The restricted loader is not an OS security attestation. Mapping entries were
checked; source-object attributes, if any, were passed unchanged and remain
uninterpreted by these checks, with complete original file bytes preserved.
Tensor-table equality does not validate every serialized metadata field,
activation choice, neural-model numerical behavior, recognition, botanical
identity, image-word link, manuscript language/key/sound/meaning/translation.
No forward computation or native/holdout data was used. E859unreviewed transformer
implementation/transitives/E858terms discrepancy/pretraining-overlap uncertainty
and all old failures remain explicit.

**Next step.** Complete a separately registered fixed text-only font/layout and primary-transform qualification on owned synthetic material, then freeze the executable E856 known-source control before any actual control image/prompt inference. No prompt/class/crop/model tuning or native admission follows from this state fit.

## Correctness and preservation

Fresh qualification counts:{"release": 11, "schema": 15, "software": 9, "stages": 22, "tiny_runtime": 19}.
Tiny lane imported the real fixed Torch/NumPy runtime only for owned small
checkpoints/Linear models, exercised1
adapterAPIcall(s), verified restoration/zeroauditdenials and rejected a synthetic
unapproved global with its marker ABSENT. It did not load realE887weights or
construct the fullViT. Pure staged simulation used no target imports/realAPI;
5failure stages. Initial synthetic helper output collision was preserved,
then role-separated outputs qualified in an additivev2 edition. Earlier reader
edition preserved; the pre-freeze static whitelist refinement was requalified
with path/query/error/key/frame/cache/histogram taint and cap cases, before any
actual data view. Unchanged E883CPU/adapter and E865reader5-process3-gate10 reused,
not fresh. Sourcefree success is not an actual file result; the two actual

Freeze1140bindings/32selected runtime
fingerprints/four registrationGit-byte checks/localrelease/completedpermit
preceded actual weightload/ViTconstruction. Originalfinal1161
bindings, no target import or deserialization in that final. Driver
109.211729s/guard113.694872s. One5375ASCII aggregate
viewCOMPLETE/exclusiveintent/strictpairedreturn; no parameter keys/values,
software/source paths, code/frames, URLpath-query or header dump. All owned
children ended. Protocol experiments/E888_RESTRICTED_CPU_STRICT_MODEL_STATE_PROTOCOL.md;
final results/E888/v1/independent_audit.json; exposuredata/metadata/E888_exposure_log.json.

188closed scopes/15originalP0partials unchanged. E887postfinalpathviewdeviation/
E884emptyrun/missingoriginals/E872originalPARTIALfinal-exists distinction/
allraw/checksums/witnesses/uncertainty/closednegatives/splits-exposures/holdouts/
E847flags/LFS/Gitmap preserved. No new model weights/sourceversions, publication/
push/contact/cloud/reset. GoalACTIVEtargetaround1%remaining.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E891 — Retained preprocessing failure metadata

19Oct2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; RETAINED_FAILURE_METADATA_DIAGNOSIS_AGREES.

## Plain-language explanation

**Question.** Which broad stage and error types did E890 retain when neither

**Approach.** Two separate stdlib implementations normalized a fixed selection
of fields from the same two already retained receipts. No runtime/font/transform
was rerun and no source code, error message, frame or image was viewed.

**Finding.** Diagnosis agreement:True; prospective exact-stage/type
prediction:True. Derived bounded projection:
```json
{
    {
      "mode": "producer",
      "probe_absent": true,
      "diagnostic": {
        "type": "TypeError",
        "stage": "SYNTHETIC_PROBES_AND_HEADING_METRICS",
        "code": "FIXED_FONT_OR_PREPROCESS_REFUSED",
        "raw_message_omitted": true
      },
      "font_before": {
        "bytes": 1036584,
        "SHA256": "c9b76220a5be42ead4733611e417cd65c5fd8aeaa33eb56576ac378a37d130a1"
      },
      "font_after": null,
      "audit_denials": 0,
      "intermediate_synthetic_extent": "UNKNOWN_NOT_RETURNED"
    },
    {
      "mode": "reference",
      "probe_absent": true,
      "diagnostic": {
        "type": "AssertionError",
        "stage": "SYNTHETIC_PROBES_AND_HEADING_METRICS",
        "code": "FIXED_FONT_OR_PREPROCESS_REFUSED",
        "raw_message_omitted": true
      },
      "font_before": {
        "bytes": 1036584,
        "SHA256": "c9b76220a5be42ead4733611e417cd65c5fd8aeaa33eb56576ac378a37d130a1"
      },
      "font_after": null,
      "audit_denials": 0,
      "intermediate_synthetic_extent": "UNKNOWN_NOT_RETURNED"
    }
  ],
  "prediction_exact_stage_types": true,
  "exact_failing_line_or_root_cause": "UNESTABLISHED"
}
```
This is a new metadata result. E890's original NOT_READY result, summary and
unknown intermediate extent remain preserved. A missing font-after measurement
does not prove that the source changed. A missing completed probe does not prove
a numerical mismatch or actual control use.

**Limitations.** The retained stage covers several operations; error type and
broad stage do not establish the exact failing line or root cause. Raw error
messages were omitted at capture and are not reconstructed. No unreturned
partial probe or raster extent was inferred from disk. The two implementations
share retained evidence, OS, JSON and hashing; this is not independent external
evidence. The bounded source-history index was UNKNOWN and does not prove first
use. Font coverage/terms/semantics and recognition remain unestablished.

**Next step.** Separately register owned Enum/property tests and a prospective minimal API-representation correction before new font/transform execution. Keep font48px/layout/primary design and all scientific thresholds fixed; preserve E890 rather than rerunning or relabeling it. No model scores or actual controls exist from this diagnosis.
This diagnosis supplies no manuscript language, key, plant identity or translation.

## Correctness and preservation

15 fresh sourcefree fixture cases/five staged
failure controls passed. These distinguish valid metadata diagnosis from a
failed stage/type prediction, reject unknown/tainted/illtyped fields, preserve
exclusive results and check ownership/chronology, omitted raw paths/queries and
summary cap. Nonliteral IMPORT stages are conservatively refused. Unchanged
used fresh prefixes/projectCACHE-TEMP; zero audit denials/target imports/queries.
Freeze398bindings/32runtime identities;
final420bindings. Driver2.072814s/guard
5.065492s. One2421ASCII summary COMPLETE/strict paired
return; all owned children ended.191closed scopes/15originalP0partials.

Raw/checksums/separate witnesses/uncertainty/frozen negative results/missing
originals/closed budgets/split-exposure logs/holdouts/E847flags/LFS/Git mapping
preserved. No network/API/target imports/font parse/transform/image decode/
control/prompt/weights/model/native/holdouts/push/publication/contact/cloud/reset.
GoalACTIVEtargetaround1%. Protocolexperiments/E891_RETAINED_PREPROCESS_FAILURE_METADATA_PROTOCOL.md; original final
results/E891/v1/independent_audit.json; exposuredata/metadata/E891_exposure_log.json.

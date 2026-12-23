# E1046 — Saved feature information ceilings

## Plain-language explanation

**Question.** Did identical saved inputs occur with different provided answers,
and does that remain true when writer labels are also available?

**Approach.** Read only sealed saved TRAIN features and predictions. Complete all
source/schema/hash/EOF checks before grouping. Partition supported records by plane
alone, then separately by plane plus writer label. Dictionary counts and sorted
runs must agree on every member, answer count and tied maximum. Parent verifies
complete membership, exact keys, original order, all counts/maxima and saved
prediction consistency. The maximum label count per group is an oracle fit ceiling
using all answers, not a new classifier. Unsupported queries keep forced abstention
and remain in the full denominator; their policy loss is recorded separately.

**Findings.** Exact outcomes follow. Each forecast asks whether a supported group
has multiple supplied labels: first plane-only, then plane-plus-writer. The latter
ceiling alone can bound E1045, whose template exclusions use writer labels. Saved
predictions must be constant within those keys and their original correct count
must remain unchanged and no larger than that ceiling. A usable absent conflict
is False; incomplete/censored/disagreeing evidence remains None, not absence.

**Limitations.** The oracle uses all supplied answers and may memorize them.
Its ceiling and half-correct feasibility are not achieved predictive accuracy,
learnability, a validation score or a repaired E1045 classifier. A supported
conflict prevents perfect recovery only for that precise finite input-key family.
Writer numbers, labels and model planes are not authenticated physical glyphs,
pen events or semantic truth. Forced abstention is policy loss, distinct from
information conflicts. Shared provider/cache/runtime/observer and container
primitives are not independent empirical or semantic witnesses. No new feature,
geometry, model, coordinate, source payload, providerTEST or native body was read
or computed. No language/key/meaning/translation/decipherment or universal
undecipherability follows. E1045's failed forecast remains unchanged.

**Next step.** Preserve the exact diagnostic and retire the fixed classifier.
Do not turn oracle answers into a new reported prediction or tune the grid, keys,
distance, label map or thresholds. Further manuscript/physical claims require
new independently grounded observations and a registered frozen role; all closed
test/native bodies, source/view routes and unsupported/no-body artifacts remain.

## Complete authored aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXACT_SAVED_FEATURE_ORACLE_CEILINGS_ONLY",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "source": {
      "records": 7760,
      "supported": 7730,
      "unsupported": 30,
      "original_recorded_correct": 3434,
      "logical_memberships": 15520
    },
    "partitions": {
      "PLANE": {
        "supported": 7730,
        "groups": 7693,
        "ambiguous_groups": 10,
        "affected_records": 22,
        "oracle_correct_ceiling": 7720,
        "unavoidable_supported_errors": 10,
        "forced_unsupported_errors": 30,
        "all_query_ceiling_misses": 40,
        "ceiling_half_correct_feasible": true,
        "original_observed_correct": 3434
      },
      "PLANE_WRITER": {
        "supported": 7730,
        "groups": 7725,
        "ambiguous_groups": 3,
        "affected_records": 6,
        "oracle_correct_ceiling": 7727,
        "unavoidable_supported_errors": 3,
        "forced_unsupported_errors": 30,
        "all_query_ceiling_misses": 33,
        "ceiling_half_correct_feasible": true,
        "original_observed_correct": 3434
      }
    },
    "primary": true,
    "secondary": true,
    "oracle_fit_not_predictive_accuracy": true,
    "physical_or_native_reference_admission": false
  },
  "complete_partition_ledgers_identical": true,
  "inputs_identity_after": true,
  "oracle_fit_not_predictive_accuracy": true,
  "physical_or_native_reference_admission": false
}
```

All original source/result bytes, checksums/uncertainty/separate witnesses/frozen protocols/results/splits/exposures/27originalpartials/LFS/map and closed scopes preserved. All owned children ended/no pending reading; artifacts local. No push/publish/contact/cloud/provision/reset.

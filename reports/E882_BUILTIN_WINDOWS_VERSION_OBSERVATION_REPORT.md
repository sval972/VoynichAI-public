_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E882 — Bounded built-in version data compared

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; BOUNDED_BUILTIN_VERSION_OBSERVATIONS_AGREE.

## Plain-language explanation

**Question.** Do the two fixed Python interpreters provide compatible bounded
version data from the built-in API named in E881's reviewed fallback?

using separately written extraction code and a different field order. The
validated exact types/bounds and required zero audit denials. No WMI, shell,
checker compared saved records without making another version call.

**Finding.** Both interpreters returned agreeing bounded observations; platform_version is [10, 0, 19041]. Prediction:True. Gates{"both_valid": true, "exact_one_query_each": true, "normalized_observations_agree": true, "source_cache_empty": true, "zero_denied_audit": true}.
Full agreed projection: {"observation": {"sequence": {"status": "COMPLETE", "items": [{"status": "COMPLETE", "type": "builtins.int", "value": 10}, {"status": "COMPLETE", "type": "builtins.int", "value": 0}, {"status": "COMPLETE", "type": "builtins.int", "value": 19045}, {"status": "COMPLETE", "type": "builtins.int", "value": 2}, {"status": "COMPLETE", "type": "builtins.str", "value": ""}]}, "named": {"major": {"status": "COMPLETE", "type": "builtins.int", "value": 10}, "minor": {"status": "COMPLETE", "type": "builtins.int", "value": 0}, "build": {"status": "COMPLETE", "type": "builtins.int", "value": 19045}, "platform": {"status": "COMPLETE", "type": "builtins.int", "value": 2}, "service_pack": {"status": "COMPLETE", "type": "builtins.str", "value": ""}, "platform_version": {"status": "COMPLETE", "type": "builtins.tuple", "value": [10, 0, 19041]}, "product_type": {"status": "COMPLETE", "type": "builtins.int", "value": 1}, "service_pack_major": {"status": "COMPLETE", "type": "builtins.int", "value": 0}}, "checks": {"sequence_five_typed": true, "required_named_present": true, "all_present_fields_supported": true, "named_sequence_consistency": true}, "platform_version_and_compatibility_triplet_kept_separate": true}, "observation_SHA256": "b7b1a4e0f633ea2cfc9d888a882b9f46b28a52e780e9c2a5c592f56405a4c971", "result_object_types": ["sys.getwindowsversion", "sys.getwindowsversion"], "query_calls_each": 1}.
Query counts[1, 1].

**Limitations.** Two interpreters share the Python/kernel/API/hardware lineage;
this is reproducible current API data, not independent OS backends, a canonical
Windows release/marketing name, WMI equivalence or complete machine identity.
It does not recover old E877/E880 values or prove runtime/model readiness.
Missing/unsupported fields remain explicitly unknown. The unreviewed helpers,
release tables and module context from E881 stay unreviewed; no extra source or
fingerprints are not a complete native/OS security attestation. No manuscript
language, key, meaning or decipherment is established.

**Next step.** Register E883 as a NEW narrowly scoped compatibility experiment: only the reviewed zero-argument _syscmd_ver call from frozen _win32_ver line414 may return a freshly rechecked built-in platform_version string, bound to E882. No source-file edits or process permission. Qualify caller/argument/source/API/restore refusals and unchanged limited CPU probes; keep old E877/E880 failures and unknown historical values unchanged. No weights/model/control/native admission before that evaluation.

## Exact controls and preservation

Protocol experiments/E882_BUILTIN_WINDOWS_VERSION_OBSERVATION_PROTOCOL.md;
original final results/E882/v1/independent_audit.json; exposure
data/metadata/E882_exposure_log.json. Fresh35
synthetic cases/5staged failure paths; ZEROactualversionqueries in qualification.
Fake tests cover separate version families, named/sequence inconsistency,
unknown/unsupported/missing/bool/bounds/length/scalar failures, exact one-call
and exception handling, no repr/unknown attributes, bounded iteration, corrupt
pairs/receipts and summarycap. E865reader5/process3/gate10 reused NOTfresh.
Freeze124bindings/32selectedruntimefingerprints; final
144bindings/driver0.951435s; one3257
ASCIIsummaryCOMPLETE/exclusiveintent/strictpairedreturn/allownedchildrenended.
182closed/14originalP0partials unchanged. E881limitedsourceview/E880DENIED-
NOT_READY/oldE877UNKNOWN/E874base-E879supplement/missingoriginals/E867capstop/
E847reservedflags/holdouts/rawchecksums/witnesses/uncertainty/splitlogs/LFS/Gitmap/
allclosed scopes preserved. No targetpackages/weights/model/sourceimages/native
manuscript bodies/features/statistics/training/holdouts, process permission,
push/publication/contact/cloud/reset.

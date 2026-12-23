_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E882 — Compare bounded built-in Windows-version observations

19 October2026 America/Chicago. Register before implementation/qualification or
actual OS-version query. E881selected source explicitly contains the fallback
winver.platform_version or winver[:3]. No further platform.py/helper/frame view
or imported source-function execution is needed or permitted in this scope.

Plain-language question: do the two pinned Python interpreters return compatible
typed data from the built-in sys.getwindowsversion, especially platform_version?
This is measurement of a candidate data source before designing any adapter;
not proving a Windows marketing release, canonical OS truth, WMI equivalence,
old E877/E880 values, or model/runtime readiness.

One producer query in BASE3.13 and one separately implemented reference query
only five sequence entries plus named major/minor/build/platform/service_pack,
platform_version/product_type/service_pack_major. Two implementations use
different sequence/index/named-field extraction orders and strict normalization;
no producer extractor import. Result-object type separate, not equal-value proof.
Never repr/pickle/dir the object or inspect unrelated properties/locals/env.
Fingerprint actual interpreters/present PythonDLL/selected runtime files, never
assume builtin sys has __file__. Shared Python/kernel/API/hardware limit
independence; not independent OS backends or external signed verification.

Integer values exact int (not bool),0..4294967295; servicepack exact scalarstr
<=256chars. Tuple/list containers bounded<=16entries; required sequence len5.
Required platform_version exact tuple of3boundedints/major>0/build>0. Required
named first3 must equal sequencefirst3. Named platform/service_pack must match
sequence3/4 if present; optional missing named fields remain UNKNOWN_ABSENT,
never defaults/invented values. Present unsupported values retain type and
UNKNOWN_UNSUPPORTED status, no arbitrary str/repr/coercion. Required unknown/
missing/shape/bounds/query failure =>NOT_READY. Preserve sequence triplet and
platform_version separately; DO NOT require equality between these two families
(compatibility differences are possible). Predict all required gates and the
two complete normalized observations agree across interpreters. A difference
or unavailable API stays negative; no fallback to another API/field/query.

Redirect16cache/TEMPvariables project-local before policy, CPUonly. Existing
audit denies process/network/outsidewrites/unadmittedprojectreads; no NUL
exception needed, zero denied attempts required. No WMI/_syscmd_ver/win32_ver/
shell/nativeDLL-adapter/registry helper/target package imports. The only new
file edits, runtime monkeypatch or adapter in E882. A later adapter, if justified,
needs a NEW frozen caller/argument/source/API identity contract and controls.

Qualify synthetic data only before actual: hand-known tuples/field consistency,
missing/unsupported/bool/bounds/non-scalar/length caps, same/different version
families, exact single query count, exception preservation, no repr/unknown
attribute access, corrupted pairs/receipts/sourcecaps and staged failed/missing/
timeout/deadline paths. Actual API calls ZERO in qualification. Reuse E865
reader5/process3/releasegate10 explicitly NOTfresh. Register/localcommit first;
qualified code/input/runtime freeze/registrationGitbytes, completedclean guard/
Stop eachnonzero before dependents; originals once only.

Worker30s/reference30s/total90s/final60s; expected<10sCPU/<1MiBnewdata, hard32MiB
complete; caught bounded API refusal may be P0PASS/P1NOT_READY. Required stage
gap P0PARTIAL. P1BOUNDED_BUILTIN_VERSION_OBSERVATIONS_AGREE onlyif complete valid
required fields/zero denied attempts/independent normalized data agree.
P2CURRENT_API_DATA_ONLY_NOT_CANONICAL_VERSION_OR_RUNTIME_READY;
P3NO_PROCESS_TARGET_PACKAGES_MODEL_IMAGES_MANUSCRIPT.

One derivedASCII summary<=8000scalars, exact declared typed values/statuses and
verdicts only; exclusive intent/strict paired return/cap-incomplete stop/no
shorter view/retry. Plain-language report/exposure/state/scopedseal/localcommit,
OPclosureguard/tempGitpathspecs in tmp. All artifacts/cache/tmp/rawinsideR.
181closed/14originalP0partials beforethisscope. Preserve E881closedselectedview/
unreviewedhelpercontext, E880DENIED/runtimeNOT_READY/oldE877UNKNOWN, E874base/
E879supplement, missingoriginals/E867capstop/E847reservedflags/holdouts/rawhashes/
witnesses/uncertainty/splitlogs/LFS/Gitmap/closedscopes. No weights/model/source
images/native manuscript body/features/statistics/training, no decipherment,
push/publication/contact/cloud/reset. GoalACTIVEtargetaround1%remaining.

from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E982_io as io
io.permit();io.guard('OP_E982_opaque_retention_audit_v1');a=io.read(io.BASE+'/independent_audit.json');p=a['projection'];audit=io.read('data/metadata/E982_opaque_retention_audit.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and p['member_count']==38 and p['measured_total_bytes']==62549 and audit['status']=='PASS'and audit['native_stderr_total_bytes']==0
for path,h in audit['bindings'].items():assert io.sha(path)==h,path
latest='''## Latest E982: retained archive byte integrity

E982 completed the distinct opaque-byte check: all38 local headers, sizes and
CRCs pass; Python ZipFile/zlib1.3.1 and native libarchive3.8.9/zlib1.2.5.f-ipp
produce identical62549bytes. Member manifest SHA256
4ca81a2873e80a7d4bf8a16b51ac5eb7715d1ca5261cb6f3cf3bd825a434dbca.
Separate outputs retained; supplemental audit verifies all38 pairs and38 ended
native children. The small original common summary was received completely,
with exact exec return retained; no E981 view was replayed. No participant text
decoding/tokenization/linguistic statistics/model/control admission. E981's
38/45coverageFalse and original truncated-reading partial remain unchanged.
Report: reports/E982_RETAINED_ZIP_BYTE_INTEGRITY_REPORT.md.
'''
nexttext='''## Immediate next registered-question recommendation

No next experiment is registered. E977 provides a concrete pinned stats.py
object (25877bytes, Gitblob7b9bcca2b4c0e27a395a57cc861897bffc3d5943).
A bounded static documentary check could ask whether the published processing
code explicitly explains archive selection or metadata/file linkage. Register
before retrieval, freeze a small presentation, never execute source code or
follow its native/meaningful data paths. Preserve any literal/public-example
quarantine. An absent explanation must not become a38document statistical
fallback or a lower45coverage gate. Role/producer/meaning remain unverified.
No source/version/copy retry or old omitted-window peek is authorized.
'''
text='''# E982 — The provided archive files pass a distinct byte-integrity check

21October2026 America/Chicago /22OctoberUTC. P0PASS_SCOPED_PROVENANCE;
P1OPAQUE_ARCHIVE_BYTE_INTEGRITY_ONLY; registered predictionTrue.

## Plain-language explanation

**Question.** Are the38 files actually provided in the retained archive intact,
even though seven of the45 metadata records have no matching file?

**Approach.** Freeze a separate integrity question. Check local ZIP headers and
fixed size limits, then use Python and an installed native archive reader to
decompress each file as opaque bytes. Compare every output byte and verify
sizes, checksums and process completion. Do not read the participant texts.

**Findings.** All38 provided files pass the frozen header/size/CRC checks. Both
readers produce identical bytes, totaling62549. The result removes the specific
concern that these retained files fail the registered byte-integrity checks.
There were no new network requests. The original small integrity summary was
received in full; its exact tool return is saved.

**Limitations.** Seven metadata records are still missing from the pinned
archive. The complete45-record coverage gate remainsFalse. Intact bytes do not
establish a writer's identity, original handwriting, transcription accuracy,
language, meaninglessness or a representative comparison sample. No text was
decoded, tokenized, interpreted, statistically analyzed or admitted to a model.
This experiment supplies no manuscript reading, language, cipher family or key.

**Next step.** A separate bounded static check of the concrete pinned processing
script could test whether its published loading/selection rules explain the
metadata-to-archive discrepancy. Do not execute that code or retrieve its input
corpora. If an explanation is absent, preserve that limit rather than admitting
a smaller statistical control or lowering the failed complete-cohort gate.

## Source, result and exact roles

Reuse only results/E981/v1/retained_source/archive.zip,36050bytes, SHA256
a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe;
foreign Gitblob e39a55b84387e398bf43019ebb47ce82eb89c5ba. No redownload,
alternative version, alias repair or omitted E981 metadata/comment reading.
E981's independent source-directory final remains byte-identical at SHA256
8c6ed215447530955b1b39be4520fdac7d587050b08b1fefea1fe66af305aa3b;
its original reading/return.json and normal closure stay absent. E981 is still
the24th original P0partial. E901/E933 remain separate complete nonpasses.

All38 measured outputs have matching sizes, SHA256 and CRC32; total62549bytes.
The compact member-checksum manifest SHA256 is
4ca81a2873e80a7d4bf8a16b51ac5eb7715d1ca5261cb6f3cf3bd825a434dbca.
Original E982 independent_audit.json SHA256
d9a2f1f3d622c42777078d2bc570e90f8fc71b63cb0821c5172ac50c3744762a.
Full per-index checksums live in the machine result; no member table or text is
reprinted here. A/B raw outputs remain separate under run/producer_bodies and
run/reference_bodies. The latter also preserves exact native stdout/stderr and
terminal records. Source labels are not independently verified producer IDs.

A uses ZipFile plus slice/int.from_bytes local-field checks and Python zlib1.3.1.
B uses an independent binary directory/local-header walker, native bsdtar3.8.9 /
libarchive3.8.9 /zlib1.2.5.f-ipp, and a bitwise CRC implementation with the known
123456789 => CBF43926 vector. Both validate contiguous local records, exact
header/name agreement, bounded sizes, unique eligible names and all measured
CRCs. The native reader emits to captured stdout, never source-derived paths.
The flat safe-name contract rejects archive pattern metacharacters before any
native command, documented before source execution in code-preparation metadata.

Separate algorithms/codecs share source bytes, OS, hashing/JSON primitives and
one observer. They are not independent documentary witnesses, outside scholarly
verification or proof of authorship/semantic truth. CRC is a consistency check,
not cryptographic authentication. This protocol does not separately establish
exhaustion of every possible unused compressed-stream bit, full decoder security
or accuracy of original transcription. Selected runtime/binary fingerprints are
not a complete environment or loaded-image trace.

## Verification and preservation

52owned source/contract cases passed, including stored/deflate/empty-body/UTF8
flag cases, CRC damage, conflicting local fields, duplicate/unsafe/pattern names,
overlap/gap/prefix/trailing, unsupported features and bound/type/refusal cases.
Three real bounded-native stdout/stderr/deadline controls, four fresh complete
flows, six both-position actor failure/missing/deadline controls, strict JSON,
duplicate-final, standalone and immutable-outer checks passed before actual work.
The real4096ASCII owned display passed byte-for-byte; the actual global integrity
summary was <=4096ASCII and its complete original exec return was saved exactly.
No old E981 rendering, shortened replacement or missing-output backfill occurred.

The original registrationv1 used the wrong level of the prior result's JSON and
failed before registration/spec writes or decompression. Its script/log/guard
remain. Registrationv2 corrected that preparatory lookup and was locally
committed before implementation. No extra original source partial is invented.

Both actual actors/controller ended0. A supplemental retention audit verifies
all38 saved output pairs byte-for-byte and all38 native child receipts, including
parent PID, bounded capture status and exact stdout/stderr hashes; stderr totals
zero bytes. The original final binds top-level run files, not nested raw body
directories. The additive audit and closure/seal bind those nested outputs; the
original final remains unchanged. This is a disclosed preservation scope, not a
new source run or independent meaning check.

All24 original partials/conditional absences, raw sources/checksums, separate
witnesses, frozen negatives, native47TRAIN28VAL26FINAL, E128/E847 exposures,
exclusions, split/exposure logs, closed holdouts/scopes, LFS filters and490row
old-to-new local commit map are preserved. No native text/image/feature/statistic,
holdout, external source execution, GPU, cloud or identifying scan was used.
Everything remains projectlocal. No push/publication/contact/provision/reset.
Latest observed93%remaining; goal ACTIVE toward about1% with completion reserve.
'''
io.local('data/metadata/E982_report_draft.md').open('xb').write(text.encode())
io.write('data/metadata/E982_closure_plan.json',dict(utc=io.now(),P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],expected_projection=p,latest_state_text=latest,next_state_text=nexttext,opaque_retention_audit_SHA256=io.sha('data/metadata/E982_opaque_retention_audit.json'),supplement_completed_guard_SHA256=io.sha('logs/storage_resume_2026_10_03/OP_E982_opaque_retention_audit_v1_guard.json'),supplement_completed_log_SHA256=io.sha('logs/storage_resume_2026_10_03/OP_E982_opaque_retention_audit_v1.log')))
print('E982 plain-language report and evidence-limited closure plan prepared.')

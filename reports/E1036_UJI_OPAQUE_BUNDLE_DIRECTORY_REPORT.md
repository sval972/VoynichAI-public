_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1036 — Opaque UCI bundle and complete directory metadata

## Plain-language explanation

**Question.** Does the exact source-supplied ZIP have a complete supported
directory with the two already documented filenames, without opening any member?

**Approach.** Prospectively permit absent MIME only for opaque retention, require
byte0 local ZIP signature and complete directory format in both readers. This
first UJI intake is not a retry of E1032, whose body remains absent.
Freeze one bounded ordinary GET, retain complete or partial opaque
bytes/checksums and enforce header/body/EOF/process limits. For complete bytes,
compare ZipFile.infolist with a separate binary central-directory reader. Keep
every original metadata row and compare full ledgers. Predict exactly two
non-directory filenames, safe nonempty supported-file metadata and no duplicate
full names. Directory-name conventions and supplementary attribute flags remain
separate fields; contradictory file directory attributes fail file eligibility.
No member is opened, extracted, CRC-tested, decompressed or interpreted.

**Findings.** Exact capture status/hash/byte count, full directory counts and
expected-name conditions follow. True supports only this opaque intake and
filename/structure prediction. False means the supported complete directory fails
that rule. None means the complete required test was unavailable/unsupported;
it does not establish dataset absence. All member bodies remain DEFAULT_CLOSED.

**Limitations.** A captured SHA256 identifies these received bytes, not a
prepublished or authenticated release. Central-directory sizes/CRCs/local offsets
are reported metadata; actual member data, local-header integrity and payload
CRCs have not been verified. Owned corrupt-payload controls demonstrate that
directory parsing can pass despite payload corruption. Original names/extras/
comments and uncertain flags are retained without Unicode substitution. The two
readers share the same source, provider, runtime/OS/observer and some primitives;
this is computational agreement, not independent source/writer/physical evidence.
Parsed-client headers/counters are not wire octets or all backend requests;
actual OS security token untraced. Source documentation describes one writer
and processed signals, but no member array/documentation/label/image/code was
examined to authenticate these claims, units, calibration, transformations,
rights, annotation quality/uncertainty or historical/native comparability. All
material DEVELOPMENT/quarantined/potentially pretrained, native membership
NOT_VERIFIED; no corpus/TRAIN/validation/test or physical-reference admission.
No provider evaluation/nativeTRAIN/VAL/FINAL access. E1028negative and
E1017None/eight absences unchanged. No language/key/cipher/meaning/translation/
decipherment established.

**Next step.** Preserve this captured version, separate witnesses and every
conditional absence/partial. No retry/alternate URL/client/host/copy/cap or
filename/subset repair. Even a positive requires a separately registered
history/role/byte-integrity/reading-budget scope before any member body use.
The numeric data and documentation are both closed; no automatic followup.

## Complete authored aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "EXPECTED_OPAQUE_BUNDLE_DIRECTORY_ONLY",
  "prediction_pass": true,
  "projection": {
    "source_status": "COMPLETE_BODY",
    "reported_status": 200,
    "header_gate": {
      "eligible": true,
      "reason": "BODY_READ_PERMITTED",
      "declared_length": null,
      "conditions": {
        "status_200": true,
        "exact_reported_URL": true,
        "BINARY_MIME_OR_ABSENT": true,
        "identity_encoding": true,
        "declared_length_within_cap": true,
        "transfer_framing": true
      }
    },
    "body_complete": true,
    "entity_retained_bytes": 2304811,
    "entity_SHA256": "0881b522911b99d9922820289441b50fd3d307f71cd7f9cc70e86872424a5f90",
    "directory_member_count": 2,
    "reported_total_uncompressed_bytes": 7137767,
    "directory_records": 0,
    "file_records": 2,
    "expected_name_conditions": {
      "exactly_two_files": true,
      "expected_basenames_once": true,
      "file_metadata_eligible": true,
      "no_duplicate_full_names": true
    },
    "primary": true,
    "member_payload_decompressions": 0,
    "member_payload_permission": "DEFAULT_CLOSED",
    "CRC_and_actual_payload_integrity_NOT_VERIFIED": true,
    "no_physical_or_native_admission": true
  },
  "complete_ledgers_identical": true
}
```

## Preservation


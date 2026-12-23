_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1032 — Opaque UCI bundle and complete directory metadata

## Plain-language explanation

**Question.** Does the exact source-supplied ZIP have a complete supported
directory with the two already documented filenames, without opening any member?

**Approach.** Freeze one bounded ordinary GET, retain complete or partial opaque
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
  "P1": "NOT_READY_COMPLETE_OPAQUE_DIRECTORY",
  "prediction_pass": null,
  "projection": {
    "source_status": "HEADER_REFUSAL",
    "reported_status": 200,
    "header_gate": {
      "eligible": null,
      "reason": "MISSING_CONTENT_TYPE",
      "declared_length": null,
      "conditions": null
    },
    "body_complete": false,
    "entity_retained_bytes": 0,
    "entity_SHA256": null,
    "directory_member_count": null,
    "reported_total_uncompressed_bytes": null,
    "directory_records": null,
    "file_records": null,
    "expected_name_conditions": null,
    "primary": null,
    "member_payload_decompressions": 0,
    "member_payload_permission": "DEFAULT_CLOSED",
    "CRC_and_actual_payload_integrity_NOT_VERIFIED": true,
    "no_physical_or_native_admission": true
  },
  "complete_ledgers_identical": true
}
```

## Preservation


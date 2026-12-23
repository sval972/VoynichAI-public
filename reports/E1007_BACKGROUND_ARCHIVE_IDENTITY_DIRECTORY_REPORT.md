# E1007 — Background archive byte identity and directory metadata

## Plain-language explanation

**Question.** Do the two pinned background candidates have the reported file
identities and complete consistent ZIP directory listings?

**Approach.** Two fixed no-follow requests retain opaque bytes. Separate Git
blob identity calculations and ZIP readers compare every directory row through
complete lossless ledgers, with raw filenames preserved. No member is opened.

**Findings.** The registered byte/directory criterion is True.
The exact source/byte/count metadata is recorded separately in the aggregate.

**Limitations.** Directory sizes and CRC fields are advertisements, not measured
decompressed contents or verified CRCs. Owned corruption tests deliberately pass
the directory check. Shared provider/runtime/observer means two algorithms are
not independent source or human witnesses. Provider names/roles do not verify
writers, pairing, annotation, physical regions, stroke units or native truth.
The root license's terms and unresolved archive-specific rights coverage remain;
no ownership/all-file certification or public redistribution follows.
Complete empty, unavailable and refused are distinct states. A failed or
censored scope is not repaired by changing a filename, URL, cap or interpretation.

**Next step.** If identities and directories pass, a new registered cached
metadata-only role/pairing review must precede any image, label or coordinate
opening. Keep provider evaluation archives closed and preserve raw nonuniform
stroke sampling. Native physical/H012analysis still lacks an admitted control.
This result cannot choose a decipherment model or translate manuscript text.

## Preservation and process history

Raw headers/complete or partial bodies/checksums, separate full source-order
ledgers, original aggregate reading and frozen protocol/code remain unchanged.
All material is DEVELOPMENT/quarantined; native-example membership NOT_VERIFIED.
Zero member decompressions/CRC tests/extractions or code execution. No protected
text/image statistics, feature design, calibration, fitted model or role change.
Preserve 27 original partials/absences, 47/28/26 splits/exposures/exclusions, LFS
and the local commit map; foreign Git IDs remain separate. All artifacts/TEMP
local. No push/publication/contact/cloud/provision/reset. No language, cipher
family, key, sound, meaning or decipherment is established.

The first framework preparation stopped because E981 ZIP readers were bound by
this experiment's registration rather than the predecessor freeze. It preserved
already emitted files; v2 completed absent files using the correct bindings.
An owned unsafe-path fixture was normalized by Windows' ZIP writer; prospective
v2 used literal binary names. Original failures remain; no source-dependent
repair, changed scientific prediction or enlarged source cap.

## Exact aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "BACKGROUND_BYTES_AND_DIRECTORIES_VERIFIED_ONLY",
  "prediction_pass": true,
  "projection": {
    "archive_slots": [
      {
        "slot": 0,
        "source_frame": {
          "slot": 0,
          "source_status": "COMPLETE_ENTITY",
          "response_status": 200,
          "logical_open_calls": 1,
          "complete_entity_bytes": 9464212,
          "complete_entity_SHA256": "ad41ab679c8b5d90b271ef46be6987cc81211774a695c29dcc5367b2b26ee640",
          "partial_entity_bytes": null,
          "partial_entity_SHA256": null,
          "packet_SHA256": "91b72f0b208ec58596bc60958cb913edeb4947e57393ba9c99ad63ff22ed69d4",
          "charset_assumed": null,
          "started_utc": "2026-10-22T09:42:02.434001+00:00",
          "finished_utc": "2026-10-22T09:42:03.140837+00:00"
        },
        "byte_identity": {
          "actual_bytes": 9464212,
          "actual_SHA256": "ad41ab679c8b5d90b271ef46be6987cc81211774a695c29dcc5367b2b26ee640",
          "computed_Git_blob_SHA1": "71fd167eb6fdd312049395fbd247147a4b234231",
          "expected_bytes": 9464212,
          "expected_Git_blob_SHA1": "71fd167eb6fdd312049395fbd247147a4b234231",
          "matches_reported_pin": true
        },
        "directory": {
          "directory_member_count": 20275,
          "central_directory_bytes": 2278542,
          "central_directory_offset": 7185648,
          "EOCD_offset": 9464190,
          "archive_comment_bytes": 0,
          "archive_comment_SHA256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
          "all_derived_members_UTF8_SHA256": "30e1edf0d8f36d3e6064739fbdc31c058d6f1b951d7fc063622887ead47e7fcd",
          "duplicate_member_name_groups_count": 0,
          "advertised_total_uncompressed_bytes": 4810560,
          "reported_member_CRCs_not_verified": true,
          "member_payload_decompressions": 0,
          "no_semantic_or_producer_identity_inferred": true
        }
      },
      {
        "slot": 1,
        "source_frame": {
          "slot": 1,
          "source_status": "COMPLETE_ENTITY",
          "response_status": 200,
          "logical_open_calls": 1,
          "complete_entity_bytes": 25653493,
          "complete_entity_SHA256": "c1e445d158fd74b6adf81f1387ebe051f5a23923bdb0c16f539d6e707ce056d4",
          "partial_entity_bytes": null,
          "partial_entity_SHA256": null,
          "packet_SHA256": "79f94e13e6a181c10e967504a4a046bf808c6903494477445a7c0d3cefc3ed54",
          "charset_assumed": null,
          "started_utc": "2026-10-22T09:42:04.095104+00:00",
          "finished_utc": "2026-10-22T09:42:05.120827+00:00"
        },
        "byte_identity": {
          "actual_bytes": 25653493,
          "actual_SHA256": "c1e445d158fd74b6adf81f1387ebe051f5a23923bdb0c16f539d6e707ce056d4",
          "computed_Git_blob_SHA1": "05dbf52784622173102d94b02c1867bd989bf31d",
          "expected_bytes": 25653493,
          "expected_Git_blob_SHA1": "05dbf52784622173102d94b02c1867bd989bf31d",
          "matches_reported_pin": true
        },
        "directory": {
          "directory_member_count": 20282,
          "central_directory_bytes": 2299449,
          "central_directory_offset": 23354022,
          "EOCD_offset": 25653471,
          "archive_comment_bytes": 0,
          "archive_comment_SHA256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
          "all_derived_members_UTF8_SHA256": "35e81df0d4424eb03226a979e1af75c0cfc7114891673fee057c4c03e2571760",
          "duplicate_member_name_groups_count": 0,
          "advertised_total_uncompressed_bytes": 78766841,
          "reported_member_CRCs_not_verified": true,
          "member_payload_decompressions": 0,
          "no_semantic_or_producer_identity_inferred": true
        }
      }
    ],
    "prediction_pass": true,
    "member_payload_decompressions": 0,
    "no_member_roles_or_native_admission": true
  },
  "complete_selected_metadata_bytes_identical": true,
  "complete_directory_ledgers_identical": true
}
```

[Registered image archive](https://raw.githubusercontent.com/brendenlake/omniglot/057f034baf2ecb8530bc5710e5a23584d2a519cc/python/images_background.zip), [registered stroke archive](https://raw.githubusercontent.com/brendenlake/omniglot/057f034baf2ecb8530bc5710e5a23584d2a519cc/python/strokes_background.zip).

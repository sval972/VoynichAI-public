_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1005 — Pinned tree inventory and directory-object checks

## Plain-language explanation

**Question.** Does one complete file-listing reproduce its reported directory
checksums, and does it name unique candidates for the two background archives?

**Approach.** Keep one exact tree URL fixed. Two separate readers check source
frames and reconstruct each directory's Git object from names, modes and
reported child identifiers. Compare all node/certificate ledgers and root bytes.
Owned tests compare both serializers with Git's object builder in a separate
project-local bare test repository; the main repository's objects/refs are not
used as fixture storage. No listed file payload is requested or executed.

**Findings.** The registered root/directory condition is True. Returned metadata contains 36 nodes and 5 directory certificates, with 0 local digest mismatches. The unique ordinary positive-reported-size background-candidate condition is True.

**Limitations.** A Git tree checksum covers its names, modes and referenced object
IDs, not the file-size metadata supplied alongside it. It does not verify blob
bytes, availability, ZIPformat, images, trajectories, rights, author/date,
signature, data roles, physical ink or native units. A filename may name a
pointer or another format. Internal consistency under the frozen UTF8/Gitmode
interpretation is not independent provider or historical truth. A root checksum
can still match when a descendant's metadata fails; every directory is checked
separately using reported child IDs, without repairing a preferred tree.

checks both implementations; Git is a third software oracle on owned examples,
not a second source or paleographic witness. The source's metadata order,
Unicode, modes, sizes and repeated object references remain intact. Repeated
IDs are not counted as independent observations. Unknown/refused/truncated data
does not become zero, and a complete empty tree is a different observation.

**Next step.** Any useful literal candidate still needs a separately registered
input-role/rights/uncertainty and format/byte-identity intake before acquisition.
Do not follow listed links, choose another match/path/name/window, enlarge caps,
or acquire evaluation archives or members. File sizes and contents require new
evidence. This inventory does not qualify native/H012image analysis or decode text.

## Scope and preservation

Complete source-order node and directory-certificate ledgers, root payloads,
source bytes/checksums, separate witnesses and original bounded reading are
retained. Owned tests cover Gitordering, NFC-distinct Unicode, special modes,
duplicate references, deep mismatch with matching root, size-only changes,
truncation, empty/unavailable cases and both-position metadata/ledger/root faults.
No original source result is repaired or rerun. The unexecuted initial generic
metadata templates are retained; scientific entries delegate to full-ledger code.

Whole returned metadata remains DEVELOPMENT/conservatively quarantined with
native-example membership NOT_VERIFIED. Counts are engineering metadata, not
protected text/image statistics or features. No blob/archive/code/pixel/label/
stroke/native/protected entity or corpus/physical/H012admission, fitted model,
calibration or role assignment. Preserve all27originalpartials/absences,
47/28/26roles/exclusions/exposures, LFS and local commit map. Foreign IDs remain
separate; E1002's earlier window is not retroactively pinned by these checks.
All artifacts/cache/TEMP local; no push/publication/contact/cloud/install/reset.
No language, cipher family, key, sound, meaning or decipherment is established.


## Pre-source operational release supplement

Original release-lint v1failed on two EOFblank lines in copied qualified validators. Their exact frozen bytes remain unchanged. Operational v2verified only those EOFexceptions and preserved raw HTTPheaders, with all other staged whitespace clean. Original failed guard/log/capture and original code-freeze v1remain; a committed immutable supplement bound the new lint/closure/launch controls before any source request. Scientific code, source, limits and predictions were unchanged.

## Exact aggregate and target metadata

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "ALL_REPORTED_TREE_OBJECTS_REPRODUCE",
  "prediction_pass": true,
  "background_candidate_condition": true,
  "projection": {
    "source_frames": [
      {
        "slot": 0,
        "source_status": "COMPLETE_ENTITY",
        "response_status": 200,
        "logical_open_calls": 1,
        "complete_entity_bytes": 8806,
        "complete_entity_SHA256": "46ecaf5ef8f0dc53460878591a1080ceee68ff68bec31b0444ba611a46a62215",
        "partial_entity_bytes": null,
        "partial_entity_SHA256": null,
        "packet_SHA256": "e7ccba7f3d4fb7c7af31ea22e47c9efbb3897e60c5e5d08501861284e3b4f722",
        "charset_assumed": false,
        "started_utc": "2026-10-22T09:06:43.616547+00:00",
        "finished_utc": "2026-10-22T09:06:43.919593+00:00"
      }
    ],
    "inventory": {
      "expected_root_SHA1": "decc3b9b7c5ce9a99656127519e1ebec912a4904",
      "reported_root_SHA1": "decc3b9b7c5ce9a99656127519e1ebec912a4904",
      "root_identity_matches": true,
      "computed_root_SHA1": "decc3b9b7c5ce9a99656127519e1ebec912a4904",
      "all_directory_IDs_match": true,
      "directory_certificates": 5,
      "mismatched_directory_count": 0,
      "returned_nodes": 36,
      "type_counts": {
        "blob": 32,
        "commit": 0,
        "tree": 4
      },
      "ordinary_blob_nodes": 32,
      "duplicate_SHA1_references": 0,
      "all_source_order_nodes_UTF8_SHA256": "212176d66dc0cc5814905c6f8e32032934f63561db5543bcf13394fc1d8f8b11",
      "targets": {
        "images_background.zip": {
          "match_count": 1,
          "matches": [
            {
              "path": "python/images_background.zip",
              "mode": "100644",
              "type": "blob",
              "reported_SHA1": "71fd167eb6fdd312049395fbd247147a4b234231",
              "size_present": true,
              "reported_size": 9464212,
              "reported_URL": "https://api.github.com/repos/brendenlake/omniglot/git/blobs/71fd167eb6fdd312049395fbd247147a4b234231",
              "ordinary_blob": true
            }
          ],
          "unique_ordinary_positive_reported_size": true,
          "file_format_and_contents_verified": false
        },
        "strokes_background.zip": {
          "match_count": 1,
          "matches": [
            {
              "path": "python/strokes_background.zip",
              "mode": "100644",
              "type": "blob",
              "reported_SHA1": "05dbf52784622173102d94b02c1867bd989bf31d",
              "size_present": true,
              "reported_size": 25653493,
              "reported_URL": "https://api.github.com/repos/brendenlake/omniglot/git/blobs/05dbf52784622173102d94b02c1867bd989bf31d",
              "ordinary_blob": true
            }
          ],
          "unique_ordinary_positive_reported_size": true,
          "file_format_and_contents_verified": false
        }
      },
      "reported_sizes_not_cryptographically_bound_by_tree": true,
      "not_blob_bytes_or_availability_or_format_verification": true
    },
    "prediction_pass": true,
    "background_candidate_condition": true,
    "no_blob_archive_image_stroke_or_native_admission": true,
    "UTF8_and_Git_mode_interpretation_conditional": true
  },
  "complete_selected_metadata_bytes_identical": true,
  "complete_node_certificate_ledgers_identical": true,
  "root_payload_bytes_identical": true
}
```

[Requested pinned tree metadata](https://api.github.com/repos/brendenlake/omniglot/git/trees/decc3b9b7c5ce9a99656127519e1ebec912a4904?recursive=1).

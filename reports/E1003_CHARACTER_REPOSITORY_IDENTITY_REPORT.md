# E1003 — Character-control repository identity metadata

## Plain-language explanation

**Question.** Can two fixed metadata endpoints report the proposed repository
identity and a commit object for its literal master branch?

**Approach.** Make one no-redirect attempt at each registered endpoint. Retain
the client headers, complete or partial bytes, and error receipts. Two separate
readers verify source frames, hashes, headers, strict JSON and selected metadata.
No linked object, file contents, README tail, dataset, image or code is opened.

**Findings.** The registered reported-identity condition is True. The exact repository name, branch reference and reported commit identifier are retained below. These are provider metadata assertions, not verified file contents.

**Limitations.** A reported commit identifier is a potential immutable target;
it does not verify any archive, file, creator, date, drawer, stroke or physical
unit. The branch endpoint itself is mutable. This observation does not
retroactively pin E1002's earlier managed README to this commit. Both sources
retain their separate times, hashes and uncertainty. License metadata, including
null or NOASSERTION, is a designation or unknown, not permission or a legal
conclusion. A default-branch difference must remain visible; it does not justify
substituting another branch. Foreign Git IDs are not mapped through this local
repository's historical commit migration.

Client headers and TLS/network libraries do not provide a complete wire trace,
server/backend attestation, universal request/retry count or independent
documentary corroboration. Both readers share one source pair, runtime,
serialization and observer. Source body/private-error prose stays unlisted.

**Next step.** Preserve the exact metadata outcome and all failed/unknown states.
Only a separately registered immutable-object inventory could identify a future
source target; no linked request or file acquisition follows automatically.
Do not retry, change clients/TLS/hosts/paths/branches, infer rights, or promote
E1002task assertions into physical or native evidence.

## Qualification and preservation

Owned transport fixtures cover complete/unavailable/no-follow/header/partial/
length/overcap/close-error cases and source-process termination. Source admission
and body interpretation have separate implementations. Both-position process
faults and complete-metadata missing/mutation/disagreement checks passed.

The original transport version's potential overheader prefix loss was corrected
prospectively before source, with full old code and PASSqualification retained.
The v2overheader fixture failed by wrongly requiring MIME interpretation after
the header-size refusal; v3corrected that fixture with acquisition unchanged.
A preparation note's claimed17preserved v2fixture folders was corrected
additively to the measured14. Initial reader AST syntax failure was repaired
before imports/source, with broken originals retained; its original tool return
was not retained locally and is not reconstructed. None used actual input.

The source-provenance helper was appended to the existing IO module after
transport qualification. Its exact old prefix was recovered by the qualified
SHA256, and unchanged old AST nodes checked. New pre-source entry/gate probes
refuse without a freeze or source marker; this is not a claim that an old missing
original scientific result was backfilled. All versions/failures remain.

Whole responses remain exposed DEVELOPMENT/conservatively quarantined;
native-example membership NOT_VERIFIED. No deliberately requested native or
protected entity, dataset, pixel, label, feature/statistic/model fit, calibration,
physical/H012or corpus admission. Preserve all raw bytes/checksums, uncertainty,
separate witnesses,27originalpartials/absences, split/exposure/exclusions/LFS/map.
All artifacts/TEMP local; no push/publication/contact/cloud/install/reset. No
native language, key, meaning, cipher family or decipherment is established.

## Exact selected metadata

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "REPORTED_REPOSITORY_AND_BRANCH_IDENTITIES_MATCH",
  "prediction_pass": true,
  "projection": {
    "source_frames": [
      {
        "slot": 0,
        "source_status": "COMPLETE_ENTITY",
        "response_status": 200,
        "logical_open_calls": 1,
        "complete_entity_bytes": 5329,
        "complete_entity_SHA256": "3aadb6df1c701cded5f35474880a33ef1096f4008c285627ce88b71a45743b48",
        "partial_entity_bytes": null,
        "partial_entity_SHA256": null,
        "packet_SHA256": "22ce04ec0977c11a4be752034654c9ed431e8508d2f8531fdddf287cca54b408",
        "charset_assumed": false,
        "started_utc": "2026-10-22T08:00:03.676312+00:00",
        "finished_utc": "2026-10-22T08:00:03.992572+00:00"
      },
      {
        "slot": 1,
        "source_status": "COMPLETE_ENTITY",
        "response_status": 200,
        "logical_open_calls": 1,
        "complete_entity_bytes": 351,
        "complete_entity_SHA256": "e80d9c5f49a6f74427a16d256c49505ec17469c9da88ae1ca49c325ab3228e7a",
        "partial_entity_bytes": null,
        "partial_entity_SHA256": null,
        "packet_SHA256": "2b7019d43226947f5d68037700dc063ec584546ff7b0459b8f0092b5f0738a83",
        "charset_assumed": false,
        "started_utc": "2026-10-22T08:00:04.685661+00:00",
        "finished_utc": "2026-10-22T08:00:04.939486+00:00"
      }
    ],
    "repository": {
      "id": 44546177,
      "full_name": "brendenlake/omniglot",
      "private": false,
      "fork": false,
      "archived": false,
      "disabled": false,
      "default_branch": "master",
      "default_branch_is_literal_master": true,
      "literal_full_name_matches": true,
      "license_field_present": true,
      "license": {
        "name": "MIT License",
        "spdx_id": "MIT",
        "html_url": null
      },
      "license_designation_not_rights_or_permission": true
    },
    "branch_reference": {
      "ref": "refs/heads/master",
      "object_type": "commit",
      "reported_SHA1": "057f034baf2ecb8530bc5710e5a23584d2a519cc",
      "literal_ref_matches": true,
      "commit_type_matches": true,
      "lowercase_40hex_SHA1": true,
      "foreign_Git_ID_not_local_migration_reference": true
    },
    "prediction_pass": true,
    "provider_metadata_only_not_file_authorship_or_dataset_truth": true,
    "no_retroactive_E1002_commit_identity": true
  },
  "complete_selected_metadata_bytes_identical": true
}
```

Sources: [repository metadata](https://api.github.com/repos/brendenlake/omniglot), [literal branch reference](https://api.github.com/repos/brendenlake/omniglot/git/ref/heads/master).

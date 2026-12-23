_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E887 — Fixed model-file acquisition and byte identity

19 October2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE;VERIFIED_PINNED_WEIGHT_BYTES_ONLY.

## Plain-language explanation

**Question.** Can the new one-host transport configuration obtain the exact model file declared by the source we
previously reviewed, before attempting to load or use a model?

**Approach.** One fixed URL/revision and a bounded server-directed HTTPS
redirect chain were permitted. Each response and its headers were preserved.
The file was streamed to disk without decoding or loading it. A separate Python
checker verified the chain, transfer and current bytes; when eligible, the
controller owned a native Windows checksum process as a separate flat child.
No retry, alternate endpoint, model loader or image inference was used.

**Finding.** The full file matched the registered size and checksum in the streaming producer, fresh Python checker and native checksum utility. Prediction:True. Requests:2;
native hash process:True. Final byte result:
```json
{
  "positive": true,
  "reason": "VERIFIED_PINNED_WEIGHT_BYTES_ONLY",
  "fresh_check": {
    "eligible_for_native": true,
    "hops": [
      {
        "hop": 0,
        "status": 302,
        "header_ok": true,
        "body_ok": true,
        "identity": {
          "bytes": 0,
          "SHA256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        },
        "body_path": "data/raw/local_models/E887/00_entity.bin",
        "media": ""
      },
      {
        "hop": 1,
        "status": 200,
        "header_ok": true,
        "body_ok": true,
        "identity": {
          "bytes": 598599013,
          "SHA256": "e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4"
        },
        "body_path": "data/raw/local_models/E887/01_entity.bin",
        "media": "application/octet-stream"
      }
    ],
    "fresh_identity": {
      "bytes": 598599013,
      "SHA256": "e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4"
    },
    "body_path": "data/raw/local_models/E887/01_entity.bin",
    "Python_SHA256": "e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4",
    "producer_prediction_agrees": true,
    "no_target_imports": true,
    "no_acquisition_or_deserialization": true
  },
  "native_SHA256": "e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4",
  "expected_bytes": 598599013,
  "expected_SHA256": "e380384f0c30d425d8c6c40f24471f9dd497fbdfa734a89c461a94aee95f0ef4",
  "source_server_declaration_not_independent_provenance_or_safety": true
}
```
Raw response files/headers/errors are local underdata/raw/local_models/E887; exact SHA/path links
are in data/metadata/E887_exposure_log.json. Signed server query values remain
in ignored raw evidence and were not exposed in the tracked summary.

**Post-final view deviation.** The original summary also displayed a104scalar
CDN path despite the intended exclusion. Its checksum matches E886derivedpathSHA,
so later exposure of that same value is logged additively. Originalprojection/
final/COMPLETEreturn are preserved without rerendering; signed query values/
fullsignedURLs/otherheaders remain unviewed. This is not a wholly compliant
human-view boundary. Byteidentity remains verified; no missingexecutionstage
or neworiginalP0partial. See reports/E887_POST_FINAL_PATH_EXPOSURE_ADDENDUM.md
and data/metadata/E887_post_final_path_view_deviation.json. An additive
postview closing script binds this deviation and preserves the originally
frozen closing script unexecuted; scientific results were not recalculated.

**Limitations.** Matching size/checksum establishes byte identity against the
earlier server declaration. It does not establish signed authorship, safe
deserialization, correct tensor layout, architecture compatibility, complete
separate weight/dataset terms, training independence or historical-drawing
recognition. The three digests share OS/hardware and the expected checksum is
not an independent provenance oracle. TLS uses the existing trust store.
Client EOF is not full wire-framing validation. Raw files follow the existing
ignored policy: local preservation/hash links do not promise Git-clone
availability. Prior LR157/LR158 metadata exposures remain separate and source
history outside reviewed index/manual coverage stays UNKNOWN. No manuscript
language, key, plant identity, sound, meaning or translation was tested.

**Next step.** Register a synthetic-qualified strict CPU weights_only safe-load and exact key/shape check against the frozen architecture. Keep model construction, control image font/layout and actual recognition separately gated.

## Correctness, gates and preservation

Qualification56sourcefree cases/
18release-summary-streaming cases,
8failure-stage cases, actual native hashes of synthetic bytes only;0external
requests. Unchanged13HTTPResponse/reader5/process3/gate10 tests reused, not fresh.
At exactly the entity cap one EOF probe distinguishes completion from an
oversized transfer; one excess byte is separate error evidence, never admitted
file data. Reference180s budget is implemented as controller-owned worker60s
then native hash<=120s within the shared180s; no nested owned subprocess.
The scientific contract/criteria remain unchanged. New additive streaming hash,
seal/staging/checkpoint helpers preserve all predecessor versions and avoid
loading a600MBpayload into memory merely to verify its checksum.

Initial freeze preparation failed before creating a freeze because its copied
Git-show check named a nonexistent protocol filename. Originalscript/failed
guard/log and the missing initialfreeze observation are preserved; additivev2
resolves the actualprotocol from registrationbindings and pins completedv2guard.
No source request followed the failed prerequisite or scientific criterion
changed.

E886identifiedliteralus.aws.cdn.hf.co as the sole failed URL predicate in
E885. This NEW configuration adds only that exact hostname prospectively;
E885NOT_READY remains frozen, no wildcard or old signedURL replay. Fresh host
qualification15cases includes exact-newhost
synthetic redirect/nativehash and old-policy refusal. No other transport gate
changed.

E884's original prelaunch parent failure remains CLOSED PARTIAL, originalrun
EMPTY/final-reading-sourcebytesABSENT/0GETs. This NEW scope qualified explicit
parent preparation completed before freeze and was checked again at permit
and actualstart. Preflight18cases
include injected link/reparse indicators, not a live adversarial symlink race
proof. No actual symlink was created in qualification. Freeze678bindings/
33selected runtime fingerprints; final
708bindings. Driver14.423167s/guard
17.035984s. One4850ASCII view COMPLETE/exclusiveintent/strict
pairedreturn; all owned children ended. Protocol
experiments/E887_PINNED_WEIGHT_ACQUISITION_IDENTITY_PROTOCOL.md; original final
results/E887/v1/independent_audit.json.

187closed scopes/15originalP0partials unchanged. Raw/checksums/witnesses/
uncertainty/frozennegatives/closedscopes/missingoriginals/splits-exposures/
holdouts/E847flags/E877preservation/LFS/Gitmap preserved. No deserialization,
target package import, model, controlpixels/prompts, native protectedbody/
features/statistics/training/calibration/holdouts, push/publication/contact/
cloud/reset. GoalACTIVEtargetaround1%remaining.

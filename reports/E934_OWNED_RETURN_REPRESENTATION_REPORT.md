_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E934 — Fully retained owned-image return representation diagnostic

21October2026 America/Chicago/UTC. CLOSED. P0PASS_SCOPED_PROVENANCE/P1NOT_READY_REPRESENTATION/primaryNone.

## Plain-language explanation

**Question.** Can we retain a tool's complete return and determine whether it
contains exactly the image we supplied, without assuming its packaging or
displaying a manuscript page?

**Approach.** We created a small eleven-by-seven color image with a fixed pixel
pattern. Before the single tool call, two separately implemented decoders were
tested on known successes, changed images, malformed data and process failures.
The code and fixtures were frozen and committed. We then saved the complete
recognized image candidate; an invalid early candidate could not be discarded
to rescue a later good one. Only a bounded metadata summary was read once.

**Finding.** The new return did not meet the frozen representation and unique-payload rule. The complete serialized return was retained; no image was emitted. The actual classification is NOT_READY_REPRESENTATION, with primary
prediction None. The metadata below states the observed field types, MIME,
detail presence and payload checks without exposing image data.

**Why it matters toward decipherment.** Reliable source handling is a prerequisite
for observations about handwriting and layout. This experiment measures that
prerequisite on an image we created. It supplies no manuscript reading, layout
finding, stroke interpretation, sound, language, key or translation.

**Limitations.** A saved JSON representation is not a record of wire bytes,
non-enumerable runtime internals or what a user interface displays. The requested
detail is kept separate from whatever detail metadata was actually returned.
Identical fields are duplicate representations, not independent evidence. The
two implementations share Python JSON, SHA256, the operating system and the same
PNG structure/checksums are checked without decompressing returned image pixels.
The lost E933 return remains unknown: this new call cannot diagnose it or fill
E933's absent manuscript stages. No general transport or native-view admission
follows from a successful small fixture.

**Next step.** The measured return declares application/octet-stream, which
the frozen PNG-only rule correctly refused. Register a separate SOURCE-FREE
offline audit of the already retained owned payload: test strict canonical
base64 and PNG byte identity while preserving the opaque MIME label separately.
No second tool call, reinterpretation of E934's original rule, or manuscript
input is needed. Native observation remains a later separate protocol requiring
source-history review, full pixel identity, uncertainty and observation gates.

## Actual bounded metadata projection

```json
{
  "P1": "NOT_READY_REPRESENTATION",
  "prediction_pass": null,
  "root_kind": "OBJECT",
  "root_fields": [
    {
      "key": "image_url",
      "kind": "STRING"
    },
    {
      "key": "detail",
      "kind": "STRING"
    }
  ],
  "root_returned_detail": {
    "present": true,
    "kind": "STRING",
    "value": "original"
  },
  "requested_detail": "original",
  "candidates": [
    {
      "path": "$.image_url",
      "representation": "IMAGE_URL",
      "declared_MIME": "application/octet-stream",
      "declared_MIME_kind": "STRING",
      "returned_detail": {
        "present": true,
        "kind": "STRING",
        "value": "original"
      },
      "encoded_value_kind": "STRING",
      "status": "REFUSED_PAYLOAD",
      "bytes": null,
      "SHA256": null,
      "dimensions": null
    }
  ],
  "unique_payloads": [],
  "selected_payload_index": null,
  "all_candidates_supported": false,
  "JSON_nodes_checked": 21,
  "raw_return_fully_retained": true,
  "image_emitted_to_observer": false,
  "no_native_source_or_semantic_inference": true
}
```

Stored fixture 107B, SHA256 0538bdce1f199232444b3e9d349ba4026a5950314a69a6fe1635235788e68a1c, dimensions11x7.
Raw envelope results/E934/v1/raw/0.json, SHA256 426c05a7035377afe5ce9da7d64c52b4416ca6072ceeda949729385ab6957e40.
Final results/E934/v1/independent_audit.json, SHA256 f76a5173acad949f933a3e38897ea8b6a518ef580b07c1d0891de3f5a4603216.
Observer image emissions ZERO; native source inputs/views ZERO; one owned call.
No additional tool call or alternate client. Raw return stored before payload
interpretation, not only a matched subset. Unknown fields stay in the raw file.

## Qualification and process evidence

Final qualification edition: 68typed/representation/PNG/
envelope cases,68base64vectors,68CRCvectors,3validPNGstructures,
29fresh full-driver entries,4strict rawJSON
refusals,6real failure/missing/deadline controls at BOTHworker positions and one
missing-raw control. Full final write and strict reread covered; all children
ended. Node capture tests cover UTF8 lengths, cap and nonserializable failures.
The actual V8 capture also passed three owned UTF8 known vectors before its call.

The first qualification failed in its harness when it tried to strictly reread
an intentionally invalid unpaired-surrogate fixture as valid scientific JSON.
Original code, artifacts, terminal and guard1 preserved. Separate v2 explicitly
tested refusal and passed. Before freezing, review added duplicate-PLTE and PNG
reserved chunk-bit refusals; v2 code/results preserved, full v3 qualification
passed with unchanged registered criteria. No actual tool call occurred during
any qualification edition. These source-free controls are not originalP0partials.
The direct owned fixture factory recorded runtime fingerprints but not its
original PID; that missing launch detail is disclosed, not retrospectively
invented or rerun.

Registration 52712f5c3, release
08ad03a7d; frozen
1416artifact bindings and10selected runtime
files, not a full environment attestation. Committed-byte launch check
70.525s. Actual outercontroller and
command, stdio and source/final bindings checked. No claim of OS-level isolation.

## Preservation

234closed scopes/17originalP0partials; complete E901/E933 technical nonpasses
separate. E933 original actualcase/freeze/permit/pixels/view/observations/final
remain ABSENT, unmatched old return unrecoverable. E917 original finalABSENT;
E899 emptyraw/oldstage uncertainty unchanged. Native47TRAIN/28VAL/26FINAL and
external protected values stay closed under their frozen rules. E045priming,
E932nominal source-only result, E329failed five-fold gate and E847public-overlap
UNKNOWN remain. H006/H012 unconfirmed. No new native feature/statistic/model/
calibration/role assignment. Raw sources/checksums/separate witnesses/uncertainty/
protocols/results/splits/exposures/LFSrules/490rowcommitmap unchanged. Selected
artifacts freshly rehashed; older sealed manifests linked without claiming a
global replay. All artifacts/TEMP/cache/env inside project; CPUonly/no GPU,
install, cloud, push, publication, contact or reset. GoalACTIVEtowardabout1%.
Structural fit is not translation; no language/key/decipherment established.

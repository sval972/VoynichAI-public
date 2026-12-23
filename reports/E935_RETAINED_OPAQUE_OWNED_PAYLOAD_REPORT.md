_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E935 — Retained opaque-MIME return contains the exact owned PNG

21October2026 America/Chicago/UTC. CLOSED. P0PASS_SCOPED_PROVENANCE/
P1OWNED_OPAQUE_PAYLOAD_EXACT_PNG_ONLY/primaryTrue.

## Plain-language explanation

**Question.** E934 saved a tiny image return but refused it because the wrapper
called its data application/octet-stream rather than image/png. Does that
already saved return actually contain the exact small PNG image we supplied?

**Approach.** Register a new offline test before decoding the saved payload.
Keep the MIME label as observed; accept only two explicitly named wrapper forms,
strictly decode base64 and check PNG structure/checksums and complete byte
identity against our stored fixture. Two independently implemented parsers and
decoders ran in fresh processes after qualification, freezing and a local release
commit. No new tool call, image display or manuscript input was needed.

**Finding.** Both implementations found exactly the stored107byte11x7PNG:
SHA256 0538bdce1f199232444b3e9d349ba4026a5950314a69a6fe1635235788e68a1c.
The returned detail metadata is the string original, matching the request as
metadata only. The declared MIME remains application/octet-stream. The PNG
payload's size, SHA256 and dimensions match the owned fixture. E934's original
PNG-only result remains NOT_READY_REPRESENTATION/None, not repaired or replaced.

**Why it matters toward decipherment.** This removes a specific source-handling
uncertainty for one small image: an opaque MIME label can wrap exact PNG bytes.
It lets a future protocol require byte identity explicitly instead of guessing
from a label. It supplies no handwriting, paragraph, sound, language or meaning
evidence, and does not establish a general image-return guarantee.

**Limitations.** The input is one synthetic image already used in development,
not independent data or a recognition benchmark. Byte identity is not proof of
what a user interface displays or of physical ink. SHA256 is computational
identity, not a mathematical collision-free guarantee. PNG structural checks do
not decompress the returned pixels. Selected code and runtime fingerprints are
not a full environment attestation. Both implementations share JSON/SHA256/OS/
computational verification, not independent human review. E933's unmatched old
return was not retained and remains UNKNOWN; this result cannot diagnose it.

**Next step.** Prepare a NEW source-history-reviewed and registered protocol for
one coarse layout observation of the unchanged old f80r TRAIN development
rectangle. Qualify its exact pixel preparation, returned-byte check and complete
observation/final path before actual source access. A fixed wrapper conversion
may change only the MIME prefix after byte identity is established, retaining
that conversion in the receipt; it must never resize or alter image bytes.
Treat any mismatch or incomplete view as unassessed, with no retry, zoom or new
extent. Preserve E933's stop and missing originals. Old priming and unverified
physical borders prevent independent confirmation; H006 needs a later valid
boundary/model design, not this prerequisite or a coarse view alone.

## Exact evidence and correctness

Original raw results/E934/v1/raw/0.json SHA256 426c05a7035377afe5ce9da7d64c52b4416ca6072ceeda949729385ab6957e40, unchanged.
Input is a serialized JSON representation, not wire bytes/runtime internals.
Root direct image_url plus detail, with no extra candidate fields. Strict
UTF8/duplicate/nonfinite/surrogate/envelope/index/call/UTC/tree validation; two
named MIME forms only, canonical base64,512KiBdecodedcap, full PNGchunk bounds/
CRC/order/IHDRRGB8/noninterlaced/IEND/no trailing bytes. Sourceexpected metadata
types checked; exact size/SHA/dimensions, no arbitrary sniffing/format rescue.
Requested and returned detail are separate and never used as payload identity.

Qualification44purecases/22
fresh complete final-driver entries/4strict rawJSONrefusals/6real failed-missing-
deadline actorcontrols at BOTHpositions/one missing-input control. Known success
under both wrappers plus changed-image negatives prevent always-refuse success.
covered. All qualification guardsPASSfirstattempt, all children ended.

Auses exact named-prefix comparison and standardbase64strict+reencode with the
qualified Astruct/zlib PNGwalker. Bparses delimiters/grammar separately and uses
manual quartets/paddingbits/manualCRC/integer PNGwalker. E934's validator is a
shared prior prerequisite, not a new independent oracle; its old classification
is retained as metadata. No original criteria or raw files modified.

Registrationef7465409/release
b3db9c9ff; freeze binds
403artifacts/5selected runtimefiles.
Committed-byte permit verification21.522s.
PIDparent/commands/stdioraw checks pass; actualguard
3.172s. No OS-level isolation claim.
FinalSHA256 d4245e9044c8ef1806342607635207005e219c36bfe894562ab2e9af6375e213.
One bounded metadata summary read once/pairedreturn, ZERO observerimages and
ZERO new tool calls. No native file, pixels, corpus, model or protected values.

## Preservation

235closedscopes/17originalP0partials/E901-E933separatenonpasses. E933actualcase/
freeze/permit/pixels/view/observations/finalABSENT; E917originalfinalABSENT;
E899emptyraw/oldscopeabsences and unknowns unchanged. Native47TRAIN/28VAL/26FINAL,
CATMuSprotectedvalues, E045priming, E932nominalmetadata-only result, E329failed
fivefoldgate/E847overlapUNKNOWN preserved. H006/H012untested. No nativefeatures/
stats/calibration/training/role reassignment. Rawchecksums/separatewitnesses/
uncertainty/frozenprotocols-results/splits-exposures/LFSrules/490rowcommitmap
unchanged. Newselectedbindings rehashed, oldsealslinked notgloballyreplayed.
All artifacts/TEMP/cache/env projectlocal, CPUonly/no install/GPU/cloud/push/
GoalACTIVEtowardauthorizedreplenishedabout1%remaining. Structuralfit is not
translation; no language/key/sound/meaning/decipherment established.

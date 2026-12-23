def render(a):
 p=a['projection'];finding='The required full comparison did not establish an answer; missing or refused data remains unknown.'
 if p is not None:finding='The16member-byte condition is '+str(p['prediction_pass'])+' and bounded-format condition '+str(p['secondary_format_prediction_pass'])+'. Complete member count is '+str(p['complete_members'])+'; measured total '+str(p['measured_total_bytes'])+' bytes. These are byte/format observations.'
 return '''# E1010 — Fixed external pilot byte integrity and bounded formats

## Plain-language explanation

**Question.** Are the16previously fixed pilot files internally intact, and do
the image structures plus one bounded stroke document support further format work?

**Approach.** Two independently checked directory/header readers resolve only
the exact fixed member indices and raw names. Python ZIPand native libarchive
produce bounded binary copies with separate CRC calculations. Full files and
manifests are compared. PNGchunks are checked without decoding pixels; only
ordinal0's complete bounded ASCII stroke document may be read, without a prefix
or alternative example. All other stroke documents remain opaque.

**Findings.** '''+finding+'''

**Limitations.** A matching archive CRC and byte copy is not a verified human
annotation, producer, character identity or image/trajectory correspondence.
PNGstructure success is not pixel-codec validity, ink truth or a rendering test.
ASCII eligibility is not a coordinate grammar, origin, scale, timing convention,
stroke unit or alignment. No pixels are decoded, viewed, thresholded or cropped;
no trajectory is parsed, interpolated, resampled, fitted or interpreted here.
This is a convenience DEVELOPMENTpilot, not held-out accuracy or a population
claim. Two implementations share provider/cache/OS/hash/runtime/observer, not
independent physical or documentary truth. Source membership is NOT_VERIFIED
and all material stays DEVELOPMENT/quarantined. Native/H012analysis remains
NOT_READY. Root license terms and archive-specific rights uncertainty remain.

**Next step.** Treat any human observations about the one admitted document as
exploratory/source assertions. A new frozen parser/annotation/uncertainty and
alignment protocol is required before coordinate or image interpretation.
Preserve nonuniform raw sampling and every source failure; no alternate sample,
prefix, source, conversion, cap increase or smaller pilot repairs a refusal.
Provider evaluation, unselected members and native holdouts stay closed.

## Preservation, process and scope

Original archives/selection/closed-default roles remain. This scope grants only
the registered16opaque files, eight PNGstructures and one bounded full document;
it grants no corpus/model/physical/native admission. All returned complete or
partial bytes, native stderr/terminals, intents, separate manifests, exact raw
names/hashes, frozen versions and both original tool returns are retained.
Unknown/incomplete/refused is distinct from a measured complete negative.
No placeholder or other witness fills a missing original.

An owned cancellation probe initially failed: taskkill was access-denied and
root-only fallback left the bounded descendants to end naturally. Original
failed code/logs/markers stay intact. Prospective Win32snapshot/held-handle
cleanup passed a fresh three-level normal/stop probe before actual source.
This engineering change does not alter source, scientific predictions or caps.
Literal native names containing wildcard characters are prospectively refused
before any member opening; selection is never substituted or repaired.

Preserve27originalpartials/absences,47/28/26native splits/exposures/exclusions,
all older closed scopes/tails, LFS and saved local commit map. All artifacts/
TEMP/cache local; no push/publication/contact/cloud/provision/reset. No language,
cipher family, key, sound, meaning or decipherment is established.
'''

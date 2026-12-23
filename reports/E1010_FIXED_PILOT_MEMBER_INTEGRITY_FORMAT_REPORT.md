# E1010 — Fixed external pilot byte integrity and bounded formats

## Plain-language explanation

**Question.** Are the16previously fixed pilot files internally intact, and do
the image structures plus one bounded stroke document support further format work?

**Approach.** Two independently checked directory/header readers resolve only
the exact fixed member indices and raw names. Python ZIPand native libarchive
produce bounded binary copies with separate CRC calculations. Full files and
manifests are compared. PNGchunks are checked without decoding pixels; only
ordinal0's complete bounded ASCII stroke document may be read, without a prefix
or alternative example. All other stroke documents remain opaque.

**Findings.** The16member-byte condition is True and bounded-format condition True. Complete member count is 16; measured total 18196 bytes. These are byte/format observations.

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

## Exact aggregate and bounded source observation

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "FIXED_MEMBER_BYTES_AND_BOUNDED_FORMAT_READY_ONLY",
  "prediction_pass": true,
  "secondary_format_prediction_pass": true,
  "projection": {
    "prediction_pass": true,
    "secondary_format_prediction_pass": true,
    "complete_members": 16,
    "measured_total_bytes": 18196,
    "PNG_conditions": [
      true,
      true,
      true,
      true,
      true,
      true,
      true,
      true
    ],
    "PNG_IHDRs": [
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      },
      {
        "width": 105,
        "height": 105,
        "bit_depth": 1,
        "color_type": 0,
        "compression": 0,
        "filter": 0,
        "interlace": 0
      }
    ],
    "full_document_status": {
      "status": "COMPLETE_FULL_ASCII_DOCUMENT",
      "eligible": true,
      "bytes": 1476,
      "SHA256": "93e5f0f10af70574d264311ae82d1328573c491012f027614ca8dc3b9826c3e8",
      "raw_line_endings": {
        "CRLF": 0,
        "LF": 70,
        "CR": 0
      },
      "full_document_no_prefix_or_normalization": true,
      "no_numeric_or_trajectory_interpretation": true
    },
    "pixel_decodes": 0,
    "trajectory_interpretations": 0,
    "source_scope": "EXACT16_FIXED_EXTERNAL_DEVELOPMENT_PILOT_MEMBERS_ONLY"
  },
  "complete_member_manifests_identical": true,
  "all16_full_member_files_identical": true,
  "complete_document_artifacts_identical": true,
  "full_document_admitted_for_single_reading": true,
  "one_observer_document_note": {
    "utc": "2026-10-22T11:21:38.393458+00:00",
    "semantic_observers": 1,
    "interpretation_status": "EXPLORATORY_FORMAT_OBSERVATION_ONLY",
    "reading_return_SHA256": "af7d35834afeb611634f0f31aa0764793d1bab502ab438a92598c0a6fb42457c",
    "source_document_SHA256": "93e5f0f10af70574d264311ae82d1328573c491012f027614ca8dc3b9826c3e8",
    "plain_language_observation": "The full admitted document visibly contains literal START and BREAK lines and comma-separated three-field numeric-looking lines. This describes formatting only. Column meanings, coordinate origin/scale/orientation, timing units, physical pen-up events, writer/letter identity and image alignment remain unverified. No numeric parser, trajectory interpretation, resampling or pixel decode was performed.",
    "short_evidence_spans": [
      "START",
      "BREAK"
    ],
    "not_independent_annotation_or_physical_truth": true
  }
}
```

Source: fixed E1009selected members inside original pinned E1007background archives. No network, evaluation archive, unselected member, pixel decode or trajectory interpretation.

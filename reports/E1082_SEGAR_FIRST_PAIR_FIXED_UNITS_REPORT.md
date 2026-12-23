_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1082 — First Segar pair overview: fixed candidate writing units

## Plain-language explanation

**Question.** Can the fixed first body row and its first two separated writing
groups on each of the catalogue's first facing poem copies supply usable
candidate units? Are the two English groups readable in the unchanged overview?

**Approach.** Keep English folio1v and charactery folio2r fixed before pictures.
Save both complete original image-tool returns and verify their exact original
JPEG bytes through two separate consumers before any display. Use the documented
opaque-or-JPEG wrapper policy; change only the presentation prefix, keeping every
base64 character and image byte. Display both full original frames once. Record
one observer's row/group rectangles, readings, alternatives, confidence and
unknowns; two independent programs check the complete record and frozen gate.

**Findings.** UNASSESSED_FRAME_OR_FIRST_GROUP_SELECTION; primary None. The complete bounded
one-observer record below is the authority for which candidates, if any, were
actually selected and readable. A passing gate supplies candidate units only.
An unclear frame/leaf/row/group selection stays unassessed; low confidence on
otherwise usable fixed selections fails the candidate gate. No clearer group,
row, poem, crop or resolution was substituted after seeing the source.

**Limitations.** Visible separated groups are candidate ink clusters, not
certified characters, pen strokes or words. Their geometric order does not prove
that the two pictures encode corresponding words. A remembered catalogue incipit
is priming, not visual confirmation. One AI observer is not independent physical
or paleographic corroboration, despite independent mechanical record checks.
Catalogue/manifest labels and the two image addresses share institutional lineage;
source foliation, physical leaves, scale, photographs and manuscript attribution
are not authenticated here. Rectangles are localisations, not segmentation truth.
Whole-overview size can limit detail without meaning the tool return was truncated.
No full Bright/charactery encoder, sign meaning or native Voynich prediction is
made ready by this physical candidate gate. E708's independent physical/meaning
gaps and E834's full-rule gap remain.

**Next step.** Evaluate only what these fixed candidates support. A later
historical mechanism test needs documented rules and independently assessable
unit/word correspondence; neither is established by positional resemblance or
this observer's confidence. Preserve uncertainty and close these view/group
budgets without automatic enlargement, crop, alternative row/group/folio/poem or
source-copy rescue. Independent physical review would require a separate frozen
study and an actual authorized reviewer; none is collected or contacted here.

## Complete one-observer record and mechanical gate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "status": "UNASSESSED_FRAME_OR_FIRST_GROUP_SELECTION",
  "primary": null,
  "complete_ledgers_identical": true,
  "metadata": {
    "observation": {
      "leaves": [
        {
          "role": "ENGLISH",
          "whole_frame_visible": true,
          "appearance": "HANDWRITTEN",
          "main_leaf_unambiguous": true,
          "first_body_row_unambiguous": true,
          "selection_unambiguous": false,
          "row_box": [
            145,
            238,
            730,
            309
          ],
          "selection_note": "The main nominal leaf has a heading above horizontal poem-body writing. Its first body row is clear, but a large gold decorated initial adjoins dark letters at the start. Under the fixed separated-ink-group rule I cannot assign a confident first-versus-next group boundary without treating a recognisable word as the selection rule. No decorated initial is skipped and no later group is substituted.",
          "groups": [
            {
              "name": "FIRST_GROUP",
              "box": null,
              "localisation_confidence": "UNKNOWN",
              "visual_note": "The decorated initial and adjacent dark letters make the first candidate group boundary uncertain. No definite box or literal is assigned.",
              "literal": null,
              "alternatives": [],
              "reading_confidence": "UNKNOWN"
            },
            {
              "name": "NEXT_GROUP",
              "box": null,
              "localisation_confidence": "UNKNOWN",
              "visual_note": "With no unambiguous first group boundary, the immediately next separated group is not selected. No recognised word is substituted.",
              "literal": null,
              "alternatives": [],
              "reading_confidence": "UNKNOWN"
            }
          ]
        },
        {
          "role": "CHARACTERY",
          "whole_frame_visible": true,
          "appearance": "HANDWRITTEN",
          "main_leaf_unambiguous": true,
          "first_body_row_unambiguous": false,
          "selection_unambiguous": false,
          "row_box": null,
          "selection_note": "The main nominal leaf shows a compact area of sign-like marks in narrow vertical sequences below a separated upper mark. An English-style first horizontal body row and the relevant reading direction are not unambiguous. I do not reinterpret the frozen first-row rule as a vertical-column selection or assign English words to the marks.",
          "groups": [
            {
              "name": "FIRST_GROUP",
              "box": null,
              "localisation_confidence": "UNKNOWN",
              "visual_note": "No first body row or direction is unambiguous under the frozen rule, so no first separated group is selected."
            },
            {
              "name": "NEXT_GROUP",
              "box": null,
              "localisation_confidence": "UNKNOWN",
              "visual_note": "The next group depends on an unselected first group and remains unselected. No sound, sign name or English reading is supplied."
            }
          ]
        }
      ],
      "observer_count": 1,
      "independent_paleographic_verification": false,
      "word_correspondence_established": false,
      "complete_encoder_established": false,
      "native_Voynich_inference": false,
      "observations": [
        "Both complete original image frames were visible once. Main nominal leaves are distinguishable from edge fragments of facing leaves.",
        "The English frame shows a heading and horizontal body writing with a decorated initial; the charactery frame shows vertically arranged sign-like sequences.",
        "The whole English body and heading were visible, and a partial facing English text region is visible in the charactery frame. These incidental extents are exposed DEVELOPMENT; no additional readings were collected."
      ],
      "inferences": [
        "The two layouts do not supply an automatic shared horizontal-row or word-order alignment. Catalogue same-poem attribution remains a separate assertion."
      ],
      "unknowns": [
        "First separated-group boundaries at the English decorated initial; charactery reading direction and first-row definition.",
        "Physical foliation, ink-unit/word ownership, exact word correspondence and operative encoding rules remain unverified."
      ],
      "contradictions": [
        "Different visible layouts do not refute the catalogue's facing-copy claim and do not establish which marks correspond to which English words."
      ]
    },
    "fixed_group_candidate_passes": [
      false,
      false,
      false,
      false
    ],
    "mechanical_record_check": "PASS",
    "observer_count": 1,
    "independent_paleographic_verification": false,
    "word_correspondence_established": false
  },
  "physical_observers": 1,
  "independent_paleographic_verification": false,
  "word_correspondence_established": false
}
```

## Correctness, delivery and preservation

Owned delivery v3 passed 192 checks/33 representation fixtures,
Unchanged E1071 A/B consumers use standard strict base64 plus re-encoding versus
the independently implemented E934 manual quartet decoder. Named MIME, complete
envelope/detail/path, exact source bytes/SHA and whole capture identity are
checked. Their zero-call field describes consumer activity; the whole E1082
scope made two view_image calls and two first human image emissions, zero GETs.

Owned observation v2 passed 379 checks/138 records, complete
owned JPEGs at both declared geometries exercise the same combined receipt/
observation/final link validator and exclusive write/strict reread used in the
actual path. Five corrupted receipt links leave their owned finals absent.
Box bounds/containment/order, uncertainty, literal/alternative limits, type/bool
errors and unsupported meaning/encoder/independence promotions are refused.

All earlier owned editions remain. Delivery v1 passed its declared checks;
expanded v2 reached final bookkeeping but refused an existing output with
FileExistsError, so its guard1 is not a pass. Fresh v3 uses distinct paths.
Pre-geometry record code is preserved; both validators made registered within-row/
left-to-right constraints explicit before pixels. Original observation edition
qualified software link checks with a tiny fixture; fresh v2 uses separately
generated images at both declared geometries. No actual data informed revisions.

Code, inputs, parent seals and selected runtime files were qualified/frozen and
locally committed before source calls. Both complete original envelopes were
retained before any pixel emission. Original MIME/returned detail/presentation
prefix and encoded/decoded hashes remain separate. No image bytes were changed,
reencoded, resampled, cropped, rotated or enhanced. Tool/UI internal processing
retained. The whole bounded metadata record was received once with its exact

No new network/service/copy/body/textlayer request, alternate resolution/format/
folio/poem, OCR, source reprint or redisplay. No native/protected feature/statistic/
model/split-role change, actual human-review collection or researcher contact.
All raw/checksums/separate witnesses/uncertainty/frozen failed results/splits/
exposures/29 original partials/four technical nonpasses/holdouts/E847 quarantine/
LFS/historical commit mapping/all closed budgets preserved. No E1074/E1053 replay,
recovery or missing normal-stage backfill. No push/publication/cloud/provision/
usage reset. Structural fit is not translation; no Voynich language/key/sound/
meaning or decipherment is established.

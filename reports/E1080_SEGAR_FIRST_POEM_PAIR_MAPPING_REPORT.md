_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1080 — Fixed first-poem pair metadata mapping

## Plain-language explanation

**Question.** The catalogue says Segar's first poem, Agrippa, has facing English
and charactery copies on folios 1v and 2r. Can the saved manuscript manifest
locate those exact two folio labels and supply two distinct image addresses?

**Approach.** Fix both folios before inspecting their manifest labels or pictures.
Two separate implementations preserve every label, language path, order and
missing field. Each requires a unique whole-label match and one explicit JPEG
painting annotation whose target is the matched canvas. Both complete ledgers
must agree. The pair passes only when both canvas and image addresses differ.
No page offset is inferred from the 33 canvases or the catalogue's folio count.

**Findings.** Status DISTINCT_FIXED_PAIR_EXPLICIT_IMAGE_POINTERS; primary True. The complete
selected metadata result is recorded below. This is an address-mapping result.
No manuscript image, service or body address was requested, decoded or viewed.
If the pair is unsupported, ambiguous or absent under the registered rule, no
winning single target or alternative poem is selected.

**Limitations.** Catalogue and manifest are associated institutional assertions,
not independent physical witnesses. Distinct addresses do not establish distinct
image bytes, physical leaves, foliation accuracy, page orientation or readable
words. Canvas and image dimensions remain separate declared metadata fields.
Root rights wording is retained literally without legal or publication judgment.
English wording and charactery word boundaries, alignment and generation rules
remain unassessed. Incipits and cover wording already exposed in E1078 remain
DEVELOPMENT and priming, so future work on this source cannot claim blind reading.
This historical example does not establish Voynich ancestry, language or mechanism.

**Next step.** If both addresses are ready, register a bounded technical acquisition
of this fixed pair after exact source-history and completed-scope review. Freeze
decoder, byte, dimension, runtime and stop rules before requesting images. Any
later physical inspection requires its own fixed question and view budget. If
the mapping is not ready, preserve that outcome without a different-folio rescue.

## Complete selected metadata result

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "status": "DISTINCT_FIXED_PAIR_EXPLICIT_IMAGE_POINTERS",
  "primary": true,
  "complete_ledgers_identical": true,
  "metadata": {
    "canvas_count": 33,
    "targets": [
      {
        "role": "ENGLISH",
        "target_folio": "1v",
        "status": "UNIQUE_LABEL_EXPLICIT_IMAGE_POINTER",
        "primary": true,
        "matching_canvas_count": 1,
        "all_canvas_labels_present": true
      },
      {
        "role": "CHARACTERY",
        "target_folio": "2r",
        "status": "UNIQUE_LABEL_EXPLICIT_IMAGE_POINTER",
        "primary": true,
        "matching_canvas_count": 1,
        "all_canvas_labels_present": true
      }
    ],
    "selected_pair": [
      {
        "role": "ENGLISH",
        "target_folio": "1v",
        "metadata": {
          "canvas": {
            "index": 5,
            "id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000002/canvas/c/6",
            "label": {
              "en": [
                "f. 1v"
              ]
            },
            "label_present": true,
            "width": 6198,
            "width_present": true,
            "height": 7253,
            "height_present": true
          },
          "matching_labels": [
            {
              "path": [
                "en",
                0
              ],
              "span": [
                0,
                5
              ],
              "literal": "f. 1v"
            }
          ],
          "annotation_page_count": 1,
          "annotation_count": 1,
          "annotation_page_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000002/canvas/c/6/page",
          "annotation_page_id_present": true,
          "annotation_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000002/canvas/c/6/page/image",
          "annotation_id_present": true,
          "annotation_type": "Annotation",
          "motivation": "painting",
          "target": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000002/canvas/c/6",
          "image_body_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000002/full/875,1024/0/default.jpg",
          "image_body_type": "Image",
          "image_body_format": "image/jpeg",
          "image_body_width": 875,
          "image_body_width_present": true,
          "image_body_height": 1024,
          "image_body_height_present": true
        }
      },
      {
        "role": "CHARACTERY",
        "target_folio": "2r",
        "metadata": {
          "canvas": {
            "index": 6,
            "id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000003/canvas/c/7",
            "label": {
              "en": [
                "f. 2r"
              ]
            },
            "label_present": true,
            "width": 6406,
            "width_present": true,
            "height": 7253,
            "height_present": true
          },
          "matching_labels": [
            {
              "path": [
                "en",
                0
              ],
              "span": [
                0,
                5
              ],
              "literal": "f. 2r"
            }
          ],
          "annotation_page_count": 1,
          "annotation_count": 1,
          "annotation_page_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000003/canvas/c/7/page",
          "annotation_page_id_present": true,
          "annotation_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000003/canvas/c/7/page/image",
          "annotation_id_present": true,
          "annotation_type": "Annotation",
          "motivation": "painting",
          "target": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000003/canvas/c/7",
          "image_body_id": "https://bl.digirati.io/images/ark:/81055/vdc_100165230271.0x000003/full/904,1024/0/default.jpg",
          "image_body_type": "Image",
          "image_body_format": "image/jpeg",
          "image_body_width": 904,
          "image_body_width_present": true,
          "image_body_height": 1024,
          "image_body_height_present": true
        }
      }
    ],
    "root_rights": "https://www.bl.uk/help/how-to-reuse-images-of-unpublished-manuscripts",
    "root_rights_present": true
  },
  "image_pixels_and_services_unopened": true
}
```

## Scientific correctness and preservation

Qualification v2 passed 651 checks over 137 owned fixtures, one independently
hand-specified complete pair ledger and 18 faults across both actor positions.
Actual tabs, literal backslash/t, language paths, duplicate matches, missing
labels, ordering, aliases, annotation counts/types/targets, optional IDs,
dimensions and booleans, literal URI profiles, rights and whole-view caps were
checked. Ledger-only disagreement is caught even with an unchanged summary.

The initial owned qualification stopped on an incorrect expected False where
missing labels require unknown. Its original code, fixtures and failed guard
are preserved; the selector rule did not change. A proposed regex-escape defect
was also disproved before actual input. Original patterns were correct, stayed
unchanged and passed code-point/tab/backslash controls. The false diagnosis,
failed assertion and superseding disposition are all retained.

The implementations use separate selectors and their respective unchanged
E1079 profile validators, sharing Python/JSON and this observer. Mechanical
agreement is not independent paleographic or historical corroboration. Raw
source bytes and checksum remain unchanged before and after both processes.
The whole bounded metadata window was received once with its exact original

Zero new network requests, images, OCR, native/protected text/features/statistics/
models or split changes. E1078 documentation and E1079 metadata retain their
separate scopes. All raw/checksums/separate witnesses/uncertainty/frozen protocols/
failed results/split-exposure logs/29 original partials/four technical nonpasses/
holdouts/LFS/migration mapping/closed budgets are preserved. No E1074 or E1053
replay, recovery or normal-path backfill; no researcher contact, publication,
push, cloud provisioning or usage reset. Structural fit is not translation;
no Voynich language, key, sound, meaning or decipherment is established.

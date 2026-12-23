_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1067 — Supplied Add MS 21164 manifest metadata

## Plain-language explanation

**Question.** Does the exact metadata address supplied by the catalogue link
identify the London Add MS 21164 witness and provide a complete page inventory?
The concrete documentary connection is Schmitz's separately cited Lo witness.

**Approach.** Register one verified-TLS GET in the actual reviewed network context.
Reject unsuitable headers before body reads. Flush observed payload chunks into
an exclusive local file, keeping error fragments separate. Check complete bounded
retention and the externally captured invocation, then run two separate validators
over every ordered canvas. They share standard JSON/runtime, but do not import
one another's metadata selector. Display one bounded whole root-metadata summary.
No image, annotation body, image service or linked context is selected or opened.

**Findings.** Both complete inventory ledgers agree: Presentation3, 177 ordered canvases, dimensions complete True, expected shelfmark marker True, raw root identifier equals request True. Registered primary True. The manifest is a provider metadata assertion; no physical leaf has been examined.

**Limitations.** A manifest label, identifier and inventory are metadata, not an
authenticated physical collation, original HTML href, script reading, historical
truth, complete sign inventory or word meaning. Canvas count is not a folio-offset
oracle. Catalogue77folia plus flyleaves cannot silently map177canvases to leaves.
The provider was already used for separate Egerton747; repeated institutional
lineage is not independent corroboration, and the manuscripts remain separate.
Purchase1955 versus quoted1855 stays unresolved. Rights-field presence is not a
legal interpretation or image/publication clearance. Strict JSON/profile refusal
would mean unassessed under this bounded contract, not invalid IIIF everywhere.
The installed reader's accepted EOF does not certify strict wire framing or all
unexposed OS/TLS buffers; disk flush is not a power-loss durability guarantee.

**Next step.** Separately register an exact-label inventory/mapping question before
using the private canvas list. Preserve original label alternatives/missingness;
do not select a page by resemblance or guess an image URI from an ARK. Any later
pixel inspection needs an explicit known-source control question, history review,
source-specific budget and uncertainty record. This preparatory result does not
make a full historical encoder or a Voynich test ready.

## Bounded metadata outcome

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "status": "SUPPORTED_MANIFEST_METADATA",
  "primary": true,
  "complete_ledgers_identical": true,
  "metadata": {
    "version": 3,
    "raw_context": "http://iiif.io/api/presentation/3/context.json",
    "raw_root_label": {
      "en": [
        "add ms 21164"
      ]
    },
    "root_label_present": true,
    "raw_root_id": "https://bl.digirati.io/iiif/ark:/81055/vdc_100055986585.0x000001",
    "root_id_equals_requested": true,
    "shelfmark_marker": true,
    "marker_matches": [
      {
        "path": [
          "en",
          0
        ],
        "span": [
          0,
          12
        ],
        "literal": "add ms 21164"
      }
    ],
    "canvas_count": 177,
    "dimensions_complete": true,
    "rights_field_presence": {
      "rights": true,
      "license": false,
      "attribution": false,
      "requiredStatement": false
    }
  },
  "image_body_service_pointers_unselected": true
}
```

Retained entity receipt (payload bytes, not source prose):

```json
{
  "path": "data/raw/external_manuscripts/E1067/retained_entity.bin",
  "retained_bytes": 647348,
  "sha256": "5da565c42843f01a1db8b0fb64b7edaec76eac41a3207f1d706d9aced7225c93",
  "termination": "eof",
  "eof_seen": true,
  "declared_length_matches": true,
  "explicit_read_calls": 86,
  "body_elapsed_seconds": 0.4047308000008343,
  "read_api": "HTTPResponse.read1",
  "normalized_incomplete_reads": 0
}
```

Owned qualification passed before the source request, including real installed
HTTPResponse.read1, header zero-read refusals, cap/overflow/EOF/length, late data,
error graphs, disk/short-write propagation, metadata type/order/missingness/limits,
both parser positions on failure/deadline/missing/disagreement/ledger/input faults,
and original whole tool-return checks. Exact frozen qualification counts and
fixtures remain in data/metadata/E1067_qualification.json and results/E1067/v1/.
Externally retained tool arguments/chunks confirm the reviewed execution context;

All raw/checksums/uncertainty/separate witnesses/frozen protocols/results/split-
exposure logs/28originalpartials/LFS/map/unread/refused/closed scopes preserved.
No native/protected text/image feature/statistic/model/role change, actual reviewer
collection, GPU/install/Azure/provision/reset/push/publication/contact. All children
ended/no pending view. Structural fit is not translation; no language, cipher,
key, sound, meaning, translation or decipherment is established.

# LR094 — Egerton747 manifest and the preselected control leaf

Completed 16 October 2026. Metadata only: no pixels, physical caption reading,
modern species identification or Voynich semantic association.

## Plain-language explanation

**Question.** Does the catalogue's digital link identify a precise leaf that
we could examine later as a picture-and-caption control?

**Approach.** Fetch the one explicitly linked metadata file, preserve its
original bytes, and independently check every listed leaf. Select the first
documented titled-plant leaf by its exact folio label, before looking at images.

**Finding.** The file loaded successfully and has one exact match for folio
106v. It supplies a direct image pointer and dimensions. This makes an image
inspection technically possible. It provides no transcription of the caption,
so the literal wording and its connection to a specific drawn object remain
to be checked.

**Limitations.** A correct file/folio link is not a correct reading or species
name. The source's image-use statement has a country qualification, which we
preserve without interpreting it as universal permission or a publication
clearance. No plant was chosen by similarity to Voynich.

**Next step.** Register a bounded inspection of this one already selected leaf.
Keep literal caption alternatives, object association and modern names separate.
If the writing remains unclear, retain that result instead of selecting a
different plant to obtain an apparent success.

## Acquisition and source statements

The single GET to the [owner-linked manifest](https://bl.digirati.io/iiif/ark:/81055/vdc_100058663072.0x000001)
returned HTTP200/application-json and 1,128,463 bytes. Its raw SHA256 is
`b3d45df72bd2bd8dbdfa15e6f94168c7af4aa21c11441f1e42c6c796d7eb5ac4`.
The response reports a last-modified date of 31 October 2024. The original
body, response headers, URL, UTC and checksum are retained; no claim to the
historical accuracy of the hosting metadata follows from the checksum.

This is IIIF Presentation3 metadata with 309 canvases and 309 image-body
pointers. There are no textual-body annotations or additional canvas
annotation pages in this particular file. The source states: “Public Domain
in most countries, other than the UK.” That statement appears at manifest
level and under usage terms. All per-canvas metadata is also retained. A
metadata declaration is distinct from an independently assessed legal status.

The unique label match is `f.106v`, zero-based canvas index219, with canvas
dimensions 4064×5899. The declared image body is a 706×1024 JPEG route; its
service pointers also report the larger source dimensions. These are metadata
values, not measured downloaded-image dimensions. The leaf was fixed by the
catalogue's start of its titled-plant range, not by its contents or resemblance.

## Readiness decision

| Evidence layer | Current status |
|---|---|
| Named manuscript / original catalogue link | Documented by LR093 |
| Actual manifest bytes and all canvas metadata | Acquired and independently checked |
| Unique exact folio106v selector | PASS, index219 |
| Explicit image/service pointer | Identified, not fetched |
| Source usage statement | Retained with its country qualification |
| Physical caption text | UNKNOWN |
| Individual caption-to-object association | UNKNOWN |
| Modern species identity | UNKNOWN |
| Qualified caption truth / native semantic anchor | NOT READY |

A separately scoped local image inspection is now operationally ready.
Caption-reading accuracy cannot yet be evaluated against independent literal
ground truth. Neither image availability nor the owner statement establishes
a Voynich reading, source lineage, general image license or publication rights.

## Correctness, preservation and closed budget

The [protocol](../experiments/LR094_EGERTON_MANIFEST_METADATA_PROTOCOL.md) was
registered before parser implementation and the one GET. Fourteen source-free
fixtures passed. The independent walker reconstructed every source canvas,
label, dimension, image/service pointer, root statement and target selection
from the raw JSON, without importing the producer parser. All comparisons
passed. It additionally retained every canvas's original metadata. This parser
is not claimed to cover arbitrary IIIF annotations; no unhandled additional
canvas annotations were present in the acquired file.

Original source bytes are under data/raw/external_metadata/LR094/. Derived
metadata, complete per-canvas supplement and audit are in results/LR094/v1/.
The source exposure is known-source DEVELOPMENT metadata only, not newly
opened Voynich text. No thumbnail/image/info-service/linked-license request,
retry, challenge execution, corpus admission or protected-text read occurred.
The acquisition and audit storage guards finished normally without physical
events. The one-request scope is CLOSED; a later image phase needs its own
fixed leaf/view budget. No GPU, Azure, installation, reset, contact or
publication was used. Sealing follows closed logs and freezes all new artifacts.

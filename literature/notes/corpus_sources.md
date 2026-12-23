_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Corpus sources and acquisition decisions

Verified 2026-09-19. Exact acquisition timestamps, URLs and SHA-256 hashes are in `data/metadata/download_manifest.json`; structured assessments are in `data/metadata/source_inventory.json`.

## Transliterations

| ID | Primary download | Alphabet | Status and lineage |
|---|---|---|---|
| ZL | [ZL3b-n.txt](https://voynich.nu/data/ZL3b-n.txt) | Extended EVA | Downloaded; Zandbergen's part of the Landini/Zandbergen effort, updated 13 May 2025. |
| IT | [IT2a-n.txt](https://voynich.nu/data/IT2a-n.txt) | EvaT | Downloaded; Takahashi's 1999 text through the Landini-Stolfi interlinear; June 2025 file maintenance. |
| CD | [CD2a-n.txt](https://voynich.nu/data/CD2a-n.txt) | Currier | Downloaded; Currier/D'Imperio, IVTFF conversion dated 2 February 2023. |
| FG | [FG2a-n.txt](https://voynich.nu/data/FG2a-n.txt) | FSG | Downloaded; Friedman's First Study Group via Reeds/Guy and interlinear conversion. |
| GC | [GC2a-n.txt](https://voynich.nu/data/GC2a-n.txt) | v101 | Downloaded; Glen Claston's voyn101 text; June 2025 file maintenance. |
| RF | [RF1b-e.txt](https://voynich.nu/data/RF1b-e.txt) | Extended EVA | Link verified; not downloaded. Combines ZL and GC, so is not an independent witness. |
| TT | [Takahashi's original pages](https://www.voynich.com/pages/) | EVA | Index verified; not downloaded. Distinct from the older IT extract. |
| LSI | [Stolfi release page](https://www.ic.unicamp.br/~stolfi/voynich/98-12-28-interln16e6/) | EVA | Historical lead; endpoint timed out. No verified full download. |

The [maintainer's history and download table](https://voynich.nu/transcr.html) establishes lineage. Coverage and shared editorial ancestry must be reported when measuring agreement. EVA letters are visual transliteration components, neither known phonemes nor assured manuscript glyph units.


## Rights

The [voynich.nu licensing section](https://voynich.nu/roadmap.html) explicitly places the transliterations linked from its tables under **CC0**, including the five downloaded files. This is a directly verified provider statement. Fonts, articles and third-party images have separate terms. Credit transcribers and maintainer despite CC0. The IVTFF document has the site's general permission to use material with source acknowledgement; a document-specific standardized license was not established.

Yale's [reuse page](https://www.library.yale.edu/policies/reuse) links its [open-access policy and FAQ](https://web.library.yale.edu/sites/default/files/files/faq_oatodigitalrepresentations_pdworks_21mar2012.pdf), allowing reuse of unrestricted public-domain collection images and encouraging attribution. The downloaded manifest has no top-level `rights` URI, but its metadata contains a generic copyright/site-license disclaimer. Preserve this distinction instead of assigning Yale images or catalog prose a CC0 label. The FAQ's harvesting limits describe an old service, not verified current IIIF throughput rules.

## Authoritative image inventory

The [Yale catalog](https://collections.library.yale.edu/catalog/2002046) identifies Beinecke MS 408. The [downloaded IIIF manifest](https://collections.library.yale.edu/manifests/2002046) uses Presentation 3 with Image API 2 services. Raw copy: `data/raw/metadata/yale_2002046_manifest.json`; parsed inventory: `data/metadata/yale_canvases.json`.

**213 canvases** include covers, edges and combined foldouts. This is not a count of manuscript pages or surviving leaves. Provider attribution is Yale University Library. Cite: *Cipher manuscript (Voynich manuscript). General Collection, Beinecke Rare Book and Manuscript Library, Yale University.* Add Beinecke MS 408, folio/panel, canvas ID and acquisition date for figures.

| Manifest label | Image/canvas object ID | Dimensions | Mapping issue |
|---|---:|---:|---|
| 1r | 1006076 | 2972 x 3766 | Transcription f1r. |
| 67r | 1006194 | 4972 x 3738 | Contains multiple transcription panels. |
| 68r | 1006196 | 7993 x 3828 | Foldout; panel mapping needs inspection. |
| 85v and 86r (foldout) | 1006231 | 7925 x 7268 | Rosettes spread; do not split by numbering alone. |
| 116v | 1006277 | 2686 x 3697 | Marginalia require separate annotation. |

Manifest-advertised f1r JPEG: `https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg`; original TIFF: `https://collections.library.yale.edu/download/tiff/1006076`. These URLs were inspected in metadata, not separately downloaded or pixel-verified. Read future URLs from the pinned manifest rather than assuming contiguous object IDs.

The [Beinecke collection page](https://beinecke.library.yale.edu/beinecke/collections/beinecke-cipher-voynich-manuscript) confirms high-resolution research access and links the [physical catalog](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.htm). The catalog provides collation and missing-leaf information but includes outdated/disputed historical interpretations. Keep its claims attributed. Its terminal-folio numbering also differs from current f116v usage and needs reconciliation.

## Multispectral images

[Lisa Fagin Davis's 8 September 2024 release](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/) links a [public folder](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig). It names ten imaged folios and permits viewing/downloading. It requests credit to The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology, plus Beinecke MS 408 and folio. No standardized license was established; no files downloaded. Keep raw bands separate from processed pseudocolor images. Mirrored show-through and facing-page offsets can mimic hidden writing.

## Next acquisition steps

1. Review folio/panel-to-canvas mappings, allowing many-to-many relations and crop coordinates. Start with f1r, an ordinary herbal folio, f67r, the Rosettes spread and f116v.
2. Fetch a small JPEG/service-metadata pilot into `data/images/`, recording SHA-256, bytes, dimensions, capture source and retrieval date. Defer bulk TIFF/multispectral acquisition until justified by an experiment.
3. Audit transcription disagreements against images before glyph labeling. Preserve uncertain spaces, alternatives, rare characters, marginalia and invalid-locus flags.
4. Follow the [IVTFF specification](https://voynich.nu/software/ivtt/IVTFF_format.pdf), format 2.0.1 / document 2.0.2 (8 July 2025), cached in `data/raw/documentation/`. Declare word-boundary and symbol-unit policies. `$H` is Davis hand, `$C` Currier hand, `$L` Currier language classification; these are attributed metadata, not linguistic ground truth.

No raster-image downloads, GPU training or Azure resources were used in this inventory task.

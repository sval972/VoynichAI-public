_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR083: an open herbal image route is available; exact plant truth is not yet secured

## Plain-language explanation

**Question.** Can we find a known illustrated herbal for testing whether a plant
picture can be connected to its written name, before trying this on Voynich?

**Approach.** Search institutional catalogues and inspect their descriptions and
actual image links. Keep a drawing's subject, a historical label's spelling,
and a modern catalogue description as different kinds of evidence.

**Findings.** Penn Libraries' LJS46 catalogue documents plant drawings with Latin
names and supplies public image files, including a master for folio 2r. The
catalogue does not identify that folio's specific plants or transcribe their
names. Its collection index also identifies LJS62, a fifteenth-century herbal
in the Dioscorides tradition, with an explicit catalogue and XML link.

**Significance.** We now have a working institutional delivery route, avoiding
the earlier low-resolution control's limitations. We still need a documented
name-to-drawing association; knowing that a book contains plant names does not
give us the answer for a particular picture.

**Limitations.** No image was downloaded or viewed. Neither physical caption
readability nor a species identity is established. LJS46's illustrations are
catalogued around 1520, later than Voynich's commonly discussed early-fifteenth-
century parchment date; this is preparation for an external development control,
not evidence of a direct historical relationship or a Voynich language.

**Next step.** Retrieve only the source-linked LJS62 catalogue/XML metadata in a
new bounded phase. Prefer its period-relevant known herbal if it supplies a
specific labelled entry. Register any later image acquisition and viewing
separately. No earlier native image budget is reopened.

## Attributed institutional information

The [LJS46 catalogue](https://openn.library.upenn.edu/Data/0001/html/ljs46.html)
describes an Italian illustrated herbal with later texts about Morocco. It
assigns Latin plant names and occasional Italian to folios 2r–53v and describes
110 colored plant drawings. It marks images/content public domain and metadata
CC-BY-4.0. The catalogue explicitly links folio 2r to web JPEG
`0266_0008_web.jpg` and master `0266_0008.tif` (listed 130.3 MB). This is a
delivery link, not a measured image resolution or certified caption.

The [collection index](https://openn.library.upenn.edu/html/0001.html) lists
Oversize LJS62 as an eastern Mediterranean fifteenth-century herbal in the
Dioscorides tradition, linking `/Data/0001/html/ljs62.html` and its TEI XML.
These are institution-attributed descriptions, not our manuscript reading.

## Acquisition and audit

Two fixed discovery queries were used; the Oxford query supplied no usable
retained item in the combined return. Two web-reader opens timed out. A
prospective, preserved delivery amendment allowed exactly those two catalogue
HTML URLs via verified-TLS HTTP; both returned 200 on their first direct
requests, without redirect. No remaining web opens/finds were used.

The raw index has 188,675 bytes (SHA256
`f7bd8b8bbd0fe8a03e53b332cd68fd3abdd075df3be5cce58cab2273b7079523`);
the LJS46 HTML has 200,000 bytes (SHA256
`24400de77af5642263279a0c324a11c62801c9df8b5d83e093e14f7ee6ed23ce`).
Both match declared Content-Length and end in a closing HTML tag. All original
web errors, source bytes, headers and receipts are retained. Selected web
representations are separately labeled and are not original HTTP copies.

The preservation audit verifies bytes, hashes, catalogue links and delivery
bounds; it is not independent botanical or palaeographic adjudication. No
images, native/protected text, model, software installation, GPU, Azure,

[Original scope](../literature/notes/LR083_open_labeled_herbal_control_scope.md),
[prospective delivery amendment](../literature/notes/LR083_raw_metadata_amendment.md),
raw acquisition.

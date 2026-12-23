_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR084: a high-resolution Greek herbal, without caption ground truth

## Plain-language explanation

**Question.** Does Penn's period-relevant herbal provide a usable route for
investigating historical plant labels?

**Approach.** Retrieve only its source-linked catalogue and XML description;
check their language/date, drawing locations, captions and image specifications.

**Findings.** The institution describes a fifteenth-century Greek herbal with
71 medicinal-plant drawings on folios 1r–10v, red captions and later notes.
Its XML explicitly links folio 1r to a 5,598 × 6,987-pixel master TIFF and a
1,442 × 1,800 web JPEG. No individual plant name or caption transcription is
provided by this metadata.

**Significance.** This is a concrete high-resolution external source where we
can test whether captions can be read and connected to drawings. It improves
source readiness, not our knowledge of any Voynich word.

**Limitations.** Dimensions are metadata declarations until the file is decoded.
Catalogue/XML descriptions come from the same institution, not independent
expert confirmation. The relationship of illustrations, captions, later notes
and main herbal text still needs inspection. Species identity and exact Greek
letter readings are not certified. Greek is the control's documented language,
not a proposal that Voynich is Greek.

**Next step.** Register a one-leaf high-resolution readability/association pilot,
fixed to the first catalogued plant-drawing folio, 1r. Record every visible
caption and uncertainty before looking up any plant name. Only after that
consider an independently sourced caption/entry comparison; never use a
plausible picture to fill unclear letters silently.

## Source assertions and acquisition

The [institutional catalogue](https://openn.library.upenn.edu/Data/0001/html/ljs62.html)
and [TEI metadata](https://openn.library.upenn.edu/Data/0001/ljs62/data/ljs62_TEI.xml)
identify the script as Greek cursive minuscule. They describe 679 chapters and
a contents list of 697, with attribution to Dioscorides, Galen and Isocrates;
these differing counts and attributions remain as catalogued. They locate
drawings at the beginning, a prologue at 11r and contents at 17r, with main
herbal text at 31r. Thus an illustration's location alone does not establish
a main-text chapter correspondence. Images/content carry a public-domain
mark; metadata carry CC-BY-4.0, attributed here to Penn Libraries.

Exactly two verified-TLS requests returned HTTP200, no redirect, 306,295 bytes
in total: catalogue196,502, XML109,793. Raw headers, bodies, hashes and times
are retained; the catalogue closes as HTML and XML parses with no DTD/entity
declaration. The source link selection and acquisition code were frozen before
delivery. Declared master dimensions are equal for the first folio and its
neighboring surfaces; no pixels were acquired or inspected.

The audit checks raw byte identities, response lengths, parsed metadata and
the source-derived image paths. It cannot certify handwriting or plant truth.
No searches, extra requests, protected/native data, model, GPU, Azure, software
storage guard clean. Metadata acquisition is complete; caption truth is not ready.

[Scope](../literature/notes/LR084_LJS62_metadata_scope.md),
selection freeze,
raw acquisition.

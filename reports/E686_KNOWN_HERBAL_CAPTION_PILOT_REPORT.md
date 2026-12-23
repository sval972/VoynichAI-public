_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E686: a usable image, but still no independently secured plant-name pair

## Plain-language explanation

**Question.** Can a high-resolution page from a known medieval herbal give us
a reliable drawing-and-name example for the botanical strategy?

**Approach.** Fix the first illustrated leaf of Penn's Greek LJS62 before seeing
it. Download its original scan, verify the file, and inspect exactly one page
overview and four fixed crops. Record visible labels before any plant-name
lookup, retaining unclear letters and uncertain associations.

**Findings.** The scan is sharp enough to examine individual ink strokes. We
distinguish eight plant-drawing groups and record 17 candidate writing clusters.
Some writing is beside roots, some is split across a drawing, and darker notes
surround one plant. I cannot confidently transcribe any complete caption from
these fixed views without filling uncertain letters using prior knowledge.
No plant species is assigned.

**Significance.** The high-resolution source route now works. The missing piece
is an independently checked caption reading and its relationship to a plant,
rather than merely more image pixels. The split writing also shows why “the
word underneath a picture” may be an unreliable automatic pairing rule.

**Limitations.** This is one primed AI observer on one fixed external leaf,
not an expert judgement that the writing is unreadable. The known Greek genre
and language were already supplied by the catalogue. The apparent drawing
groups and writing clusters are operational observations, not certified
segmentation, original/copy dates, plant identities or historical names.
Nothing here assigns meaning to a Voynich word or favors Greek for Voynich.

**Next step.** Keep the image and uncertain readings, close this leaf's viewing
budget, and require a published entry-level transcription/identification before
using a historical drawing as known-answer botanical evidence. Do not search
for the most plausible plant to repair a difficult label. Other research can
continue without treating this unavailable semantic anchor as established.

## Source and fixed observations

The institution's [LJS62 catalogue](https://openn.library.upenn.edu/Data/0001/html/ljs62.html)
identifies a fifteenth-century Greek herbal and supplies the first folio's
master. The one request returns HTTP200 with **117,410,504 bytes**, SHA256
`9a00f053a1c9b80be9b8178cc71ee5eb1048d65537335cdfad5da72f818f945e`.
There is no redirect or retry. The primary frame decodes as RGB5598×6987,
matching the source metadata. A second RGB128×160 reduced frame remains in the
unaltered TIFF but is not viewed.

The eight observed groups are arranged roughly as four pairs. Shapes include
divided leaves, radial leaves/spikes, thin stems with round terminals, a broad-
leaved plant with a large root, heart-like leaves, oval leaves and lobed leaves.
These descriptions are not species diagnoses. Red/brown writing and darker
annotations are visually distinguishable; their chronology and authorship are
unknown. Purple marks cross parts of the page. Several writing clusters extend
around stems or roots, so spatial adjacency alone does not resolve their extent.

All 17 tentative clusters retain null complete readings. For example, C11's
unverified observer candidate is `ἀρ[κ/ξ/?]ιον?`; it is **not** normalized to a
known plant name. Others preserve only possible endings or complete illegibility.
No external name lookup occurs and no caption is selected for one. The frozen
ledger preserves approximate position references, associations and reasons for
uncertainty, without creating extra extraction boxes or crops.

G1 source/dimensions/fixed-pixel checks **PASS**. G2 complete confident observer
caption **NOT MET**. G3 some spatial associations **SUPPORTED**, without species
or exact inscription boundaries. G4 independent transcript/species truth
**NOT ASSESSED**. These gates concern this pilot, not the whole manuscript or
botanical approaches generally.

## Preservation, correctness and format repairs

Eight crop-geometry fixtures pass. Each crop preserves native source pixels;
the independent checker reconstructs every RGB byte by explicit source-row
addressing and verifies PNG round trips. The overview is explicitly resampled
to a maximum2048side and never treated as a native-resolution measurement.
The four mechanically fixed quadrants have approximately5%total overlap on
each internal dividing axis. No content-based crops, enhancement, OCR, image
generation, retouching or additional source image is used.

The original preparer failed an unnecessary single-frame TIFF assumption.
Its code, clean physical guard and empty output directory remain unchanged.
Additive V2 selects the source-declared primary frame and successfully creates
all five images, but manifest serialization fails on TIFF's exact rational
DPI metadata. The PNGs are retained. V3 independently verifies those existing
pixels and serializes DPI as exact integer numerator/denominator pairs; no
image is regenerated to change a result. The narrative V2 note incorrectly
stated reduced-frame dimensions160×200; a preserved clarification gives the
actual128×160. No source or scientific selection is changed by these repairs.

All failures are logical adapter/metadata issues, with no Disk154/NTFS140
events. The transfer took about7.2worker seconds; preparation and verification
took seconds. Every source, derivative, hash, freeze, view receipt and failure
is retained. Pixel verification shares Pillow's TIFF decoder and cannot
independently authenticate physical ink, caption readings or botanical truth.
The observer ledger freezes before any possible future lexical lookup.

No Voynich/native protected pixels or text, language-model fitting, GPU, Azure,
Morgan/Vienna/native optical budgets remain closed. This fixed leaf is also
closed without adaptive crop/leaf/name rescue.

[Protocol](../experiments/E686_KNOWN_HERBAL_FIRST_LEAF_PILOT_PROTOCOL.md),
observer ledger,
source/pixel manifest,
view receipt.

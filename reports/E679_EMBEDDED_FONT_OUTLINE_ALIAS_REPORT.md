# E679: one exact documentary font alias, without answer fitting

## Plain-language explanation

**Question.** Is a sign that failed our same-font table join actually stored
twice with different codes in two embedded fonts of the same paper?

**Approach.** Extract the original two font programs and inspect every used
table unit. Resolve each encoded unit to its actual font glyph. Compare the
exact drawing commands and widths, without visual similarity thresholds or
German answers. Keep empty/unequal glyphs unresolved.

**Findings.** All95used units have qualified mappings to font glyphs. Across
276cross-font pairs, one has identical nonempty outlines and metrics: font25
byte3dand font84CID0020. These are the two documentary encodings relevant to
the chart's ni.181pairs have unequal outlines;94involve empty outlines and
are retained without automatic aliases.

**Significance.** We can now justify one missing link using source typography,
rather than its effect on answer agreement. This repairs a documentary encoding
obstacle. It does not discover a cipher value, prove manuscript glyph identity,
or say anything about Voynich signs. The old key and reader results are unchanged.

**Limitations.** This is exact program-outline/metric identity under declared
PDFencoding rules. Font hinting/raster pixels may still differ. Full PDFstandard
delivery failed because the documentation PDF was too large; the primary search
excerpt and local data-selection rules are preserved. No image comparison or
new crop was used. The three umlaut-label gates remain unqualified.

**Next step.** Register a new supplied-table join using only this qualified
alias, then freeze its output and reader lattices before another answer check.
Keep the original76-entry relation and E678outcomes as separate controls.

## Exact source and comparison accounting

|Item|Count|
|---|---:|
|Embedded font programs|2|
|Original font program bytes|34536|
|Used font25units|92|
|Used font84units|3|
|Qualified unit-to-glyph mappings|95|
|Empty qualified glyph programs|2|
|All cross-font unit pairs|276|
|Nonempty exact program-outline/metric pairs|1|
|Unequal outlines|181|
|Pairs involving an empty outline|94|

The accepted documentary pair is `(font25,raw3d)`and`(font84,raw0020)`.
The remaining font84units0069and0003are not merged into any font25unit.
In particular0003has an empty outline, but is not automatically dropped or
promoted to a cipher-space/plaintext value. Original fontobjects/rawbytes,
all source-cell references, glyph indices and raw drawing records remain saved.

Font25is a namedWinAnsiTrueTypefont; actual WindowsUnicode(3,1)cmap records
select its glyphs. Unicode is used only as an encoding selector, not a visible
sign or plaintext interpretation. Font84is an Identity-HType0font with embedded
CIDFontType2and explicit IdentityCID-to-GIDmap. Its ToUnicodevalues do not decide
glyph identity. Both font names remain insufficient evidence for an alias.

Canonical drawing commands retain point/contour order. Only the intrinsic
units-per-em conversion is applied, using exact rational values of parser
coordinates. No fitted translation/rotation/scale, tolerance, contour reversal,
reordering or overlap removal. Normalized TrueTypeadvance/leftsidebearing and
actual PDFdeclared widths must also agree. Missing components cannot silently
turn into empty outlines. The qualified pair passes every declared equality.

## Qualification and audit

Eighteen pure fixtures and2048seed679artificial pairs test exact equality,
intrinsicemscaling, changedcoordinates, width/metric differences, missing or
conflicting maps, CIDunits, emptyglyphs and no affine fitting. The first runner
uses known constructed variants as its oracle; its comment overstated code
independence. A separately preserved checker reconstructs all2048raw questions
from the frozen seed and verifies every canonical fraction/status without
importing the producer canonicalizer/comparator. All checks pass. Two additional
PDFadapter fixtures test indirect-array resolution and JSONmetadata retention.

The original source framer copied both embedded fonts but failed when a CID
width-array reference was not dereferenced. A dependent comparison attempt
failed closed because no unit freeze existed. Both failures and partial bytes
are retained. AdditiveV2uses PDFdictionary indexing for the same width/default
objects, with new output directories and unchanged scientific gates. The copied
font bytes in failed and successful paths are identical. This was a logical
adapter error, not a physical disk event; orchestration now checks dependency
success before launching the next stage.

Independent source audit re-extracts original PDFfont bytes, maps every used
unit through actual font tables, and manually expands component references
using recording operations. It imports neither producer mapping/canonicalizer
nor comparator. Exact command/metric fractions and every one of276pairs are
rechecked. Shared externalpypdf/fontToolsparsers/drawing primitives are disclosed.
Selected localruntime files and sourcefont/unit/comparison outputs are hash-frozen.
P1allunitretention/P2exactaliasgates/P3noanswerorvalueinference pass.

Technical planning preserved2queries/2opens, including the Adobe22MBdelivery
failure. One unused documentation-open slot is closed. No font/data download,
new source/image/nativeprotected exposure, model/decoder run, key extension,
install, GPU/Azure, contact/publication or reset. All short guarded CPUstages
have clean physical storage checks. E676visual budgets remain closed.

[Protocol](../experiments/E679_EMBEDDED_FONT_OUTLINE_ALIAS_PROTOCOL.md),
all comparisons,
[independent audit](../results/E679/v1/independent_audit.json),
[fontTools recording documentation](https://fonttools.readthedocs.io/en/latest/pens/recordingPen.html),
[primary PDFstandard reference](https://opensource.adobe.com/dc-acrobat-sdk-docs/standards/pdfstandards/pdf/PDF32000_2008.pdf).

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E851 — Botanical PDF/XML metadata coherence

19 October 2026. CLOSED. Registered e16e464d8; qualified frozen release
57f652a84 preceded all actual PDF/XML parsing. No network or document pixels.

## Plain-language explanation

**Question.** Before viewing this known botanical book as a possible model control,
do its PDF pages and the accompanying scan inventory describe a coherent file?
This checks whether we can plan a fixed page review without guessing offsets.

**Approach.** We preserved the E850 originals, compared all PDF page counts and
boxes using pypdf and Poppler, and compared every XML leaf record using two
separate implementations. We tested the software on synthetic files first.

**Finding.** Both files contain 229 page/leaf records, matching the earlier
catalogue assertion. The PDF geometry implementations agree within the frozen
0.0051-point tolerance; the XML implementations agree exactly on their complete
parsed projections. The XML lists unique integer leaf numbers 0 through 228.
It labels index 5 as Title and the other 228 records as Normal.

**Limits.** Agreement does not prove that XML index 5 is physical PDF page 6.
It also does not settle whether the book is dated 1787 or is Volume 3 published
in 1790. Those are separate physical questions. The PDF and XML derive from
the same digitization, so they are not independent witnesses to botanical truth.
No plant identity, picture-to-word link, language, key or translation follows.

**Next.** Register a fixed physical review of PDF pages 1–8 to inspect the title,
volume and date and record any plate/label visibility in that window. Do not
extend the window or choose a species to fit a Voynich drawing. A later fixed
known-source control must establish its own label and image evidence before
model setup or native use.

## Scientific results and frozen gates

P0 PASS_SCOPED_PROVENANCE, 434 selected bindings freshly checked.
P1 PDF_XML_METADATA_ONLY. P2 COUNTS_COMPARE_ONLY_ALIGNMENT_UNVERIFIED.
P3 NO_TEXT_PIXELS_EDITION_PLANT_MODEL_NATIVE.

All four predictions pass: PDF count229, XML count229, PDF geometry agreement,
XML projection agreement. Complete producer/reference arrays remain in
results/E851/v1/run and independent_audit.json; no pages were filtered.
First PDF page is 612×792 points; displayed pages2–8 are 366×627 points with
rotation0 and UserUnit1. Coordinate ranges over all pages are lower-left0,0,
upper-right x366–612/y627–792; MediaBox and CropBox remain separate arrays.
No exact pixel count or crop decision is inferred from rounded reference values.

XML pageType frequencies are Normal228/Title1, no unknown/multiple/nested/missing
pageType cases. First8 XML records lack pageNumber elements; no global printed
page-number claim is made from that display. XML parsed values follow parser
entity/EOL normalization; original raw bytes/checksum remain authoritative.
ET and minidom share Expat, limiting implementation independence. Cross-software
agreement is not external expert verification or physical alignment proof.

## Correctness, provenance and operations

59 source-free cases, three actual Poppler/pypdf/ET/minidom fixtures (20/21/22
pages), complete source-refusal case, deliberate geometry corruption refusal,
four injected driver cases and three additional same-command failed/missing/
timeout cases passed before actual source. Five actual strict-byte recorder
cases and three real success/failure/timeout process controls passed.
Qualification v1 exposed a test-injection filename mismatch: the intended
failure was never injected and the assertion rejected the test. Original code,
fixtures and failed guard are preserved; additive v2 and same-command checks
fully qualified before the source run. This was not an actual-source P0 partial.

Freeze binds402 project artifacts and64 selected runtime files, including the
complete selected pypdf implementation, both Python executables, XML modules
and Poppler executable; not a complete OS/native-dependency inventory.
Four git-show byte comparisons establish the registration commit. Original
independent final ran once, then one 6352-scalar ASCII summary was
displayed COMPLETE with paired exclusive intent/return. No shortening, second
display, source retry or parameter rescue occurred. The small reading-recorder
call used direct base Python; no separate storage guard is claimed for it.
Actual pipeline/final/prepare guards report no Disk154/NTFS140 stop events;
all owned children ended. This is not a global storage-health guarantee.

Raw sources remain E850/book.pdf SHA256
9470222a4ef0123c0fe3b8dabee6214c49f42494f2f00e9fc016123b01af4b3f and
E850/scandata.xml SHA256
26a4ad04872d88dbc36073d57b4980cf43ae9e603916fb5fc99c7104373fea5d.
No PDF content extraction, rendering, OCR, image decode, model installation,
weights, inference or native protected body/features/statistics/holdouts were
raw-frame uncertainty and unlocated examples UNKNOWN remain. Eleven actual
historical P0 partials are unchanged. Raw ignored artifacts remain local with
hash bindings; no clone availability claim. No push/contact/Azure/reset.

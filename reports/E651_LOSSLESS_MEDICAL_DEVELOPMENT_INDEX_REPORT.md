# E651: a lossless medical development-source index

## Plain-language explanation

**Question.** Can we make the medical text usable for controlled research while
keeping every editing and word-boundary choice visible?

**Approach.** Assign the entire work to development before counting words. Mark
the header, software page markers, provisional words, numbers, punctuation and
spaces. Keep their exact original positions so the whole file can be rebuilt.
Preserve spelling differences and accents rather than silently merging them.

**Findings.** The index covers all 3,702,592 original bytes with
763,320 spans. Its declared word rule yields 363,618 word
candidates and 36,948 distinct literal forms. Independent checks
confirm complete byte coverage, every span's type and the inventory arithmetic.

**Significance.** We can now prepare a source-specific medical vocabulary or
known-answer control without losing the link to the original text. This helps
address the narrow genre coverage of our earlier biblical vocabularies.

**Limitations.** These are computational word candidates in one modern digital
edition, not certified medieval word boundaries, plant names, physical letters
or a Voynich reading. This whole work is development material; related versions
cannot be independent test sources. Original edition/cleaning/accuracy/rights
uncertainties remain. Existing fitting vocabularies and all native results stay.

**Next step.** Separately register explicit orthographic views and coverage
controls before using any of these words for fitting. Retain removed marks and
unsupported characters in conversion ledgers. A new medical-source control can
test robustness; it cannot identify Voynich's language by itself.

## Exact scope and view

Source version JK009278-ara1, SHA256 `7cd5618a5ee2c8a195fa552a46d46da333803671fe21227585981323ef371862`. Entire work role
`EXTERNAL_DEVELOPMENT_ENTIRE_WORK` is frozen before the new lexical inventory.
Prior opening web excerpt/framing exposure remains. No validation/final work is
created or opened; no source version is merged or replaced. This admits the
exact bytes for private source-development work under recorded limitations,
not a new active dictionary or an independently verified historical transcript.

WORD starts with a Unicode Letter and continues through Letters/Marks; internally
supported U+200C/U+200D are preserved and flagged. Tatweel and combining marks
remain literal. All scripts are retained. No NFC/NFKC, case conversion, spelling
repair, mark deletion or inferred word joining. This is deliberately distinct
from E063's named orthographic views; no old tokenization changes silently.

PageV.../ms... recognition uses fixed exact patterns and explicit Unicode word
boundaries. Continuation tildes do not license repairing words across lines.
Unrecognized strings, punctuation, numbers, orphan marks and controls remain
explicit. All offsets refer to original UTF-8 bytes, not codepoint positions,
printed page coordinates or actual manuscript glyphs.

|Span kind|Count|
|---|---:|
|NUMBER|1178|
|OTHER|367836|
|SOURCE_HEADER|1|
|STRUCTURAL_CONTINUATION|28465|
|STRUCTURAL_MILESTONE|1216|
|STRUCTURAL_PAGE|1006|
|WORD|363618|

Body codepoint inventory has 68 distinct codepoints;
WORD inventory has 36. These include representational
and editorial distinctions; neither number is an established letter/phoneme
inventory. Word-flag occurrence counts: {}. Flags may overlap.
Literal type frequencies/first original byte offsets remain in the compressed
word-type index, with full source support in the span file.

Python runtime and Unicode 15.1.0 are recorded. The definition
may yield counts different from the source catalog's token/character labels;
those original labels are preserved and are not silently replaced or interpreted
as checksums of our tokenization. All new counts describe only this declared view.

Post-freeze exploratory concordance: WORD+NUMBER span counts total
364,796, numerically matching the retained catalog
LENGTH 364,796. WORD-only character count
1,592,820 does **not** match CLENGTH
1,594,070; retain that initial mismatch. One explicitly
recorded follow-up adds the 1,250 NUMBER codepoints:
1,594,070, agreement True.
Neither comparison was a frozen prediction. No tokenization was altered to
obtain agreement, and numeric totals do not prove identical provider boundaries,
source accuracy, historical spelling or semantic correctness.

## Scientific verification and execution

Sixteen fixtures pass, covering multibyte offsets, composed/decomposed forms,
mixed scripts, joiners, orphan marks, line endings, literal/embedded/near-miss
markers and deliberately deleted/mutated index records. All 1,000 seeded
source-free strings/20,502 spans pass independent typed-property,
byte-coverage and inventory checks before source indexing.

Full source outputs freeze before a separate streaming audit. It imports neither
the index producer nor its summary collector. Contiguous exact byte spans cover
the entire file; all types, literal frequencies, first offsets, flags and both
codepoint inventories independently agree. No dropped byte, hidden exclusion or
partial vocabulary is labeled complete. Source index producer20.94s,
independent source audit13.31s. The full source phase starts after
E650's timed-search output freeze; no new long GPU/Azure run.

All four main and two supplemental monitored stages terminate cleanly without
physical disk errors. Exact
raw source, edition metadata, earlier failures, native/protected text and closed
image gates remain. No fitted model, new native feature, language ranking,
translation, publication/contact or reset.

[Protocol](../experiments/E651_LOSSLESS_EXTERNAL_MEDICAL_INDEX_PROTOCOL.md),
source audit,
source roles.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR076: a concrete medical-text metadata lead is identified

## Plain-language explanation

**Question.** Can the project's published metadata identify an actual medical
work, after its older search website failed to provide a record?

**Approach.** Follow the release's explicit metadata link, preserve the complete
catalog file and look for two fixed spellings. Keep all matches and distinguish
author identity from a name appearing elsewhere in a record.

**Findings.** The catalog contains two digital versions of Ibn Baytar's
Jamic Li Mufradat, plus another work by that author flagged as uncorrected OCR.
Nine name matches include unrelated authors/editor mentions; three records
belong to the selected author. These are metadata leads, with no book text yet
acquired or admitted to the experiment.

**Limitations.** A catalog flag is not a measured accuracy guarantee. Two versions
of the same work are related resources, not independent historical samples.
Edition details refer to modern publications; they do not date manuscript ink.
This gives no evidence that Voynich is Arabic or that a particular plant is named.

**Next step.** Register source-specific acquisition/quality checks for any chosen
version before building a genre comparator. Preserve version differences, markup,
editorial material, uncertainty and future splits. Current dictionaries stay fixed.

## Documented candidate records

The primary index identifies:

- `0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1`
- `0646IbnBaytarAndalusi.JamicLiMufradat.ShamAY0034792-ara1`

Both carry Arabic language metadata, literal uncorrected_OCR=False flags and
edition strings mentioning Beirut, Dar al-Kutub al-Ilmiyya and2001. Their literal
status values are pri/sec; no vetted-quality interpretation is inferred. A third
author record, TafsirKitabDisquridus.AOCP20251104069-ara1, has an empty edition
field and uncorrected_OCR=True. All exact fields and other hits are retained.
[Primary metadata index](https://github.com/OpenITI/RELEASE/blob/master/metadata/OpenITI_metadata_2025-1-9.tsv).

The label2025-1-9 is retained as a source filename, not interpreted as January9.
The mutablemaster route is bound to exact received bytes rather than called an
immutable commit. No source body, token frequencies, word inventory or language
score is computed. General project license/provenance warnings remain as
documented in LR075; item-level body/edition checks still precede admission.

## Access, parsing and preservation

Three substantive web opens, zero web finds/searches. The11.5MBadvertised
file exceeds the web reader's4MBlimit. A prospective technical amendment permits
one ordinary logical fetch with at most two standardHTTPSredirect hops; the
record contains the actual302/200requests, verifiedTLS, headers and full bodies.
No retry, guessed path, authentication or access-protection bypass.

Complete metadata body12,092,756bytes, SHA256
10a025fcfc1bf96d218096f0dfe1d9416f9ff277f092c42622cb012cc4da2a61.
There are14,107metadata records, not distinct works. Two local literal,
case-insensitive find patterns are used; no diacritic folding or normalization.

The first parser's strictCSVquote interpretation failed. Its seven fixtures and
failure remain. A framing check finds exactly27raw-tab fields on every physical
record. A separate v2 parser treats quotation marks as literal cell data and
preserves all cells/duplicates. All eight v2 fixtures pass. Independent literal
tab splitting checks every record and all nine matches, sharing neither the
production parser nor itsCSVquote handling. No source byte is repaired/replaced.
The first candidate-registry preparation also stopped on a schema assumption:
author_from_uri contains a spaced display name, not the compact author ID.
The v2 finalizer uses the explicit version-URI prefix; source fields, the failed
finalizer and all earlier files remain. No corpus admission occurred.

All successful guards are clean; the parser failure is not a physical disk
error. No native/protected/image/PDF/book-text exposure, corpus admission, GPU,

[Scope](../literature/notes/LR076_explicit_OpenITI_metadata_index_scope.md),
candidate registry,
all matching records.

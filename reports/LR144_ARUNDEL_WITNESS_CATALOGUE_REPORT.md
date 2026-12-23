_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR144 — Exact catalogue lead returned; frozen context selector missed it

## Plain-language explanation

**Question.** Can the British Library identify the separate Arundel manuscript
used in Rose's partial shorthand edition and provide a public digital pointer?

**Approach.** Two fixed institutional searches, followed by at most one record
open if its title and shorthand context passed a rule frozen before searching.
The rule expected a few specific shorthand terms. Empty and error outcomes
were tested before any real search.

**Finding.** The search returned the exact Arundel MS165 record header. Its
description names a work about the notarial art in different Latin wording.
That wording did not match the frozen context list, so no candidate qualified
and no record was opened. This is a false negative of the chosen selector,
not evidence that the manuscript or treatise is absent.

**Limitations.** The useful description is still a search rendering. Its
folio/date/language claims have not been checked by opening the catalogue or
viewing the original. Rose's claim that this copy depends on Oxford stays a
reported relationship; it is not independent corroboration. No rule or complete
word encoder was recovered.

**Next step.** Separately register a direct metadata inspection of the literal
returned record. Freeze identity and public-pointer gates around this new lead
before opening it. Preserve LR144's failed selection unchanged; no repeat search
or retroactive pass. Any manuscript-image reading requires a later registration.

## Registered execution and interpretation

Registration `9f787facc`; qualified code/reference freeze `3e4a0cbef`.
One managed web.run call containing both fixed queries returned12candidate
headers in complete-header format. The first is the
[British Library Arundel165 record](https://searcharchives.bl.uk/catalog/040-002039448).
Its title passes the exact-number condition, but its text lacks the fixed
shorthand/ars-notaria/ars-notoria/incipit alternatives. All other headers also
fail the frozen selector. Selected[]; zero record opens, clicks, finds, additional
queries, ordinaryGETs, downloads, image/PDF/original-manuscript views or OCR.

The first search block calls item5 “De arte, quæ dicitur notaria, libellus”,
lists its start as fol.100.b, and gives “Preciosa anima philosophorum” as the
incipit. Those are source-reported metadata, not a manuscript transcription.
The next-item start does not establish the treatise's endfolio. Descriptive
dating distinguishes the first two items from the rest; the wider structured
date range must not be assigned to the treatise as a precise date. Structured
English/Latin entries are whole-record metadata, not a newly established
historical language or Voynich language. A blank digitised-content field and
generic access advice in a search return do not prove worldwide unavailability.
An unresolved archival identifier is not a qualified page-delivery URL.

Complete actual tool result, arguments, UTC and candidate block offsets are
preserved in literature/notes/LR144/. This is a managed search representation,
not raw origin HTTP bytes or a complete original catalogue/manuscript. Incidental
search descriptions of other manuscripts/lists remain in the raw return and
are not adopted as new rule evidence. No per-query counts or absence inference.

## Checks and preserved scope

89finite source-free checks covered wrappers, exact title/number/context/host/
port/PDF exclusions, parsers, first-selection order, error stops, plans, spans
and gates. Four actual synthetic-root prepare/final-audit drivers exercised a
positive pointer, no results, partial headers and a blocked opened record.
No driver contacted a source. These checks establish finite software behavior;
they do not show the lexical selector is adequate for Latin descriptions.

The unchanged final checker passed132bindings: P0PASS_SCOPED_PROVENANCE,
P1NOT_READY/P2NOT_READY, one managed call,12headers, zero opens/record anchors.
Its zero record anchors reflect the unopened branch; it does not authenticate
external historical review. Required guards ended0 with no Disk154/NTFS140.
No child stage remains active. Final audit used an OP_ guard tag and did not bind
its own live log.

LR144 closes this exact search/selector scope. E799's local pre-HTTP failure,
negative-final qualification gap and v2/v3 preservation records remain intact;
no failed Bandini/SLUB/JSTOR/Haines/Oxford or Archive-Mentz route was reopened.
R/O/a/Florentine sources remain distinct. No native/protected/DCS/CATMuS/global
dictionary body or original manuscript image, no actual key/language/translation
or decipherment. Local CPU only; no cloud/reset/push/publication/contact.

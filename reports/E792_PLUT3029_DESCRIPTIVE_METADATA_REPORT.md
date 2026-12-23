_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E792 — Catalogue lists Aristotelis Ars Notaria within Plut.30.29

17 October 2026. CLOSED. Registration `72bb0b041`; code freeze `7579eb1ed`,
before the single request. P0 scoped provenance PASS; catalogue metadata only.

## Plain-language explanation

**Question.** Does the modern shelfmark lead supply descriptive evidence about
the volume's contents, particularly the shorthand work reported by Rose?

**Approach.** Registered one metadata request for the literal record pointer.
Qualified and froze source selection, metadata parsing and a separate checker
before fetching it. Preserved exact response bytes, checksums and process logs.
After the independent audit ended, read only the registered descriptive fields.

**Finding.** The record repeats `Plut.30.29` and its geomancy title. Its contents
field explicitly includes `XVII. Aristotelis Ars Notaria; Aristoteles;
{IT:FI0100_Plutei_30.29_0016}`. This gives a specific catalogue component lead,
stronger than numeric shelfmark agreement alone. `dmrecord` is string `"607275"`,
numerically equal to the requested integer pointer. The date range is reported
as `1201-1300`. The manuscript itself has not been inspected.

**Limitations.** A catalogue attribution to Aristotle does not establish
authorship; Rose's historical heading and disputed attribution remain distinct.
The old-to-modern shelfmark mapping is still UNVERIFIED. A catalogue entry does
not establish text identity, physical survival, legibility, complete figures,
verb rules or a usable word encoder. Contents numbering is irregular and repeats
VI; the source is preserved without correction. No language, actual key,
translation or decipherment is established.

**Next step.** Register a bounded lookup of the exact component identifier as
an explicit operational hypothesis. Its surrounding braces belong to the
catalogue's contents syntax; removing them for an identifier query must be
declared, not silently treated as a literal object URL. Any follow-up remains
descriptive metadata until separately admitted page/image evidence is available.

## Actual source and observations

One exact unauthenticated GET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/plutei/607275/json`.
HTTP200/application-json, complete 3,003-byte entity, exact resolved URL, identity
encoding. Retained source `data/raw/external_methods/E792/00_entity.bin`; full
SHA256 is in its receipt, independent audit and seal. Empty error graph retained
separately. No redirect, retry, credentials, cookies, proxy, range request or TLS
change. Parent elapsed time and all owned PIDs are in `results/E792/v1/run/`.

P1 **COMPLETE_JSON_ENTITY_ONLY**; P2 **DESCRIPTIVE_METADATA_SCHEMA_ONLY**;
P3 **EXACT_LOCATOR_METADATA_ONLY**. This identifies catalogue metadata, not the
historical witness. No source/admin/config field was interpreted as a command,
general access permission or provenance guarantee.

The registered post-audit reading covered title, subjec, descri, relati, source,
creato, contri, date, datazi, rights, dmrecord and find exactly once. The preserved
reading log is `results/E792/v1/manual_field_reading.json`, with source hash and
the terminal audit prerequisite. Descri and contri are empty objects, not empty
text supplied by us. Source is a 1,384-character contents string. It contains 18
pipe-separated entries in raw order, with displayed numerals
I, II, III, IV, VII, VI, VIII, IX, X, XI, XII, XIII, XIV, XV, XVI, XVII, V, VI.
The target is entry index 15, not a re-sorted or renumbered seventeenth position.
The duplicate VI entries retain separate identifiers ending 0006 and 0018.

The catalogue names Hugo Satiliensis in creator metadata, gives a Bandini Tomus2
catalogue reference and source suffix `{{55}}`, and reports `rights` as
`CC BY-NC-SA`. These remain attributed metadata, not an adopted authorship for
every component, a resolved page reference or a new permission conclusion.
The date field enumerates 1201 through 1300, while datazi summarizes 1201-1300;
this is a catalogue date range, not 100 independent dated observations. Find is
`607276.cpd`, retained separately from requested pointer607275. No sibling ID
was substituted, no catalogue reference followed and no component opened.

Literal casefold phrase indexing finds one `ars notaria` occurrence in source,
zero `ars notoria`, and neither phrase in title. Descri is not a scalar string.
Phrase occurrence is catalogue wording, not semantic verification or an OCR
reading of the manuscript. Raw fields/empty structures/types/order remain intact.
Historical R/O/a/Florentine witnesses and editorial readings remain separate.

## Verification and exposure

`results/E792/v1/independent_audit.json` reports
**PASS_SCOPED_DESCRIPTIVE_METADATA_RECORDS / PASS_SCOPED_PROVENANCE**: 80 frozen
bindings, one network start, 3,003 entity bytes, independent source-pointer/URI/
schema/typed-relation/phrase-index reconstruction, chronology, guards and owned
process completion. All completed guards ended zero without Disk154/NTFS140 or
a stop reason. The manual reading followed the terminal audit, with its own
explicit; no external peer review or independent human reading is claimed.

Before source: 12 selection, ten URI, 14 metadata, 30 HTTP, 22 body, six synthetic
scheduling/stop and two path controls passed. They cover booleans, unsafe/sibling
pointers, leading zeros preserved, wrong dmrecord, missing fields, phrase spacing,
deep/duplicate/nonfinite/invalid-UTF8/BOM/oversize JSON and lone surrogates.
Unchanged process/retention components and their controls are reused by hash;
finite fixtures are not universal wire-framing certification.

All new exposure is catalogue DEVELOPMENT, including its reported Latin titles.
Zero manuscript body/OCR/vocabulary/image/native/protected/DCS/CATMuS/global
dictionary requests. Provider documentation mentions server-side OCR-presence
and file-size checks within the metadata method; no client text body was fetched.
Validation/test holdouts remain closed and prior exposure qualifications remain.

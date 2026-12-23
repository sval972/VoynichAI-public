_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E798 — Candidate scan found; frozen volume-hint gate remains unready

17 October 2026. CLOSED; fixed direct Bandini metadata lookup family closed by
registered no-qualified-lead rule. Registration `5ed7ace97`; freeze `d84e43c6f`.

## Plain-language explanation

**Question.** Can the digitizer's direct catalogue interface identify a scan of
the cited Latin catalogue and explicitly support volume two?

**Approach.** Registered two exact catalogue queries, then at most two metadata
requests selected by fixed title/volume-priority rules. Qualified and froze the
producer, separate checker and bounded reader before requesting data. Preserved
all original responses and read the complete derived ledger after the audit.

**Finding.** The first query returned zero records; the second returned seven.
The first selected holding names Tomus2 but also Tomus1 in the same title, so it
fails the frozen no-other-volume-hints gate. Its metadata lists a9,992,965-byte
PDF and checksums. The second selected holding describes an Italian catalogue
dated1778, not an established volume-two Latin scan. No PDF was downloaded.

**Limitations.** The first title may combine a series description with an
individual volume, but that interpretation is unverified. A metadata hint is
not the visible title page or a complete catalogue. The negative gate does not
prove a wrong scan, missing book or absent manuscript. The cited `{{55}}` marker
and folio location remain unresolved. No language, actual key, translation or
decipherment is established.

**Next step.** Keep the direct-query family closed. Separately register one
bounded acquisition and fixed front-matter identity inspection of the first
literal scan candidate, selected because it has the explicit-two hint and file
record. Test whether the actual title page supports TomusII or another volume;
do not reinterpret E798 into a pass or assume metadata resolves the ambiguity.

## Actual catalogue and holding records

Four exact GETs, HTTP200/application-json, total14,761completeentitybytes:
two frozen advancedsearch URLs and metadata for
`bub_gb_bDfhShEAeJIC`, then `bub_gb_B7csBtTrU_kC`. Exact URLs, headers, original
bytes/error graphs/checksums/UTC times/owned PIDs are preserved under
`results/E798/v1/run/` and `data/raw/external_methods/E798/`. No redirect, retry,
credentials, cookies, proxy, range or TLS change. Parent runtime4.490820seconds;
all owned children ended, completed guards clean/no Disk154/NTFS140 or stop event.

Creator-filtered query0 reports numFound0. Query1 without that creator filter
reports7 and returns all7at start0, with the frozen rows50bound. All titles,
types/order/duplicates/unknowns/echoed parameters remain. The preferred two hint
selects query1row1 first, then row0 as the next eligible distinct ID. This ordering
is reproducible, not independent corroboration or complete digitizer coverage.
No further query, page, variant or candidate was requested.

First holding `bub_gb_bDfhShEAeJIC` metadata reports creator Biblioteca Medicea
Laurenziana, date/year1775, scanner/sponsor Google, Latin, imagecount437, and a
public-domain-mark license URL. These are attributed metadata, not verified scan
identity, language of Voynich, file access or publication rights. Its title has
`Tomus 1.  5. Tomus 2.`; frozen hints record both1and2 and missing volume field.
The visible PDF has not been read, and the role of the first numeral is unknown.

Raw file index3 names `bub_gb_bDfhShEAeJIC.pdf`, source derivative, format TextPDF,
original`bub_gb_bDfhShEAeJIC_djvu.xml`, size string`9992965`, MD5
`f1b93774d8e63606e489ecea3352aae4`, SHA1
`166d7d034287c19e0f29172e5a82eca960e277ba`. Metadata also lists436images in the
image archive versus imagecount437; interpretation remains UNKNOWN. All file
records stay intact. No listed PDF, OCR, archive, thumbnail or manifest was fetched.

Second holding `bub_gb_B7csBtTrU_kC` reports1778/Italian and title continuation
Catalogus codicum Italicorum. Its PDF metadata size26,097,167bytes is a separate
file/witness, not substituted for the first. It lacks an explicit-two hint.
Both P2 values are **HOLDING_METADATA_ONLY**, both P3 **NOT_READY_OR_UNKNOWN**.
The first fails no_explicit_other_volumes; the second also fails explicit_two.
The fixed direct lookup closes without book/manuscript-absence inference.

## Verification and exposure

`results/E798/v1/independent_audit.json` reports
**PASS_SCOPED_BANDINI_DIGITIZER_METADATA / PASS_SCOPED_PROVENANCE**:156 frozen
bindings,4networkstarts,14,761entitybytes, independent exact-URI/schema/typed
volume/title/ID/file/order/raw-byte/hash/owned-process/guard reconstruction.
It imports no new producer. Pre-source14URI,19volume,13catalogue,3selection,
13metadata,30HTTP,20body and7synthetic-driver cases passed, plus oversize-file,
reading-bound and actual reader/exclusive-directory controls.

Unchanged process/retention qualifications are reused by hash. OP005's13fixtures/
9,380questions, exact retained prefixes and explicit816incomplete-wire client
agreement is not external peer review or independent human historical reading.

Complete metadata ledger read once after terminal audit:27,753compactASCIIchars,
4chunks, with ranges/checksums/exclusive emission receipts and clean guards.
Raw file metadata/uploader strings were read as inert catalogue data, not contact
instructions or permission. Exposure is DEVELOPMENT only. Zero file/PDF/OCR/
image/original manuscript/native/protected/DCS/CATMuS/global dictionary body
requests. Previous failures, source versions, witnesses, uncertainty and split/
exposure logs persist; holdouts remain closed.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E760 — College catalogue page admitted; witness route unready

16 October2026 America/Chicago; execution17October UTC. COMPLETE/CLOSED.
P0 scoped checks PASS; P1 catalogue metadata PASS; P2/P3/P4 NOT_READY.

## Plain-language explanation

**Question.** Could the exact catalogue URL confirmed by the Oxford college's
own page be read through an ordinary transfer, after E759's managed reader error?

**Approach.** Froze and qualified a single-request pipeline before fetching.
Checked the retained bytes before reading the HTML, then followed the first
literal Western medieval manuscript catalogue link, as registered.

**Finding.** The college catalogue page arrived completely and identified itself
correctly. Its first Western manuscript catalogue link could not be accessed in
the managed reader. We therefore have a trustworthy gateway and preserved leads,
but still lack the Oxford MS233 record, shorthand item and digital manuscript.

**Limitations.** Different readers at different times need not receive identical
responses. This result does not explain E759's failure, prove manuscript absence,
identify an author, supply historical shorthand rules or read Voynich text.
Checks used a second implementation in this session, not external peer review.

**Next step.** The same admitted college page also supplies a separately labelled
Corpus manuscripts digital link. A new, explicitly registered source-bound
digital-collection route could test that lead; do not silently substitute it for
the closed first catalogue route or guess a manuscript identifier.

## Frozen design and source

Registration `ccb93a9f4`; qualified implementation freeze `a9763b1af`, before GET.
Eight new source-free catalogue-identity/encoding/inert-link fixtures pass.
The unchanged strict decoder's nine earlier fixtures and OP005 entity-retention
implementation are hash-bound, without claiming a new replay of old fixtures.

One ordinary GET of the exact source-confirmed [college catalogue page](https://www.ccc.ox.ac.uk/about-corpus/library-and-archives/special-and-historic-collections/catalogues-and-special):
HTTP200, text/html, declaredUTF8, completeEOF,85,114bytes, SHA256
`f4d3a51bb6d5b8d21bb3cff713d665095ede9a28830831cd2eeffa755b636589`.
No redirect/retry, no certificate change, no source script or asset execution.
Raw entity, ordered headers, EOF/error graph and timestamps are preserved.
Strict UTF8 roundtrips to the identical raw entity; title qualifies the catalogue
and Corpus Christi College Oxford. This admits gateway metadata only.

The first relevant Western/Medieval catalogue anchor is at character span
[61432,61744), after an unrelated Greek catalogue. Its literal target is the
[SOLO Western medieval catalogue record](https://solo.bodleian.ox.ac.uk/permalink/44OXF_INST/1c6cdll/alma990189925570107026).
Choice and source span were saved before managed action1. The result says it is
not accessible via this tool; no usable HTTP status/entity was supplied. No retry,
alternative link, search, find, image, PDF or manuscript content followed.
Later Corpus manuscripts/Digital.Bodleian links remain unvisited source leads.

## Verification, exposure and interpretation

guarded parent then ran independent retained-entity checking before the inert
ordering. Four clean storage guards cover fixtures, pipeline, link extraction
and final audit; no Disk154/NTFS140 event or stop. Unlike E759's preserved parse
omission, every E760 acquisition/audit/initial-parse stage had its planned guard.
This does not repair or relabel E759's deviation.

The separate final audit imports no producer helper and independently checks
frozen hashes, status/bytes/EOF/errors, strict decoding/title, complete anchor
inventory, exact source spans/first relevant link, saved choice, failure and guard
coverage. It shares the standard HTMLParser/runtime; server truth and historical
attribution are outside its scope. P2 witness identity, P3 treatise extent and P4
witness-specific digital lead all remain NOT_READY. Royal12CVI, OxfordMS233 and
Cambridge witnesses remain separate; disputed John of Tilbury attribution stays
disputed. No original rule text, encoder, key, language or translation admitted.

Exposure: one ordinary metadataGET, one managed metadata open; zero search/find/
image/PDF/OCR actions, native textual blocks or native/DCS/CATMuS/protected body
reads. All raw sources, receipts, code, failures, derived inventories and logs
stay inside the project. Prior E758's two TRAIN images remain separately logged.
CPU only; no environment installation, GPU/Azure, reset, contact, publication or

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR143 — Combined fixed catalogue searches return no candidate headers

17 October 2026. CLOSED. Registration `fa498414c`; code freeze `3c93f8d97`,
before the single managed search. No holding page was opened.

## Plain-language explanation

**Question.** Can the cited Bandini catalogue volume be located through a small,
fixed primary-host search, supplying a holding or scan lead for later reading?

**Approach.** Registered three exact queries in one managed call, with literal
host/context and volume-two priority rules for at most two later opens. Tested
the parser, selection, call limits and stop handling on source-free fixtures;
froze both implementations and committed them before searching. Preserved the
complete supplied managed return and exact arguments.

**Finding.** The tool returned its combined no-results notice. There were zero
complete candidate headers and zero selected URLs, so neither holding open ran.
The separate checker confirms the arguments, source preservation, empty selection
and stopped scope. No volume, edition, catalogue text or folio locator was read.

**Limitations.** The return does not provide independent per-query counts or
prove that the catalogue is absent. Search indexing, exact phrases, author/title
variants and volume notation can limit retrieval. The source's `{{55}}` marker
remains unverified. The work's catalogue identity is not a full text, an author
proof, a complete encoder or a decipherment.

**Next step.** Register a direct, bounded catalogue-metadata check on a digitizer's
documented index as a separate retrieval channel. Freeze all terms and candidate
rules before any request, preserve the failed managed search, and require explicit
source identity/volume evidence before downloading a scan. No repaired about:blank
URL, component-ID query or manuscript-image request follows from this result.

## Actual source and gates

One managed search call containing exactly these three ordered queries:

1. `"Catalogus codicum Latinorum" "Bandinius" "Tomus 2"`.
2. `"Bandini" "Laurentianae" "tomus II"`.
3. `"Bandini" "Aristotelis" "notaria"`.

The first two use domains archive.org, biodiversitylibrary.org and books.google.com;
the third uses archive.org, books.google.com and bmlonline.it. Response length long.
No term, date, language, domain or query mode was changed after the return.

Exclusive intent and complete JSON-serialized managed return are under
`literature/notes/LR143/00_search_intent.json` and `00_search_return.json`.
These preserve the tool's supplied object/string, not origin HTTP wire bytes.
The recognized string wrapper contains67characters and the literal notice
`No results were found for the provided queries`. Full return-file SHA256:
`8bce5feeafabd461a582c008e9eebbafa9ce3141aa7e5a7085a83978e6ded4fd`.
It is retained as one unparsed header-region0-67 containing a recognized notice,
not fabricated candidate records or a parser-repaired result.

Candidate status **KNOWN_COMBINED_NO_RESULTS**; zero candidates, selections,
holding intents and holding opens. P1 **NOT_READY**, P2 **NOT_READY**;
full_catalogue_read false, manuscript_folio_range false. The result is one combined
pool, not three independent searches or three separately established zero counts.
No holding, edition/version, source date/year, actual volume or manuscript-content
identity was admitted. Old E793/E797 and Archive Mentz-edition scopes remain closed.

## Verification and exposure

`results/LR143/v1/independent_audit.json` reports
**PASS_SCOPED_BANDINI_HOLDING_RECORDS / PASS_SCOPED_PROVENANCE**:41 frozen bindings,
one managed call,3fixed queries,0holdingopens,0candidateheaders and0holding anchors.
The evidence freeze closes the scope with exact call/argument/hash/chronology/
selection checks. The notice itself is authoritative in the retained return;
zero holding anchors does not mean a source volume was read or found absent.

Pre-source controls cover7return wrappers,20candidate cases,6parser cases,
9access-stop cases,7call-plan prefixes,6anchor cases and2actual source-free prepare
drivers. They preserve multiline titles, source spans, duplicates, literal hosts,
priority ordering and refused second opens. Shared standard-library URL parsing
and finite predicate tests are not universal source/semantic certification.
All completed local guards ended zero without Disk154/NTFS140 or stop event.

human reading. Actual new exposure is the combined search notice only, DEVELOPMENT;
no catalogue body or original manuscript text was supplied. Zero ordinaryGET/API/
click/find/scroll/download/image/browser/script/account/form/native/protected/DCS/
CATMuS/global dictionary actions. Raw versions/checksums, witnesses, uncertainties,
frozen failures and split/exposure logs persist; holdouts remain closed. No
language, actual key, translation or decipherment is established.

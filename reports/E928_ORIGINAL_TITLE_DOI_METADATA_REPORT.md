# E928 — Exact title matches one journal DOI; source date roles remain separate

20 October2026 America/Chicago (actual UTC21October). CLOSED.
P0PASS_SCOPED_PROVENANCE; P1EXACT_TITLE_SINGLE_DOI_METADATA_POINTER; predictionTrue.

## Plain-language explanation

**Question.** Can a small bibliographic query identify the original benchmark
paper's title and one unambiguous DOI, after the earlier search selected a
different citing paper?

**Approach.** We froze one catalogue query requesting at most five records.
Raw titles were kept unchanged; a separate version collapsed whitespace and
ignored case for exact matching. The first matching row had to be eligible,
and every matching row had to agree on one literal DOI. Two separate programs
checked the same raw response and complete final output.

**Finding.** One row exactly matches the observed title and gives DOI
10.1007/s10032-010-0115-7. It is a journal-article record. A similarly named conference record has
a different title and DOI and stays unselected. No paper or linked source was
opened. The frozen metadata-pointer prediction passes.

**Why it matters toward decipherment.** This supplies a concrete route to the
intended benchmark paper's record. It does not supply annotation definitions,
training data, verified masks or a manuscript reading. A new bounded reading
can now ask what reference labels mean without treating a citing paper or a
similar conference title as the original source.

**Limitations.** Publisher-deposited catalogue fields are not independently
authenticated authorship, paper identity, edition, rights or content. The
selected record's issued-date parts refer to2010; the earlier citing reference
gave2011, and the title contains2009. These are preserved source claims with
different roles. Their relationship is unresolved; no online/print explanation
or date correction is invented. A remote search ranking is not exact relevance.

**Next step.** History-gate the exact selected DOI URL and register one managed
record reading. Check the original title and explicit annotation definitions,
creation, uncertainty and scoped roles; record date roles separately. Preserve
unavailable or ambiguous outcomes. No automatic DOI resolution, publisher-path
guessing, conference substitution, article/PDF/asset/test-label access follows
from this metadata result. E926/E927's citing-work scopes remain closed.

## Observed metadata and distinctions

Selected raw title: DIBCO 2009: document image binarization contest.
Record0/one exacttitle match/all5titles assessable/allmatchingDOIseligible/
oneuniqueDOIliteral/selected0, no optionalfield differences across matchingrows.
Selected literal route https://doi.org/10.1007/s10032-010-0115-7. Source typejournal-article, three derived author
names and issued-date parts[[2010,5,13]] are retained in the original whitelist
projection. These are catalogue fields, not semantic or chronological proof.

Rows1–4 remain unselected, including a proceedings record for a similarly named
2009competition and records for other rounds. Titles, identifiers, dates and
authors are never merged across records. No source-score/year/handwriting
desirability choice occurred. Source total-results919,967 is a catalogue query
field, not a count of relevant benchmark papers. Exactly5records were returned.
No missing DOI, author, date or edition was filled from memory. Original title
context, secondary citation2011 and all prior frozen results remain unchanged.

## Exact acquisition, source bytes and original reading

[Requested catalogue metadata](https://api.crossref.org/works?query.title=DIBCO+2009%3A+document+image+binarization+contest&rows=5&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ctype%2CURL). One callerGET attempt/ordinary
verifiedTLS/no redirects/retries/auth/cookies/range/proxy/client/TLSchange/
querybroadening/pagination. Status200/eligibleJSONmetadata/identityencoding/
strictUTF8/defaultcharset/EOF, 3,456retainedentitybytes. Parsedheader declarations
are not wireoctets/actualformatproof; bytecompleteJSONcontract independently
checks the entity. No network-byte or underlyingwire-count claim. Private
headers/errors not manually displayed/diagnosed. No ETag/checksum substitution.

Raw data/raw/catalogue/E928/entity.bin, SHA256 6934d247b5078d2c49c9ad8b979bf802f5465fc0f67f7fb7e1939f368e749fb9. It is preserved locally under existing
ignore/LFS policy and hash-bound; no force-add, rule change or cloneavailability
promise. Raw titles/source fields remain unchanged. Derivedmatching version
casefold+whitespace only, no punctuation/entity/NFC/diacritic/wordrepair or
manuscript tokenization change. StrictJSON duplicate/nonfinite/surrogate refusal
applies globally. Optional unknown/type/cap fields stay explicit omissions.

One original5,382ASCIIscalar metadata projection COMPLETEonce/intent-return/
audit/projection hashes bound/no shortened rerender/pendingintent. Whitelisted
titles/DOIs/first4derivedauthornames/dateparts/type/safeURL only. No abstract,
unknownfield text, arbitrarylinks/queryvalues, privateheaders or rawbody display.
Allfive metadata rows are now exposed documentary discovery, not pristine test
material. No DOIresolver/record/article/PDF/image/dataset/testlabel/native/model
was opened. PublicnativeexampleflagFalse/closedVAL-FINALunchanged.

## Scientific correctness and scope of independence

Before actualGET, 38owned header cases cover MIME/charset/
status/URL/duplicates/framing/chunked-plus-length refusal/caps. There are
61metadata cases covering positive/negative/firstmatch/
unresolvedearlier-title/allmatchingDOI/badfirst/conflicts/exactliteralcase,
titlevariants/punctuation/entity/Unicode/optionalomissions/unsafeURL/abstract
exclusion and root/row bounds. Six strictsourceJSON/UTF8/BOM/size refusals.
Eleven capturecases include exactEOF/length mismatch/overcap/metadata-body
refusal/no read/openfailure/emptyentity and ownedclockdeadline. Header gates
independent; clientdechunked bytes are not allwire traffic.

Seven fresh complete driver/final entries cover positive, negative, incomplete
titlecoverage, metadata/acquisition/sourcecontract refusals and emptyentity.
Six real injected failed/missing/deadline controls cover metadataANDrequest
actor partial-output paths; children reaped/expectedmissing outputs preserved.
Standalone success and oversizedprojection refusal/no-shorter-rerender pass.
Full namespaceassembly/write/strict reread qualified before source; positives
prevent always-refuse. All qualification firstexecution; no actualrerun or
sourcecriterionrepair. Old E896/E923versions and old failedresults preserved.

Actual one request+two metadataworkers0/ended/no timeout. Streamdigest and
producer65536byte/reference8191byte reads, separate strictJSON/title/DOI/URL/
selection implementations, exact outputs and independent reconstruction match.
Commands/PIDs/parents/stdio hashes/terminal receipts and finalbindings checked.
Sharedagent/stdlib/oneentity not independentdocumentarywitnesses or external
semantic review. Final 3.009s; allrequired
guards0/noevents/stop. Registration ce8035e91, release
9e5c7c474, terminalpermit
beforeGET. Freeze binds216projectpaths/12
selectedruntime files, not fullenvironment/CAstore/remote publisher provenance.

## Preservation and meaning

228closed scopes/17oldP0partials/E901separate/E917originalfinalABSENT. E927null/
retainedtailsclosed/ancillaryrecordererror-code-log-v2 preserved/no extraP0partial,
E926GT-TRAINFalse/continuityconcernINFERENCEONLY/E925titlemismatch/E924False/
E923noGET-body/E921bothFalse/E919conditionalabsences/E912endpointfailure/H012
realwritingUNTESTED/E911captionnegative/E904rejectionfailure unchanged. Raw/
checksums/witnesses/uncertainty/frozen failures/splits/exposures/exclusions/
closedholdouts/LFS/map preserved. Allartifacts/cache/TEMP/env projectlocal;
CPUonly/scope32MiB inclraw-fixtures-indexarchives-reserve/noinstall/GPU/cloud/
nativefeature/threshold/model/statistics/labeladmission/push/publish/contact/
reset. No activeownedworkers/pendingintents. GoalACTIVEtowardauthorized
replenishedabout1%, finishreserve. Structuralfit nottranslation; no language/
key/cipherfamily/meaning/decipherment established.

Protocol experiments/E928_ORIGINAL_TITLE_METADATA_PROTOCOL.md.
Final results/E928/v1/independent_audit.json.
Exposure data/metadata/E928_exposure_log.json.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E939 — One catalogue query from a preserved 2016 citation key

21October2026. Register before implementation/request/reading. Exact URL and
query title in data/metadata/E939_catalogue_key_preparation.json, derived from
E938's ALREADYREAD citation hint, not an authenticated original work title.
Only search-key transformation: replace literal hand-hyphen-LF-written with
handwritten. Preserve original citation/spans/windowhash unchanged. No general
dehyphenation, manuscript tokenization change, guessed DOI or source-title repair.
Sourcehistory literalAPIURL/no knownSHA/noPDFpages and manual reports precede
registration. E140Otsu1979/E896recentVoynich/E928DIBCO2009 catalogue routes are
separate work queries; prior API use does not make this firstuse/independent.

## Exact source and prediction

ONE verified-TLS GET to the frozen Crossref /works?query.title=...&rows=1 URL.
No redirect/retry/proxy/auth/cookies/range/client/alternateURL/sourcecopy/DOI
resolution/publisher/article/PDF/image/dataset/executable/nativebody request.
ExactcallerURL/status200/application-json/UTF8(or absent)charset/identityencoding.
Header constraints:<=256pairs/nameASCII1..128/value<=8192/noCRLF-NUL; no duplicate
type/length/encoding/transfer headers; at mostone ASCIIdecimalContent-Length
<=512KiB/20digits; TEabsent orchunked, TE+length refuses. CompleteEOF/length and
receivedentity<=512KiB. Connection/read10s/bodyclock20s/requestactor40s killwait.
Preserve raw/checksum/parsedclientheaders/privateerror separately, never display
privatevalues or infer universalwirecounts/failurecause. Rawignoredhash notclone
availability. Failedcomplete acquisition =>P0PASS/sourceNOT_READY/primaryNone;
missing requiredactor/receipt/deadline =>originalP0PARTIAL/None, preserve stages.

StrictUTF8/dupekeys/nonfinite/surrogates/sourcecap/JSONtree depth16/nodes10000.
Rootstatusok/message-typework-list; messagetotal-results nonnegative strictint;
itemsarray length0or1 and <=total-results. No choose-first from >1returned items.
For one record, titlearray EXACTLYone nonemptystr<=2048, no firsttitle repair.
Compare title and frozen querykey by Unicodewhitespace REMOVAL pluscasefold ONLY,
preserving both literal strings; no punctuation/word/hyphen/accent change.
Emptyitems =>False. Unassessabletitle/schema =>None. Assessabletitle primaryTrue
iff targetcomparisonmatches AND one eligible literalDOI; otherwiseFalse.

DOIeligible: ASCII10.dot+4..9digits/slash+1..128totalcharacters; suffix starts
ASCIIalnum then ASCIIalnum . _ ; ( ) / : + -, no URLguess/query/fragment/percent/
escape/entity or correction. Keep literalcase. Derive https://doi.org/+eligible
literal only as a metadata pointer, not a performed request/authentication.
P1TARGET_TITLE_DOI_METADATA_POINTER or NO_VALID_TARGET_TOP_RECORD_POINTER;
title/sourcecontractunassessable =>NOT_READY. No secondaryTRAINprediction or
GTclaim: catalogue cannot establish those. Source authors/date/venue not keys.

Retain source metadata with explicit bounds/omission markers: titleliteral+
derivedform, DOIeligible+literal, authorsfirst4/totalcount(max100)/name<=256,
type<=64, container-title0..8strings<=512each, safeHTTP(S)staticURLliteral(no
credentials/port/query/fragment/IP/escapes/control/Unicode) <=2048, and source
datefields created/issued/published/published-online/published-print separately.
Eachdatefield literalJSON<=4096scalars else wholefieldOMITTED with reason; no
date-role merging or inferred event/publication identity. Missing/unsafe/overcap
auxiliaryfields explicitlyomitted, never silently truncated. Complete rawJSON
retained evenforomittedauxiliaryfields; allrawmachineprocessed/notpristine.

## Qualification and bounded actual path

AstrictJSON/predicate/regexDOI/recursive tree versus Bindependent loops/manual
source, not independentsemanticreview or documentarywitnesses. Freshisolated
BASE-I-S-B metadataworkers20s sequential, requestworker40s/ownedouter180s killwait.
P0PASS only completeagreeing actors/bindings; disagreementtechnicalnonpass;
requiredfailed/missing/deadlineactor or receipt originalP0PARTIAL. Namespacefinal
exclusivewrite+strictreread before any source-driven decision; no rerun/backfill.

Beforeactual qualify owned positive-target/whitespace/case/negative-title/empty/
ambiguousitems-titles/schema/DOI/header/length/encoding/cap/strictJSON/UTC-receipt
cases; different date roles/auxiliaryomissions, complete fresh final paths and
sixreal failed/missing/deadline controls at BOTHmetadataworker positions, plus
source-request-failure/partial-stage final controls. Preserve failed editions.
Freeze/localregistration+releasecommit/terminalpermit before ONErequest.

After terminalfinal, one original ASCIIprojection of selectedboundedmetadata+
source/P0/P1 summary<=128000scalars, exclusivehashintent/COMPLETE_METADATA paired
return. No abstract/references/fullrawbody humanread, secondprojection/query,
DOI resolution or linked resource by thisscope. Futurepaperneedsnewliteralhistory/
identity/version/readiness/protocol. Exactrouteclosesafterattempt, no rescue.
ProviderTEST/validation values remainclosed until laterdocumentedfrozeneval.

## Preservation and resources

E938False and1570tail CLOSED/no AAMPDFpathgrammarwidening/citingworkbodyrecovery;
E9372016HTMLroute/2011route/2010DOI/2019negative/IEEE8270154 stayclosed. E917
originalfinalABSENT/bibliographyUNKNOWN. E936nativepixel-viewexposure preserved,
H006/H012untested/no paragraphsemantics; E933actualstagesABSENT/lostreturnUNKNOWN/
E934None/E935ownedonly. No nativecorpus/feature/statistic/model/calibration/
role reassignment, no protectedbodyvalues or maskadmission. Allraw/checksums/
witnesses/uncertainty/protocols-results/splits-exposures/holdouts/LFS/map preserved.
CPUexpectedseconds-to1minute/RAM64MiB/scope32MiB includingraw/fixtures/indexarchives/
sealreserve. Allartifacts/TEMP/cache/env projectlocal/no install/GPU/cloud. Notify
actualbounds/stopplan before source. Plain-language report question/approach/
finding/limits/next, state/session/localcommit. No push/publication/contact/reset.
GoalACTIVEtowardauthorizedabout1%, finishreserve. No language/key/decipherment.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E928 — Original benchmark title: five-row bibliographic metadata query

20 October2026 America/Chicago. Register before implementation/request.

## Exact source, lineage and prediction

ONE ordinary verified-TLS GET to:
https://api.crossref.org/works?query.title=DIBCO+2009%3A+document+image+binarization+contest&rows=5&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ctype%2CURL
Exactorderedparameters in preparation, no datefilter/sort (titleyearnotpubyear).
Observedtitle DIBCO 2009: document image binarization contest comes from E924's
alreadyreadwindow. Metadata request is a prospective Crossref catalogue query,
not an established work/DOI/authorship/edition. Existing E896query.title/select
conventions reused; no currentAPI behavior assumed before response.

Primary: all titles are assessable; at leastone exact normalizedtitle rowmatch;
FIRSTmatchingrow selected BEFORE DOIeligibility; ALLmatchingrows must have one
unambiguous eligible DOIliteral. Exactliteralduplicates retained, sourceorder
preserved. Badfirst/latergood/conflictingDOIs False/no attractive substitute.
Zero exactmatch False for boundedcataloguepresence only/notworkabsence. If any
rowtitle is unassessable, predictionNone/P1NOT_READY_TITLE_COVERAGE: never skip
an unresolved earlier row and claim firstmatch/allmatches proved. Complete
schema/acquisitionrefusalNone, requiredactorfailure/deadline/missingP0PARTIAL,
independentdisagreement technicalnonpass. No actualrerun/backfill/criterionrepair.
This is metadata title/DOIpointer matching, NOT papercontent/GTmeaning/quality/
rights/providerTRAINadmission/strokeownership/historicalcomparability/decipherment.

ExactURL/no targetSHA/noPDFpages historyUNKNOWN_IN_INDEX_COVERAGE; manualAPI
E140/E896differentworks and exacttitleE924 reviewed, relatedE925-E927 reviewed.
Misses not firstuse/pristine/independence. E925selected DIFFERENT citingwork/
E926GT-TRAINFalse/E927namedsectionunassessed scopes closed, no retry/lineoffset/
copyrepair. Oldretainedtails/omittedlinks/exposures/exclusions preserved. E896
laterpartialLR152exposure DEVELOPMENT/excluded/no rawrerender. Publisher-deposited
catalogue fields not independent corroboration or authenticated paper identity.

## Request and entity contract

urllib/ProxyHandler({})/no-redirect handler/ordinary verifiedTLS. No retry,
redirect/querybroadening/pagination/auth/cookie/range/proxy/client/TLSchange or
DOIresolution/record/article/PDF/abstract/link/image/dataset/testlabel/native/
model followup. Acceptapplication/json/identityencoding. Connection-readtimeout
10s/bodyloop20s/requestactor40s killwait; entity retained<=512KiB/rawexclusive/
EOF/exactContentLengthifpresent. Oversize chunks notretained; networkbytes and
internalwirecount not independentlyobserved. Preserve any partialraw/error.

Two independent pre-body gates require statusstrictint200/exactresolvedURL/
parsedheaderlist<=256pairs/names1..128ASCII/values<=8192/noCR-LF-NUL. Critical
Content-Type/Length/Encoding/Transfer-Encoding each atmostonce. Explicit
application/json with optional singlecharset=utf-8 (quoted/unquoted/case-insensitive),
no otherparameters/list/comments; absentcharset defaultstrictUTF8/no BOM,
sniffing/replacement/decodingrescue. Content-Encoding absent oridentity. Transfer-
Encoding absent orsingleexactchunked; chunked PLUS Content-Length refuses.
Content-Length absent or1..20ASCIIdigits<=512KiB. Clientdechunked entity is not
wirebytes. MIME is declaration/notactualformatproof; strictJSON parser only,
no binary/image/archive decoder. Headerdisagreement preventsbodyread. Parsed
status/headerclaims/privateerrors retainedlocally/hashbound, not manually
displayed/diagnosed. ETag notSHA256. No failurecause/workabsence inferred.

## Strict metadata schema and selection

Source bytes<=512KiB, strictUTF8/JSON duplicatekeys/nonfinite/surrogates refused
globally, includingunknownfields. Rootdict/status'ok'/message-type'work-list'/
messagedict/total-results strictnonnegativeint/itemslist0..5<=total. Nonobject
row refuseswholecontract. Unknownsourcefields remain raw, neverprojected or
used for criteria; JSON parsing is machineprocessing, not a pristinebyteclaim.

Perrow titlefield list1..4nonemptyUnicode strings, each<=2048scalars and sum
<=4096 => rawtitlelist retained plus derivedtitles. Otherwise explicitomission/
title_assessableFalse, wholematchpredictionNone. Derivedtitle = splitUnicode
whitespace/joinoneASCIIspace then casefold; EXACT equality to same derived
observedtitle. No punctuation/entity/diacritic/NFC/wordrepair. Bibliographic
matching only; no manuscript tokenization, sourceversionreplacement or witness
merge. All titles/duplicates/order/uncertainty preserved. Matching indices and
every literalDOI/eligibility retained. Morethanone titlevariant per row never
creates separate witnesses. Firstmatchingrow before DOI eligibility.

DOI sourcevalue nonemptystring<=128scalars matching wholeASCIIgrammar
10.[4..9digits]/[firstASCIIalnum][zeroormoreASCIIalnum or . _ ; ( ) / : + -].
No whitespace/query/fragment/percent/entity/URL normalization. Prefixperiod
literal; no DOIvalidity/resolution/authentication guarantee. Uniqueness uses
EXACT strings (even case variants remain distinct/ambiguous, no assumed
canonicality). Missing/type/cap malformedDOI retainedomitted/eligibilityFalse;
doesnotallow skipping a namedrow. Selectedrecord only if allmatchingDOIseligible
and oneuniqueliteral, otherwise selectedNone/predFalse. Optionalfield conflicts
across sameDOI rows flagged and never merged into a synthetic record.

Whitelist perrow: index/rawtitles/derivedtitles/title_assessable/exactmatch,
DOIbounded/eligible; authorcount (list<=100) and first4derived names (name if
present else given+family, eachbounded<=256scalars/omissions explicit), issued
date-parts only if onelist of1..3 strictints0..9999 (shape/notcalendar-chronology
proof), typebounded64, public_static_URL orwholeomissionstatus. No abstract,
arbitrarylink fields/queryvalues/contactaddresses or fullsourcebody projection.
URL must be absolute lowercaseHTTP/S/ASCII<=2048/nonIPASCII-DNShost/no credentials/
port/query/fragment (includingempty?/# BEFOREparse), control/space/quote/backtick/
angle/brace/backslash absent; retainliteral/no normalization. UnsafeURLwholly
omitted, not shortened. Missing/type/cap optionalfields explicit; no authors/
dates/edition guessed. SameDOI differing authors/date/type/publicURL fields
flagged, not repaired; primary only title+DOI pointer. Full rawsource preserved.

## Independent checks and original reading

Separate JSON decoding/scalar validation/title matching/DOIgrammar/selection/
URL-whitelist implementations, reference imports no producer. Separate fresh
isolated/no-site/no-bytecode workers20s killwait/exactsourcebefore-afterSHA and
Namespace finalanalysis/fullserialization/strictJSONreread knownanswers before
actual. Qualify positive/negative/empty/refusal/error/unknown-title/duplicate/
badfirst/conflict/case/punctuation/entity/Unicode/optionalomission/caps/unsafeURL,
requestMIME/framing/length/EOF/cap/timeout and strictJSONrefusals. Fresh complete
driver/final entries positive-negative-refusal/acquisitionfailure, real failed/
missing/deadline actor controls and standalone success; positivecases prevent
always-refuse passing. Preserve pre-sourcefailededition/log before anycorrection;
newfixtureedition/unchangedcriteria beforeactualonly. No source-driven repair.

Freeze exactquery/input/code/runtime and localreleasecommit/terminalpermit before
GET. Afterterminalfinal ONEoriginalASCII whitelistedmetadata/outcome projection
<=128000scalars (unavailableoutcome<=4000), exclusiveintent/hash/COMPLETE/PARTIAL/
TRUNCATEDpairedreturn/no shorter rerender. Machineledgers/rawmetadata exposed
for this scope, not pristine evaluation. Followup exactsource requires ownhistory/
registered question/roles/bodybudget, no automaticpointer/assetreading.

## Resources and preservation

CPUonly seconds-to2minutes/RAMestimate64MiB/scope32MiB inclraw/fixtures/index
archives/reserve. Allartifacts/cache/TEMP/env insideproject. Plain-language
report/question/approach/findings/limits/next/state/log/seal/localcommits. Preserve
raw/checksums/witnesses/uncertainty/frozen failures/splits/exposures/exclusions/
closedholdouts/17oldpartials/E901separate/E917finalABSENT/LFS/map. E927ancillary
recordererror/code-log/v2 unchangedcriteria preserved/no additionalP0partial.
No nativefeatures/statistics/thresholds/labeladmission/models/GPU/cloud/install/
push/publish/contact/reset. H012realwritingUNTESTED. Structuralfit nottranslation;
no language/key/cipherfamily/meaning/decipherment established. GoalACTIVEtoward
authorizedreplenishedabout1%, finishreserve.

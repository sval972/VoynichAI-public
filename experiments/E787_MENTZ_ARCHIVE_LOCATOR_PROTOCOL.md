_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E787 — Bounded catalogue leads for the unread Mentz1912 fuller edition

17October2026, BEFORE new query/item requests. E786closed: Rose's print visibly
omits the promised verb passage and much other material; completeencoder
NOT_READY. Johnen1917 and Haines cite Mentz, *Zwei Stenographiesysteme des
späteren Mittelalters*,1912. These citations depend on Mentz, not independent
observations of his rules. Prior trace has57vs67volume conflict and a cached
Dresden61page offprint/fromKorr.1912nos6–9 claim; originalworkunread. LR116TLS,
LR117challenge and later limited searches stay closed. No SLUB/JSTORretry or
challenge/TLS workaround. New publicArchive catalogue route only.

## Question and frozen requests

Can the now-tested public catalogue service supply an actual item/file lead for
the fuller work or its periodical container? P1 predicts usable boundedJSON;
P2 predicts at least one title/creator/year-qualified work or Dresden serial
lead. Failure/zero is retained, never archive/library/work absence. Metadata
cannot recover the missing operations, establish authorship or prove article
presence/readability. A later PDF/source-reading experiment must be registered.

Exactly THREE queries, in order, to observed/tested
https://archive.org/advancedsearch.php:
1. `title:stenographiesystem* AND mediatype:texts`
2. `creator:mentz AND mediatype:texts`
3. `title:korrespondenzbl* AND date:1912 AND mediatype:texts`
Wildcard/field behavior is an explicit endpoint hypothesis; no query rewriting
after results. EachJSON/rows50/page1/identifierascending; repeatedfl[] in order
identifier,title,date,year,volume,creator,mediatype; no callback/newfields/pages.
Save exactURI/orderedparameters/echoedserverparams/allrecords/sourcebytes. Source
year is not guaranteed by a query condition. No specific57/67volume filter or
inferencefromID. No fourthquery/unrelatedsearch/alternateendpoint.

After all threefixedqueries (unless sharedblock stops scope), first up toTHREE
distinct safeASCIIIDs in querythenreturnedrecordorder. Identifier scalar exact
[A-Za-z0-9._-]{1,100}. Title scalar orlist-of-strings; nonstringmember rejects.
Casefold only, no OCR/Unicode repair. Qualifying title contains either
`stenographiesystem`, or BOTH `stenograph` and `mittelalter`, or BOTH
`korrespondenzbl` and `stenograph`. These are LEADS, not accepted work identity.
No cleanerPDF/contents/figure resemblance/dateguess selection. Preserve all
recorddispositions; other-year/titlevariants remain explicit. First3 cap applies
acrossqueries; no replacement after itemfailure. E781's generic first3 diagnostic
must not govern this different selection.

One documented GEThttps://archive.org/metadata/{literalID} per selecteditem/max3,
eachseparatecopy record. Reuse qualified exactURL200/completeidentityJSON/
strictUTF8/duplicatekey/nonfinite/error/schema gates, scalaridentifier matches,
fileslist-of-objects. []/error/errcode/successfalse/wrongID/types areNOT_READY.
Preserve fullmetadata/files/checksums/private/rights/visibility fields. Inventory
literalPDF-like filenames/format/source/size/md5/sha1/private, no filedownload/
preview/fulltext/OCR/image/articlebody. Filename never invented from identifier.

## Source-local identity classifications

WORK_METADATA_ONLY requires title allthreezwei/stenographiesystem/mittelalter,
creator wholewordMentz, and explicit publicationyear1912 with no supplied
recognizedconflict/ambiguousyear. A hyphenated spelling may remainLEAD if it
does not satisfy this exactfrozen identitypredicate; do not silentlyrepair.
DRESDEN_SERIAL_CONTAINER_METADATA_ONLY requires titlekorrespondenzbl+stenograph,
explicit1912 and Dresden literally in creator/publisher/description. Otherwise
LEAD_OR_UNKNOWN; not rejection of the historical work. Lists/scalars preserved.
Year accepts exactfourdigitstring orinteger1000..9999(notbool); date accepts
leadingfourdigits/boundary, string/list only. Atleastoneyear/datevalue required;
all suppliedvalues recognized and1912, otherwiseUNKNOWN/conflict. Keepvolume
verbatim; no arithmetic or57/67resolution without source. Serialcontainer does
not prove Mentzarticlepresence or issuecompleteness. Metadata does not settle
Mentz's argument, Tilburyattribution, fullencoder or a Voynich language/key.

## Bounds, qualification and preservation

Qualify newwildcardURI/order/titlefilter/crossqueryfirst3/dedup/ID/metadataidentity/
yearconflict/serialDresden/path/caps controls source-free; reuse unchanged E781
HTTP/JSON/retention modules byhash. Freeze producer AND separate checker/commit
BEFOREdata. Independentchecker imports no producer and reconstructs actual
requests/bytes/gates/order/dispositions/identity/fileledgers/exposure/chronology.

Max6ordinaryGETs (3catalogue+3metadata),4MiBeach/24MiBraw/<32MiBnewstorage/
<512MiBRAM/localCPU. Eachchildsocket45sec/deadline120sec; totalparent8min and
checkpoint everyrequest; stop/kill/wait ownedchild atdeadline. Notify before run.
Stop all futurecalls401/403/429/HTMLchallenge; no retry/auth/cookies/redirect/
range/scripts/assets/TLS/OSchanges/endpointsubstitution. Individualnonshared
JSONfailure may leave remainingfixedindependentrequests available; no newchoices.
Disk154/NTFS140 => stop/notify/endownedchild. Unclassifiederrorfragments separate
fromentitybytes; strictuniversalwirevalidation notclaimed. Allartifacts/TEMP/
cache project-local. No install/GPU/Azure/reset/push/publication/contact.

No native/protectedcorpusbody/newnativeimage/globaldictionary. Historical
catalogueDEVELOPMENT only; preserve sources/checksums/editions/witnesses/
uncertainty/failedresults/frozenprotocols/split-exposurelogs. Plain-language
report/question/approach/findings/limits/next; state/localcommit atmilestone.
GoalACTIVE toroughly20%remaining aftersafecompletion; latest56%remaining/44%used.

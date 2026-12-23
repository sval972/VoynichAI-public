_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E798 — Fixed direct digitizer metadata check for the cited Latin catalogue

17 October 2026, before implementation/requests. LR143's three fixed combined
managed searches yielded no results/zero opens. E797's record nevertheless cites
Bandini's Latin Laurentian catalogue, Tomus2; {{55}} role/edition/year unverified.
E798 tests a different, previously documented catalogue-metadata interface, not
a revised managed query, independent confirmation or old-route repair. Archive
Mentz lookup, E793 and E797 stay closed; this is a separately cited book target.

Question: can direct holding metadata identify candidate scans of the named Latin
catalogue and explicitly support volume2? No catalogue PDF/body/image download.

Two fixed Archive advancedsearch GETs, in order (ordinary JSON/schema failure
does not remove the second; access/HTML/transfer/deadline stop does):
1. `title:catalogus AND title:latinorum AND creator:bandini AND mediatype:texts`.
2. `title:catalogus AND title:mediceae AND title:latinorum AND mediatype:texts`.
Basehttps://archive.org/advancedsearch.php, urlencode query pairs in order:
q, fl[] identifier,title,creator,volume,date,year,mediatype,description;
sort[]=`identifier asc`,rows50,page1,outputjson. Exact URLs frozen before request.
No other term/field/query/date/sort/paging/endpoint/alias/language expansion.

Use unchanged complete HTTP/strictUTF8JSON/retention/process/stop components by
hash. Search schema: object/no error/errcode/non-true success; responseHeader
status integer0(notbool); response numFound nonnegative integer/start integer0/
docslist<=50, numFound>=returned. Preserve every doc/order/type/duplicate/unknown
field and total/echoedparameters; first50notcompletecollection. Bad shape NOT_READY.

Candidate ID must be a scalar safe ASCII[A-Za-z0-9._-]{1,100}, no normalization.
Title scalar string or all-string list; at least one title contains casefold
catalogus+latinorum+one of mediceae/laurentianae. This lexical holding lead is not
edition identity. Metadata volume/title/description provide a lexical priority
for 2/II: bare stripped volume string2/II or named Tomus/Volume/Vol(optional dot/
space)2/II in title/description/volume. Record other explicit bare/named volumes
and ambiguity without repair. Unknown/wrong type is preserved, not inferred.
After both valid catalogues, pool candidate rows in query then raw document order;
prefer explicit-two hints, preserve order within tiers. Select FIRST TWO distinct
literal IDs. Preserve all copies/duplicates, not independent witnesses. Zero
eligible IDs stops metadata stage; no title/identifier/suffix guessing or query rescue.

At most2metadata GETs for those IDs, `https://archive.org/metadata/{literal_ID}`,
in selected order. No slash/path inference, mirror/retry/auth/cookie/proxy/range/
redirect/TLS change. Access401403429/anyHTML MIME/prefix, transferfailure/deadline
stops remainder; ordinary JSON/schema failure may leave next frozen slot.

Metadata schema: object/no service error, metadataobject.identifier exactly the
requested scalar ID, fileslist<=50000objects. Preserve complete metadata and file
inventory/raw types. Record title Latin-catalogue gate, Bandini substring in
creator/title, explicit-two/other-volume/unknown evidence, dates/year raw. Do not
force publication year or select by a guessed era. P2 HOLDING_METADATA_ONLY if
schema fits. P3 VOLUME2_PDF_METADATA_LEAD_ONLY only if title/author/two hint fit,
no explicit other-volume hints and at least one pdf-like file (nameends.pdf or
formatcontainspdf casefold). Otherwise NOT_READY/UNKNOWN, not absence. Each PDF
lead is a raw file record/index, not a verified accessible scan or publication
right. Metadata access does not authorize a hidden/restricted file. No file,
OCR/fulltext/image/manifest/corpus body is requested here. Ambiguous/multi-volume
metadata remain explicit and may require a separately frozen identity inspection.

P1 completeJSON or NOT_READY perrequest. Metadata/catalogue DEVELOPMENT only;
no original manuscript folios/range, full catalogue reading, language/author/
rule/encoder adoption. No qualified volume2lead by end CLOSES this fixed direct
Bandini metadata lookup family: no new query variants/paging/unbounded browse.
Negative results do not prove book/manuscript absence. Any PDF/primary-body stage
needs separate registration, source selection/access/readiness and resource caps.

Qualify producer AND separate checker before source: exactURI/query order/source
types/bounds/title/volume priority/duplicates/firsttwo/metadataID/file gate, HTTP/
JSON/stops/conditional scheduling/path/read bounds. Reuse unchanged controls by
hash. Freeze/commit before GET. Checker imports no new producer, independently
reconstructs source/URLs/rawbytes/hashes/gates/selection/order/ownedPIDs/guards.
After terminal independent audit, read bounded complete derived metadata ledgers
once if <=200000compactASCIIchars, otherwise explicitly unviewed. No source-query
repair or implicit complete-volume claim. Freeze chunked reader before source.

Max4GET/2MiB each/8MiB raw/<24MiB newdisk/<256MiB RAM/localCPU/socket45/
child120/parent600sec. Notify before run; wait same shell session terminal before
audit. Disk154/NTFS140 stop/notify/end-wait owned child. Project-local artifacts/
TEMP/cache, no GPU/Azure/install/reset/push/publication/contact. Plain-language
report/state/localcommit, preserve rawchecksums/uncertainty/separate witnesses/
frozen failures/split-exposure logs/closed holdouts. No native/protected/DCS/
CATMuS/globaldictionary/newnativeimage/body reading. FullencoderNOT_READY;
no language/actualkey/meaning/translation/decipherment. GoalACTIVE toward roughly
20% allowance remaining; safely finish/checkpoint active stages.

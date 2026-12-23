_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E797 — Literal work-entry descriptive metadata and conditional URL resolution

17 October 2026, before implementation/requests. E796 complete metadata index
read once after terminal audit supplies entry205, raw path /node/node/1/page/15:
`XVII. Aristotelis Ars Notaria`, pageptr STRING`607272`, pagefile`607273.url`.
These remain different source values; never infer a pointer from filename.
E793's component-ID query stays CLOSED. This route is supplied by independently
checked parent structure, not a modified identifier query or numeric guess.

Question: does the literal entry's descriptive record match the source label/
file/pointer, and can its URL-item endpoint supply a destination string? No
destination, manuscript page or image is fetched in this experiment.

Source gate: independently rebuild E796's declared tree from original E794 raw
bytes and verify equality to its frozen index. Require E796 independent audit
PASS and complete7chunk reading receipts. Select FIRST page ledger entry in raw
order whose pagetitle.casefold equals exactly `xvii. aristotelis ars notaria`.
Require pageptr nonnegative integer(notbool) or1..10ASCIIdecimal string; pagefile
ASCII safe basename[A-Za-z0-9._-]{1,100}, ending literal `.url`. E789 first Plutei
secondary_alias supplies literal safe token plutei; no slash stripping. No
fallback/substring/title repair/ID guess/URL path execution. Current source fixes
index205/pointer string607272/file607273.url; original types/spelling retained.

Initial exact GET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/plutei/607272/json`.
LR142's literal descriptive-metadata signature supplies alias/pointer/format.
Reuse complete HTTP/strictUTF8JSON/stop/retention/ownedprocess controls by hash.
Metadata P2: top-level object, no error/errcode/non-true success flag, nonempty
scalar title/find. Preserve all other values and empty structures verbatim.
Conditional readiness requires title.casefold equal the selected full raw label,
find exactly equal source pagefile and safe basename, and optional dmrecord
present as valid nonnegative int/1..10ASCIIdecimal string NUMERICALLY equal to
source pointer. Preserve dmrecord original type/leading zeros; equality is an
internal observation, not a rewrite. Missing or discrepant field stops with
URL request NOT_RUN, no substitution or source absence inference. Optional identi
equality to E792 unbraced work token is recorded separately, not assumed.

ONLY if this metadata gate passes, one exact GET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemUrl/plutei/607273.url/json`.
Use literal matching source/metafind filename, never pointer or an inferred URL.
LR142 lines386-397 supplies alias/find/JSON syntax. No other method/request.
P2 URL_ITEM_SCHEMA_ONLY requires strictJSON object with nonempty scalar URL,
no error/errcode/non-true success. Preserve raw URL. Record parseable absolute
HTTP/HTTPS scheme/hostname/path, userinfo/control/backslash flags without repair;
P3 LITERAL_URL_METADATA_LEAD_ONLY only for <=4096character absolute HTTP/HTTPS,
hostname, no userinfo/control/backslash or parsing exception. Otherwise NOT_READY.
Non-HTTPS/off-root destinations remain explicit metadata, NEVER followed. No
HTTP-to-HTTPS upgrade, redirect, host assumption or URL/script execution.

P1 completeJSON or NOT_READY per response. P3 metadata readiness and URL lead
only; no old-to-modern mapping, author, text identity, target folios, rights,
rule completeness or productive encoder established. Public success limited to
actual attempts/client/time, tenant version UNKNOWN. Transfer/HTML/access failure
or deadline stops remainder. No retry/redirect/auth/cookies/proxy/range/TLS change.

After terminal independent audit, read fixed descriptive fields title/identi/
subjec/conten/descri/source/relati/creato/contri/date/datazi/rights/dmrecord/find,
plus URL value only if that response's strictJSON/schema passes. Bound complete
selected scalar payload to20000compactASCIIcharacters, otherwise do not display;
log exact fields/readiness/exposure. Catalogue folio references remain claims
until original images are separately admitted. No unregistered followup.

Qualify source/first-label/safe filename/typed-pointer/URI, metadata and conditional
matching, raw ID relation, URL-scheme/host/userinfo/control/backslash/type, JSON,
scheduling/stop/path/read bounds before source. Reuse unchanged old components
by hash. Freeze producer AND separate checker/reader and commit before requests.
Checker imports no new producer; independently reconstruct source tree/selection/
separate implementations are not external peer review or independent human reading.

Max2GET/2MiB each/4MiB raw/<12MiB newdisk/<256MiB RAM/localCPU/socket45/
child120/parent300sec. Notify before run; same shell session terminal before audit.
Disk154/NTFS140 stop/notify/end-wait owned child. Project-local artifacts/TEMP/
cache. No destination/body/OCR/fulltext/vocabulary/image/IIIF/manifest/browser/
scripts/native/protected/DCS/CATMuS/global dictionary/newnativeimage request.
Metadata method's documented server-side OCR-presence/size checks are not client
body requests. Preserve raw checksums/uncertainty/witnesses/frozen failures/split
logs/closed holdouts. Plain-language report/state/local commit. No GPU/Azure/
install/reset/push/publication/contact. Fullencoder NOT_READY; no language/
actualkey/meaning/translation/decipherment. GoalACTIVE toward roughly20% remaining.

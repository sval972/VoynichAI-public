_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E789 — One unauthenticated collection-list readiness request

17October2026, BEFORE implementation or API request. LR142 admitted two provider
documentation records, both redirected to classic-version localized pages. The
overview explicitly says read-only XML/JSON; the function reference supplies
collection-list syntax and hosted HTTPS constraints. Public access, actual tenant
version/service and response schema remain UNKNOWN. LR140's generic JavaScript
shell and LR139's qualification partial remain closed; no successful tenant
metadata result or witness identity has been inferred.

Question: will one ordinary unauthenticated request using that syntax return a
bounded, readable collection list for the library-delegated host? This is a
readiness hypothesis, not a claim that documentation establishes tenant support
or grants credentials. The primary BML homepage displayed the delegated host;
its metadata is not the desired manuscript or a full rule source.

Exactly ONE ordinary GET, no redirect/retry/resume/auth/cookie/range/proxy/TLS
change or alternative endpoint:
https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json
This is an explicit tenant-host substitution of the full function template and
JSON parameter, using the provider's HTTPS instruction. The request URL itself
was not an observed literal library object link. Preserve the derivation, actual
URL/headers/status/resolve/error/UTC/ownedPID/source bytes and computed checksums.
Do NOT request the sandbox, wsAPIDescribe, collection fields, item metadata,
queries, unpublished items, text/vocabulary/words, manifests, images, thumbnails,
PDFs, object files, scripts/assets or catalogue/browser UI. Zero follow-up calls.

Stop after the one request regardless of outcome. HTTP401/403/429/challenge/
HTML/refusal => NOT_READY, no bypass/credential attempt. Preserve failed/partial
entity prefixes and unclassified exception fragments separately; never append
fragments to source bytes or call a byte cap proof of EOF. No universal strict
HTTP wire-framing claim. A failure does not prove tenant/library/source absence.

Bounds: byte cap2MiB; <8MiBnewdisk/<128MiBRAM/localCPU;socket45sec/ownedchild120sec/
parent150sec, checkpoint intent before call and receipt/terminal state afterward.
Notify before execution. On timeout/storage stop end/wait owned child. Wait SAME
shell session to actual terminal before independent audit. Disk154/NTFS140 =>
stop/notify, no further experiment. Project-local all artifacts/TEMP/cache.

P1 COMPLETE_JSON_ENTITY_ONLY requires status200/exactresolvedURL/noHTTPortransfer
error/identityencoding/completeEOF/consistentdeclaredlength; Content-Type exactly
application/json, text/json or text/plain after header MIME parsing; strictUTF8/
JSON, no duplicate keys/nonfinite/overflow/BOM/repair. HTML or wrongMIME is not
silently parsed as JSON. Recursion/decode/size errors preserve bytes and fail gate.
Reuse unchanged qualified E781 strictJSON and OP005-retention modules by hash;
new text/plain admission and list/schema gates need own producer/separate checker.

P2 COLLECTION_LIST_SCHEMA_ONLY is an EXPLICIT SCHEMA HYPOTHESIS: top-level list,
at most2000rows, each object with nonempty scalar strings `alias` and `name`.
Keep all original rows/order/unknown fields/duplicates/visibility values verbatim;
no source replacement or dedup/rename. [] => EMPTY_LIST_METADATA_ONLY, not absence.
Other shapes/error wrappers/ambiguous types => SCHEMA_NOT_READY, no adaptive parser.
Schema acceptance alone does not establish BML attribution, publication permission,
actual manuscript or a complete catalogue. Visibility/publishing fields remain
UNKNOWN unless actual source explicitly states their role; no private/item action.

P3 PLUTEI_LABEL_LEAD_ONLY if a welltyped row's name casefold contains the whole
Unicode word `plutei`, or both `medicea` and `laurenziana`. This is only a literal
collection-name lead, not the manuscript/old-to-modern locator mapping, independent
historical corroboration or an encoder. Record all rows and label dispositions,
no selection-driven second request. Aliases are source strings, not validated
paths or permissions for future use. Any later alias/item request needs new
registration and safe literal identifier controls. No guessed collection or ID.

Qualify newHTTP/MIME/encoding/completion/deepJSON/list/schema/type/label/bounds/
URL/exclusivepath/stop controls with finite synthetic cases before source. Replay
unchanged JSON/retention qualification by hash; no source data or protected corpus
for design. Freeze producer AND independent checker/commit before GET. Independent
checker imports no producer, reconstructs request/retainedbytes/gates/order/
separate implementations are not external peer review or independent human source
reading. Preserve all failures and document exploratory changes as new versions.

All actual catalogue bytes are DEVELOPMENT, not pristine and not manuscript text.
Preserve raw/checksums/uncertainty/sourceversions/separateR/O/a/Florentinewitnesses/
frozen protocols/results/split-exposure logs. Plain-language report, state milestone
and useful local commit. Native validation/final/test, DCS/CATMuS/globaldictionary
corpus bodies/newnativeimages stay closed. No language/sounds/meaning/actualkey/
translation/decipherment established. NoGPU/Azure/install/reset/push/publication/
researchercontact. GoalACTIVE until roughly20%allowance remains, with safe stages.

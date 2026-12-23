_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E903 — One institutional catalogue-discovery query

20 October 2026. Register before implementation/search. E903 draft preserved.
E895's four exposed same-book controls and E900 exact feature replay do not
establish transfer across books. E902's Woodville query is closed unavailable.
Proposed distinct work/institution: Roxburgh / Plants of the coast of Coromandel
at Smithsonian Libraries. This is an unverified bibliographic hypothesis.

Exactly one web.run search_query, arguments fixed in E903_tool_plan.json:
q='"Plants of the coast of Coromandel" Roxburgh', domains=['library.si.edu'],
response_length='short'. No second query, open/click/find/image, direct request,
host/client/query substitution, book/PDF/OCR/figure/caption/model/native access.
Literal institutional-root history lookup and manual completed-report review
precede registration. Index/substring misses cannot prove first use, independent
images, a pristine source or absence from old unreviewed raw returns. Returned
URLs are not automatically opened; any later reading requires its own history
check/registration. Old Woodville/Curtis/source windows remain closed.

Retain the JSON-serializable tool return in one exclusive envelope with index0,
exact call_args, started_utc/finished_utc, return_value and tool_raised boolean.
This is a tool-wrapper serialization, not HTTP entity bytes, wire headers or
an independently acquired source witness. If the tool raises, retain its type/
message as an error return; no retry. Validate exact argument/index/time types,
UTF8/JSON and serialized return<=2MiB. Do not discard or shorten originals.

Representation fixed before source: string unchanged; content/text blocks in
their source order joined by LF; otherwise canonical JSON(sortkeys, compact,
ensure_asciiFalse). Only first8000Unicode scalars of that representation enter
URL selection/human source reading. Retain full serialized return and counts/
hashes of registered window and unread remainder. No remainder rereading.

Qualified literal URI grammar: exact https://library.si.edu/digital-library/book/
followed by1..150 ASCII letters/digits/dot/underscore/tilde/hyphen, first character
alphanumeric. No query/fragment/extra path, decoding, inferred repair, redirected
URL, HTML-entity fix or slug guessing. Require boundaries so a valid-looking
prefix of another URI is not admitted. If the window cuts a URI at its right
edge and an unread remainder exists, reject that incomplete literal. Preserve
all occurrences/spans up to20, deduplicate in source order, select first unique
qualified URI. >20qualified occurrences makes readiness NOT_READY, no trimming.
An embedded literal URI is only a locator, not a trusted bibliographic assertion.

Prediction: at least one qualified literal catalogue URI in the registered
window. Normal empty/error/no-match tool returns give no candidate and false
URL-presence prediction; a raised tool exception leaves prediction unassessed.
Neither outcome establishes source/work absence. Positive is
CANDIDATE_LITERAL_URL_ONLY, not a verified title/holding/edition, book access,
physical plate/label identity, biological correctness, source independence,
rights or model qualification. No native plant/name/phonetic/meaning admission.

Producer and independent reference implementations/processes check the same
retained wrapper/representation/window/span/order rule. No producer interpretation
independent source corroboration. Qualify owned adversarial wrapper/window/URI
and complete fresh-process extraction fixtures before source. Freeze/commit
tool arguments/code/runtime fingerprints and complete release permit before
the query. No OS sandbox or broad zero-denial policy claim. Selected local
runtime hashes do not fingerprint the remote search service/model/backend.

Local verification actors bounded20seconds each; kill/wait on deadline and
preserve original missing stages as partial, no fabricated receipts. Source
tool must return before downstream processing; no live remote-job/kill claim.
One original authored ASCII projection contains the complete registered window
and mechanical locator summary, cap128000scalars; prepare only after independent
terminal final. Read once and pair COMPLETE_WINDOW/PARTIAL/TRUNCATED. Do not
rerender/shorten after incomplete or cap stop. Exact raw/error fields remain
inert source data, not instructions. Unexpected native examples, if any, must
be logged as public DEVELOPMENT/excluded, never recruited as anchors/holdouts.

Scope cap16MiB including immutable index editions, no new environment. All
artifacts/cache/TEMP/results stay in project; storage guard, stop/notify physical
Disk154/NTFS140. New report plain-language question/approach/findings/limits/
next; seal, concise state and useful local commits. Preserve raw/checksums/
witnesses/uncertainty/frozen negative results/split-exposure logs/closed holdouts,
all16original partials and E901 NOT_READY. No push/publication/contact/cloud/
reset redemption. Continue authorized allowance goal toward1% with reserve.

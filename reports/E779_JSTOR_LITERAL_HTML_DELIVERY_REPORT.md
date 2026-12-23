# E779 — Client challenge retained; frozen filter false negative preserved

17 October2026. CLOSED. Registration `e716df715`; corrected qualified code and
independent checkers `ff160f55c` before the single reviewed network request.
**Final P0 PARTIAL_PROTOCOL_CHALLENGE_STOP_GATE_FALSE_NEGATIVE;
P1 NOT_READY_CLIENT_CHALLENGE; P2 NOT_READY.**

## Plain-language explanation

We fetched the exact public JSTOR article page once, hoping its original HTML
would contain a source-provided PDF link. The response arrived completely, but
it is a page titled "Client Challenge", asking for JavaScript to proceed. We
did not execute that code, load its assets or make another request. The frozen
filter did not recognize this title and allowed an inert metadata parse. That
parse found no article identity or delivery pointer. We preserve this incorrect
admission decision and explicitly grade the challenge-stop protocol requirement
as partial. A second program reproduced the frozen decision, but reproduction
does not make an inadequate criterion correct. The article's rules remain
unread. The next useful route is a separately registered original journal-
container search at another primary archive, not a retry or challenge bypass.

## Exact response and corrected gates

One ordinary GET attempt, exact https://www.jstor.org/stable/4471313, reviewed
`exec_command require_escalated`, standard verifiedTLS/trust unchanged, no
redirect/retry/auth/login/cookie sending or alternate URL. HTTP200, text/html,
UTF8, no compression;3038bytes retained, cleanEOF/declaredlength3038 matched.
Raw SHA256 `32ed63159c77e21ee19ca1b9aa3213ccf0218eb59539560b132a8e68ef0e18ea`.
Error graph retained separately, zero normalized incomplete reads. This does not
claim strict wire-framing completeness, consistent with OP005's known limit.

The original v1 byte/filter result P1 PASS_COMPLETE_HTML_ENTITY_ONLY is preserved.
Its source-title denylist omits Client Challenge, so it is a false negative for
the registered challenge stop requirement. Four inert meta/link tags were parsed,
identity=false/pointers0. No anchor, script, stylesheet/font/image or supplied
operational instruction was followed. This parse is a protocol deviation, not
an admitted article-metadata inspection. HTTP200/completeHTML is insufficient
for source identity or readiness. P1/P2 are NOT_READY in the corrected closure.

## Preserved qualifications, failures and independent checks

Source-free attempt1 failed because the helper method `offset` collided with
HTMLParser's internal integer attribute. Attempt2 reached the control assertions
but failed on an incorrect assumption about the old OP005 audit's JSON schema;
neither produced a completed qualification receipt. Both eight-file code versions,
logs and return1 guards are byte-preserved under prequalification_v1/v2. They
precede all source requests. No unavailable-tool protocol or raw source changed.

Corrected attempt3 completed21 entity and25 HTML/link fixtures before code freeze/
commit/GET. Fixtures cover status/URL/MIME/compression/length/cap/interruption,
some challenge titles, source offsets/UTF8/CRLF, escaped attributes, metadata/
anchor ordering, identity, userinfo/lookalikes/relative/active/crossarticle and
unrelated links, duplicate attributes/comments/scripts/unclosed/nested anchors.
This finite suite does not cover all challenge wordings. No post-source retest
is presented as a prospective successful prediction or repair of this result.

The frozen final implementation imports no producer and checks47 bindings,
source provenance/timing/one owned child/exact URL/request headers, retained
bytes/errorgraph/fixtures/parser records and all gates as coded. Its v1 PASS
is **frozen-logic reproduction only**, not full protocol certification. Both
implementations share qualified HTTP retention, stdlib HTMLParser/decoding and
an incomplete source-quality definition; no independent human review is claimed.

After reading the retained source, a separate additive correction freeze and
14-binding preservation audit retain literal raw-byte title/message anchors,
complete transfer, the original47-binding audit, four parsed tags/no pointers,
and all old exposure/result/code versions. Corrected P0 is explicitly partial.
The correction was made after exposure, not pre-registered or blind. The original
exposure `admitted_HTML=true` remains frozen, with a v2 interpretation recording
the challenge/false-positive parse and no admitted article source. This is a
data-quality correction, not a new successful challenge detector.

All actual-source guards end0/no Disk154/NTFS140/stop reason; qualification
attempts1/2 return1 and remain failed. Network child ended normally in0.40sec,
pipeline guard2.99sec. Reviewed tool-call receipt records actual request context,
not independent cryptographic/human approval or permission causality proof.

## Limits, preservation and next step

No retry/browser/otherJSTORroute/challenge bypass or PDF acquisition in this
scope. LR133's primary publication metadata remains valid within its own scope;
it did not admit the article bytes. Rose1874 remains separate from unread
Mentz1912, Mentz1931, Johnen1917 and Schmitz1893. No Tilbury attribution or57/67
conflict resolved. A primary archive's documented catalogue API may provide an
independent copy/container lead; register its docs/query/item-selection bounds
before any request. Never infer a source file path from an item identifier.

All raw/source versions/checksums/errors/frozenfailedresults/exposure/splitlogs
remain in project. No native/DCS/CATMuS/protectedbody/newnativeimage/global
dictionary/ruleargument/encoder/fit, GPU/Azure/install/reset/push/publication/
contact. No language, sounds, key, meaning, translation or decipherment established.

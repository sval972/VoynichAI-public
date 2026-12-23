_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E754 — Published PDF link qualified; article admission refused

16 October 2026, America/Chicago. COMPLETE/CLOSED. P0 PASS; P1 delivery metadata
PASS; P2 article PDF NOT_READY. No retry, fallback or content review.

## Plain-language explanation

**Question.** Does the already identified Haines article provide a literal download
link, and can we admit the delivered file for a later reading of historical rules?

**Approach.** Downloaded the exact article page, independently checked its bytes,
and inspected only delivery metadata. Froze the published PDF URL before making
the one optional PDF request permitted by the protocol.

**Finding.** The page supplied the expected title, DOI and article identifier and
an explicit PDF URL. That URL returned HTTP 403 with a small HTML response. No
article PDF was admitted, parsed or viewed.

**Limitations.** This establishes delivery metadata and a failed request on this
occasion. It says nothing about the correctness of the article's argument, the
rules of medieval shorthand, or whether other authorized delivery methods exist.
No language, key or decipherment is established.

**Next step.** Close this route. The separate MGH-hosted scan already recorded in
LR115 has no qualified title or readable text yet. A new registered source
qualification could identify it visually before deciding whether it supplies
relevant historical rules. Do not infer its identity from its hosting location.

## Frozen observations

The exact source was [Haines 2008 on Persée](https://www.persee.fr/doc/scrip_0036-9772_2008_num_62_1_3985).
The first response was HTTP 200, complete EOF, 111,305 bytes, strict UTF-8 with
concordant HTTP and HTML declarations. SHA256:
`5b5eb58f5a285099bf39a289d746b2b721386344d3b9a8f7e036c2c27b0e5425`.

Its citation_pdf_url metadata supplied the complete literal
`https://www.persee.fr/docAsPDF/scrip_0036-9772_2008_num_62_1_3985.pdf`.
This was selected under priority 1, at character span [10681,10750), before the
second GET. Two priority-4 duplicate literals were retained. No endpoint was
assembled and no PNG interface control was mistaken for the article.

The second response was HTTP 403, content type text/html, complete EOF, 296 bytes.
SHA256: `da0cdc79749686393e479bf0fab2a7cb96566d7ef0f72cfa1ccb18baa7d27486`.
Its original response and error graph remain separate from the HTML metadata
source. No PDF signature/page count/content or image observation was obtained.
The metadata's dc.rights value "free" is a recorded publisher label, not an
interpreted licence or successful-access claim.

## Verification, exposure and preservation

Twenty source-free codec/route tests passed before acquisition. Preregistration
and implementation were committed before GETs. Entity audits preceded metadata
inspection; a separate regex-based final audit imports no producer or selector
and verifies bytes, source spans, ordering, literal lineage, frozen bindings,

Two GETs retained 111,601 bytes total, zero retries/redirects/searches/page views.
Disk154/NTFS140 events. All source bytes, headers, failures, tests and logs remain
inside the project. Article bytes are documentary/development exposure; the full
argument remains unreviewed and is not claimed pristine future evaluation.
No native, DCS or CATMuS body was read. No GPU/Azure, contact, publication, push or
usage reset. This fixed scope is closed; its failure is not linguistic evidence.

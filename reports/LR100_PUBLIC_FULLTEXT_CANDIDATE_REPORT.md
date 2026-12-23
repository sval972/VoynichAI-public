# LR100 — Public full-text candidate returned a server error

16 October 2026. No full article body, image, native text or new semantic claim.

## Plain-language explanation

**Question.** Does one standard public repository URL return the exact paper
already identified on primary records?

**Approach.** Treat the URL as an unverified candidate, make one registered
request, preserve the response and admit an article only after transfer,
XML and identity checks.

**Finding.** The server returned HTTP500 with a declared and received empty
body. The error response arrived completely, but no article was admitted.
The source's abstract and published figure-caption evidence from LR098
remain available; the full methods are still unread.

**Limitations.** This exact response does not show that the paper is absent,
permanently inaccessible or unsuitable. It does not verify API documentation,
explain the server error, identify a plant or refute a caption reading. The
fifteen parser fixtures do not turn an empty response into article evidence.

**Next step.** Close this request without another endpoint attempt. A future
source control can start from the explicit literal label/folio/object relation
already present in the published figure captions, preserving its documentary
role and lack of independent reading-accuracy certification. It need not
pretend the full paper or the earlier f106v reading has been verified.

## Preservation and exact gate

The [protocol](../experiments/LR100_PUBLIC_FULLTEXT_CANDIDATE_PROTOCOL.md)
explicitly distinguished this response-validated candidate probe from LR098's
unfulfilled documentation-gated request. Source identifier/DOI/title stayed
fixed; no plant-name query, alternative proxy, credentials, challenge handling,
retry, image or other route was used. The qualified HTTPResponse.read1 receipt
records EOF, declared length0 and the empty-file SHA256. Its error graph is
empty; source admission correctly remains false because status is500.

All original response bytes, headers, URL, UTC and receipts are retained in
data/raw/external_articles/LR100/. The independent audit verifies the exact
URL, complete error-response bytes/hash, false admission gate and absence of
parsed-article output. No JATS source body existed to independently parse or
review. Fifteen source-free parser/identity/DTD-safety fixtures passed before
the request; that is a software result only.

Both storage guards close normally without physical Disk154/NTFS140 events.
The network/server outcome is a separate error class. No new corpus/model,
protected text, figure pixels, GPU, Azure, installation, reset, researcher
contact or publication occurred. Old failures and source versions remain
unchanged. Scope CLOSED; future work should address a distinct evidence
question using available primary data, rather than more access-route probes.

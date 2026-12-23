_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR116 — Primary catalogue request stopped; citation conflict unresolved

16 October2026, America/Chicago. COMPLETE/CLOSED. P0 recorded-failure integrity
PASS; P1 original entry NOT_READY; P2 printed-digit observation UNKNOWN.

## Plain-language explanation

**Question.** A retained search transcription says Mentz's1912 study appeared in
journal volume67, while the Haines citation says57. What does the original
contemporary catalogue page actually print?

**Approach.** Registered one exact request for the already identified library
scan, with a fixed sequential page-view budget if it could be admitted.

**Finding.** The local TLS check rejected a self-signed certificate in the chain.
No HTTP response, source file or catalogue page was received. Neither candidate
digit reading can be resolved from this attempt.

**Limitations.** The failure does not show that the library source is unavailable
to everyone or that either citation is correct. The origin of the certificate
chain problem is unestablished. Search OCR is not an observation of printed digits.
No historical rule or manuscript language was tested.

**Next step.** Preserve both57 and67 with their source roles. An independently
justified critical-edition holding/delivery trace may help locate the actual
work; do not repeat this request, guess a URL or silently change TLS policy to
repair the failed scope. A complete historical rule remains needed before coding.

## Source lineage and exact result

The [SLUB catalogue scan](https://digital.slub-dresden.de/data/kitodo/Brsfded_39946221X-19130421/Brsfded_39946221X-19130421_tif/jpegs/Brsfded_39946221X-19130421.pdf)
was already present in LR115's exact-title search. That retained rendering gives
"67. Jahrg.1912" for an offprint; the separately retained Haines opening-page OCR
gives journal57,1912. No claim is made that the former accurately reads the
original printed digit or that the latter has been checked against Mentz.

The acquisition receipt's GETs=1 records one planned GET attempt. It is not proof
that an HTTP GET crossed the wire: no HTTP status, headers or entity were retained.
The exception chain is urllib.error.URLError → ssl.SSLCertVerificationError,
reporting CERTIFICATE_VERIFY_FAILED and a self-signed certificate in the chain.
No partial data fragments were present. The error graph is preserved; there is
no source-byte checksum because no source body exists.

Preregistration `db95754f1` and implementation `e5e533266` preceded the attempt.
The acquisition and record-audit guards ended0 with no storage events, and the
not a crash or a rejected scientific hypothesis. PDF parsers, renderer and page
views were never reached. Prepared but unused code is retained unchanged.

## Verification and exposure

The second audit imports no producer, checks all frozen hashes, source URL in
the old return, both conflicting snippets, exact exception graph, absence of
entity/parser/render artifacts and both clean guards. It verifies records, not
the remote certificate chain or the unavailable printed entry. No external peer
review is claimed. No retry, redirect, fallback or certificate-policy change.

Zero new source-body/image exposure; previous search exposure remains recorded.
No native/DCS/CATMuS/holdout/globaldictionary body, linguistic fit, GPU/Azure,
install, usage reset, contact, publication or push. All artifacts stay in project;

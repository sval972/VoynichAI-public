# LR086 — One scholarly HTML body, explicit-link extraction only

LR085 freezes a first-folio documentary entry-text candidate, no pixels.
Acquire exactly its primary URL, once, using verified TLS, <=3 redirects,
60-second request timeout and <=5 MiB body. Preserve returned bytes, status,
headers, final URL, timestamps/checksum; preserve HTTP error body or partial
body when available. No retries, linked page requests, JS execution or
guessed manifest/API/asset URLs. Check HTML Content-Type before reading body;
reject non-HTML without image decoding. Retain any errors.

Before first request bind this protocol, downloader/parser code, original URL
and LR085 frozen documentary output. Parse retained static HTML inertly with
standard-library HTMLParser; extract every anchor href/text and resolve only
against the received URL. Preserve base-element ambiguity; don't silently
assume HTML base changes. Select explicit links only when their visible text
matches BnF graecus2180 catalogue identity or f.05r already selected by LR085.
Retain link duplicates and uncertainty; no fetching targets in this scope.

Prediction: static HTML may expose catalogue/folio targets and source usage
terms, but it may be an app shell. A declared viewer link is not a verified
image/IIIF endpoint, rights grant, pixel-text match or caption truth. Failure
closes the request, not all documentary opportunities. No external code,
package installation, browser execution, new image/leaf/crop, corpus/training,
protected/native text, GPU/Azure/contact/publication/reset. E686 stays closed.

Verify acquisition hash/bytes, MIME, script-parser omission and anchor linkage
independently before readiness report. No model accuracy claim. Report with
plain-language section; local commit. STOP all physicalDisk154/NTFS140.

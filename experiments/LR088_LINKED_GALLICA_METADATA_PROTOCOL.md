# LR088 — Two explicitly linked Gallica viewer metadata bodies

Freeze LR087 selected links and their source hashes. Acquire the two DISTINCT
targets exactly as supplied by that HTML: manuscript f1 landing and selected
05r f15 view. One request each, verified TLS, <=3 redirects per request,
60 seconds/request, <=5 MiB HTML/body, <=10 MiB total. Run with the network
permission already shown necessary. No retries. Preserve all received headers,
URLs, body/error/partial bytes, hashes and access failures. Reject non-HTML
before reading an unexpected image body.

Read only the inert retained HTML. Extract explicit anchors and metadata
attributes, plus declared script source URLs as inert strings. Inline script
may be inspected as inert text only for explicitly written metadata endpoint
or rights strings; do not execute, fetch imports, synthesize endpoint paths
or infer URLs from examples. A generic viewer does not verify a particular
image, foliation or caption. Catalogue identity, folio mapping, delivery route
and rights are separate gates. No claims from tags without source offsets.

No images, crops, folio change, browser/JS execution, linkedtarget fetch,
corpus/model/native/protected text, GPU/Azure/contact/publication/reset.
If a page blocks access, retain it and close the budget; no access-bypass
or rescue. Independently verify exact link selection, receipt/body hashes,
MIME/limits and any adopted static metadata before reporting readiness.
Include plain-language section and local commit. STOP physicalDisk154/NTFS140.

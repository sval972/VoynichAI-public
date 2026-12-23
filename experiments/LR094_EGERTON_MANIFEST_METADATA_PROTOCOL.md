# LR094 — One explicit Egerton747 manifest metadata dependency

Registered 16 October 2026 after LR093 closes. New metadata-only scope follows
the exact digital-content link in the retained owner catalogue, not a retry
of the old redirected catalogue or Morgan403. No further search queries.

One GET only to
https://bl.digirati.io/iiif/ark:/81055/vdc_100058663072.0x000001
using a project-local acquisition script. Normal HTTP redirects may follow,
record final URL; timeout60s, body cap4MiB. No retry/challenge execution or
authentication. Preserve raw successful JSON/error text bytes, headers,
status/finalURL, UTC, checksums and failures. Reject image/* response before
reading body; no images, thumbnails, canvas image/info service or linked
license-page requests. No new native corpus or protected data.

Qualify a pure metadata parser with >=10 source-free fixtures before GET:
IIIF v2/v3, language maps, missing/ambiguous labels, malformed lists/objects,
image URLs retained but not fetched, exact folio matching, rights statements
and textual annotation distinction. Preserve raw labels and all canvas IDs,
dimensions and declared image/service pointers, plus root rights/attribution/
requiredStatement/metadata fields. Absence of a field remains absence, not
a legal determination. Never execute or follow arbitrary metadata strings.

Select no plant by appearance. The documentary range starts with f106v, so
the only candidate control leaf is a UNIQUE exact label for106v after stripping
whitespace and optional f./fol. prefix (case-insensitive), using regex
fullmatch (?:f(?:ol)?\.?\s*)?106v. No approximate page-index/filename guessing.
Zero/multiple matches -> NOTREADY. Retain all canvases, not selected ones only.
Selection is metadata-only and fixed before pixels. No caption reading or
species truth is inferred from a folio label. Text annotations present in the
manifest are external known-source DEVELOPMENT exposure, not native anchors.

Audit acquisition hashes and rebuild canvas/label/selection/rights from raw
JSON using a separate independent walker without the producer parser. A
successful metadata request need not pass caption/image-control readiness.
Freeze code before GET, outputs before audit, report uncertainty and next
gate. Do not extend source scope on failure. Plain-language report/localcommit,
seal after closed storage guard. STOP physical Disk154/NTFS140. No long CPU,
GPU/Azure/install/reset/contact/publication. Roughly1% allowance stop applies.

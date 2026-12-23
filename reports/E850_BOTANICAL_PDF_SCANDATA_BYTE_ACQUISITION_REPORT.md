_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E850 — Exact source bytes acquired; edition and images still unread

19 October 2026. Registered `a6a2d0722`; prospective method/qualification
amendments `50cb4ff2f` and `c3c8e7013`; qualified release `8b4749f9f`.

## Plain-language explanation

Before using botanical illustrations as a known-source model control, we need
to know exactly which source files we have. We acquired the single original
PDF and separate derivative scan-data file selected by LR160. Requests could
follow only a small number of checked Archive-host redirects preserving the
exact item and filename. Two different hash implementations checked each file
before it could be admitted or copied into its stable byte edition.

Both files match the source metadata's byte counts, MD5 and SHA1. Python and
the native Windows hashing utility also agreed on their new SHA256 values.
This establishes reproducible file-byte identity relative to that metadata.
It does not establish that the PDF is a structurally valid book, a particular
physical edition, a color scan, a plant identification, a readable caption or
a useful model control. We did not parse the PDF or XML, extract text, decode
pixels or view any page. The metadata conflict between date 1787 and the
description of volume 3 published in 1790 is still unresolved.

Three source-free preparation failures were caught before any source request.
Windows blocked the original PowerShell script-file hash method. A registered
amendment selected read-only native `certutil -hashfile` commands. That utility
then rejected the empty binary test fixture; the error and clean storage guards
were preserved without diagnosing disk health. A prospective clarification
kept empty-file refusal as a negative control and rejected wrong-size responses
before native hashing. Finally, a receipt wrapper rejected nested test paths;
an additive wrapper fixed only the qualified fixture-path handling. All failed
versions and diagnostics remain. The valid-size positive admission rule and
expected source identities were unchanged, and the full v4 qualification
passed before the real files were requested.

The registered prediction held: both actual files match their declared
identities. Next, separately register PDF/XML metadata checks, including
independent PDF page-count/geometry and safe XML leaf-metadata parsing. Only
then should a fixed physical title-page/plate review resolve edition and
control-image questions. Model weights, installation and inference remain
unadmitted. No botanical or native meaning follows from matching file hashes.

## Exact acquired artifacts and separate witnesses

Known source item `botanicalmagazi00unkngoog`; two artifacts of the same Google/
Harvard-attributed digitization. The XML is a derivative, not an independent
botanical witness. The actual payload total is 4,076,868 bytes. Original hop
bodies, response headers, locations, transfer/error graphs, UTC and checksums
are retained under `data/raw/external_articles/E850/` and
`results/E850/v1/run/`. Stable byte editions were created once after both
implementations agreed; original hop bodies remain unchanged. No normalization
or source replacement. Existing ignored-raw policy remains; no Git-clone
availability claim or LFS-rule change.

| Byte edition | Exact bytes | Actual SHA256 |
|---|---:|---|
| data/raw/external_articles/E850/book.pdf | 4,008,040 | 9470222a4ef0123c0fe3b8dabee6214c49f42494f2f00e9fc016123b01af4b3f |
| data/raw/external_articles/E850/scandata.xml | 68,828 | 26a4ad04872d88dbc36073d57b4980cf43ae9e603916fb5fc99c7104373fea5d |

PDF MD5 `2483765bcc14ddb9b1d9b1ea7649504c`, SHA1
`5997d23c33e83cd2efcaeb2f0a84a4bf8ffd3f1a`; XML MD5
`02afbdedd83e58e86ec35ccb86106100`, SHA1
`ce7f16a340155fd1dfaf5a6dcfdbb95890d57392`. These match LR160's frozen source
assertions. Source metadata is not a separate trusted checksum oracle or
signed provenance. MD5/SHA1 matching is not a security or execution-safety
certificate; SHA256 records the exact newly retained bytes.

## Actual requests, independent checks and gates

Four GETs: PDF `archive.org` HTTP302/empty entity, then
`dn760008.eu.archive.org` HTTP200/4,008,040 bytes; XML `archive.org`
HTTP302/empty entity, then `ia903205.us.archive.org` HTTP200/68,828 bytes.
All approved HTTPS paths preserved the exact item/filename; one redirect each,
below the frozen two-per-asset limit. No automatic redirects, retries, Range/
resume, alternate item/file/client/header, auth/cookies, searches or links.
Raw locations/query strings remain in receipts and were excluded from the
reading display. The second asset started only after first-asset admission.

Independent entity/sequence checking precedes producer file admission. For
valid-size/signature bodies, native Windows certutil computes MD5/SHA1/SHA256
without executing content, changing policy, loading the blocked script or
using certificate-store/network utility commands. Raw native stdout/stderr
are retained; exactly one ASCII hex line per algorithm is required, avoiding
lossy locale decoding. Python independently computes the same hashes. Final
verification recomputed native hashes under fresh receipt paths; original
pipeline checks were not overwritten. Nominal signatures only were inspected:
`%PDF-` and XML prefix. No structural parsing or semantic review.

Qualification v4 passed 68 listed checks, 13 unchanged HTTPResponse framing
tests and fourteen staged driver/checker cases. Three positive nonempty binary
fixtures matched all three native hashes; the fourth, empty fixture was an
explicit refusal/negative case, not a successful three-hash check. Native
hex-parser ambiguity/locale-byte fixtures, URI policy, first/second source
refusals, bad/loop/excess redirects, wrong checksum, truncated transfer,
complete-empty200 refusal, missing/failed stages, deadline and corruption were
tested. Three actual owned process controls and five actual strict-byte reading
receipts passed. Synthetic profiles stay inside qualification directories;

Freeze bound 1,314 code/fixture/guard artifacts and thirteen selected runtime
files; original registration and each amendment were verified by four Git-byte
checks. The actual pipeline guard completed in 21.63 seconds; original final
guard in 5.12 seconds. All actual owned children, including native hash children,
ended. No Disk154/NTFS140 events were recorded by those guards. This is not a
global disk-health diagnosis or complete OS/trust-store inventory.

Original independent final ran once, passed scoped provenance with 1,422
bindings and verified four GET intents/four GETs in completed assets. One
original 1,987-scalar ASCII byte-metadata projection was fully read and paired
COMPLETE. No body or pixel display, second view, parser, renderer or OCR.
Closure separately checks post-final reading records, final process/guard,
completed OP logs and original bindings. Code agreement on one source does not
establish historical/botanical truth or external expert review.

P0 `PASS_SCOPED_PROVENANCE`; P1 `DECLARED_FILE_BYTES_ONLY`;
P2 `NO_PDF_XML_PARSE_OR_PIXEL_REVIEW`; P3 `NO_MODEL_OR_NATIVE_ADMISSION`.
Eleven historical actual P0 partials remain unchanged; the three preserved
pre-source failures are not additional actual P0 partials.

## Preserved failures and protected scope

Original code snapshots, partial fixtures and diagnostics are in
`results/E850/source_free_failure_v1/`, `_v2/`, `_v3/`, with exact manifests
under `data/metadata/E850_source_free_failure_v*.json`. Original failed guards
and code remain. The amendments are prospective, not repairs to actual source
results or weakened checksum expectations. The qualified actual driver/checker
are v3, native hash helper v2, recorder v4; the code-freeze record is authoritative.

No PDF/XML parsing, text extraction, page rendering/pixel decoding or document
body interpretation. No model/weight download, package/environment install,
training, inference, GPU or Azure. No local native/protected corpus body/image,
native features/statistics/calibration/training or holdout evaluation. E847
raw-frame identity unverified, no pristine claim. Unlocated public examples
remain unknown. Separate witnesses, uncertainty, raw checksums, frozen results,
split roles/logs, LFS policy, local commit map and closed prior scopes unchanged.
No native language, cipher family, key, botanical identity, meaning or translation.

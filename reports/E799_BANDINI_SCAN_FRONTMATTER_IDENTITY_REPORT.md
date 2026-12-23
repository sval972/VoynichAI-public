_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E799 — Scan acquisition stopped locally before HTTP; identity remains unknown

## Plain-language explanation

**Question.** Does the ambiguous catalogue holding actually contain Bandini's
Latin Laurentian catalogue, volume two? Earlier metadata named volumes one and
two together, so it could not settle this question.

**Approach.** Freeze a single metadata-selected PDF route and its exact size and
checksums. Admit the bytes only after a separate transfer check, then inspect
eight fixed front-matter pages if the container and render checks pass.

**Finding.** The operating system refused the local socket call, with permission
error10013. There was no HTTP response, no retained PDF and no source page view.
The experiment stopped. This is an infrastructure outcome, not a finding that
the catalogue is wrong, unavailable, incomplete or absent.

**Limitations.** The final checker had been written for successful eight-page
viewing and lacked a qualified negative-final path. We preserved that gap. A
separate post-result audit verifies the stopped records, but does not turn the
original protocol into a fully verified pass. No historical rule was admitted.

**Next step.** Preserve this route as stopped, without a retry or replacement.
Reassess remaining already documented primary-witness or fuller-edition leads;
register any genuinely new source question before execution. A future network
plan must specify its execution permissions before the first request. No native
holdout should be opened to compensate for this failure.

## Registered scope and result

Registration `70e1b9a75`; frozen implementation/qualification `0d5841dbe`.
The selected metadata source is E798 response02, identifier
bub_gb_bDfhShEAeJIC, first raw PDF-like file index3,
bub_gb_bDfhShEAeJIC.pdf, sizeSTRING9992965, expected MD5
f1b93774d8e63606e489ecea3352aae4 and SHA1
166d7d034287c19e0f29172e5a82eca960e277ba. These remain metadata claims;
there is no newly acquired PDF whose checksums could be compared.

One local library attempt to the registered construction produced
URLError(PermissionError10013). No response status/headers/Location/stream/body
exists; delivery of a request to a server is UNKNOWN. Zero second requests,
parsers, actual-source renderers, image views or text extraction. The error
exception graph is retained at
data/raw/external_methods/E799/00_outer_error.json; no partial bytes are present.
Do not reinterpret empty-body SHA256 in a decision as a downloaded empty file.

normally after recording this failure. Acquisition elapsed1.417534700seconds;
qualification/freeze/acquisition guards returned0 and reported no Disk154/NTFS140.
This is recorded ownership, not a host-wide process inventory. No escalation,
TLS/proxy change, retry, resume, alternate host/tool or replacement was attempted.

The unchanged frozen entity audit reports PASS_SCOPED_ENTITY_PROVENANCE with
PDF_ready=false. It reconstructs source selection from retained E798 metadata
and verifies the limited stopped transfer record. It does not establish a PDF
or historical identity. The original final checker is UNRUN. Additive
results/E799/v1/independent_audit_v2.json is post-result failure preservation;
P0 remains PARTIAL_NEGATIVE_FINAL_BRANCH_NOT_QUALIFIED_BEFORE_SOURCE,
P1 NOT_READY_NO_HTTP_RESPONSE_OR_PDF, P2 UNKNOWN_UNVIEWED.

## Correctness and exposure

Before acquisition,128 finite producer/reference checks covered literal source
selection, bounded decimal values, URI/redirect/transfer/hash/trailer/challenge
decisions, geometry and observation schemas. Four actual source-free process
cases exercised success, failure, timeout with kill/wait, and an artificial
eight-page pypdf/pdfinfo/Poppler render. The eight generated blank pages were
checked by PNG CRC/dimensions, not manually viewed. Runtime/library/native-binary
fingerprints were frozen. These controls missed the negative-final branch and
do not prove network readiness, universal wire integrity or human reading accuracy.
Post-result v2 tests preserve that distinction and reject ten mutated failure
records; they do not change the old gates or repeat the source request.

E798's Tomus1/Tomus2 conflict,1775/Latin metadata and437/436image-count ambiguity
remain unchanged. The scan front matter and the catalogue marker55 remain unread.
No native corpus block, protected holdout, original historical manuscript image,
DCS/CATMuS/global dictionary, new transcription, word rule or complete encoder
was admitted. All raw versions/checksums/witnesses/uncertainties/frozen failures
and exposure logs remain separate. No language, actual key, translation or
Voynich decipherment is established. Local CPU only; no cloud/reset/push/contact.

## Additive preservation correction

The first seal check caught one v2 hash recorded too early: its own still-open
stdout log was empty when hashed, then received the final summary line. It
refused to seal before any index/exposure-log mutation. Original v2 audit,
verifier, failed seal and both logs are preserved. The v3 post-close addendum
requires exactly that one changed path, verifies the final line and terminal
guards, and freshly hashes all114old bindings plus the correction records.
Original v2 alone is not a fresh all-bindings pass. Neither correction changes
the source outcome, original P0partial, or any gate, request, parser or exposure.

# E838 — Known preprint PDF retained; printed identity and methods unread

19 October 2026. Registration `884be8aaf`; qualified freeze/local commit
`2cb72327b` preceded the sole request.

## Plain-language explanation

The project already knew Turenne's preprint from its abstract. We want to review
a specific claim about rare repeated initial-letter sequences: how was the event
chosen, and what probability model makes it rare? That is a possible question
about a proposed writing mechanism, not evidence for Hebrew, Arabic, plants,
word meanings or a decipherment.

E838 obtained a response from the known paper's version-pinned PDF route. The
response has the expected PDF header and ending, and its transfer records pass
an independent audit. This prepares a later review. We have not opened pages,
confirmed the printed title or author, parsed the PDF, or checked any scientific
claim. A separately frozen opening-page review is the next step.

## Observations

One unauthenticated GET of `https://arxiv.org/pdf/2609.20835v1` returned HTTP200
and 4,542,755 bytes, below the frozen 8MiB cap. No redirects/retries/followups.
The v1 suffix is an explicit operational version-pin hypothesis based on LR003's
version record and unversioned citation PDF link; it is not an independently
verified printed version or source-provided literal pinned file link.

SHA256: `40eeb61e00b794c05748e03a85107ea4edef24793efe13fe05c07b7ff964bcb0`.
MD5: `e9191859950f034f9e5c4c085f4893dd`.
These describe retained bytes. There was no external size/hash oracle.

P0 `PASS_SCOPED_PROVENANCE`, 474 checked bindings. P1
`NOMINAL_PDF_ENTITY_ONLY`; P2 `PRINTED_IDENTITY_UNVERIFIED`; P3
`DOCUMENT_METHOD_AND_NATIVE_NOT_READY`. All actual children ended, required
stages completed and guards were clean. No document body display or parser ran.

## Correctness and limitations

Qualification passed 36 finite checks, 14 actual staged-function fixtures and
three real process controls (success/failure/timeout). The changed-interior-byte
fixture is deliberately admitted when its envelope remains valid: no external
checksum oracle is invented. Synthetic stage chronology, guards and process
receipts are labeled. They test branches, not host provenance. Producer and
reference are separately written but share Python facilities. Two executable
fingerprints are selected, not a full runtime/TLS/trust-store inventory. OP005
retention is unchanged; universal strict HTTP wire framing is not proved.

This is a known-work acquisition, not a discovery, replication, peer review or
method endorsement. The LR003 displayed July28 date/2609 identifier discrepancy
remains unresolved. LR153's rejected fresh-discovery proposal remains rejected.
E837's refused exact morphology attachment remains closed without workaround.
No native corpus, protected split, image, source code or other attachment was
opened. The original 11 actual historical P0 partials and all frozen failures
remain unchanged. No language/key/meaning is established; structural fit is not
translation.

## Preserved artifacts and next scope

Protocol: `experiments/E838_KNOWN_PASTICHE_PDF_ACQUISITION_PROTOCOL.md`.
Registration/freeze: `data/metadata/E838_preregistration.json` and
`data/metadata/E838_code_freeze.json`. Raw response and error sidecars:
`data/raw/external_methods/E838/00_entity.bin`; ordered headers/UTC/checksums in
`results/E838/v1/run/receipt.json`. Qualification/stages/independent final:
`results/E838/v1/`. Ignored raw bytes are local, not promised in a Git clone.

Next register the opening-page window, fixed rendering limits, identity check,
method-record questions and public-example quarantine before parsing or views.
Do not silently extend pages or adjust rendering after an unclear result. A
missing record in a bounded window will not prove it is absent from the paper.
All useful work stays local; no publication/contact/cloud/reset.

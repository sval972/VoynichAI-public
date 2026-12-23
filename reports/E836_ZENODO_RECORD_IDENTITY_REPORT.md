# E836 — Primary metadata identifies a possible morphology-paper review

19 October 2026. Registered at `3b1ec5460`; qualified code frozen and committed
at `3d3e1b3a6` before the request. The protocol remains unchanged.

## Plain-language explanation

The question was whether a search result really points to the claimed Voynich
paper. Its attachment list also mentioned an apparently unrelated HIV paper.
We requested the primary record's metadata once, checked the retained response
independently, and read only a fixed projection of identity and file fields.

The record has the expected title and four listed files. Both filenames seen
in the search result are present. There is also a separately named Voynich PDF
of 163,508 bytes. That is a concrete possible source for the next review. The
mixed listing does not show that either paper is wrong, that any file contains
what its name suggests, or that the record is fraudulent. No document was fetched.

This moves the project from an uncertain search lead to a specific document
candidate. It contributes no manuscript reading, word meaning, language, key,
or independently verified morphology result. The next step is a separately
registered bounded acquisition of the exact Voynich PDF, verifying its supplied
size and checksum before admitting it for a later frozen method review.

## Observations and gates

- One unauthenticated GET, HTTP 200; 8,609 retained entity bytes. No redirect,
  retry, pagination, file request, source image, corpus access, or follow-up.
- P0 `PASS_SCOPED_PROVENANCE`, 490 checked bindings. P1
  `CHECKSUM_RETAINED_JSON_ENTITY_ONLY`; P2 `RECORD_IDENTITY_FIELDS_ONLY`;
  P3 `FILE_INVENTORY_METADATA_ONLY`. Document/method/native admission remains false.
- Record ID is integer 23113674. The exact title is *Structural Decipherment
  Without Lexical Recovery: A Cross-Validated Morphological Analysis of the
  Voynich Manuscript*.
- Creator, affiliation, ORCID, publication date 2026-10-03, DOI
  10.5281/zenodo.23113674, preprint type, CC-BY-4.0 and open-access field are
  provider assertions, not independently verified status or permissions.
- The legacy file list contains these literal names, in source order:

| Name | Represented bytes | Represented checksum |
| --- | ---: | --- |
| Voynich_Structural_Decipherment_Zenodo_Metadata_v1.0.txt | 4,595 | md5:f7504d80b72a21498b08546e2fae2acd |
| Voynich_Structural_Decipherment_Without_Lexical_Recovery_v1.0.docx | 50,611 | md5:e2b826b865da51c0e852fc0e8f9f6690 |
| Voynich_Structural_Decipherment_Without_Lexical_Recovery_v1.0.pdf | 163,508 | md5:c7d56f0d87122337ac38495b83253d81 |
| Dominik_2026_Ensemble_Geometric_Persistence_HIV1_Env_Glycan_Shield.pdf | 400,265 | md5:d86c8df25f431e7fe4a3da5e52e197b4 |

These are metadata checksums; no listed file's bytes were verified by E836.
The uncertainty forecast that both search-listed names would be present was
supported. Two additional represented filenames were observed without changing
the frozen forecast or treating search omissions as contradictions.

## Validation, reading and limits

Before source access, qualification passed 59 finite checks, 14 cases exercising
the actual staged producer/entity/final functions, three actual reader cases,
and real owned-process success/failure/timeout controls. All actual children
ended. Synthetic stage guards, process identities and transport receipts are
explicitly labeled; they are branch tests, not independent host evidence.
Producer/reference implementations are separate but share Python facilities.
Only two executable runtime fingerprints were selected; this is not a complete
runtime, TLS, operating-system, or trust-store inventory. OP005 retention is
reused unchanged and does not prove universal strict HTTP wire framing.

The final audit preceded projection and reading. One 2,983-character ASCII
chunk was requested once, returned complete, and immediately recorded. No
description, abstract, references, native examples or document text was read.
Raw response, ordered headers, error sidecars, hashes, process receipts, original
search return, typed unknowns and whitelisted file objects are preserved.
There is one semantic observer; no external reviewer or peer-review claim.

The original 11 historical P0 partials remain unchanged. No closed native-image
reader, corpus split, search family, manuscript grid, source refusal or failed
source protocol was reopened. Structural fit is not translation.

## Reproducibility artifacts

Protocol: `experiments/E836_ZENODO_RECORD_IDENTITY_PROTOCOL.md`.
Registration/freeze: `data/metadata/E836_preregistration.json` and
`data/metadata/E836_code_freeze.json`.
Raw response: `data/raw/external_methods/E836/00_entity.bin`, with its checksum
in the receipt and independent audit. Stages, qualification and final audit:
`results/E836/v1/`. Reading plan, ledger, intent and return:
`results/E836/v1/reading/`. Raw local payload availability is not a promise that
a Git clone contains ignored source bytes. No push or publication.

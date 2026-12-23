# E1057 — Exact version-record bibliographic metadata

## Plain-language explanation

**Question.** Can a public version-pinned metadata record clarify the title,
author and date labels of the already known paper? Earlier retained HTML and PDF
labels did not establish what their different dates meant.

**Approach.** Make one ordinary verified-TLS GET to the exact registered API URL,
with no redirects or retry. Refuse body reads on unsuitable status/headers. Parse
only a complete bounded UTF-8 entity. Compare ElementTree and Expat witnesses for
the fixed title, sole author, exact version identifier and labeled UTC dates.
Preserve raw bytes, parsed text and normalization separately. Display one bounded
status/date aggregate; source prose, abstracts, names and unexpected IDs stay private.

**Findings.** The two complete selected-field ledgers agree. The fixed identity forecast is True. Provider-labeled dates are shown below without an inferred chronology.

**Limitations.** One provider lineage is not independent documentary corroboration.
Matching bibliographic metadata cannot authenticate correspondence to the earlier
PDF bytes, establish peer review, prove writing/deposit chronology or resolve
every template/date label. A refused or unavailable response gives no bibliographic
answer. Both parsers share a runtime and source. Underlying network/cache/wire and
operating-system buffering are not traced. No PDF/page, attachment, algorithm,
manuscript image or native text was opened by this scope. No language, key, sound,
meaning, translation or decipherment has been established.

**Next step.** Preserve the result and unresolved date/version roles. Do not retry
another API variant, identifier, host, client, copy, link or page. The incomplete
generator remains closed; E1053's consumed partial aggregate is not recovered.
The research priority remains independently assessable physical text units and
meaning constraints, with training-only exploration and frozen holdout gates.

## Correctness, provenance and bounded exposure

The first qualified freeze included its still-live guard log. Release planning
rejected that binding before any request. Original code, qualification and freeze
remain unchanged. Separate v2 code excludes only its own live freeze files and
passed the complete owned qualification again before release/source execution.

Registered exact source: https://export.arxiv.org/api/query?id_list=2609.20835v1
The route was an explicitly proposed metadata endpoint, not a previously verified
source-provided link. History lookup and manual prior reviews preceded registration.
Negative index results did not prove first use, independence or pristine evidence.
The prospective one-byte overflow probe never raises the complete-entity cap.

Owned fixtures qualify header refusals/zero reads, one logical opener, exact and
over caps, partial/error/EOF handling, strict XML and selected fields, date validation,
namespaces, normalization and complete independently implemented ledgers. Full
process checks include both actor positions, failure/missing/deadline/disagreement,
ledger corruption and source mutation. Qualification is computational verification,
not authentication of historical claims or independent paleographic judgment.
Code/input/runtime are frozen and the local release committed before the request.
All owned children ended. One exact aggregate was received complete and retained.

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "status": "NORMAL_RECORD",
  "primary": true,
  "entry_count": 1,
  "identity": {
    "ID": true,
    "title": true,
    "authors": true
  },
  "dates": {
    "published": {
      "UTC": "2026-07-28T16:51:57Z",
      "day_equals_prior": true
    },
    "updated": {
      "UTC": "2026-07-28T16:51:57Z",
      "day_equals_prior": true
    }
  },
  "PDF_byte_correspondence": "NOT_VERIFIED"
}
```

Transport: {"EOF": true, "body_status": "COMPLETE", "explicit_read_calls": 2, "logical_open_calls": 1, "observed_body_bytes": 3187, "private_error_class": null, "status": 200}.

Exact observed entity identity: {"SHA256": "49dd51ea485f52b8aa6f1d1bbc799ff07d96ecd182f31a952c96b39ff398217b", "bytes": 3187, "path": "data/raw/external_methods/E1057/retained_entity.bin"}. Raw bytes remain project-local and Git-ignored; no clone availability is promised.

All raw/checksums/uncertainty/separate witnesses/frozen protocols/results/split-exposure logs/28originalpartials/LFS/map/no-body/unsupported/unread/refused/closed scopes preserved. Main47TRAIN/28VAL/26FINAL and providerTEST roles unchanged. No push/publication/contact/cloud/provision/reset.

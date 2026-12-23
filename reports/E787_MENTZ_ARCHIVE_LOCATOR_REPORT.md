_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E787 — Frozen public catalogue search did not locate the fuller Mentz edition

17 October 2026. Registration `5c35b8469`; producer and separate checker frozen
and committed `b89d09c41` before all requests. Historical catalogue DEVELOPMENT.

## Plain-language explanation

**Question.** Can a public catalogue locate the fuller 1912 edition cited by
later historians? Rose's earlier article omits essential rules, so a complete
shorthand encoder cannot be reconstructed from the article we have read.

**Approach.** Three searches were fixed before seeing results: the distinctive
title word, the surname Mentz, and a periodical title with 1912. We saved the
returned bytes, kept every displayed record, and requested separate metadata
only for the first qualifying title leads. No book, article, image or OCR was
downloaded. Checksums and the rejected records remain available.

**Findings.** Both title leads were catalogue copies of a different book:
Kaeding's German frequency dictionary, dated 1898. Neither satisfies the frozen
identity checks for Mentz's 1912 work or the Dresden periodical. The periodical
query returned zero. The broad surname query returned 50 of 99 records; none
of those displayed records qualified. The original predictions therefore fail
to provide the desired source, even though retrieval and record checks passed.

**Limits.** These bounded queries are not a complete catalogue search, and a
zero result does not establish that the work is absent. Search field and
wildcard behavior were hypotheses. Other Mentz records were outside the fixed
first page. The two Kaeding records are separate catalogue copies, not two
independent witnesses of the medieval shorthand rules. Their document files
were inventoried from metadata, not opened or used as replacement evidence.

**Next step.** Consider a separately registered search using Arthur Mentz's
given name and the periodical title without the unsuccessful date condition.
Keep all current failures closed, preserve the unresolved 57/67 citation, and
require source identity and complete operative rules before designing an
encoder. No Voynich language, actual key, meaning or decipherment is established.

## Observations and frozen decisions

| Request | Observed result | Retained entity bytes |
|---|---|---:|
| `title:stenographiesystem* AND mediatype:texts` | numFound 2, both 1898 Kaeding leads | 907 |
| `creator:mentz AND mediatype:texts` | numFound 99, first 50 displayed, none title-qualified | 14,352 |
| `title:korrespondenzbl* AND date:1912 AND mediatype:texts` | numFound 0 | 400 |
| metadata `bub_gb_PHEVAAAAYAAJ` | LEAD_OR_UNKNOWN; title/creator/year fail target | 160,996 |
| metadata `hufigkeitswrter00kaedgoog` | LEAD_OR_UNKNOWN; title/creator/year fail target | 133,396 |

All five ordinary GETs returned 200 and passed the exact-URL, identity encoding,
complete-entity and strict-JSON gates. Total **310,051 entity bytes**. No redirects,
retries, HTML challenge or shared access stop occurred. Parent elapsed 5.830321
with no Disk154/NTFS140 or stop reason. No assets, document files, scripts,
new native images, native text blocks, protected bodies or global dictionary.

Both item metadata records explicitly give year/date 1898, Kaeding as creator,
and no volume. The raw title strings differ in Unicode composition; they were
preserved separately without normalization. The producer's broad title-lead
predicate intentionally admits the word Stenographiesysteme in these dictionary
titles; it is a lead predicate, not a work-identity predicate. No post-result
predicate repair or replacement selection was made. The first item inventories
one PDF-like file, the second two; none downloaded. Literal names, size, MD5,
SHA1, private/rights and all other metadata remain in each full raw response
and the derived file ledger. No inference of article presence or completeness.

## Verification and uncertainty

`results/E787/v1/independent_audit.json` reports
**PASS_SCOPED_RECORD_AND_FROZEN_GATES**, **112 checked bindings**, five actual
network starts, exact entity hashes/bytes, cross-query selection and source-local
identity replays. It imports no E787 producer. Reused E781 producer/reference
JSON/HTTP modules and entity-retention modules were unchanged and hash bound.
The audit also replays prior 36 JSON and nine HTTP fixtures. New qualifications
include 12 title, 30 identity/year/conflict, five cross-query selection, twelve
metadata JSON, five catalogue schema, three exact URI, invalid-index/slot and
exclusive-path controls. Five synthetic-child cases exercise the actual parent
loop for six-request bounds, 403, HTML under an incorrect MIME type, individual
bad JSON continuation, and timeout stopping. Those cases make no network calls
and do not independently test actual sockets or OS termination.

**P0:** scoped stored execution/retention check passes. **P1:** bounded catalogue
and separate metadata available. **P2:** desired work/container identity
**NOT_READY**; both item classifications LEAD_OR_UNKNOWN. Complete medieval
encoder remains **NOT_READY**. Predicate agreement, finite controls and byte
preservation do not certify adequate historical definitions, literal accuracy,
implementations. The original source claims, uncertain authorship, witness
differences, 57/67 citation and omitted rules remain unresolved.

Raw entities: `data/raw/external_methods/E787/00_entity.bin` through
`04_entity.bin`. Plans, request headers, receipts, source hashes, echoed query
parameters, selection dispositions, analyses and parent/child chronology:
`results/E787/v1/run/`. No extraction or aggregation of Voynich holdouts.

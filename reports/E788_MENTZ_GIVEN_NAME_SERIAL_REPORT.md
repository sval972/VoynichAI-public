_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E788 — No qualified fuller-edition lead; bounded Archive search family closed

17October2026. Preregistration `511e953cd`; producer/separatechecker freeze
`cf1237d38`, both before requests. Historical catalogue DEVELOPMENT only.

## Plain-language explanation

**Question.** Did the previous search miss the fuller Mentz edition because the
author query was too broad, the periodical date condition was unhelpful, or the
title was indexed under separate words? The earlier Rose article omits actual
verb rules, so it cannot support a complete shorthand encoder.

**Approach.** We fixed three new queries before execution: Arthur and Mentz in
the creator field, the periodical title without a date, and the two title stems
for shorthand and Middle Ages. A fixed filter could select up to three new
metadata records. Already checked Kaeding copies were excluded. No document,
image or OCR was downloaded, and no query was changed after results.

**Findings.** The author query returned a different work from 1906. The broad
periodical query returned 50 of 75 catalogue records; no displayed record met
the frozen title/year-or-volume condition. The word-part query selected an
1896 study of Goethe and Tironian notes. Its separate metadata did not qualify
as Mentz's1912 edition or the Dresden periodical. The desired source is still
unread, and the productive encoder remains incomplete.

**Limits.** A bounded query failure is not proof of absence. Twenty-five
periodical records were outside the first page; catalogue descriptions can be
incomplete, and the query syntax itself was a hypothesis. The 57/67 citation
conflict was neither resolved nor used to infer a date. The Goethe study's
title is a broad lead, not evidence about the missing medieval rules. We did
not open its PDF or promote it to replacement evidence.

**Next step.** The preregistered stopping rule closes this Archive edition-search
family. Review an independent primary-source or witness route and register any
new acquisition/identity experiment before execution. Preserve the unavailable
edition and incomplete rules as explicit limitations; do not build a historical
encoder by filling them with guesses. No Voynich language, actual key, meaning,
translation or decipherment has been established.

## Observed requests and decisions

| Fixed request | Observed result | Entity bytes |
|---|---|---:|
| `creator:(arthur AND mentz) AND mediatype:texts` | 1: Beiträge zur Osterfestberechnung bei den Byzantinern;1906; rejected title | 527 |
| `title:korrespondenzbl* AND mediatype:texts` | 75 total;first50; no qualified displayed serial | 11,418 |
| `title:stenograph* AND title:mittelalter* AND mediatype:texts` | 1:1896Goethe/Tironian-notes study; selected lead | 633 |
| metadata `goethesbeziehung00dewi` | LEAD_OR_UNKNOWN; fails work/author/year/serial/Dresden checks | 12,829 |

Four GETs, all 200, **25,407 exact entity bytes**, parent elapsed2.8401794sec;
no Disk154/NTFS140 or stop reason. No retries, redirects, access challenges,
auth, cookies, extra queries/pages, PDF/body/OCR/image/native/protected access.

The selected item gives title *Goethes beziehungen zu den tironischen noten
[microform], der geschwindschrift des mittelalters und der modernen stenographie*,
creator *Dewischeit, Curt, b.1874*, date1896, no year/volume field. It inventories
literal `goethesbeziehung00dewi.pdf`, derivative TextPDF, size4,461,298bytes,
MD5ee18eb2f4770c42b8880e0428736f32d/SHA15486cb2fb6c4c1abc986a2bbcd0a9dc40104d377.
Those are remote metadata claims, not verified document hashes; file not fetched.
All metadata fields and file records remain in the raw response and ledger.

## Correctness and verification scope

`results/E788/v1/independent_audit.json`:
**PASS_SCOPED_RECORD_AND_FROZEN_GATES**, **115 bindings**, exact4actualstarts,
URLs/rawsizes/hashes/schema/selection/chronology. New source-free qualifications:
29lead predicates,5cross-query selection cases,3exactURIs,4invalidindices,
4invalidslotcounts,2exclusivepath controls. Thirty unchanged E787 identity/year
fixtures and twelve JSON fixtures replay in the checker; older E781 36JSON/
9HTTP fixtures also replay. Five actual-parent/synthetic-child scheduling cases
cover six-request cap, shared403, HTML with wrong MIME, individual malformedJSON
continuation, timeoutstop. Synthetic cases use no sockets and do not test actual
OS child termination. Reused E787 schema/identity, E781 JSON/HTTP and retention
modules were unchanged and hash-bound. Checker imports no E788 producer.

P0 scoped stored execution checks pass; P1 boundedJSON metadata available;
wrote separate implementations. No external peer review, independent historical
verification, universal wire-framing validation or complete catalogue search is
claimed. Finite controls cannot establish that these source definitions are
sufficient for decipherment. Source bytes, editions, witnesses, uncertainty,
failed results and split/exposure logs remain separate and preserved.

Raw copies `data/raw/external_methods/E788/00_entity.bin` through`03_entity.bin`;
plans/headers/echoedparameters/selection/receipts under`results/E788/v1/run/`.
All artifacts/TEMP/cache local; noGPU/Azure/install/reset/push/publication/contact.

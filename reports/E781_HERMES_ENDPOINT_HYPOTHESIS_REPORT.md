_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E781 — Valid catalogue response; no records for the fixed year query

## Plain-language explanation

We tested a fixed public search request to find the 1874 Hermes journal containing
Rose's partial *Ars Notaria* edition. The request worked and returned zero records.
The service repeated the intended search terms and settings in its response.
Because no records qualified, no item metadata or source PDF was requested.

This is a narrow negative result. A journal can be present without the expected
search-year field, or under different title/date metadata. It is not evidence
that the historical edition is absent, nor evidence for or against a Voynich
reading. A separately registered title/date comparison is the next step; the
zero result and original request remain unchanged.

## Frozen method and evidence

Registration `275f3b7f2`; qualified producer and separate checker committed before
data in `defae68af`. E780 remains closed at its negative documentation gate.
E781 explicitly tested a source-informed endpoint hypothesis, not a repaired
E780 pass. Exact query: `title:hermes AND year:1874 AND mediatype:texts`; requested
fields identifier,title,date,year,volume,creator,mediatype; identifier ascending,
50 rows, page 1, JSON. Exact encoded request is in the plan/receipt.

One ordinary GET, HTTP200/application-json, exact URL, complete retained entity,
330 bytes. SHA256 `2bbba9cba1226be0b37470c0082069c97bc7bad7b0f62bf5c64ab75966b0ab46`.
Raw source: `data/raw/external_methods/E781/00_entity.bin`. The response gives
integer status0, numFound0, start0 and an empty docs array. Echoed query/qin match
the registered query; fields, sort, rows50 and start0 match the request. This
supports request execution, not completeness or correctness of archive indexing.

**P1 catalogue JSON admission PASS; P2 no container lead / NOT_READY.** The first
three rule selected no IDs, so zero metadata GETs, PDFs, images or article text.
No second query or substitute candidate was attempted in E781.

Thirty-six JSON, nine HTTP, eight unsafe-ID and two exclusive-path controls
passed source-free. The pre-data frozen independent implementation audit passes
19 bindings, reconstructs the actual request/admission/empty selection and checks
peer review or a full wire-framing theorem. All completed guards report no
Disk154/NTFS140 events; all owned stages ended normally.

## Preserved limits and exposure

The item-metadata success branch was fixture-qualified but not exercised on actual
items. Nothing establishes journal issue completeness, article presence, rule
readings, Rose/Tilbury attribution, or Mentz's unresolved page-count identity.
Catalogue metadata is development evidence. No native/DCS/CATMuS/protected corpus
body or new native image was read. No original historical article was admitted.
Raw bytes, frozen results and separate witness requirements remain. Structural
fit is not translation; no language, sounds, intended key, meaning or decipherment.

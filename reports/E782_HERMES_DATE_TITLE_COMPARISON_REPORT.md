_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E782 — Date query empty; journal-title query yields twenty other-date records

## Plain-language explanation

We checked whether the previous empty search was caused by using the year field
or an overly broad journal title. The fixed date-1874 search returned zero; the
fixed Hermes-and-Philologie title search returned twenty records. None had a
displayed 1874 date. No candidate passed the registered selection, so no item
metadata or article PDF was requested.

This narrows these particular search routes, not the archive's holdings. A
volume can have incomplete or mistaken catalogue dates, and journal titles can
be recorded differently. The next registered search should test volume 8 and
an explicitly hypothetical neighboring date, preserving every conflict until
an actual scan can be checked. No historical year is corrected from arithmetic.

## Method, observations and outcomes

Registration `f4f81ea8b`; source-free qualification and producer/checker freeze
committed `c58ec9486` before data. Two fixed GETs; same endpoint, requested seven
fields, identifier ascending, rows50/page1/JSON. No pagination or substitutions.

1. `title:hermes AND date:1874 AND mediatype:texts`: HTTP200, complete380bytes,
   numFound0/docs0. Server qin repeats the original query; its query field expands
   date1874 to a calendar-year timestamp range. SHA256
   `42dcf0a1b59accc1dd7a2bf35da89d24d9b39b47776201239e4adf62d856e210`.
2. `title:hermes AND title:philologie AND mediatype:texts`: HTTP200,
   complete4,665bytes, numFound20/docs20. SHA256
   `5bb7290cf67d9a622be59ae8c2cea0a19c365e008883b503e93b627eec3a0948`.

Raw responses are `data/raw/external_methods/E782/00_entity.bin` and
`01_entity.bin`. All twenty records and dispositions remain in source order.
Their displayed dates run from1867 to1960; none begins1874. These are source-local
metadata claims, not verified publication years or a complete journal inventory.
Examples include explicit volume2/date1867 and volume26/date1891; extrapolating
volume8 from them would be a hypothesis, not a date correction. LR133's article
metadata still says Hermes8(3),1874,303–326. The physical-year issue is unresolved.

**P1 bounded catalogue JSON PASS; prediction that date query finds leads failed;
P2 target selection/metadata NOT_READY.** Zero selected IDs; no item requests.

Important schema limitation: actual returned `year` fields are integers. E782's
frozen rule permits only scalar/list strings for supplied year/date fields and
therefore rejects those records as unknown/conflicting. Both implementations
reproduce that rule. It is not silently relaxed after seeing the data. None of
the displayed dates supplies1874 anyway. The original E781 catalogue helper's
generic first-three list is retained as an unused diagnostic; E782's separate
explicit-year ledger alone governs metadata selection.

## Checks, exposure and limits

Twelve date, four cross-query selection, two exact URL, four invalid-index, three
invalid-slot and two exclusive-path controls passed source-free, with unchanged
E781 JSON/HTTP gates bound by hashes. Pre-data independent checker passes19
bindings and reconstructs both receipts,5,045entitybytes, empty selection,
library assumptions; this does not certify adequate definitions, indexing,
physical collation or historical readings. Strict universal wire validation is
not claimed. Completed guards had zero Disk154/NTFS140 events; owned stages ended.

Two catalogue GETs, zero item metadata/PDF/image/article-rule reads. No native
textual corpus, protected body, global dictionary or new native image. This is
development literature metadata, not held-out decipherment evidence. Preserve
raw bytes, separate copies, uncertainty, closed failures and exposure logs.
No language, sounds, actual key, meaning, translation or decipherment established.

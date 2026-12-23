_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E793 — Component query returns parent volume; exact-ID gate stops follow-up

17 October 2026. CLOSED; component-ID lookup family closed by its registered
no-lead rule. Registration `818213502`; code freeze `a916dec80`, before request.

## Plain-language explanation

**Question.** Can the identifier listed beside *Aristotelis Ars Notaria* locate
a component record with descriptive metadata, without guessing record numbers?

**Approach.** Registered an exact identifier-field query and one conditional
metadata request, permitted only for the first literal identifier match.
Declared the catalogue's brace/semicolon interpretation before data. Qualified
and froze the producer and separate checker, then retained the original response.

**Finding.** The response contains one record, but it is the parent volume:
pointer607275, identifier `IT:FI0100_Plutei_30.29`, title `Hugonis Satiliensis
geomantia et alia aliorum opera`. It is not the requested component identifier
ending `_0016`. The literal gate rejected it. The conditional metadata request
did not run, and no component pointer or folio range was established.

**Limitations.** The endpoint's `exact` mode did not yield a literally equal
identifier in this attempt. Its matching/indexing behavior, identifier-field
role and catalogue brace interpretation remain unresolved; we do not diagnose
the cause from one result. This is not evidence that the listed work is absent.
The E792 contents statement remains positive catalogue evidence. No original
page, text body, complete encoder, language, actual key or decipherment is
admitted by this lookup.

**Next step.** Preserve and close this identifier lookup without alternate
spellings, titles, fields, query modes, browsing or pagination. Separately test
the known parent volume's compound-object structure. Provider documentation
names the structure method but the retained section lacks a complete signature;
any alias/pointer/format construction must be an explicit bounded hypothesis.

## Actual source and decision

Exactly one GET, no retry/redirect or follow-up. Its full URL is in
`results/E793/v1/run/00_plan.json`: searchstring
`identi^IT:FI0100_Plutei_30.29_0016^exact^and`, percent-encoded as frozen, returning
title/identi/subjec/conten/relati. E792's first matching raw pipe entry remained
at index15, displayed XVII, attributed Aristoteles, with original braces intact.
The derived identifier removed only the declared outer delimiters. E789's literal
Plutei secondary alias and E790's unique identifier/return fields passed the gate.

HTTP200/application-json, complete661bytes. Raw source:
`data/raw/external_methods/E793/00_entity.bin`, with full SHA256 in receipt,
independent audit and seal; separate empty error graph retained. Pager start
`"1"`, maxrecs`"20"`, total integer1. Returned collection `/plutei`, integer
pointer607275, shelfmark `Plut.30.29`, conten empty string; raw catalogue reference
and unknown fields remain intact. Records/order/types/duplicates were not merged,
truncated or repaired. This result is the same parent catalogue entity, not a
new independent witness. Title equality to the source component title is false.

P1 **COMPLETE_JSON_ENTITY_ONLY**; P2 **QUERY_METADATA_SCHEMA_ONLY**;
P3 **NO_QUALIFIED_COMPONENT**. Stop **NO_QUALIFIED_COMPONENT**. No metadata gate,
second plan, second network start or conditional metadata entity exists. The
lookup family closes without manuscript-absence or historical-identity inference.
The old-to-modern mapping remains UNVERIFIED and Aristotle authorship unestablished.

## Verification and exposure

`results/E793/v1/independent_audit.json` reports
**PASS_SCOPED_COMPONENT_METADATA_RECORDS / PASS_SCOPED_PROVENANCE**:98 frozen
bindings, one network start,661entitybytes, independent source grammar/URI/schema/
first-lead/conditional-stop/raw-byte/hash/chronology/owned-process/guard checks.
Parent elapsed1.086837seconds; all owned children ended. Guards ended zero, no
Disk154/NTFS140 or stop event. Actual new requests were one, despite maximum two.

Before source,15source,12URI,10query,11metadata,20body and seven synthetic driver
cases passed. They distinguish identifier from title equality, preserve the first
of duplicate leads and typed pointers, reject malformed source delimiters and
unsafe identifiers, and stop correctly on HTML/transfer/timeout or no lead.
Unchanged HTTP/strict-JSON/process/path/retention controls were reused by hash;
finite controls are not universal wire-framing or historical certification.

No conditional metadata field reading occurred because its request was NOT_RUN.
The returned query ledger was read after the terminal independent audit. All
exposure is descriptive catalogue DEVELOPMENT. Zero manuscript body/OCR/fulltext/
vocabulary/image/browser/manifest/native/protected/DCS/CATMuS/global dictionary
requests. Holdouts, distinct historical witnesses and prior qualifications persist.

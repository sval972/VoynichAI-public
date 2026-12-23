_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E804 — Fixed metadata inventories for the two E803 Willis items

17 October2026. Before implementation/requests. Metadata DEVELOPMENT only.

## Plain-language question and prior evidence

E803's complete primary catalogue response gives six Willis records. Its frozen
first-two rule selected rows0/1, catalogued1602 and1638. No book or rule was read.
This experiment asks what those two exact digitized-item records describe,
which files they list, and what access restrictions they actually report.
The aim is a traceable source for a future executable shorthand control, not a
new statistical fit or evidence of transmission to Voynich.

Literal IDs and documented Archive /metadata/{ID} URLs are frozen in
logs/source_history_lookups/E804_planned_items_v1.json, derived from
results/E803/v1/manual_metadata_observations.json without changing characters.
Both exact-URL OP006 lookups are unmatched within its old bounded index; manual
E803/LR148/LR149 and E798 interface review establish lineage/prior exposure.
Unmatched does not mean first use, pristine or independent confirmation. Do not
merge1602/1638, other Willis authors, digital dates, copies or editions. E803's
query family stays closed, and no discussion-thread escape was repaired.

## Frozen requests and stopping

At most TWO ordinary GETs, exactly these selected IDs in row order:
0 bim_early-english-books-1475-1640_the-art-of-stenographie-_willis-john_1602
1 bim_early-english-books-1475-1640_the-art-of-stenographie_willis-john-stenograph_1638
URLs are https://archive.org/metadata/ plus each entire safe literal ID.
No query, search, variant ID, paging, extra item, file/PDF/OCR/image/manifest
request, browser, HEAD, redirect/retry, cookie/account/loan/auth/challenge,
certificate/proxy/provider change. Authorize network wrapper before first
attempt. Each slot has one start at most. A transport/access/HTML/challenge/
deadline failure stops the remainder. A complete admitted JSON/schema failure
may leave the second already frozen independent slot; this is not a fallback
for a failed file. Preserve skipped slots and the reason.

ordered headers, full entity or prefix, hashes and separate exception/error
fragments. No strict wire-framing claim. HTTP200/same requested-resolved URL/
application-json or text-json MIME/identity or absent encoding/EOF/no exception/
declared-length agreement required BEFORE strictUTF8 JSON parsing. Cap is not
EOF. Independent entity child must end before parser. HTML or challenge text
does not become catalogue data merely because MIME says JSON.

## Metadata and file-record gates

Strict JSON rejects duplicates/nonfinite/overflow/invalidUTF8. Item schema is
object/no error/errcode/non-true success, metadata object with identifier exactly
the requested scalar ID, files list <=50000 objects. Preserve entire original
metadata and file list with raw types, order, fields and uncertainty. Unknown
types or wrong ID fail schema; never normalize an ID to make it agree.

P1 CHECKSUM_RETAINED_JSON_ENTITY_ONLY on admitted transport, otherwise NOT_READY.
P2 ITEM_METADATA_SCHEMA_ONLY if schema fits, otherwise NOT_READY.
P3 PDF_FILE_RECORDS_ONLY if schema, explicit JohnWillis creator and stenograph
title (unchanged E803 lexical gate) fit and at least one file is PDF-like:
name string ends.pdf or format string contains pdf, case-insensitive. Otherwise
NOT_READY_OR_UNKNOWN. This is a file-inventory finding, not book identity,
complete collation, a usable/public PDF, original signs, rules or encoder.
Preserve every file, not only candidates; retain exact PDF indices/JSON pointers/
raw name/format/size/md5/sha1 and any other fields. Do not construct download URLs
or pick a byte-acquisition file in E804.

Record raw presence/type/value separately for top-level is_dark/is_restricted,
metadata access-restricted-item/restricted/rights/licenseurl and each PDF private
field. Interpret only explicit bool True/False or case/outer-whitespace-insensitive
strings 'true'/'false' as EXPLICIT_TRUE/EXPLICIT_FALSE; absent is MISSING, other
types/values UNKNOWN. Rights/license fields are source claims, not legal advice
or public-access proof. Missing private/restriction flags do not establish public
access. A restriction on one file is not silently assigned to all files/copies.
Any later file request requires a new source-specific protocol/history/access
gate. Never request an explicitly private/restricted/hidden file or bypass access.

Record all dates/title/creator/edition/page-count fields as reported. Do not
authenticate printed authorship or edition number from metadata, conflate first
edition and revision, or infer physical chronology from identifiers. Same provider
and related works are not independent witnesses to one unchanged system.

## Verification and exposure

Before requests, qualify producer and independent reference for exact two URLs/
ID/order/budget, HTTP/strictJSON/schema/name/file detection/flag raw-type states,
reader functions with synthetic positive/negative responses and disclose synthetic
process receipts separately from actual owned-process controls. Freeze code,
reader and controls and commit first. Independent final code imports no new
producer; recheck raw bytes/hashes/gates/order/owned PIDs/deadlines/guards before

After terminal independent audit, read the complete derived two-slot metadata
ledger once if <=200000 compact ASCII characters, frozen6000-character chunks;
larger stays explicitly unread, no chosen excerpt. Preserve plan/hash/chunks/
one-time receipts/output limits. No source-informed gate repair. Any incidental
unrelated native examples remain quarantined documentary exposure. No original
book/PDF/image/OCR/rules/native/protected/DCS/CATMuS/global dictionary body.

Max2 GETs/2MiB each/4MiB raw;45sec socket/120sec network child/30sec checker/
300sec parent. Expected<5min/<16MiB new disk/<256MiB RAM/localCPU. Notify before
run, checkpoint each ended child/response; no retry. All artifacts/TEMP/cache
inside project. Disk154/NTFS140 stop/notify/end-wait recorded owned children/no
dependent stage. Plain-language report/exposure/state/local commit; preserve
raw/checksums/witnesses/uncertainty/frozen failures/splits. No GPU/Azure/install/
reset/push/publication/contact. Full encoder NOT_READY, no language/sounds/key/
meaning/translation/decipherment. GoalACTIVE toward20% remaining; latest35%remaining/
65%used, finish or safely checkpoint active stages before stopping.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E795 — Retained structure shape diagnostic, without label values

17 October 2026, before diagnostic implementation/execution. E794 returned one
complete15,377-byte JSON entity but failed its frozen tree schema/resource gate.
That result and parser stay closed/unchanged. No manual page/node labels were
read. E795 is explicitly post-response exploratory metadata diagnosis, not a
new pristine source or a repair of E794. No GET, browser or external source.

Question: what bounded JSON shape explains the mismatch, without reading page
titles, files, pointers, manuscript content or changing the extraction rules?

Bind E794 entity/receipt/audit/seal. Recheck complete JSON and source checksums;
source cap4MiB. Use the unchanged strict decoder and independent decoder by hash.
Record root type and separate root gates: object/errors/success/type presence,
type field JSON kind/nonempty-string, page/node presence. Do not expose scalar
values (including pointer numbers, file strings or type string values).

Preview in raw source order, root depth0 through depth4, first32children per
dict and first2elements per list, at most2048 preview rows/200000 compact ASCII
JSON characters. Each row: raw JSON pointer when <=2048characters, otherwise
null with explicit omission; depth, JSON/Python kind, string character/UTF8 byte
length/representability, container length, displayed dictionary key descriptors
(first32, exact key if <=128characters else null/explicit length/omission),
children selected/omitted by bound and depth-stop flag. Keys are schema names,
not instructions. Preserve JSON-pointer escapes; never follow a path. No scalar
values, full-text extraction, corpus features or page index. Bounds/cutoffs and
partial preview coverage explicitly reported, not full hierarchy verification.

P1 retained strictJSON only, P2 BOUNDED_SHAPE_DIAGNOSTIC_ONLY. A root condition
failure can identify a sufficient rejection of the old gate; passing root gates
does not locate every deeper failure. No post-hoc modification/rerun of E794 or
old manifests. Any newly informed extractor requires separate preregistration,
synthetic qualification, freeze/commit and independent check before execution.

Qualify producer and separate checker on source-free nested/order/escaped-key/
depth/child/row/character/key/path bounds, types/Unicode and no scalar leakage.
Freeze both and commit before reading actual raw structure. Independently
reconstruct preview from original bytes, inputs/code/fixture checksums, prior
failure, storage guard and output scope; no producer import. After terminal audit
and reading are not external peer review or independent human evidence.

Local CPU <30sec/<32MiB RAM/<2MiB newdisk; all artifacts/TEMP/cache project-local.
Use storage guard; Disk154/NTFS140 stop/notify, no other experiment. No network/
image/body/OCR/vocabulary/IIIF/manifest/browser/script/native/protected/DCS/CATMuS/
global dictionary access or original-page reading. Metadata DEVELOPMENT only.
Plain-language report/state/local commit, preserve raw/checksums/witnesses/
uncertainty/frozen failures/split logs/closed holdouts. No GPU/Azure/install/
reset/push/publication/contact. Full encoder NOT_READY; no language/key/
translation/decipherment. GoalACTIVE toward roughly20% allowance remaining.

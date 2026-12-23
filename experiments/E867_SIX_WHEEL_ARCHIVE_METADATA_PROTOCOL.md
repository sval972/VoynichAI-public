_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E867 — Six fixed wheel archives and embedded metadata

19 October2026. Register/commit before implementation/ZIPparse. Plain-language
question: do all six verified files have coherent bounded archives, complete
perfile RECORD hashes and matching embedded package identity/tags? What exactly
do embedded metadata headers say compared with the retained release metadata?
Predict all6archive/RECORD agreements and all6expected embedded identities/tags;
separately predict each literal Requires-Dist list matches its release metadata
when that source list is nonnull. Null versus absent is separately reported,
never silently normalized into equality. No runtime/recognition/native claim.

## Sources and prior exposure

Only six exact profiles in data/metadata/E867_source_preparation.json, including
literal source paths/sizes/SHA256/expected name-version/dist-info folder/
filename-tag components and prior release-field presence/null/license claims.
Five E865verified editions00..04 plus separate E866wcwidth edition; original
E865NOT_READY/nativenotstarted/namededitionABSENT and old negatives unchanged.
Six new SHA history lookups UNKNOWN, manual completed E865/E866/LR162records
known. These bytes have been hashed/nominal-signature checked, not previously
ZIP-directory/file/header parsed; no first-use/pristine/global absence claim.

## Archive and RECORD contract

Adapt qualified E858two-reader archive/RECORD functions with change manifest,
preserving originals: producer basePython3.13 ZipFile plus manual local-header/
extent/CRC checks; reference bundledPython3.12 manual central/local structs/
DEFLATE/CRC. Shared zlib/CRC/SHA/base64/CSV/email primitives limit independence.
Keep E858classic single-disk ZIP-only/no ZIP64/no unsupported encryption/flags/
methods; exactly contiguous nonoverlapping local extents, unambiguous EOCD,
literalASCII paths1..256/no control-backslash-colon-absolute-empty-dot-dotdot,
case collisions/aliases/symlinks rejected. Unknown bounded extras preserved,
ZIP64/Unicode-alias extras refused. No path extraction or target-code execution.
Cap rawarchive8MiB (timm exceeds E858old2MiB), compressedmember8MiB; retain
uncompressedmember8MiB/aggregate32MiB/membercount2048/ratio200 bounds. These
are prospective limits, no expansion after source refusal. DEFLATE complete
stream/expectedsize/CRC32/SHA256 for every member, sorted RECORD coverage of all
non-directory files, sha256 base64url canonical43chars/exact declared decimal
size; only literal RECORD self row may have empty size/hash. All member rows/
hashes/layout retained computationally; no source-code/body semantic review.

RECORD directory is profile's exact dist-info folder, parameterized explicitly
without shared mutable globals. Required exact METADATA/WHEEL each<=64KiB/
strictUTF8/scalars; header parsers preserve arrays/presence/raw sourcebytes,
state parser-normalization limits. Header fields: Name/Version/Requires-Python/
Requires-Dist/License/License-Expression/License-File/Classifier;
Wheel-Version/Root-Is-Purelib/Tag/Generator. <=128values/field, each<=4096scalars.
Identity verdict requires one canonical expected Name, literal expected Version,
Wheel-Version1.0, one Root-Is-Purelib value true-or-false (reported, no guessed
expected value), expanded WHEELTag set exactly filename tag Cartesian product.
No marker/specifier evaluation/default filling/field repair. Literal duplicate
Name/Version/tag anomalies retained as failed identity, not hidden by cleanup.

Compare literal Requires-Dist lists and Requires-Python with separate original
release fields; source null/empty/absent versus no embedded headers explicit.
Preserve raw embedded license headers/classifiers and prior release claims as
separate witnesses; no included license body read/terms-clearance conclusion.
Inventory only license/COPYING/NOTICE basename locators inside exact dist-info,
plus .pth/entry_points.txt/.data/scripts locators (not semantic review/permission
to execute). No package Python/compiled body/README or metadata description
display. Fixed root counts/members/RECORD/header data retained, no extrasfollowup.

## Gates, correctness and reading

Two owned workers30s each/total120s, each fixed six-profile pass. Base stdlib
producer and bundled stdlib reference -I -S -B, no target/tooling imports.
P0scoped provenance orPARTIAL required stage/deadline; P1SIX_ARCHIVE_RECORD_
INTEGRITIES iff all6parse/RECORD+independent outputs agree; P2SIX_EMBEDDED_
IDENTITIES_ONLY iff all6identity verdicts, else NOT_READY; P3NO_INSTALL_TARGET_
IMPORT_WEIGHTS_MODEL_NATIVE. Requirement literal comparisons reported separately,
not silently merged into identity/runtime success. Archive refusal retained
perfile diagnostic; no new cap/path/member/protocol or file/version substitution.

Source-free E858archive corruption/path/bounds/RECORD cases adapted to explicit
dist parameter/newcaps, plus new6profile identity/tag-compression/header/
missing/timeout/deadline/corruption tests. Explicitly reuse unchanged hashbound
E865strictreader5/processcontrols3/releasegate10 qualification without claiming
fresh replay; changed reader projection cap checked sourcefree. Runtime paths
from qualified E858/861 freshly hashed before use, selected not fullOSattestation.
Freeze code/source/priorbindings/qualification/runtime/four registrationgitshow;
completed clean freeze/local exact committed release/separate completedexclusive
qualify additively, original independent finalonce60s/no backfill.

One original ASCII metadata summary<=48000scalars:6archivecounts/integrity/
identity/tag/header arrays/source comparisons/rootcounts/hooks/license locators,
no full member/RECORD lists or license/code bodies. Full computational records
retained with hashes. Exclusiveintent/strictbytepairedreturn; cap/incomplete
stop/no retry/shortening. CPU<2min/newstorage<64MiB/monitoredguard/allchildren
ended; allnewartifacts/cache/TEMP projectlocal/noGPU/Azure/network. No install/
target import/weights/model/images/native bodies/features/stats/training/holdouts.
New plain-language report/exposure/state/scopedseal/localcommit; then explicit
dependency-marker closure/runtime freeze, not automatic import. E855absences/
12P0partials/E856design/E861current-byte and repeatlimits/E847reservedflags/
raw/checksums/separatewitnesses/uncertainty/frozenresults/splits/LFS/mapping/
closedscopes preserved. No language/key/translation. GoalACTIVEtarget29/latest40;
no reset/push/publication/contact/cloud provisioning.

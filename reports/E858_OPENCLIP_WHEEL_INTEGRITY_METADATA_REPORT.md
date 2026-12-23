_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E858 — Wheel integrity and embedded metadata

19 October 2026. CLOSED. Registration db772233b;
qualified release 4fc85b4d4. P0 PASS_SCOPED_PROVENANCE
(226 bindings); P1 ARCHIVE_INTEGRITY_AND_EMBEDDED_IDENTITY;
P2 METADATA_LICENSE_ONLY_CODE_UNREVIEWED;
P3 NO_EXTRACTION_INSTALL_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** Is the retained OpenCLIP wheel internally intact, and what does it
actually say about its version, dependencies and software license?

**Approach.** A standard Python ZIP reader and a separately written directory,
local-header and bounded-decompression reader checked the same retained bytes.
Both verified every file against the wheel's RECORD checksums. Only package
headers, wheel headers and the exact included license were read as text.

**Findings.** Both readers agree on 125 files and 1,768,630 uncompressed bytes,
with complete per-file checksum coverage. The embedded identity is
open-clip-torch 2.24.0, Python >=3.7 and py3-none-any. All 21 dependency strings
match LR161 literally after header parsing, including training-extra markers.
All six registered code paths are present; their hashes and line counts are
retained, but their code has not been reviewed. The registered predictions pass.

There is a licensing discrepancy: the License header is UNKNOWN, the classifier
says Apache Software License, and the included LICENSE has MIT permission and
warranty wording. LR161's empty license field/null expression remain separate
provider claims. This report preserves the discrepancy without choosing one
field as an authoritative statement of all terms.

**Limits.** Integrity is not software safety, authorship, compatibility or model
ability. Both readers share zlib/CRC/SHA/CSV/email primitives, so their agreement
is not a fully independent security audit. Internal RECORD checks are not a
publisher signature. The included text addresses software/documentation; it
does not resolve model-weight or dataset terms. No language, key, translation,
botanical truth or word-picture link is established.

**Next step.** Register a fixed review of the six code modules, including model
loading, preprocessing and tokenizer paths, before selecting a dependency
runtime. No installation, weight acquisition or model execution is admitted by
this result. E856 remains a prospective known-source control design.

## Boundaries, correctness and operations

The exact E857 wheel is 1,497,056 bytes, SHA256
2537dbe76c8008caa46652bc97cb32bceeae56baff6289e7b4eb22539a80c801.
No new retrieval occurred. Raw bytes, member order, names, flags, methods,
offsets, attributes, sizes, CRC and uncompressed SHA256 are retained separately.
All files were decompressed as bytes only for integrity; no extraction, source
AST/module-body review, import, exec, package install or hook execution occurred.
Metadata description/readme body remains unreviewed. Header-parser normalization
is not byte-verbatim evidence; original archive bytes remain authoritative.

Root counts: open_clip 108, training 12, dist-info 5. No entry-point/.pth/script
locators were found under the registered predicate. This is not an unrestricted
software-security conclusion. Full arrays/RECORD are hashbound, not all names
were displayed. Six fixed paths are __init__.py, factory.py, transform.py,
tokenizer.py, model.py and pretrained.py under open_clip/.

Qualification: 48 source-free archive cases, six actual staged
driver/checker cases, five strict-byte readers and three real owned-process
controls; plus 10 release-gate cases and two actual selected-runtime
unsafe paths, case collisions, symlinks, encryption, ZIP64, overlap, truncation,
CRC/RECORD/hash/size, metadata and input/member/aggregate/ratio limits rejected.
Duplicate/overlap warnings came from deliberately malformed synthetic fixtures.
No actual wheel was parsed during qualification.

Freeze 206 project bindings/24
selected runtime files, with built-in module origins and interpreter/DLL backing
handled explicitly. Four git-show registration byte checks, completed clean
freeze guard, local release commit and completed exclusive launch permit preceded
Original independent final ran once before one 7082-scalar ASCII
projection, COMPLETE and paired by strict bytes; no second view or shortening.
The small recorder used direct base Python, no separate guard claimed.
All owned children ended and monitored guards were clean; not global disk-health
proof. No source pixels, weights, model, protected native body, features,
statistics, training or holdout access. E855 original partial/missing artifacts,
12 original P0 partial scopes, E853 negative, E854 exploratory continuation,
E847 conditional reserved-group exposure flags/exclusions and uncertainty remain.
Raw sources/checksums/separate witnesses/frozen results/splits/LFS/commit map and
closed scopes are unchanged. No push, publication, contact, Azure or reset.

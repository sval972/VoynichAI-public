# E861 prospective pre-import inventory amendment v2

19 October 2026. Original inventory v1 stopped before all-package completion;
no code freeze, launch permit, actual target-import pipeline or numeric result.
No actual P0 partial added. Original CPU inputs/versions/path order/tolerances
and predictions remain unchanged. This amendment is committed before v2 runs.

The v1 implementation imposed a stronger condition than the registered current-
installed-byte inventory: every nonbytecode payload except RECORD itself needed
a declared RECORD checksum. Torch's10,938 nonbytecode files/4,649,015,511bytes
passed, then torchvision stopped on its LICENSE row's empty hash/size. That
Torch per-file hash list was held in memory and not persisted before the stop;
only the completion-count log and raw metadata/RECORD copies survive. Do not
claim first-attempt per-file fingerprints were retained. V2 recomputes them.

Manual metadata-only review of preserved torchvision RECORD found201 unhashed
nonbytecode literal rows, including RECORD self and a second spelling with a
Windows backslash. Original generation/publisher provenance is not established.
No package code or license body was semantically reviewed. Empty hashes do not
prove corrupt bytes or correct publisher bytes. Never fill them in or rewrite
the environment/RECORD. Existing source versions remain separate.

V2 records every current nonbytecode file's SHA256 and byte count, checks declared
hash/size when present, and labels missing declared hashes UNKNOWN_CURRENT_BYTES
ONLY. Preserve each literal row name/hash/size and row index. For this Windows
installed RECORD only, accept slash/backslash spelling with exact raw spelling
retained, resolve under project/selected bundled root, reject absolute/colon/NUL/
outside-root paths. Record raw-name aliases to the same resolved path explicitly;
do not merge source rows or infer independent copies. Unique-physical-file counts
are separate from literal-row counts. This is installed-byte identity, not wheel
integrity, signed publisher evidence or software safety.

Before new inventory, qualify missing-hash/alias/containment/declared-hash/size
cases without target imports. Use exclusive payload_inventory_v2 output; preserve
the original v1 code/guard/log/raw copies and failure. Write a per-distribution
checkpoint as each completes, then final manifest, avoiding loss of completed
identity lists on a later failure. Existing8GiB/40000file/bounds and bytecode
exclusions unchanged; no file skipped because its checksum is missing.
All remaining preregistration requirements and research boundaries remain.

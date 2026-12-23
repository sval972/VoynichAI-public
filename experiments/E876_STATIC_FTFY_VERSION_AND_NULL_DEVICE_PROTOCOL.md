_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E876 — Static ftfy version binding and specific NUL-device diagnosis

19October2026. Register/commit before implementations, correctness controls or
actual source analysis/device probes. E875P0PASS/P1NOT_READY and its missing
original tokenizer/SFAPIprobes stay unchanged. No original runtime retry.

Plain-language questions: what bounded static version binding is in the exact
ftfy entry source, and is the observed Windows NUL endpoint the specific null
character device? These are two separate observations. Predict exactly one
supported module-top-level literal __version__ assignment, different from the
metadata release6.1.3. Its value is NOT assumed. Predict NULmaps solely to
\Device\Null and a separately opened handle reports FILE_TYPE_CHAR and accepts
the fixed19synthetic bytes. Neither prediction changes an old gate.

## Static source question

Use only data/metadata/E876_source_preparation.json's262144byte-bounded raw
snapshot/SHA of the exact E875ftfy entry file. Preserve original source, archive
and metadata release as separate witnesses. No import, exec, eval, target API,
alternate module/source hunt, code modification or full body/license/header dump.
Producer BASE3.13AST vs reference BUNDLE3.12tokenize/manual literal parsing.
Enumerate direct module-top-level assignments/deletions/augassignments whose
target is bare __version__. Support one simple direct assignment or simple str
annotation with a single quoted unescaped ASCII literal [A-Za-z0-9._+!-]{1,128};
compound/chained/dynamic/escaped/nonliteral forms =>unsupported. At most8bindings;
strictUTF8/scalars/syntax/caps. No full control-flow/import/effect analysis: a
static literal does not prove the old unlogged runtime attribute or all possible
future values. Store line/column/literal/status/count, not surrounding code.
Metadata6.1.3and any literal stay separate, not silently relabelled equal.

## Specific Windows NUL question

No device operation during source preparation or sourcefree qualification.
Actual producer QueryDosDeviceW('NUL') with1024WCHAR cap: retain returncount,
last-error and exact returned UTF16LE bytes as project-local raw data; independently
decode bounded scalar/multi-string identity. Ref makes its own bounded mapping
query, then ONLY IF the current mapping is exactly one \Device\Null opens literal
\\.\NUL with CreateFileW/OPEN_EXISTING/write access, requires GetFileType==2
(FILE_TYPE_CHAR), then writes exactly ASCII SYNTHETIC_E876_ONLY (19bytes), checks
WriteFile success/count and closes the owned handle in finally. If mapping/type/
platform/API/error/cap fails, do NOT write or try another device/path. No named
ordinary file, disk, pipe, COM/PRN or broader outside-root permission. Null sink
consumes bytes without a persisted project artifact; this is the exact semantics
being tested before any future policy exception. Mapping/handle replacement races
and all OS internals are not atomically attested. Shared Windows kernel/native
API/ctypes/OS/storage limit independence; two marshalling/decoding paths plus a
different handle-type/write check are not an independent kernel implementation.
Never change E875policy, remove its denied events or classify them retroactively
as successful. A later new runtime needs a prospective exact-device policy and
qualified separate metadata/code version expectations, if these results justify it.

## Qualification, release and preservation

Fresh sourcefree static-binding fixtures (simple/annotated/multiple/chained/
compound/nested/dynamic/invalidUTF8/syntax/caps); independent native-query parser
fixtures and fake API adapters covering wrong/multiple/empty/truncated/surrogate/
oversize/error mapping, wrong/invalid handle/type/write count/close, proving no
open/write before identity/type admission. No real device query/open/write in
qualification. Fresh failed/missing/timeout/deadline/corrupt receipt stages;
reuse E865reader5/process3/gate10 explicitly not fresh reexecution.
Selected BASE/BUNDLEctypes/_ctypes/Python and kernel32/KernelBase fingerprints
operationally recorded before release, not full OS/security attestation.

One BASEproducer/one BUNDLEreference -I-S-B with fresh project cache prefixes,
30s each/total90s/finalonce60s. No target package imports/real BPE/model/weights/
images/native manuscript data/network. Snapshot<=262144bytes; raw device query
<=2048bytes/pass/newoutputs<16MiB. Freeze qualified code/inputs/runtimes/four
registrationgitshow checks/completed clean freeze/localcommit/separate exclusive
missing-artifact backfill. Source/API refusal can be P0complete with NOT_READY;
required process/deadline gaps P0PARTIAL. Preserve all failed originals.

P1STATIC_VERSION_LITERAL_AGREES iff two complete independent static results agree
with exactly one supported literal. Separate prediction that literal!=6.1.3.
P2SPECIFIC_NUL_MAPPING_CHARACTER_SINK_VERIFIED iff both mappings exact and reference
handle/type/write/close evidence meets the fixed predicate. P3NO_TARGET_IMPORTS_
MODEL_WEIGHTS_IMAGES_NATIVE. No retroactive E875value proof or readiness claim.
One derivedASCII summary<=8000scalars: sourceSHA/versionclaims/binding positions,
querycounts/decodedmapping/handle-type/write/close verdicts only; no full code/
headers/licenses/vocab/E867replacement. Exclusive intent/strict-byte paired
return/cap or incomplete stops/no shortening/retry. New plain-language report/
exposure/state/scopedseal/localcommit/checkpoint. All artifacts/caches/tmp under
project; existing software untouched. Preserve14P0partials/E855-E870-E872missing
originals/E875missingSFprobe/E873unregistered draft/E856design/E861differences/
E867capstop/E847reserved flags/rawsources/witnesses/uncertainty/holdouts/LFS/Gitmap.
No language/key/meaning/translation or cloud/push/publication/contact/reset.

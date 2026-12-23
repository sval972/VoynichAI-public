_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E870 — Pinned import origins and limited synthetic runtime probes

19 October2026. Register/commit before payload inventory/code/target imports.
Plain-language question: do the materialized seven-package overlay and selected
existing libraries import from the fixed sources and perform limited tokenizer/
serialization operations as predicted, with independent checks? Predict all
eleven primary imports/metadata versions/current module-byte identities match,
ASCII tokenizer outputs equal the independent reference, and a tiny synthetic
safetensors round trip has exactly the expected values. This is not full-model
readiness or botanical/manuscript recognition.

## Fixed sources and boundaries

data/metadata/E870_source_preparation.json freezes31selected distribution
profiles, literal METADATA/RECORD paths+SHA, allowed payload roots, eleven primary
imports and site order. Source preparation hashed those documents but did not
parse RECORD rows/hash payloads/import new targets. E868declared dependency
closure31nodes/39active/401inactive and E869519files/13842426bytes are prior
evidence, not runtime proof. New source-history lookup of E869analysis SHA is
UNKNOWN; manual completed records authoritative, not pristine/first-use evidence.
E861prior selected numeric imports/known30current-vs-RECORD discrepancies and
bytecode exclusions preserved; E867original summary-cap stop remains closed.

Runtime bundledCPython3.12.14 -I -S -B; explicit ordered sites:
1 environments/E869_bioclip_pinned_overlay/Lib/site-packages
2 environments/torch260_cu124/Lib/site-packages
3 existing bundled Python3.12 Lib/site-packages
4 environments/kraken600_cpu_overlay/Lib/site-packages.
No pip/resolver/package version/site-order changes after outputs. Existing
environments and E869overlay read-only. No new GET, weights/model construction,
source/control images, native bodies/features/statistics/training/holdouts.

## Phase A — prospective current-byte inventory before imports

This phase freezes CURRENT selected bytes, not a publisher-integrity admission.
That criterion is fixed BEFORE observing new RECORD differences; do not claim
declared hashes match when they do not. Preserve raw METADATA/RECORD, literal
rows/aliases/declared sizes and hashes, current resolved path/size/SHA and all
match/mismatch/missing-hash/malformed/unsupported-declaration states separately.
Compare exact known E861tuples without repairing or inventing causes; any new
differences remain UNKNOWN-cause/current-bytes-only. Declared differences do not
silently become matches or prove safety. Missing/unreadable/out-of-root/reparse
payloads or caps prevent inventory completion and therefore target imports.

Only each profile's exact allowed software payload root, never broad project/
native-data access. RECORD absolute/drive/NUL paths refused; relative parent and
Windows-backslash aliases retained literally, resolved then required inside that
specific root. Reject reparse traversal; preserve duplicate resolved-path claims
and unique resolved-file-path index, not a hardlink/physical-disk uniqueness proof.
Generated .pyc/.pyo/__pycache__ rows explicitly excluded, their raw rows retained.
No source environment writes/deletes/cache cleanup. Bounds:31profiles,<=40000
unique resolved payload paths/<=8GiBcurrent bytes;<=40000rows/profile and100000
total rows; metadata<=2MiB/RECORD<=16MiB/rawdocuments aggregate<=64MiB.

CSV/declaration/path/file-hash routines/chunk sizes, compare complete current
identities and declaration states. Shared hashlib/CSV/OS/storage limit
independence. Expected ~5GiBread per pass,1–3min/<96MiBnew metadata; hard limits
worker300s/total720s/newmetadata<256MiB. Notify before execution, monitored
storage stop/checkpoint, no imports until complete. Qualify sourcefree record/
alias/null/mismatch/malformed/path/missing/cap cases first. Dedicated inventory
code freeze/completed guard/exact local commit/exclusive completed inventory
or backfill. Then freeze the completed pair/index/rawdocs into runtime release.
No third full global payload-hash replay is claimed; actual loaded files receive
fresh checks against this snapshot during runtime and independent verification.

## Phase B — fixed imports, caches, audit and probes

Fresh project-local bytecode-cache prefix selected BEFORE research/target source
imports; require it empty, no clearing/reuse. -B means no bytecode WRITES, not
general suppression of existing cache reads. Qualify the fresh-prefix behavior
with a synthetic valid-but-wrong old-cache control and unchanged source fixture;
do not touch real existing caches. Source-free control proves ordinary source
cache lookup behavior only, not all interpreter/frozen/native-code execution.

Redirect TEMP/TMP/TMPDIR/XDG_CACHE_HOME/TORCH_HOME/TORCH_EXTENSIONS_DIR/HF_HOME/
HF_HUB_CACHE/HUGGINGFACE_HUB_CACHE/TRANSFORMERS_CACHE/MPLCONFIGDIR/NUMBA_CACHE_DIR/
TORCHINDUCTOR_CACHE_DIR/TRITON_CACHE_DIR/PYTORCH_KERNEL_CACHE_PATH/CUDA_CACHE_PATH
inside project/cache/E870. HF_HUB_OFFLINE/TRANSFORMERS_OFFLINE=1,
PYTHONDONTWRITEBYTECODE=1, CUDA_VISIBLE_DEVICES empty, OMP/MKL threads1.
Python audit hook denies socket.connect/getaddrinfo and Python-level writes/
filesystem mutations outside new E870cache/tmp/results roots; record attempts.
Existing sites/overlay cannot be written. This is monitored Python audit,
not an OS firewall, complete native side-effect or all-DLL attestation.

Explicit imports in frozen order: torch,torchvision,numpy,PIL,ftfy,
huggingface_hub,sentencepiece,safetensors,wcwidth,timm,open_clip. Check direct
distribution metadata versions for all31profiles without eagerly importing all
their top-level APIs. Primary module origins must belong to their selected
profile/site and match current inventory; version attribute if present must
match metadata, absence reported UNKNOWN rather than invented. Every loaded
module file under selected sites must have a current snapshot match; unexpected
site files =>NOT_READY, no auto-admission. Record research-tooling/stdlib/builtin/
nonfile origins separately; no __file__ assumption for builtins. No complete
transitive Windows DLL/OS/security proof. Target source-file hashes do not prove
an atomic adversarial filesystem snapshot. torch.set_num_threads(1); CPU tensors
only/no explicit CUDAavailability query or GPU kernels/model training.

Tokenizer: open_clip.get_tokenizer('ViT-B-16'), local installed architecture/BPE
assets with exact E860/E869 hashes, no hf-hub route. Fixed synthetic strings:
empty; 'SYNTHETIC'; 'synthetic test'; 'A. B-C'; and80space-separated 'A' words.
No digits/apostrophes/non-ASCII token-rule claims. Expect default lowerclean,
ASCII letters/period-hyphen groups, BOS/EOS/zero padding/context77 and documented
overlength truncation with final EOT. Independent BASEstdlib reference builds
the fixed byte-to-Unicode/vocabulary/first48894merge ranks from the exact gzip,
implements BPE independently and the restricted ASCII lexer/whitespace/lower
rules; checks complete token-ID matrices. No vocabulary dictionary/merge words
display or real E856prompt encoding here; source asset header/unused rows kept.

Safetensors: create CPUcontiguous float32 probe matrix
[[0.25,-0.5,1.5],[2.0,0.0,-3.5]], key 'probe', metadata
{'source':'SYNTHETIC_E870_ONLY'}; save_file then load_file(cpu), exact values/
shape/dtype/device equality. Keep generated small file under results/E870,
not BioCLIPweights. Independent stdlib little-endian header/strictJSON/dtype/
shape/offset/24payload-byte/float checks; no pickle/custom allowlist.

P0scoped provenance orPARTIAL required runtime stage/deadline. P1PINNED_IMPORTS_
ASCII_TOKENIZER_AND_SYNTHETIC_SERIALIZATION_PASS iff expected origins/versions,
fresh loaded module hashes, zero real audit attempts and independent probes pass;
else NOT_READY. P2SELECTED_RUNTIME_PROBES_ONLY_NOT_FULL_MODEL_READY;
P3NO_REAL_WEIGHTS_MODEL_SOURCE_IMAGES_OR_NATIVE. Keep failures/partial ledgers;
do not rerun imports/change versions/site order/token rules to rescue original.
One bundled runtime worker120s and one BASEstdlib reference60s/total300s/
original finalonce60s. Reference imports no target packages. On caught runtime
failure retain diagnostic/partial ledger and P1NOT_READY, not a proven cause or
independently reproduced import failure. No inference about arbitrary tokenizer
inputs/complete model numerics/weight-loading or biological accuracy.

## Correctness, release, display and preservation

Fresh synthetic inventory/declaration/path/alias/missing/bounds tests, independent
ASCII BPE toy-table/byte-map/boundary tests (named runtime mechanism, not language
evidence), synthetic safetensors good/bad headers/offsets/dtypes/bytes, sourcecache
and denied-network/write controls. Real staged failed/missing/timeout/deadline/
corrupt runtime/checker paths with sourcefree receipts; reused E865reader5/
process3/releasegate10 explicitly not fresh. No real target imports during
qualification. Fix sourcefree failures additively with originals preserved.

After PhaseA, final code/input/currentinventory/runtime fingerprints/four
registrationgitshow checks/completed clean freeze/local exact commit/separate
completed exclusive runtime permit BEFORE actual imports. Stop eachnonzero;
original final once, no backfill. One derived ASCII summary<=14000scalars:
current inventory/declaration counts, versions/primary origins/module-match and
audit counts, synthetic tokenizer/serialization verdicts. No raw metadata
headers/optional requirement/license/tag dump, replacement E867summary, full
vocab/real prompts/images. Full ledgers/results retained/hashbound. Exclusive
intent/strict-byte paired return; cap/incomplete stops/no shortening/retry.
All new artifacts/cache/tmp project-local/existing sites read-only. CPUfirst/
noGPU/Azure/requests; notify long inventory run/time/storage/stop plan. Plain-
language report/exposure/state/scopedseal/localcommit; then separately frozen
weights and E856control-image/font/executable protocols if justified.
Raw/checksums/separatewitnesses/uncertainty/frozenresults/splits/LFS/mapping/
closedscopes/E855absences/12P0partials/E847reservedflags/E856design/E861limits
preserved. No language/key/translation. GoalACTIVEtarget29/latest37/noreset/
push/publication/contact/cloud provisioning.

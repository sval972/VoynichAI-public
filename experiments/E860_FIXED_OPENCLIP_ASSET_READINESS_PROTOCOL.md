_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E860 — Fixed architecture and tokenizer asset readiness

19 October 2026. Register/commit before implementation or semantic asset reads.

## Plain-language question and predictions

Does the candidate wheel contain the exact architecture configuration and a
well-formed bounded tokenizer table needed for the prospective local control?
Predict the ViT-B-16 architecture JSON equals the pinned model's model_cfg from
LR157, and the tokenizer's exact consumed merge prefix produces the declared
49,408 vocabulary slots. If architecture fields differ, preserve every field
and report the difference; do not change either source or select another file.
This is static software readiness, not model execution or manuscript evidence.

## Known source and fixed semantic scope

Exact E857 wheel1497056 bytes/SHA256
2537dbe76c8008caa46652bc97cb32bceeae56baff6289e7b4eb22539a80c801.
History lookup UNKNOWN_IN_INDEX_COVERAGE plus manual E857 acquisition/E858
125-member integrity and header/license/E859 six-module review. Known retained
bytes, not first use or independent publisher evidence. E858 all-file hashes
already establish two fixed asset locators without semantic body review:

- open_clip/model_configs/ViT-B-16.json,294 bytes/SHA256
  66d48767ab11591f4af2d2d1bf21845c3f2bea17ac70e0989991ff166a53ae52.
- open_clip/bpe_simple_vocab_16e6.txt.gz,1356917 bytes/SHA256
  924691ac288e54409236115652ad4aa250f48203de50a9e4722a6ecd48d6804a.

Only those two payloads become semantic inputs. Whole-wheel integrity may be
rechecked as bytes; no other bodies, code modules, images, URLs or assets. All
original source bytes/checksums remain unchanged. No package import/execution,
install, model weights, tokenization of prompts or native text, transforms,
tensors, source pixels, inference, network or environment mutation.

Producer ZipFile member reads versus frozen E858 independently written archive
reader (all other members bytes-only) with exact row/hash/size agreement. Shared
zlib/CRC/SHA primitives limit independence, not security or authorship proof.
Architecture <=4096 bytes/strict UTF8/scalars/duplicate-key/nonfinite rejection;
preserve full parsed object and raw bytes. Compare against LR157 exact retained
config_object.model_cfg, no default filling or field normalization. Shared JSON
parser primitives are explicit; schema checks/independent comparison not an
independent JSON grammar. Missing or mismatched architecture=>NOT_READY.

BPE gzip input<=2MiB/output<=8MiB; one complete gzip member/no concatenation or
trailing bytes. Producer bounded GzipFile.read(cap+1) with independent zlib gzip
decoder max_length(cap+1)/eof/unused/unconsumed checks; preserve original gzip
bytes plus decompressed raw bytes as nonimported research artifacts. CRC/size
validated by gzip decoders, shared compression primitive limitation explicit.
Strict UTF8/scalars, LF-delimited rows, each line<=1024 scalars, total<=300000
lines. Preserve literal first-line header, exact counts and whole-plain SHA256;
do not display merge words or use vocabulary semantics/native matching.

Exact E859 tokenizer slice merges[1:49152-256-2+1] = first48894 after header.
Require at least48894 postheader rows; each consumed row splits into exactly
two nonempty whitespace-delimited symbols, no duplicate consumed merge pair.
Construct byte-unicode seed mapping independently by the two documented
algorithms from E859, initial256byte tokens +256 end-word forms +48894 merged
strings +2special tokens. Require49408 slots AND49408 unique strings; preserve
any collision as negative, no duplicate-removal, alias or tokenizer change.
Hash canonical consumed pairs, full vocabulary slot list and seed mapping;
compare both readers. Extra unconsumed rows counted/preserved, not silently
discarded from source. No actual tokenizer/ftfy/regex/torch import or encode.

## Decisions, views and qualification

P0 selected provenance PASS only if both required stages completed and independent
checker agrees; missing/failed/deadline required stage PARTIAL, no backfill.
P1 FIXED_ASSET_INTEGRITY or NOT_READY; P2 architecture/table readiness, including
separate architecture-equality and vocabulary-structure predictions;
P3 NO_RUNTIME_WEIGHT_MODEL_OR_NATIVE_ADMISSION even if both pass. Independent
checker once; no original-result rerun/repair. Own workers30s/total120/final60.

One postfinal ASCII projection<=10000 scalars: exact architecture and pinned
model_cfg plus explicit differences; BPE header/counts/hashes/uniqueness only,
no merge-word list. Exclusive intent/one original view/immediate strict-byte
paired return; incomplete or cap failure=>stop/no shorter/repeated view.

Source-free small gzip/JSON/archive fixtures: complete single-stream positive,
corrupt/truncated/concatenated/trailing/oversize gzip, badUTF8/scalars, duplicate
JSON keys/nonfinite/architecture mismatch, short/duplicate/malformed merge rows,
vocabulary collision and input/line bounds. Large expected-prefix fixture may
be synthetic generated strings, not actual asset. Both independent extractors/
table algorithms plus real staged success/failure/missing/timeout/deadline/
corruption, strict-byte readers and owned-process controls before source.
Frozen qualification/code/source/runtime bindings, four git-show registration
byte checks, local release commit, completed clean freeze guard and separate
nonzero before dependent action. Preserve every failure and original code.

CPU<2min/storage<32MiB/all owned children ended/storage guard. All artifacts,
caches and TEMP project-local. Plain-language report/exposure log/state/seal/local
commit. E855 original partial/absences and12original P0 partial scopes, E853
negative/E854 exploratory/E856 prospective design/E858 licensing discrepancy/
E859 static-review limits/E847 reserved-group flags/exclusions/uncertainty and
closed scopes preserved. No native protected bodies/features/statistics/training/
holdouts/language/key/translation. Target29remaining/no reset/push/publication/
researcher contact/Azure provisioning.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E859 — Fixed six-module OpenCLIP source review

19 October 2026. Register and commit before implementation or module-body reads.

## Plain-language question and predictions

Which exact code paths would load a local model, transform images and tokenize
text in candidate OpenCLIP 2.24.0? This is a prerequisite for a reproducible
known-source control, not a manuscript-reading or translation experiment.
Predict factory exposes create_model/create_model_and_transforms/get_tokenizer,
transform exposes image_transform, tokenizer exposes SimpleTokenizer, model
exposes CLIP, and pretrained exposes download_pretrained. Preserve absent or
different names as a negative result; do not search alternative modules here.

## Exact scope and prior exposure

Retained E857 wheel 1497056 bytes, SHA256
2537dbe76c8008caa46652bc97cb32bceeae56baff6289e7b4eb22539a80c801.
History lookup UNKNOWN_IN_INDEX_COVERAGE requires manual review: E857 acquired
bytes only; E858 verified all125 files/RECORD and reviewed package headers and
license, with six code paths metadata-only. These are known retained bytes, not
first use, independent publisher evidence or pristine source. E858 licensing
discrepancy remains unresolved. No retrieval, links, other modules or assets.

Read exactly open_clip/__init__.py, factory.py, transform.py, tokenizer.py,
model.py and pretrained.py. Expected hashes/bytecounts from E858 fixed_code_paths
are authoritative. Each <=32768 bytes, strict UTF8/scalars, aggregate <=120000
bytes. Producer ZipFile read versus independently implemented local-header/
bounded raw-DEFLATE extraction using the immutable E858 central directory
inventory; full payload bytes and hashes must agree. No filesystem source-tree
extraction: retain text only as nonimported research artifacts outside sys.path.
Shared zlib/hash/AST primitives explicitly limit independence. Verify known
member exact raw name/method/flags/sizes/CRC/local offset against E858 inventory.
No wheel repair, alternate version, extra path, codec or source rescue.

Record syntax-only ast.parse outline (imports, top-level/class method names and
line extents); never compile/execute/eval/import any package source. Outline
agreement is not an independent grammar implementation or software safety proof.
independent checker once after pipeline, 60s. Failed/missing/timeout required
stage gives P0 partial; completed source disagreement or missing prediction
gives P1 NOT_READY. Preserve original diagnostics, no rerun/backfill.

After final, prepare six exclusive view intents in fixed order above. Each
projection contains exact UTF8 source text with numbered lines, <=40000 scalars;
raw bytes remain authoritative and newline semantics preserved separately.
One complete original view per module, immediate paired strict-byte return.
Incomplete/truncated/cap failure => stop all subsequent views, no shortening,
alternate crop/body window or retry. Every body is already in the fixed scope;
no adaptive module selection. Human notes distinguish observed code from inferred
runtime behavior; one observer, no independent semantic reviewer claimed.

Review focus: public APIs/import dependencies, local versus HF loading routes,
torch.load arguments and external download triggers; preprocessing defaults,
resize/crop/pad/interpolation/mean-std and tokenizer/BPE asset paths/context;
model architecture/config and inference/eval/precision behavior. Identify missing
callee/asset/runtime evidence as UNKNOWN, do not follow new files implicitly.
No actual imports of open_clip/torch/torchvision/timm/etc, installation, network,
weights, transforms, tensors, model execution, source pixels or native bodies.
No selection of changed prompts/classes/crops/thresholds from outputs.

## Qualification and preservation

Source-free six-module synthetic wheel and malformed UTF8/syntax/hash/size/name/
offset/method/CRC/bounds cases; compare two extractors and outlines. Real staged
success/failure/missing/timeout/deadline/corruption controls and strict-byte
COMPLETE/PARTIAL/TRUNCATED/badUTF8/badscalar readers. Runtime fingerprints,
registration four git-show byte checks, immutable code freeze/local commit,
completed clean freeze guard and separate committed-release launch permit before
All artifacts/cache/TEMP inside project; CPU <2min, storage <16MiB, no Azure.
Plain-language report, exact source/reading exposure log, state/seal/local commit.
E855 original partial/absent paths and12 original P0 partial scopes, E853 negative,
E854 exploratory, E856 prospective design, E847 reserved-group flags/exclusions,
raw uncertainty/splits/LFS/commit map and all closed scopes preserved. No native
holdout/features/stats/training, translation, language or key claim. Target29%
remaining, no reset/push/publication/contact/provisioning.

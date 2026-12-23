_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E860 — Architecture and tokenizer assets agree

19 October 2026. CLOSED. Registration dd8c618a2;
qualified release 1bcd63a6c. P0 PASS_SCOPED_PROVENANCE213;
P1 FIXED_ASSET_INTEGRITY; P2 ARCHITECTURE_AND_TABLE_READY;
P3 NO_RUNTIME_WEIGHT_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** Does this OpenCLIP wheel contain the architecture and tokenizer
assets needed for the proposed locally reproducible botanical control?

**Approach.** Two readers checked the two exact registered wheel members. They
compared the architecture with the already retained pinned model configuration
and independently reconstructed the structure of the tokenizer's consumed table.
No package was imported and the tokenizer was not run on any text.

**Findings.** The architecture objects match exactly, without filling defaults
or changing fields. The compressed tokenizer asset is intact; its consumed
48,894 merge rows, byte-token seeds and two special tokens produce 49,408 unique
vocabulary slots. Both registered predictions pass. This removes two static
configuration uncertainties before a later runtime test.

**Limits.** Matching software assets do not show CPU compatibility, numerical
correctness, trained-weight identity, plant recognition, manuscript meaning or
translation. The readers share compression/JSON/hash primitives; they are not
independent security or authorship audits. Training-data overlap remains unknown.
Only table structure/counts/hashes were displayed, not vocabulary words. The
source's unusual first-line header is preserved literally; no format repair or
alternate asset was introduced. E858's licensing discrepancy remains unresolved.

**Next step.** Separately register a controlled CPU runtime qualification and
explicit dependency plan using the selected local inventories. Exact additional
package versions/bytes must be pinned before installing them. Actual model
weights, text-only font/layout and final E856 executable evaluation protocol are
still required. This result does not admit model or native manuscript use.

## Exact assets and retained source

E857 wheel SHA2562537dbe76c8008caa46652bc97cb32bceeae56baff6289e7b4eb22539a80c801,
1,497,056 bytes, unchanged. Exact members:

- open_clip/model_configs/ViT-B-16.json:294 bytes/SHA256
  66d48767ab11591f4af2d2d1bf21845c3f2bea17ac70e0989991ff166a53ae52.
- open_clip/bpe_simple_vocab_16e6.txt.gz:1,356,917 bytes/SHA256
  924691ac288e54409236115652ad4aa250f48203de50a9e4722a6ecd48d6804a.

Architecture: embed_dim512; vision image_size224/layers12/width768/patch_size16;
text context_length77/vocab_size49408/width512/heads8/layers12. Exact equality to
LR157 config_object.model_cfg, no different top-level keys. This compares two
retained provider objects, not independently established trained architecture.

One gzip member, exact EOF, bounded decode. Plain3,194,984 bytes/SHA256
67603cfda2e032ad77b5f8808af37789d590db664b26df8705d2bf8b3c553fc8. Literal header is
"\"bpe_simple_vocab_16e6.txt#version: 0.2".
262,146 LF-split rows,262,145 after header; consumed48,894; unused213,251 includes
the terminal empty LF row. These are delimiter-row counts, not a claim all unused
rows are nonempty valid merges. Entire original gzip/plain bytes preserved in
No vocabulary words were displayed or semantically used.

Consumed-pair SHA256da53975829bf94d79a0156fb5db8a2b2f713f6cd55df3447063bff961ae1cbf5;
vocabulary-slot-list SHA256b5b9020e1a1cf05ec942b64822ed6a74dd416d9e60750c4698bf2acf7bf948a7;
seed-mapping SHA2564db647662ec92794487754ccf597e9febd6756c39a862f4a0d68442ca3806e9f.
Canonical research serialization is explicit in code; it does not replace raw
source bytes or change the package's tokenizer. Prefix slice is exactly the
E859 code's merges[1:49152-256-2+1]. No duplicate pair/slot removal or aliasing.

## Correctness, release and operations

32 source-free cases including full48,894-row synthetic positive; single gzip
versus corrupt/truncated/trailing/concatenated/oversize refusals; strict JSON,
UTF8/scalars, duplicate/nonfinite/type/size, short/duplicate/malformed merges,
slot/special collisions and input/row/line bounds. Architecture mismatch was
retained as a completed negative equality result, not made into a parser failure.
Six staged driver/checker cases, five strict-byte readers, three real owned
Qualification passed first attempt, before actual semantic asset analysis.

Freeze187 project bindings/24 selected runtime files/four git-show registration
checks, local release commit, completed clean freeze guard and separate completed
are selected, not a complete gzip/JSON/stdlib/OS inventory. Standard ZIP reader
versus frozen manual E858 directory reader; other members bytes-only. Producer
uses bounded GzipFile plus explicit single-stream framing check; reference uses
bounded zlib gzip decoder. These share zlib/CRC/SHA/JSON primitives. Table
construction algorithms and comparisons separately written; no package code
execution or independent human semantic reviewer claimed.

Original independent final once before one2,563-scalar ASCII projection COMPLETE,
exclusive intent/strict-byte paired return; no shortening/second view. Small
recorder direct base Python/no separate guard claimed. All owned children ended,
monitored guards clean; not global disk-health proof. No install/environment
change/network/weight download/import/transform/tensor/tokenizer execution/prompt
or native tokenization/model/source pixels/protected bodies/features/stats/
training/holdout access. E855 original partial/absences and12 original P0partial
scopes unchanged. E853 negative/E854 exploratory/E856 design/E859 review limits/
E847 conditional reserved exposure flags/exclusions/uncertainty remain. Raw
checksums/separate witnesses/frozen results/splits/LFS/commit map/closed scopes
preserved. No push/publication/contact/Azure/reset.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E859 — Fixed OpenCLIP source review

19 October 2026. CLOSED. Registration c85747ea7;
qualified release 9516d383e. P0 PASS_SCOPED_PROVENANCE244;
P1 FIXED_SIX_MODULE_BYTES_SYNTAX_AND_LOCATORS. Original final P2 was
CODE_REVIEW_PENDING_EXCLUSIVE_VIEWS; this closure records all six COMPLETE.
P3 NO_PACKAGE_EXECUTION_INSTALL_NETWORK_WEIGHTS_MODEL_OR_NATIVE.

## Plain-language explanation

**Question.** Which exact software behavior must be fixed before a botanical
image model can be tested fairly on the four already documented control plates?

**Approach.** Two readers independently recovered the same six registered code
files from the retained wheel. They agreed on exact bytes, checksums and syntax
outlines. One observer then read each complete module once, without importing
or running the package. No other modules or assets were followed.

**Findings.** All predicted API names are present. Four consequential details:

- The default inference image processing resizes and center-crops. It can cut
  away the margins used in the mask comparison. It must remain a secondary
  diagnostic, separate from the frozen primary white-padding method.
- The package's checkpoint loader does not specify weights_only. It also can
  rename/delete keys or resize positional tensors before a strict load. A
  prospective local loading method must explicitly fix serialization policy,
  check exact tensor keys/shapes and avoid unreported adaptation.
- The tokenizer reads a package-local compressed BPE asset and defaults to
  cleaning/lowercasing and 77 tokens, truncating longer input. Original prompt
  strings stay unchanged; internal tokenizer normalization must be documented
  and token counts checked. The asset itself is not yet inspected here.
- The convenient hf-hub model route downloads weights/config without passing
  the retained revision pin. Some download helpers default to a cache outside
  the project. The future test needs exact locally verified artifacts and
  explicit project paths, not an implicit download during model creation.

**Limits.** This is a static review by one observer, not independently reviewed
runtime behavior, a security audit or a compatibility test. The extractors share
zlib/SHA primitives and both outlines use Python AST; they do not independently
implement the Python grammar. Imported modules, architecture JSON, BPE asset,
dependency versions and actual weights remain partly or wholly unreviewed.
No model capability, plant identity, manuscript language, key or translation
has been established. E858's licensing discrepancy remains preserved.

**Next step.** Register a bounded package-asset/import-dependency readiness step
and complete local installed-package metadata inventory before selecting the
runtime. Then qualify an offline CPU path, exact weight bytes, fixed text-only
font/layout and final executable E856 control protocol. No further book views
or protected manuscript use is needed for those prerequisites.

## Exact observations and boundaries

Six files under open_clip/: __init__.py16 lines, factory.py460,
transform.py407, tokenizer.py510, model.py624, pretrained.py584;
98,463 raw bytes total. Exact source hashes/bytes, AST outlines, numbered
projections, six exclusive intents and paired strict-byte returns are retained
in results/E859/v1 and data/metadata/E859_module_*_input.json.
Each original view COMPLETE, scalars [1475, 21239, 17288, 21757, 28895, 26606]; no
second view, shortening, alternate path, codec, version or adaptive extra module.
Numbered display is a projection; raw bytes/hex remain authoritative.

Relevant source observations, not execution claims:

- factory.py32–53 scans architecture JSON on import. 83–124 selects tokenizer;
  its hf-hub config failure can fall back to HFTokenizer. 127–161 handles
  checkpoints; 165–320 creates models. Default fp32/cpu/jitFalse/pretrainedNone;
  create_model returns without explicit eval. 360–414 returns training and
  validation transforms separately; training augmentation must not enter test.
- transform.py16–24 defines RGB/224/bicubic/shortest/fill0. 359–390 inference
  pipeline is Resize(shorter edge),CenterCrop,RGB,ToTensor,Normalize. Longest
  mode uses round-based ratio resize and default black padding, also distinct
  from primary half-up sizing/white pad. Actual torchvision/Pillow internals
  and antialias/rounding still depend on the selected runtime.
- tokenizer.py20 mutates TOKENIZERS_PARALLELISM; 262 constructs a global
  SimpleTokenizer at import. 27–28 names bpe_simple_vocab_16e6.txt.gz; 138 reads
  it without a displayed bound. 66–101 uses ftfy, twice HTML-unescape,
  whitespace clean and default lowercasing. 250–257 adds SOT/EOT, zero padding,
  long tensors and truncation. Alternative random/syntax/HF/SigLip routes are
  not selected; syntax path has NLTK downloads. All URL literals unfollowed.
- model.py native ViT/text defaults match known dimensional fields, but actual
  transformer implementation is a different unreviewed module. QuickGELU must
  methods default normalizeFalse; forward normalizes, get_logits also scales
  and optionally biases. Retained embeddings plus direct float64 cosine avoid
  treating logits/probabilities as cosine. Explicit eval/inference required.
- pretrained.py491–534 may use unchecked cached bytes when no expected digest,
  or prefix digest comparisons for some providers. 545–553 defaults revision
  None; factory calls do not supply the model pin. Existing source downloads
  are not a replacement for a new exact-full-checksum acquisition protocol.

These findings are also recorded as observations/inferences/unknowns in
data/metadata/E859_code_review_findings.json. Local architecture construction
without displayed download branches is a prospective route, not complete
offline proof; import-time dependencies remain broader than the selected tower.

## Scientific correctness and release

21 source-free cases, six staged driver/checker cases, five strict-byte readers,
three real owned-process controls, ten release-gate cases and two selected-runtime
wrong hashes/sizes/path/offset/method/CRC/inventory, malformed UTF8/scalars/syntax,
member/aggregate/input bounds rejected. Failed/missing/timeout/deadline/corrupt
stages cannot pass. Qualification did not read actual module bodies.

Original source-free v1 failed on a reference-reader attribute typo; code and
guard/log were preserved before correction. V2 failed because a negative fixture
mutated METADATA row0 rather than the selected code member; extractors correctly
ignored the unrelated row, and the assertion exposed the fixture bug. Original
v2 code/guard/log remain; additive v3 selects the literal member and fully passed
before actual source. Large negative fixtures use stored compression to avoid
an unrelated earlier ratio rejection. Neither failure is an actual source-stage
P0 partial; no original actual result was repaired or rerun.

Freeze224 project bindings/24 selected runtime files/four git-show registration
byte checks, local release commit and completed exclusive permit preceded actual
inventory. Original independent final ran once, P0PASS244; postfinal six source
views all COMPLETE and paired. Small recorders direct base Python/no separate
guard claimed. All owned children ended/monitored guards clean; not global
disk-health proof. No package import/execution/extraction-to-import-path/install,
network, weights, transforms, source pixels, model, native bodies/features/stats/
training/holdouts. Twelve original P0 partial scopes/E855 absent artifacts,
E853 negative/E854 exploratory/E856 design/E847 reserved flags/exclusions and
uncertainty remain. Raw checksums/separate witnesses/frozen results/splits/LFS/
commit map/closed scopes preserved. No push/publication/contact/Azure/reset.

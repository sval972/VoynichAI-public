_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E890 — Fixed font/layout and synthetic preprocessing readiness

19Oct2026 America/Chicago. Register before implementation, font semantic use,
synthetic raster execution or API observations. Question: can we freeze a
reproducible text-only layout and verify primary/model-supplied preprocessing
before any actual E856 control images, real prompts or model scores?

Use only E889 retained font bytes1036584B/SHA
c9b76220a5be42ead4733611e417cd65c5fd8aeaa33eb56576ac378a37d130a1.
History lookup E890_font_source_history.json UNKNOWN_IN_INDEX_COVERAGE; manual
E889 report/exposure/identity and E679 closed different embedded-font failures
reviewed. This is a new semantic use of the same bytes, not pristine or first
use. No E679 repair, fallback font, alternate size or font grid. Font family,
publisher, terms, cmap coverage and missing-glyph semantics remain UNKNOWN.

Freeze font48px, Pillow FreeType BASIC layout, black RGB text/white732x1254,
32px margins/max width668, greedy longest whitespace-word prefix that fits,
exact original E856 heading strings reconstructed by one space between words.
Reject noncanonical whitespace, empty heading, overwide word, clipping or any
line bbox height>60. Line advance60; block height60*n; top=floor((1254-block)/2);
each line x=floor((732-ceil(font.getlength(line)))/2), anchor='lt', stroke0.
Never shrink/refont/reword to fit. Actual four heading METRICS/layout compilation
only; NO actual text-only control canvas. Only rasterize owned synthetic phrase
'SYNTHETIC CONTROL. ABC XYZ.' using the same frozen algorithm, retaining its
PNG/hash/RGB pixel checksum and independent geometry/ink bounds.

Primary E856 FIT_WITH_WHITE_PAD224 unchanged: full RGB, Pillow BICUBIC,
other edge half-up rational integer rounding; odd extra pad RIGHT/BOTTOM;
white255; CHW CPUfloat32 divide255 then exact frozen mean/std. Reject zero
rounded dimension, nonRGB/bad size/shape. Synthetic patterns: white/black/RGB
constant and deterministic RGB ramps; geometry includes portrait/landscape,
square, odd sizes and actual frame732x1254 but NO actual source pixels.
Separate producer/reference implementations of geometry, word wrapping, input
generation and normalization. Shared Pillow/FreeType/bicubic backend explicitly
limits independence; no independent resampler/font-decoder proof.

Secondary: fixed current OpenCLIP2.24 image_transform(224,is_train=False,
mean=frozenmean,std=frozenstd), no model construction or pretrained resolver.
Observe exact five-stage inference object: Resize(shorter edge224,BICUBIC),
CenterCrop224, RGB function, ToTensor, Normalize. Record scalar safe attributes
including antialias/max_size/size/enums and callable module/name; no source/code
repr. Expected shortest-edge integer floor long dimension and Python ties-even
center offset. Independently apply these operations on owned synthetic RGB
patterns and compare model-supplied tensors maxabs<=2e-6; record exact tensor
hashes as observations, not tolerance-free equivalence. If recipe differs,
NOT_READY/no fallback/rescue. Actual raw function semantics beyond these inputs
unproven. Freeze resulting normalized recipe for a later executable control.

11imports/E883 explicit no-shell adapter, zero audit denials/process events,
restored adapter/source unchanged and independent fresh selected-file checks.
Shared software/OS/backend evidence, not scientific external replication.
No weights read/deserialized, model constructor/forward, actual source image
decode, actual RAW/MASKED/TEXT_ONLY/BLANK control raster, real prompt encoding,
network/native/protected/holdouts. No human source re-review of E859 closed files.

Sourcefree qualification uses fake font metrics/owned tiny arrays, geometry,
wrap/refusal/normalization/recipe comparison and controller failure cases;
no actual font parse/target imports. Reuse unchanged reader/process/gate
contracts and fixed runtime qualification explicitly not fresh. Register/local
commit -> qualify -> freeze bindings/runtime/guard -> local release commit ->
derived summary<=10000/strict paired return/no shorter retry -> plain-language
report/exposure/state/session/scoped seal/local commit.

Producer180/reference180/total420/final120s. Expected1–3minCPU/<1GiBmemory,
cap64MiB new outputs/cache; notify before this run. No GPU/cloud.
P0PASS only complete owned stages/chronology/final. Required gap P0PARTIAL.
P1 FIXED_FONT_LAYOUT_AND_SYNTHETIC_PREPROCESS_AGREE only source identity,
four exact heading layouts, synthetic raster/primary/secondary recipe and
independent numerical gates all pass. P2 NO_KNOWN_SOURCE_RECOGNITION_TEST;
P3 NO_NATIVE_OR_TRANSLATION_ADMISSION. No threshold/recipe/layout rescue based
on scores. Even later E856 four-of-four would not establish manuscript meaning.

189 closed/15originalP0partials/checkpoint105. Preserve all originals, raw
checksums/uncertainty/separate witnesses/exposure/splits/holdouts/closed failures,
LFS/commit mapping. GoalACTIVEtargetaround1%. No push/publish/contact/cloud/reset.

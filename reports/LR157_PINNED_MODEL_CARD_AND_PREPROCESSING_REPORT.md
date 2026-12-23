_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR157 — Partial preprocessing recipe, no model or native admission

19 October 2026. Registered `aada5ff65`, qualified release `82814d30a`.

## Plain-language explanation

We are considering whether a fixed modern biological image model could be
tested on known historical herbal examples. Such a test needs a reproducible
recipe before it can teach us anything. We therefore read only the model card
and configuration at the foreign model revision identified in E848. We did not
download weights, install a library or run a classifier.

The documents fill part of the recipe. They identify a ViT-B/16 model, a
224-pixel image size and exact three-channel normalization means and standard
deviations. They show `open_clip` model-loading and tokenization calls. Those
example calls use an unpinned model locator, so running them unchanged would
not implement our fixed-revision design. Interpolation and the resize/crop
policy are not specified in these documents; library defaults have not been
inspected or adopted. A complete dependency freeze and weight-byte checksum
are also missing.

The model card labels the model MIT and cautions against over-reliance on its
predictions. We record the label and request concerning open-source derivatives
as separate source statements. They do not establish complete separate weight
followed by TreeOfLife-10M does not establish that prospective historical control
images were absent from pretraining. The card's modern benchmark claims were
read as source claims, not replicated. Historical-drawing accuracy remains
unknown. A high score would not establish a Voynich plant, word or translation.

Both documentary predictions held: additional preprocessing values were located
and important readiness inputs remain unresolved. The next useful steps are a
separately registered fixed-revision weight-file metadata/checksum review and a
read-only inventory of available local inference software. These can support a
later frozen runtime/control design; no weight download or inference is admitted
here. The card's eight-A100 training setup is not a local inference requirement
and gives no reason to provision Azure.

## Exact sources and byte results

Two exact registered public raw GETs at foreign model revision
`ce901ab3c6a913f9e9ef94ce6d27761069f4f01c`, both HTTP 200. No redirects, retries,
substitute endpoint, login, credentials or link following.

| Document | Exact bytes | SHA256 |
|---|---:|---|
| README.md | 13,391 | 884f7bc0bdb34a44b41d4aab3f25e90abe1513ae1c16436bd05eb20d1ed6ca72 |
| open_clip_config.json | 469 | 86d418d7046fa9212ab70eb7cb3deeef02be46f39d7948bad5dc7649f8277208 |

Raw sources and separate HTTP/error/transfer records remain under
`data/raw/external_methods/LR157/`; exact UTF8 editions under
`results/LR157/v1/run/document_00.txt` and `document_01.txt`. No normalization.
Existing ignored-raw policy remains; no Git-clone availability claim. There is
no external checksum or Git-blob oracle for these bodies; the pinned URL and
server/API claims do not verify signed lineage or any weight bytes. The model
revision is foreign and was not remapped through VoynichAI's local LFS commit map.
LR155's GitHub code revision is a different pin and witness. E848's exploratory
metadata provenance and LR156's original NOT_READY result remain explicit.

## Documentary values and unresolved recipe

`model_cfg.vision_cfg.image_size` is integer 224 and patch_size 16; model
embedding dimension 512. Text configuration gives context length 77 and
vocabulary size 49,408. `preprocess_cfg.mean` is
`[0.48145466, 0.4578275, 0.40821073]`; `preprocess_cfg.std` is
`[0.26862954, 0.26130258, 0.27577711]`. These are exact source JSON values,
not an executed transformation. Image channels/order and the entire runtime
transformation still require code/runtime verification; normalization values
alone are not a full reproducible inference recipe.

Exact supporting literals, JSON paths/types/values and explicit unknowns are in
`data/metadata/LR157_documentary_evidence.json`. No tokenizer file was opened;
listed tokenizer names do not verify algorithm or merges. The source's training
learning-rate statement remains unchanged and was not adopted as a training
recipe. No new training is proposed. Missing dependency versions, full
interpolation/resize/crop rules, weight size/hash, image-level overlap audit,
complete separate terms and historical-domain performance remain gaps.

## Verification and gates

55 listed source-free checks, 13 unchanged HTTPResponse framing tests, nine
staged driver/checker cases, three actual owned process controls and five actual
strict-byte reading-receipt cases passed. Qualification external requests 0;
staged network receipts synthetic. Cases cover UTF8/scalars/display controls,
HTML prefixes, caps, JSON errors, first-stage gating, missing/failed stages,
deadline and corrupt config projection. Independent entity checking precedes
producer parsing. Original independent final ran once before semantic reading:
P0 scoped provenance PASS with 331 bindings; P1 pinned document bytes; original
P2 documentary review pending; P3 no model/native admission.

Post-final documentary reading was one original plaintext display per document,
13,585 and 677 Unicode scalars including headers, both COMPLETE with paired
intents/returns. The card contains Markdown, HTML, code and contact information;
all remained untrusted text data. No renderer, commands, links, contacts or
images were executed/followed. Additive documentary P2 is
`COMPLETE_DOCUMENTARY_REVIEW_WITH_EXPLICIT_GAPS`; original final P2 is unchanged.
Closure separately checks the post-final records, exact literals/config fields,
final ownership/guard and completed OP logs. All actual children ended and
storage guards were clean. Eleven historical actual P0 partials unchanged.

Independent code checks share the same source; one reader is not external
scientific verification. Client EOF is not strict wire-framing proof. Selected
runtime hashes do not inventory the entire machine or trust store.

## Protected scope and decision

No model/weight/tokenizer/code/dataset/image download beyond the two documents;
no package or environment installation, remote-code/autoload, inference or GPU.
No local manuscript or protected body/image, native features/statistics,
training/calibration or holdout evaluation. E847 conditional public validation
no pristine claim. Unlocated public examples remain unknown. Separate witnesses,
uncertainty, raw checksums, frozen results, roles/split logs, LFS policy and
closed scientific scopes remain unchanged. No native language, key, cipher
family, sound, meaning or translation is established.

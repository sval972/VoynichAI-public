_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E893 — Frozen known-source recognition control

19Oct2026 America/Chicago. Closed. PASS_SCOPED_PROVENANCE; NOT_READY.
Technical readiness:False; primary prediction:None.

## Plain-language explanation

**Question.** Can this exact local model candidate select each source book's
printed plant heading from the same four fixed alternatives, both for the
original illustration and after the previously fixed margin masks?

**Approach.** E856 froze source identities, prompts, masks and success rules
before scores. E888 verified the exact trained state fits the fixed candidate;
E892 fixed font/layout and synthetic preprocessing. This new scope attempted
the actual control: four RAW, four MASKED, four TEXT_ONLY and one BLANK image,
each through the fixed primary white-pad and secondary center-crop recipes.
Two fresh audited CPU processes used separate source/control/preprocess paths,
fresh strict-loaded models and the same exact prompts. Retained embeddings
were checked by independent pure-stdlib float64 cosine calculations.

**Finding.** The frozen attempt is NOT_READY: a technical prerequisite did not pass. It does not supply a valid recognition-capability result. Preserve the exact gates/progress and register a bounded diagnosis; do not tune parameters or infer missing results.

Technical gates:{"adapter": true, "complete_control_receipts": false, "crossworker_embeddings": false, "crossworker_scores": false, "diagnostics_absent": true, "independent_controls_and_tensors": false, "independent_tokens": false, "software": true}.
Crossworker maximum absolute differences:null.
Counts:[{"F32_F64_maxabs": null, "F32_counts": null, "F64_counts": null, "primary_pass": null, "role": "producer", "valid": false}, {"F32_F64_maxabs": null, "F32_counts": null, "F64_counts": null, "primary_pass": null, "role": "reference", "valid": false}].

Complete primary score rows unavailable; readiness failure is not a capability measurement.

The original derived summary retains the primary cosine vectors and diagnostic
argmax/margins. Full26x4scores and raw embeddings/tensors/token IDs remain in
machine artifacts; their values and pixels were not human-displayed. Primary
F32 and independently computed F64. Ties/borderlines fail. TEXT_ONLY/BLANK/
SECONDARY are diagnostics only and cannot alter or rescue the primary verdict.

**Limitations.** These are four already exposed public images from one book,
selected with prior source knowledge, not independent pristine holdouts or a
general accuracy estimate. Printed historical attributions are not certified
modern botanical truth. Pretraining/public-image memorization overlap and
accepted taxonomy remain unknown. Source-aware masks may remove plant pixels;
they do not prove metadata removal. Plate364 has uncertain mixed black/grayscale
fidelity. Physicaltitle1797/VOLXI conflicts API1787/Vol3-1790; whole binding is
unverified. E853's original source-readiness failure and E854's exploratory
expansion remain unchanged.

Both executions share the same model/software/Pillow/FreeType/bicubic/backend,
OS and source evidence; this is not external scientific replication or an
independent resampler/decoder. The exact candidate uses the recorded current
ViT-B-16 config/default activations, no forceQuickGELU override; authors'
numerical implementation is not established. E888 shape/state agreement is
not activation validation. Restricted weights-only loading is not a general
security proof. Font provenance/coverage/terms remain unestablished. No native
plant identity, crib, language/key/cipher family, manuscript word or translation
is established, regardless of this control's outcome.

**Next step.** A separately bounded diagnosis of the existing technical failure metadata, with no new source pixel view, model run, fallback or retrospective repair.

## Technical execution and preservation

Canonical E856design SHA1c2bb3d672faf6b5378998b7b090c26eb1dfcc28af1f7020741efd6613b180b2. Exact4source PNGs/
checksums/heading references unchanged; no book re-render, extra page/window,
DPI/colour recovery, OCR, taxon alias or prompt/class/threshold rescue. Current
completion counters (not reconstructed partial extent):
```json
[
  {
    "role": "producer",
    "progress": {
      "source_controls_complete": true,
      "text_embeddings_complete": true,
      "image_forward_rows": 26
    },
    "diagnostic": null,
    "decoded_all_four_sources": true,
    "incomplete_extent_unknown_unless_explicitly_completed": true
  },
  {
    "role": "reference",
    "progress": {
      "source_controls_complete": true,
      "text_embeddings_complete": true,
      "image_forward_rows": 26
    },
    "diagnostic": null,
    "decoded_all_four_sources": true,
    "incomplete_extent_unknown_unless_explicitly_completed": true
  }
]
```
No human source-image re-view. Automatic known-source/control processing and
real prompt/model work occur only in this scope; no local manuscript body,
image/features/statistics/calibration/training/validation/test or role changes.
The47TRAIN/28validation/26FINAL split and E847reserved public flags/exclusions/
unlocated examples UNKNOWN/no pristine claims remain preserved.

Fresh qualification counts:{"math": 23, "owned_runtime": 12, "release": 11, "stages": 13};
five controller failure stages. Math/masks/ties/strict margin/zeros/nonfinite/
wrongshape/bytecorruption, crossworker disagreement versus agreed wrong answer,
token fixtures, no diagnostic rescue and complete summary omission/cap tested.
correctly refused technical disagreement. Original code/failedguard/results
answer to test PRIMARY_FAIL. Production scientific checker/design unchanged.
Owned-input runtime used the fixed11imports/31metadata, actual E883adapter
and current preprocess functions with synthetic RGB images and an explicit
fake-font/draw stub. It did not parse the real font, decode a book control,
encode a real prompt, load weights or run a model. E865/E883/E888/E892 contracts
reused unchanged are not new executions. Original E890NOT_READY/E891uncertainty
and E892prospective correction preserved, no historical backfill.

sites/current selected-file inventory, explicit E883no-shell adapter/restoration,
zero denied audits/unownedprocesses required. CPUF32/eval/inference mode/no
training/augmentation/autocast/parameter adaptation; gradients absent required
before completion. Exactly explicit restricted load, strict assignFalse, full
trained tensor-table identity, source font/weight bytes before/after. Encoder
raw outputs explicitly L2normalized for cosine; no logit scale/probabilities.
F32-versus-F64tol2e-6, crossworker rawembeddingtol1e-6 and scoretol2e-6; no
tolerance rescues a failed unique-top1 decision. Shared primitives limits above.
Freeze2534bindings/32selected runtime
fingerprints; final2642bindings. Driver149.758431s/
guard156.422106s. One1741ASCII summary COMPLETE/exclusiveintent/
strictpairedreturn; all owned children ended.193closed scopes/15originalP0partials.

Raw/checksums/separate witnesses/uncertainty/frozen protocols/results/negative
results/missing originals/closed budgets/exposure-split logs/LFS/commit mapping
preserved. Ignored local font/weights remain hash-bound local prerequisites,
not a Git-clone availability promise. No network, cloud, push/publication,
researcher contact or usage reset. GoalACTIVEtargetaround1%remaining.
Protocolexperiments/E893_FROZEN_KNOWN_SOURCE_RECOGNITION_CONTROL_PROTOCOL.md; original final results/E893/v1/independent_audit.json;
exposuredata/metadata/E893_exposure_log.json. No decipherment is established.

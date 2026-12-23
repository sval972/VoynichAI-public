# E422 — Pinned preprocessing resolved statically; no Windows wheel for candidate dependency

D1/D4 PASS, D2 DOCUMENTED_STATIC, D3 DOCUMENTED_METADATA. All66selected Python/license/author members (761,274bytes) exact; independent ZIP/AST checks pass. The full raw wheel remains preserved; bundled model/image bodies excluded. One pinned JSON request200, exact response hash retained. Body1.47seconds/clean guards. No imports, installation, model parsing or inference.

Exact dataset/utils.py defines ImageInputTransforms. It converts channels, selects center normalization when valid_norm allows it, otherwise resizes, adds white padding, converts to tensor and inverts intensity. functional_im_transforms.py implements proportional integer-width Lanczos resizing and tensor inversion as max-minus-input. rpred.py disables center normalization for baseline-derived lines. These code relationships are documented; the acquired model's actual geometry/metadata and selected-row extraction provenance are still unparsed/unknown. Do not infer a justified pixel correction or exact row-to-model binding.

models.py wraps the loaded network with evaluation mode, softmax, CTC decoding and codec conversion. Actual output-weight/preprocessing equivalence remains untested. Importing the dataset package also imports training dataset modules; static dependency closure does not guarantee minimal runtime availability.

The exact [CoreMLtools8.1 metadata](https://pypi.org/pypi/coremltools/8.1/json) lists17macOS/Linux wheels and one1,512,677byte source archive, no Windows wheel. This is pinned-release availability, not proof that source installation or protobuf use is impossible on Windows. Source archive exists but was not acquired or executed here. Existing NumPy conflict/qualified environments are unchanged; no platform support/functionality claim.

Next inspect the exact advertised source archive's setup/model wrapper statically, before deciding between a standard private install and a separately qualified portable route. Preserve source licenses and version hashes. Known-reader inference would be a TRAIN-only implementation canary with anticipated/unknown upstream overlap, not fresh generalization or Voynich reading. No GPU/Azure required.

## Plain-language explanation

**Question.** How does the established reader prepare a line, and can its dependency be installed here?

**Approach.** We inspected exact source files and the dependency's published file list without running either program.

**Findings.** We now have the image preparation rules. The chosen dependency release supplies no ready-made Windows package, but it does supply source code.

**Limitations.** We have not proved that source installation works, loaded the model, or read these lines. The original line preparation is still not fully tied to a documented version.

**Next step.** Inspect the dependency's source and qualify an isolated local setup before inference.

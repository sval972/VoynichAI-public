# E421 — Exact loader requires CoreMLtools; preprocessing selection incomplete

S1 PASS, S2 PARTIAL_STATIC, S3/S4 PASS. Exact acquired wheel directory has84members. Five of six fixed selected files exist,114,560selected bytes preserved; kraken/lib/dataset.py is MISSING. Directory shows dataset is a package, but its bodies were not read in this phase. No substitute file was silently opened. Six fixtures and independent ZIP/member/AST audit pass. Producer0.18seconds/guards clean. Static import inventory is not dynamic dependency closure or Windows functionality.

The pinned vgsl.py imports CoreMLtools model/builder APIs at lines22–23. load_model at267 calls MLModel(path), obtains vgsl/codec/kraken_meta user metadata and deserializes each Torch layer from the protobuf specification. layers.py imports CoreMLtools protobuf definitions and includes LSTM gate-weight/bias transfer. There is no static evidence here that a missing CoreMLtools installation can be bypassed unchanged. Runtime/weight equivalence remains untested.

rpred.py imports ImageInputTransforms from the dataset package and constructs transforms from the loaded model input geometry. The fixed missing dataset.py selection does not resolve actual preprocessing. The preserved package metadata declares POSIX classifier; this is declared packaging scope, not proof of failure or official Windows functionality. No package imports, weight parsing, installation, source alteration or image/text inference occurred. Bundled model/image bodies were not opened. Native/protected material and existing qualified environments remain untouched.

Next separately freeze actual dataset-package/preprocessing and model-wrapper source members, and exact CoreMLtools metadata/source availability before choosing an isolated runtime. Do not invent preprocessing or remove image exterior to rescue prior failures. The pretrained canary remains an implementation/source check with anticipated/unknown training overlap, not fresh generalization or Voynich decipherment. No GPU/Azure requirement.

## Plain-language explanation

**Question.** What software and image handling does the established reader actually use?

**Approach.** We read a few exact source files without running them, keeping their original bytes and fingerprints.

**Findings.** Its model loader relies on CoreMLtools. Image handling lives in a package rather than the filename selected for this first inspection, so that part remains incomplete.

**Limitations.** Source inspection cannot prove the program runs on Windows or reads a page correctly. We have not run the downloaded model.

**Next step.** Inspect the actual preprocessing files and dependency availability, then qualify an isolated setup before testing known training lines.

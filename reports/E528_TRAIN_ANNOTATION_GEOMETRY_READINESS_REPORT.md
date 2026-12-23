# E528 — TRAIN-only geometry is readable; raster coordinates remain unverified

The selector-first reader admits 640 annotation records linked to the frozen77 TRAIN metadata image IDs, with at least one record for each of those77 images. It decodes image_id before any other requested annotation value and skips non-TRAIN geometry as uninterpreted bytes. Separate transcription/notes/category/hand fields and every pixel remain unopened. graph_id is retained only as provenance, without a label join. Raw source archive, exact projected fields, source line numbers and all earlier metadata refusals remain preserved.

The strict JSON v1 application passes fifteen fixtures and then refuses all640 strings. Its audit independently reproduces that result. The stored field uses single-quoted object syntax; the name geo_json did not guarantee valid JSON serialization. This is a format-coverage limit, not evidence of corrupt annotations, a failed coordinate hypothesis or disk trouble.

A separately registered outcome-informed v2 qualifies a bounded serialization view: strict JSON with duplicate/nonfinite rejection, or a restricted Python literal AST. Calls, names, comprehensions, tuples/sets/bytes, unpacking, duplicate/non-string keys and excessive size/depth are refused; no code executes. Exact original strings remain alongside a derived canonical JSON view and hashes. Ten serialization fixtures and fifteen retained geometry/gate fixtures pass. Invalid-syntax/nonfinite classification changes are explicit serialization refusals, not rescued geometric fits. Geometry/range rules remain unchanged.

All640 v2 records yield finite closed single-ring candidates with nondegenerate bounding rectangles. Every candidate fits x∈[0,declared width], y∈[0,declared height]; none fits the registered negative-Y or unit-square ranges. This is a numeric range observation on already permitted TRAIN discovery annotations. It does not establish top-versus-bottom origin, pixel scale, image version, rotation meaning, polygon topology, a correct physical boundary or one primitive character. A source projection label likewise cannot establish a geographic coordinate system merely from its name.

Independent byte projection and selector-before-geometry checks reproduce the admitted rows. Independent canonical-value and sorted-extrema arithmetic reproduce all640 serialization/range results; JSON/AST and tar primitives are shared and disclosed. No claim of independent parser or paleographic replication is made. All four storage guards close cleanly in about three seconds each. No new SQL read is needed for v2: it reuses the frozen v1 TRAIN projection. No network, GPU, Azure, native pixel view, graph-label interpretation, protected geometry, model fitting or language/sound assignment occurs.

The source is Torsten Timm's third-party [Archetype dataset](https://zenodo.org/records/18827108), with annotation/database CC BY4.0 and separately scoped Yale image terms. Its selections remain discovery aids, not blind ground truth or fresh confirmation. Next pin the relevant annotation-software coordinate/cutout logic and verify exact image identity before any crop or physical claim. Range fit alone does not license a source-frame conversion, and uncertain metadata images stay excluded. The separate 1.9GB image archive remains unopened.

## Plain-language explanation

**Question.** Can we safely read the boxes marking shapes on allowed training pages?

**Approach.** We checked page identity before reading a box, kept all other pages out, and verified the stored number format. The first format reader refused the strings; a separately tested restricted decoder reads them without running code.

**Findings.** We now have640 readable annotation shapes across77 permitted image records. Their numbers fit the stated image-size ranges.

**Limitations.** We have not checked the actual pictures. The numbers might use a different origin or image version, and a marked shape is not automatically a character or a sound.

**Next step.** Establish coordinate conventions and exact image correspondence before using these shapes for manuscript measurements.

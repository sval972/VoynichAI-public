# E110 — Internal boundary-prediction methods manuscript

Completed 2026-09-30. [Manuscript v0.1](../papers/boundary_prediction/v0.1/manuscript.md), with five evidence-linked tables and a scientific figure. This is an internal retrospective synthesis, not a publication or decipherment announcement.

## Plain-language explanation

**Question:** What do our recent prediction results actually tell us?

**Approach:** We brought the completed experiments together, checked every table against saved results, and explained how the different comparisons work. We credited researchers who already found the broad patterns.

**Findings:** A small rule involving the immediately previous word predicts a useful part of the manuscript's local pattern. A more distant word contributes much less under the tested setup. Some artificial copying outputs fail this test. We also show why a worse raw score can still beat shuffled comparisons and why positive and negative contributions must both be counted.

**Limits:** The observations concern transcribed shapes, not identified sounds or meanings. Reused development pages and incomplete historical controls limit generalization. Earlier work overlaps substantially, so publication novelty is unresolved.

**Next:** Investigate the unresolved structure of a retained Arabic medical source to improve comparison evidence. Native holdouts and local predictor tuning stay closed.

## Deliverable and verification

The [registered synthesis protocol](../experiments/E110_methods_synthesis_protocol_v1.md) fixed table families before compilation. All 144 numeric cells, including 40 fold values used in the figure, carry exact source hashes and selectors. The verifier checks five tables/30 rows, arithmetic, six-decimal formatting, loss conservation, equal-weight fold means, source preservation and local links. All 6,784 previously sealed unique hashes passed. No new model was fitted and no manuscript text was opened.

The figure was visually inspected: labels, zero lines, shared scale and fold/mean marks are legible. Bibliography review caught and corrected three guessed author initials in the unsealed draft; final full names were checked directly against the source title page and article TeX. The final manuscript remains Markdown; no PDF was created or claimed verified.

The manuscript keeps different denominators prominent: E104 uses repetition zero, E106 all three window boundaries, E107/E108 only the matched final two targets. Generator STA rows coincide and are explicitly not independent replications. Publication, human authorship, full-article access, historical comparability and prospective evaluation remain open.

Numeric evidence, [validation](../results/E110/v1/validation.json), [next design](../experiments/E111_design_brief.md).

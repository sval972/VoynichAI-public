# E096 - Audited decoder methods synthesis

Completed 2026-09-27. Documentary/saved-result synthesis only; no new native statistics, holdout exposure, decoding or tuning. [Internal manuscript v0.2](../papers/decoder_controls/v0.2/manuscript.md) preserves v0.1 and extends the evidence through E095. The new PDF is stored under output/pdf/voynich_decoder_controls_v0_2.pdf. It remains an internal draft; no submission, publication or researcher contact occurred.

## Plain-language explanation

We have assembled the recent experiments into a readable account of what a convincing decoder must survive. Real dictionary words can be wrong guesses. Training on vocabulary from the right kind of book helps substantially, while training mostly on entry openings can hurt performance on endings. Word-order comparisons often detect real structure, but a favorable score is still not a translation. An absolute score can even favor entirely unknown output.

The Hebrew final-letter clue now has a precise conditional result: in the primary Voynich transcription views, one proposed mechanism leaves little room for a second frequent final form. This constrains that mechanism, while historical spelling, glyph interpretation and word-boundary uncertainty prevent a general conclusion about Hebrew. The plant-name clue remains separately unconfirmed.

The draft includes these limitations, explains the experiments in everyday language, and gives a concrete next test: examine order evidence after an unknown cipher key has been selected. No decipherment breakthrough is claimed. The progress is a stronger ability to recognize misleading apparent success and to state which additional evidence is needed.

## Evidence and source audit

The numeric ledger records 140 exact result selectors. Six tables and one unchanged E090 figure summarize earlier results; 22 new table rows were independently reconstructed. Saved comparison counts give 301 all-unknown absolute scores above natural controls, 347 below and none equal; these are 648 model/group/position comparisons, not independent samples.

Eight PDF pages were visually checked; 112 nonempty manuscript/table lines matched extracted PDF text after removing exact known footers. All 5,219 previous unique hashes passed. [Validation](../results/E096/v1/validation.json) and visual QA retain details.

The bounded refresh used four search queries, two direct web opens and three successful raw PDF requests totaling 1,468,604 bytes. Three primary papers supplement the five E080 sources. Source manifest, derivatives, and page anchors preserve versions and evidence. Existing raw sources were not replaced.

Phipson and Smyth explain nonzero reference probability construction ([author-hosted corrected version](https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf)). Hemerik and Goeman supply group/invariance assumptions for random permutation tests ([published paper](https://doi.org/10.1007/s11749-017-0571-1)). Cawley and Talbot motivate including selection in evaluation ([JMLR](https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf)). Our fixed-family rank replay does not establish broader validity against wrong languages, wrong keys or generated text. No originality claim follows from this limited audit.

## Corrections and operational limitations

First-build review corrected an overstatement: E073's selected wrong key beats the true key on the estimation passage, not on the two later passages. The initial manuscript, writer, PDF and build metadata are preserved in tmp/pdfs/E096_build1, with revision record. No source result changed.

The first verifier attempt retained a page footer inside a cross-page paragraph; it was corrected to remove exact footer strings. A second check found a primary-source anchor on a read page omitted from its page list; that page was added. Original verifier/claim ledger and repair record are retained. The final verification passed. The global Python lacked pypdf; acquisition failed before networking and succeeded with bundled dependencies. Operational notes record this.

E094's earlier failed fixture and missing shell failure gate are disclosed in the manuscript. Historical transcription policy and rights gaps, shared-work dependence, unequal query lengths, adaptive exposure, accountable human authorship and independent replication remain unresolved. All main native holdouts remain closed. No GPU or Azure was used.

## Next step

Follow [E097 design](../experiments/E097_design_brief.md). Audit complete key selection for permutation invariance before registering a supplied-language unknown-key order experiment. Preserve known-key oracles and wrong-key/negative controls; do not turn favorable ranks into a translation threshold.

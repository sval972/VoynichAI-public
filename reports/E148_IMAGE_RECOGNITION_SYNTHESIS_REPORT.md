# E148: Internal methods edition preserves recognition failures and decoder uncertainty

2026-10-02. [Protocol](../experiments/E148_image_recognition_synthesis_protocol_v1.md), [new internal manuscript](../papers/image_controls/v0.2/manuscript.md), 52 source-linked numeric cells, primary attribution, [verification](../results/E148/v1/validation.json).

## Completed work

The new internal image/sequence methods edition records source geometry, whole-line editorial-export eligibility, balanced correct/mispaired learning, failed ordering controls and exact path-collapse/edit diagnosis. Four tables contain 52 source-linked numeric cells; one existing verified figure is reused. Earlier image-controls v0.1, decoder and boundary manuscripts retain their original bytes. No new source/native statistic or model fit was added.

The canonical CTC paper is preserved from its primary author-hosted location, 267,160 bytes and eight pages. Title/authors were visually checked; method, approximate best-path decoding and numerical-stability sections were selectively read. The author publication list supports ICML2006 pages369-376. This credit is not a comprehensive paper or novelty review. [Primary CTC paper](https://www.cs.toronto.edu/~graves/icml_2006.pdf), [author publication list](https://www.cs.toronto.edu/~graves/).

A consequential limitation is now explicit: best-path decoding need not select the most probable whole label sequence after summing alignments. Our small model's greedy output failures therefore do not separate image-representation/capacity limitations from probability-aggregation/decoder limitations. The core backward-variable convention differs from the paper's notation but was independently verified against path probabilities and gradients.

## Preservation and limitations

The frozen numerical/source audit passes: all52cells, four table blocks, source selectors and original paper hashes are checked;9,473prior hashes pass. Source access used one query, two opens and one normal-TLS PDF download. A Windows command-length failure in saving a web wrapper was recovered with byte chunks. A first literal PDF-selector extraction failed on source spacing/ligatures; its script, output and failure diagnosis remain retained. A console-only cp1252 excerpt-print failure is disclosed. Original PDF bytes and extracted text were not normalized to make selectors pass.

The manuscript is internal and unpublished. Stronger real-image positive controls, independent paleographic/source review, rights/authorship review and broad prior art remain necessary. No contact, publication, GPU, Azure or native test exposure occurred. The final26native test remains closed.

The next registered gate is an exhaustive known-answer probability-summing decoder test. Any later frozen-image comparison will be explicitly exploratory and will not turn E145/E146failures into a claimed successful reader. Exact source2identity/image readiness remains next before a richer data experiment. [Next design](../experiments/E149_design_brief.md).

## Plain-language explanation

We have written up what the practice-reader tests actually show, including the failures. The earlier paper remains intact, and the new edition adds exact tables and an explanation of why shuffled input can sometimes improve a poor score.

The original sequence-learning paper also warns that choosing the best guess at each image step is not the same as choosing the most probable complete transcript. That gives us a useful next question: is our decoder throwing away probabilities that should be combined?

We will check that mathematics on small examples first, then test the unchanged practice model. This is still tool-building and diagnosis, not a Voynich translation or a publication-ready breakthrough.

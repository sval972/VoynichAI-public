# E008 source, rights and prior-art audit

2026-09-19. Documentary review before conversion outcomes; updated status may be recorded separately in the report.

## Plain-language explanation

There is already published work asking whether the manuscript's apparent letters, words and spaces are the right units to analyze. We must treat those ideas as prior art. Our immediate contribution is narrower: a checked conversion of our preserved training material, with exact recovery of the original spellings and a test of how the chosen counting unit affects earlier measurements.

## Documents and reproducibility

Ten documentary assets are pinned in the source manifest: the STA/EVA and STA/EvaT rule tables, bitrans C source and manual, README, STA definition PDF, maintainer's STA/tool pages, and the versioned paper HTML/abstract. Cached originals remain ignored/local under `data/raw/E008_sources/`; no new manuscript corpus was acquired. Hashes, retrieval time, resolved URL and sizes are recorded. No blanket redistribution license is assumed for these assets. Public availability is sufficient for local reading/use, not a claim of republication permission; any eventual paper/code release must resolve mapping/source redistribution separately. Our Python implementation is newly written; it loads the pinned local rule files instead of copying their complete tables into source code.

The [maintainer's STA description](https://www.voynich.nu/extra/sta.html) distinguishes detailed reversible encoding from lossy regularisation and warns that synthetic units can contain more than one original sign. The [tool documentation](https://www.voynich.nu/extra/sp_transcr.html#software) identifies bitrans 1.5; the cached C header dates it 2025/12/06. The README's IVTT section is stale (mentions older formats/tools), so it is not our source of current parser rules. The original pinned IVTFF 2.0.2 specification remains authoritative for this project.

The actual source headers say ZL is `Eva-`, IT is `EvaT`. The [two mapping files](https://www.voynich.nu/software/bitrans/) preserve that distinction. We select detailed STA1 without regularisation, with separate source encoders. The original [bitrans manual](https://www.voynich.nu/software/bitrans/Bitrans_manual.pdf) describes greedy, non-cascading replacement; direct C inspection establishes stable decreasing-length priority across the whole input, rather than a leftmost-prefix lexer. We restrict implementation to context-free lowercase rules and verify it against the compiled unmodified reference on synthetic and training-only inputs.

## Prior-art assessment

[Rozanova and Temerev, arXiv:2608.17096v1](https://arxiv.org/html/2608.17096v1), submitted 17 August 2026, studies symbol grouping, token order and separator heterogeneity. Sections 2.1/2.8 specify a fixed composite collapse and learned BPE units; their held-out-quire analysis applies learned rules to omitted material. Sections 4.1–4.3 explicitly limit the linguistic interpretation and discuss selection and image-coordinate dependence. They report a stronger box-gap distinction than their direct-ink check and distinguish tested cipher controls from universal cipher rejection. These are author-reported findings, not our replications. We have not downloaded or executed its ancillary analysis bundle.

Our assessment: generic claims that multi-character units matter, uncertain spaces differ, or low entropy alone fails to identify a mechanism are not new findings. A credible future contribution would need a demonstrable methodological improvement or a new independently checked prediction beyond these studies. A reversible fixed mapping is also established tooling, not a new alphabet discovery. The current pilot is research infrastructure and a sensitivity check; it is not enough for a paper novelty claim.

## Exposure ledger

This review read published aggregate results, source examples and methodological sections from public documentation/paper pages. Those publications use material from across the manuscript, which can include our reserved folios. We did not extract their full corpus, reproduce their full-manuscript tables, join their examples to our held-out records or calculate our own holdout outcomes. Future claims must acknowledge this literature exposure: our holdouts remain unused for project computations, but this is not a claim of ignorance of all public manuscript information. Mapping rules are externally informed by the manuscript, not trained only on our 47 folios. The next pilot is explicitly training-only adaptive development research.

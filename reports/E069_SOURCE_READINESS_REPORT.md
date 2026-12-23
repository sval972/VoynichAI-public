# E069 - Source availability and research readiness

2026-09-24. Documentary audit; no external analysis code executed and no native corpus computation. [Frozen protocol](../experiments/E069_source_gap_protocol_v1.md).

## Plain-language explanation

We checked whether earlier studies provide enough detail for a fair comparison with our work. One substantial gap is now closed: an official supplementary archive contains the previously missing analysis scripts. We verified their exact versions before reading them. The old repository link still lacks the requested file; a newer, explicitly identified version supplies it.

This matters because apparently similar tests can answer different questions. The supplementary copying model modifies and tunes the original model. Its word-shuffling test also differs from our boundary test. We should compare those approaches carefully, rather than treat their scores as interchangeable.

Our recent successful recovery of deliberately scrambled known text is useful validation, but it is not a new translation technique or a reading of Voynich. Earlier research already recognized dictionary gaps and ambiguous anagrams. The next step is to check the newly available calculation code on small examples whose answers we can work out independently. The original copying paper remains unavailable in full through the public routes checked.

## Access and version findings

The [official arXiv v1 source archive](https://arxiv.org/src/2608.17096v1) is available. It contains334 archive members. Seven files were selectively extracted: a README, requirements and five Python sources. No native transcription or coordinate data were extracted. Six selected code/dependency files match Git blob identities at [commit956a7c4](https://github.com/lrozanova/voynich-units/tree/956a7c4fc39981f4d116fa3f4edfccce6d065571). The README differs; both versions are preserved. This closes an availability gap, not a correctness or reproduction claim. The older66f8ada edge-order URL still returns404.

The current repository has an MIT code license. Third-party data retain their own terms; we do not infer blanket redistribution rights. Acquisition used7 search queries,3 page opens and8 direct HTTP attempts, totaling7,173,217 raw bytes, within the registered limits. See source manifest, selected-file identities and access ledger.

The [Timm-Schinner publisher page](https://www.tandfonline.com/doi/full/10.1080/01611194.2019.1596999) returned403 for full text. Search-accessible metadata/notes do not substitute for reading it. The [linked Zenodo record](https://zenodo.org/records/2531632) identifies software, not an article manuscript; its53.8MB ZIP exceeds our per-file cap and was not downloaded. The article identity remains Cryptologia44(1),1-19, online2019/volume2020. A public note discusses previous-y/next-qo; our narrower internal-dy rule and surface-dy/next-q endpoint are not a direct replication of that statement.

## What the inspected code establishes

The claim matrix records exact local source anchors. These are implementation observations, not claims about historical causation.

| Component | Observed implementation | Consequence for our work |
|---|---|---|
| Copying model | Simplified Python port; calibrated copy/replacement settings | Keep separate from our original-Java E026/E067/E068 results |
| Calibration | Profile loss uses the same seed set subsequently reported | Treat as fitted descriptive comparison, not fresh-seed confirmation |
| Edge reference | Whole-token permutations within each line | Different reference question from our right-edge permutation within windows |
| Unit attack | BPE learns on all supplied lines before parity split | Odd/even attack evaluation does not establish a completely unseen pipeline evaluation |
| Triple construction | Unmapped units are deleted before triples | Test whether deletion creates new adjacency; disclose behavior before reuse |
| Cipher figure | Reads archived recovery results | Rebuilding a figure is distinct from reproducing optimization |

No numerical results from these newly acquired corpus files were loaded or recomputed. Public examples and hardcoded corpus sizes encountered in the source are recorded in the exposure ledger. Native main-holdout files remain closed.

## Prior art and our narrow contribution

[Hauer and Kondrak2016](https://aclanthology.org/Q16-1006/) already describes frequency initialization, substitution search, contextual anagram selection and vocabulary ceilings. Its decoder uses a word trigram model and larger training corpora; our E064 uses a fixed bigram model. The reported93.8% whole-word recovery belongs to five European-language synthetic benchmarks, with language assumed in decoder evaluation. It is not a Hebrew/Voynich recovery rate. We read the relevant methods/evaluation and visually checked PDFpage7, including Table2. Our exact dictionaries, key-neighborhood audits and initialization comparisons provide controlled measurements under different data and assumptions, not algorithmic novelty.

The sealed experiments remain useful evidence: E063 audited96,000 query occurrences; E064 decoded5,898 segments; E065 independently checked6,377,184 translated types; E066 recovered5 complete keys across16 starts; E067 resolved265 special-prefix proposal chains; E068 checked38,400 reference tables. These quantities are linked to exact evidence selectors. They measure completed work, not decipherment progress. Strong synthetic control performance does not identify the manuscript's language or mechanism.

## Readiness decisions and next study

Preserve both existing manuscript versions. A later edition can report the source gap as resolved at the new version, add E063-E068, and distinguish original Java, simplified calibrated Python, and different shuffle references. Do not retroactively label E021's old404 as an error. The full original copying article, historical control quality, expert review, publication rights, prospective confirmation and author/venue decisions remain unresolved. Neither draft is ready for submission.

[E070 design](../experiments/E070_design_brief.md) proposes synthetic-only function fidelity checks before any reuse of the external attack. The study will isolate selected definitions, verify probabilities and mapping scores independently, and test unknown-unit adjacency explicitly. No default driver or full-manuscript input is authorized by this documentary audit.

## Verification

The verifier checks archive safety and selected bytes, commit/blob identities, acquisition limits, source and numeric anchors, protocol inputs and all prior seals. This verifies provenance and documentary consistency; it does not certify scientific novelty, the source authors' results, or a historical interpretation. Validation.

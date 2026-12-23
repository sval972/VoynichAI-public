_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Historical control audit for E004b

2026-09-19; conducted before the matched entropy results. Six exported representations of three works are retained, not six independent historical documents.


[Cambridge's edition guide](https://casebooks.lib.cam.ac.uk/browse/what%27s-in-this-edition) explains that normalized display regularizes symbols, abbreviations and some letter forms. Much of the edition transcribes consultation preambles rather than complete case entries. Thus the two Casebook exports are not a controlled abbreviation-only intervention or complete medical prose. Modernization, selection and mixed notation remain confounds.

[Menota's representation guide](https://www.menota.org/HB2_ch3.xml) distinguishes facsimile, diplomatic and normalized levels; its diplomatic level can expand abbreviations. We preserve upstream `_fac` and `_dip` names rather than equating them with the study's broader terminology. [Menota](https://www.menota.org/EN_forside.xhtml) retains depositor rights; no blanket reuse license for our derivative upstream exports follows from archive membership.

## Direct local byte/structure observations

- All four new Corpora exports are single-line UTF-8 files. The Necrologium copies in the R cleaned folder are byte-identical. Both Wormianus R-cleaned copies have an extra U+A739 at one location relative to the Corpora exports. The difference is substantive, not merely a BOM. E004b uses the pinned Corpora exports throughout; originals are preserved.
- Necrologium_fac has 1,723 codepoints, including 208 private-use occurrences; Necrologium_dip has 2,046, including eight private-use occurrences. Short inspected examples show the fac file retains more abbreviation-like signs, while dip has longer expanded-looking forms. Both retain angle-bracket material such as calendar labels. No silent cleanup or semantic decoding of private-use characters is performed.
- The HTML paper's Appendix C associates the 1,723-character/72-character-type Necrologium row with 'Normalized', but the corresponding repository file is `_fac`. This is an apparent label/content discrepancy requiring further source-level verification, not grounds to swap file labels or announce a paper correction. The original Necrologium site was inaccessible through the research browser during this session. Original-source glyph/expansion alignment remains unresolved.
- Wormianus_fac contains 9,495 combining-codepoint occurrences; dip contains none. Codepoint lengths therefore cannot be called glyph counts. Casebook and Wormianus exports may retain upstream joins whose original document/folio boundaries are lost.
- Whitespace can produce empty fields in R-style token splits. E004b's token layer excludes empty ASCII-space fields explicitly; it is a new declared token view, not a reproduction of the published token totals. The character layer preserves spaces as exported.

Counts and source hashes: `data/metadata/E004b_availability.json`. Ten new assets total 807,526 bytes; `data/metadata/historical_extension_manifest.json` pins their Git blobs and SHA-256. Raw files and upstream code remain in ignored local research caches. No repository-asset redistribution license has been established. No additional Voynich text was acquired.

## Design consequence

Use exact-file labels, report every representation, and separate the small imperfect Latin control in interpretation. Compare equal observed n-gram counts, with explicit residual differences in alphabet, notation, continuity and sample dependence. Historical representation differences are descriptive, not causal effects of abbreviation. A source-linked pair is not yet a token-aligned expansion gold standard.

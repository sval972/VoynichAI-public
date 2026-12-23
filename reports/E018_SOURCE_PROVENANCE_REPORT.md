_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E018: a verified second-source route, with unresolved Latin provenance

Completed 2026-09-19. [Frozen protocol](../experiments/E018_provenance_protocol_v1.md); [exemplar selection](../experiments/E018_exemplar_selection_v1.md); results; [independent validation](../results/E018/v1/validation.json).

## Plain-language explanation


We found a useful route: the Cambridge Casebooks project's public repository provides structured original readings, editorial alternatives, manuscript locations and explicit links to translations. We pinned its exact version and inspected the two examples selected before reading them. One contains a Latin passage, an English translation, an abbreviation expansion and ordinary letter changes. The other is damaged and has supplied letters and gaps. A naive text extractor would mix material that must remain separate.

For the tiny Latin Necrologium control, we can now reproduce both previously used cleaned exports exactly from the cached originals. The paper's HTML table labels still conflict with the repository filenames and their matching counts. The cited original edition currently returns 404, so the historical meaning of those levels remains incompletely verified. We preserved the discrepancy rather than relabeling anything.

All 156 scientific tests and the independent audit pass. This is better source preparation, not evidence of a translation or a new Voynich pattern. Next we should select a fixed, broader Casebooks sample by a rule that does not inspect its contents, inventory its editorial markup and manuscript coverage, then decide whether it supports a controlled experiment.

## What was acquired and what failed

The source manifest preserves ten documentation/metadata assets and two XML exemplars, totaling 20,612,031 bytes. Most storage is the 18.84 MB filename/blob tree, not downloaded manuscript text. There were 21 HTTP attempts including redirects; eight requests failed. This stays within the frozen 20-document/two-corpus/60 MB/40-attempt limits.

The cited Necrologium HTTP address redirects to HTTPS, then returns 404. Direct local requests to the main and production Casebooks documentation hosts also returned 404, even though the research browser supplied indexed versions of the official pages. We distinguish those browser-mediated readings from newly fetched bytes; we did not save invented HTML responses. The official Casebooks GitHub repository remained accessible. These access failures do not establish that an edition has ceased to exist everywhere.

The [primary study, arXiv v2](https://arxiv.org/html/2010.14697v2), identifies the small Necrologium sample and source address; the [Cambridge XML guide](https://casebooks.lib.cam.ac.uk/using-the-casebooks/mining-our-xml-data) points to the project's repository. Selected relevant HTML/documentation sections were consulted. No new PDF comparison or original manuscript-image reading was performed. This limits any proposed correction of the paper.

## Necrologium: exact cleanup reconstruction

The pinned author repository revision remains `decc4caaa6515b86e42a219d1da8d81114736f2e`. Both original files have 41 numbered lines and two number resets. We do not convert those resets into verified folio boundaries. The historical source/date/language remain source-reported; this round does not authenticate every line or private-use glyph.

| Exact repository label | Original codepoints | Export codepoints excluding final newline | Export character types | Private-use occurrences, original and export | Paper HTML row matching export counts |
|---|---:|---:|---:|---:|---|
| Necrologium_fac | 2,018 | 1,723 | 72 | 208 | Normalized |
| Necrologium_dip | 2,336 | 2,046 | 41 | 8 | Diplomatic |

A declared Python reconstruction of the pinned R cleaning steps reproduces the entire UTF-8 export bytes, including their leading space and terminal newline. It joins source lines with spaces, lowercases, removes square brackets, ASCII digits and periods, collapses repeated spaces, removes question marks, then writes the terminal newline. No character reaches the rare-character deletion threshold in either small file. This is a byte-exact replay for these inputs, not a general claim of equivalence between Python and every R locale or regex behavior.

The cleanup deletes all ASCII digits, including calendar-label digits, not only line numbers. Angle-bracket calendar material remains. Private-use occurrences remain unchanged. Original strings, exact hashes, stage hashes and every edit's before/after offsets and codepoint counts are preserved. Edit alignments describe transformations between files; they are not a historical scribal-edit history. Neither file can safely be treated as unmodified, continuously laid-out manuscript prose.

The cached author CSV associates the 1,723/72 statistics with `_fac` and 2,046/41 with `_dip`; the newly pinned paper HTML uses the table labels shown above. This narrows the discrepancy to a reproducible association between specific files and table rows. We have not independently confirmed the original edition's labeling, checked a PDF rendering, or obtained an author clarification. No labels were swapped, no published correction is asserted, and earlier results remain unchanged.

## Casebooks: source readiness, not a corpus benchmark

The [first-party repository](https://github.com/CasebooksProject/casebooks-data) is pinned at `9d42295d72b5ba8889575a32d79311cc72bce73a`. Its exact nontruncated `cases` tree contains **79,881 CASE XML blobs**. That is a repository snapshot count, not an attempt to correct other edition-wide totals. Case numbers are identifiers, not guaranteed chronological order. The pinned repository license is **CC BY-NC-SA 4.0**; image rights are separate. Full source text remains in the ignored local cache.

The [official editorial guidelines](https://casebooks.lib.cam.ac.uk/about-us/editorial-and-tagging-guidelines) describe original/regularized choices that include abbreviation expansion, letter changes and glosses. Generic `orig`/`reg` pairs therefore do not identify abbreviation alone. Location and sampling metadata must be respected. These guidelines were read through the research browser; local fetch failures are recorded. The exact repository schema and entity declarations are also saved.

| Exemplar selected by lowest numeric ID | Source anchor | Observed structure | Consequence |
|---|---|---|---|
| CASE1 | MS Ashmole 234, f. 1r; Forman vol. 1 | Three choices; one glyph-bearing original branch; separate original and translated divisions linked explicitly; Latin and English metadata | Keep original/translation apart. Separate the glyph expansion from the two ordinary letter changes. |
| CASE2 | Same manuscript and folio side | One choice, four gaps and two supplied spans; language marked undetermined | Retain uncertainty and avoid invented continuous text across damage. |

Both examples belong to the same physical folio. They provide no independent-page benchmark and no estimate of corpus-wide abbreviation frequency. We did not replace the inconvenient damaged second example. CASE1 has a standard question-section sampling declaration; CASE2 has a whole-entry declaration excluding charts/astrological notes. Their different coverage is part of the data, not a reason to blend them silently.

The source files decode as UTF-8 without replacement characters. The complete structure-only inventory separates body/header elements, original/translation divisions, choices, glyph references, gaps, supplied spans, IDs, anchors and sampling declarations. It deliberately does not concatenate all branches into a usable reading. No tokenization, abbreviation classifier or new character predictor was validated here.

## Readiness matrix

| Requirement | Necrologium cached exports | Casebooks pinned repository and two exemplars |
|---|---|---|
| Exact recoverable source version | Upstream snapshot yes; primary edition unavailable | Repository commit, trees and six downloaded Git blobs verified |
| Original/expanded linkage | Two flattened files; no source-level linkage verified | Choices and translation links explicitly represented, but transformations heterogeneous |
| Unit/glyph interpretation | Private-use mapping unresolved | Glyph references/schema available; alphabet extraction remains to be designed |
| Source grouping | Line-number resets; physical folios not independently restored | Manuscript and locus anchors present in both examples; one shared folio only |
| Abbreviation-only intervention | Not ready | Partial: isolate marked expansion from other editorial choices first |
| Excluded-group prediction | Not ready | Not ready: broader fixed sampling frame and group support audit required |
| Rights evidence | Derivative upstream export rights unresolved | Pinned repository CC BY-NC-SA 4.0; no image-license inference |

The already used Menota source remains available through E012, but the prospective fallback to another Menota manuscript was not needed: Casebooks structured source access succeeded. Its later period, medical/astrological genre and editorial sampling differ from Wormianus and Voynich. A second tradition broadens controls; it does not become a matched historical substitute automatically.

## Verification and preserved failure

A separate implementation replayed cleanup by character scanning, checked every saved edit span, independently parsed the HTML table, recomputed all hashes and six Git blob identities, and inventoried the two XML examples with ElementTree without DTD/network execution. All 156 tests pass; all earlier sealed artifacts and main holdouts remain preserved. The structure run took 3.93 seconds after prior-hash checks, with no GPU/Azure or background job.

The first verifier attempt counted raw entity declarations rather than unique entity identities: it found 559 declaration occurrences, while Expat reported 558 unique name/parameter pairs. Their sets agree. The failed verifier and diagnostic record are preserved. The verifier was repaired to count unique identities, and a regression checks duplicate-entity first-definition behavior. No canonical numerical inventory changed.

Run `python tools/verify_provenance_audit.py` to repeat the canonical audit without replacing its initial validation log. The acquisition ledger is frozen with this study; future downloads require a new source manifest and experiment scope.

## Next decision

Freeze a modest deterministic sample from the complete pinned Casebooks filename tree, excluding the two inspected development examples from unseen sample selection. Build and independently verify a source-faithful inventory before computing historical predictive outcomes. Explicitly distinguish translation divisions, editorial choice families, supplied/deleted/unclear text, damaged gaps, line breaks and original manuscript/folio groups. Test support under those rules; do not broaden exclusions or switch sources after looking at comparative scores. Keep the E011/E017 predictors fixed and all Voynich main validation/test text untouched.

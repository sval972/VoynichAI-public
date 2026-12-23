_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR009 — Original supplementary methods and decoding qualifications

2026-10-04. Documentary review of Michael A. Greshko's supplementary methods, version2.1, DOI10.5281/zenodo.17219445, associated with the Cryptologia article DOI10.1080/01611194.2025.2566408.

## What was actually examined

The complete48-page supplement was read through preserved text, checked with a second PDF library, and nine relevant pages were rendered and visually inspected. Its2,563,905bytes match the archive's declaredMD5, and ourSHA256 preserves the exact source. Twenty method anchors agree across pypdf and pdfplumber. Formula extraction contains font/position artifacts; visually checked formulas take precedence, without altering original text/source bytes.

The first supplement attempt returned406 for its Accept header; a registered same-URL header amendment acquired the exact PDF. The publisher main-PDF attempt returned403 and remains unresolved. Its full main-text algorithm and original spreadsheet have NOT been examined under LR009. An extractor's final console print failed under Windowscp1252 AFTER all text/index/exposure files were saved; this output-format failure and PDF object-offset warnings are preserved. They are not storage faults or cipher results.

## Mechanism findings and implications

| Observation in the supplement | Exact location | Research consequence |
|---|---|---|
| The Naibbe discussion explicitly disclaims decipherment or confirmation that the manuscript is ciphertext | S1.6, PDF5 | Treat it as a mechanism comparator, without assigning native sounds or meanings |
| A published example assigns cheedy to ER while noting that cheedy should be reserved for unigramD | S1Table3/caption, PDF15 | Original output includes an acknowledged ambiguity; fixed Python rejection policies do not automatically reproduce it |
| Related Voynichesque decoding retains alternative segmentations/polyphonic readings and appeals to context | S2.4, PDF24–25 | Automatic unique recovery and context-assisted interpretation are distinct targets; context success needs a known-answer test |
| Voynichesque can add terminaly as a null at a global probability | S2.2.3, PDF22 | Ending-character concentration can arise from an encoding rule; it does not by itself establish Hebrew-style final letters |
| Plaintext spacing is removed and rebuilt into short chunks | S2.2.4, PDF22–23 | A ciphertext token need not be a complete natural-language word or plant name |
| Frequent native word shapes and frequencies informed table construction | S1.5–6/Table2, PDF4–5/13; S3, PDF33–37 | Later shape/frequency overlap is development fit, rather than fresh historical-key evidence |
| Six options were selected after exploratory model fits; frequencies and option ratios are alternately fitted to native top-ranked word frequencies | S3.1, PDF34–35 | Rank fit must be separated from parameter/key/language identification and independently controlled |
| Reported nearest language profiles vary with initialization | S3Tables3–5, PDF40–42 | The fitted profiles are conditional comparisons; they do not fix a native language or letter mapping |
| Five-bit encodings are used for fluctuation analysis, with above-square-root growth described as evidence of long-range correlation | S4, PDF43–44 | Test the coding-dependent null before interpreting such a diagnostic as long-range linguistic memory |

These are observations about published documentary methods, not newly measured native statistics. The complete source includes scope and limitations; the main-text settings, default deck, Naibbe separator-removal instructions and exact manual resolution procedure remain unverified. Do not transfer Voynichesque's rules wholesale to Naibbe or equate either with the latercv/vc reuse implementation.

## What this changes

E201–E203 remain controlled findings for pinned Python/table functions: ordinary-v2 recoverability and real separator-removal ambiguity can both be true. The supplement shows that ambiguity was acknowledged in the publication and that a related model delegates some decisions to context. It does not supply an executable, uniquely specified context resolver or establish that our decoder should select its best-looking reading. A future context experiment must retain alternatives, use known answers, compare wrong contexts and report abstentions.

The language-frequency model fits a rank distribution before comparison with ranked letter frequencies. Rankings do not supply a letter key. Its results are useful constraints within that proposed model, but require sensitivity/null/parameter-recovery controls before stronger identity claims. No re-fitting native ranks or rescuing closed sorting/language variants is authorized by this review.

The five-bit fluctuation claim offers a distinct known-answer question: can independent letter draws already produce above-square-root fluctuations because each letter becomes a correlated block of bits? Register exact generated null controls before calculating outcomes; do not infer the actual manuscript's correlation structure from that counterexample alone. This tests a diagnostic boundary, without excluding any language or cipher family.

For the juniper clue, resemblance to a whole plant name remains a hypothesis about token meaning. Short-chunk encoding provides a competing interpretation, while the source itself notes illustration-label limitations. Hebrew, related Arabic names and terminal forms remain research leads requiring independent physical/semantic predictions; neither this cipher nor its failures settles those leads.

## Exposure and preservation


## Plain-language explanation

**Question.** Does the original research promise an automatic, unambiguous reading, and what can its statistical similarities tell us?

**Approach.** We read the original supplementary methods, checked key passages against another text extractor and inspected the relevant pages visually.

**Findings.** The work proposes a possible way to make Voynich-like text, and explicitly does not claim a decipherment. It acknowledges a Naibbe ambiguity, and a related cipher sometimes needs context to choose a reading. Its tables were partly designed from manuscript statistics, so matching those same patterns cannot independently prove the historical key.

**Limits.** The main paper download is still unavailable and the original spreadsheet is unexamined. Our Python tests therefore cover specific implementations. No actual manuscript translation has emerged.

**Next step.** Test the coding-dependent correlation diagnostic on independent artificial letters, then qualify any context-based reading method on known answers. The separately registered image-reader comparison is running in parallel.

[Scope](../literature/notes/LR009_naibbe_methods_scope.md), [access amendment](../literature/notes/LR009_naibbe_methods_amendment_v2.md), [author's versioned archive](https://zenodo.org/records/17219445), method anchors, source qualification.

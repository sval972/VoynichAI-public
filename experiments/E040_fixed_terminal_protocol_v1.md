_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E040 v1 — Actual terminal layout in two fixed generator outputs

Freeze 2026-09-22 before computing new terminal counts. Source-informed descriptive follow-up to E039, not a fresh generator-population or causal test. E026 outputs were previously inspected for other questions; this is an adaptive research branch.

Use exactly results/E026/v1/primary_19/generated_only.txt and primary_55/generated_only.txt, each expected 1199 lines after the source line was removed. Verify them against their sealed hashes and the original all_lines.txt extraction. No generator execution, additional seeds, parameter fitting, ablation, historical-source downloads or new native statistics.

Preserve exact nonempty lines and whitespace-delimited word spellings; assert single ASCII spaces, lowercase ASCII letters, no empty lines. A word is a whitespace token, not an internal Java glyph token. Original line position is assigned before exclusions. Store every word with seed, one-based generated line and word index, line word count, literal spelling and final character. Line IDs are not manuscript folios.

Four fixed panels: (A) primary lines>=3 words/all words; (B) same lines, word length>=2; (C) all nonempty lines/all words; (D) all nonempty lines, word length>=2. Sensitivity filtering must never reassign the last word. Retain all excluded lines/words in the complete row ledger. For each seed and panel report last and nonlast word totals, full literal final-character count tables, and r/m pair totals. Primary effect = m/(m+r) among last words minus the same share among nonlast words. Also report each ending's count/word denominator and fraction of that ending in nonlast position. Zero denominator yields null, never zero or smoothing.

Prediction from E039: primary effect positive in both seeds, provided all four pair denominators are positive. Any empty denominator is unassessable; zero/negative difference fails that seed's directional prediction. Report seeds separately, no pooling, confidence intervals, significance tests, invented independent pages, subtype search or accepted-rule attribution. Interior m occurrences are exceptions to a perfect-final convention, not failures of the probabilistic generator. The program was informed by Voynich, so resemblance cannot independently establish copying or allography.


_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2362 revised decision rule | Before either transfer result

This addendum supersedes the decision and claim language of the original E2362 registration. Everything else, including all 707 prediction rows, the training and target populations and the single attempt, stays frozen. Round 1 was withdrawn before reviewer dispatch because of a filename collision and timestamp formatting. Round 2 returned REVISE BEFORE SCORING. This is linked request `e2362-pretarget-r03`, parent `e2362-pretarget-r02`. The target reference expansions have not been extracted or scored.

**Book decisions.** Let a, b and f denote local, position-mode and within-position permutation accuracies over all eligible frames in one book, counting missing references zero for every forecast. Let m be its missing fraction. Recompute all quantities in the full book and after removing each represented leaf. The original support minimums, 80% identifiable reference gate and absolute accuracy threshold remain. Require a ≥ 0.65, a − b − m ≥ 0.08 and a − f − m ≥ 0.08 in every row to support. This bounds the advantage even if the missing references favored the comparators. A clear failure requires that the same one of a + m, a − b + m or a − f + m falls below its corresponding cutoff in every row. The analysis reports every criterion that fails that way. Other assessable outcomes are inconclusive.

**Joint decision, in order.** A verification failure, changed frozen input or audit disagreement overrides everything and yields unassessable. Two book supports give support. A clear failure in any assessable book gives joint clear failure, naming the book and failed criterion even if the other book is unassessable. Any remaining combination with an unassessable book gives unassessable. All remaining combinations give inconclusive. The scorer writes the joint label and both books to score.json. A verification stop supersedes any provisional scientific label. The independent audit verifies the exact missing count, the margins, named failure criteria and joint precedence.

**Interpretation.** Absolute accuracy alone below the threshold limits exact-reading usefulness in that edition. If both context gains pass, the context advantage survives an accuracy-only failure. A failure on the position or wrong-context gain criterion limits the size of the gain against that named comparator in the affected edition. Orthography, editorial site placement, alignment and the bar encoding can each contribute. A positive shows that the AM 242 editorial context rule predicts exact editorial expansions of previously unseen visible frames in these two Norwegian legal texts when their editors supply the precise bar site. The result cannot assign scribal intent, transfer across unrelated traditions, independently locate the bar, establish a general expansion inventory or read a Voynich sign.


| Roster | Agree | Internal → terminal mode | Terminal → internal mode | Other differing calls | Distinct predicting cells among disagreements | Largest cell / disagreements |
|---|---:|---:|---:|---:|---:|---:|
| AM 242 development | 510 | 44 | 160 | 87 | 21 | 160/291 |
| AM 302 | 396 | 183 | 14 | 43 | 12 | 64/240 |
| Holm | 46 | 14 | 1 | 10 | 8 | 10/25 |

In development the terminal-to-internal switch gave 157 correct local and zero correct position calls. The internal-to-terminal switch gave 29 and 6. The former dominated the calibration's gain; the latter dominates both external disagreements. Types count exact frames, including related forms. The smaller Holm roster is particularly sensitive to a few frames. The row_contexts table supplies every prediction's backoff level, anonymous effective context cell and call type. The aggregate is in composition.json.

**Recalibration.** The original true-label development and two extreme plants retain their decisions. A third plant independently permutes calls as synthetic truths within each position and then hides up to one fifth of the roster, preferentially hiding wrong local calls that favor the position baseline. Both real geometries give inconclusive under this adversarial missingness control. The independent numerical audit reproduces them. These plants test specified data-generating rules and supply no external manuscript answers.

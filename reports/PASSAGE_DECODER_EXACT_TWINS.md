# The passage decoder gave identical keys and decisions on eight rearranged passages

All four Guizot and all four Sallust full-menu practice cases had nonidentical twins. Across the eight pairs, **32 fitted keys, 64 candidate scores and 16 release decisions agreed exactly**. Both candidate languages and both methods were compared. The trigram reader released French on all four Guizot cases and Latin on all four Sallust cases. Frequency matching abstained on all eight. The original fit and release records also reproduced the archived practice outputs. The five held authors and the second suffix played no part.

| Practice segment | Positions changed | Unchanged runs | Longest unchanged run |
|---|---:|---:|---:|
| 480-letter fitting prefix | 2,827 / 3,840 | 160 | 75 |
| 144-letter release passage | 1,050 / 1,152 | 65 | 5 |

For each segment the comparison retained alphabet handles, first and last two characters, and every single-letter, bigram and trigram count. The prefix was split at the first appearance of each handle so that the original tie-breaking alphabet order also survived. We used E102's Euler-trail construction on consecutive two-sign contexts, verified the boundary events separately with E1137's event counter, and checked the counts across the join. For each block, 16 seeded trails were considered before running either reader. Selection maximized changed positions and used no score. A unique-path invented string retained its original order. A repeated-context fixture admitted a different order.

The unchanged reader received both menus, the same handles and its original four search starts. Each exact integer trigram sum was independently recalculated before comparison with the program's floating-point score. Fit ties, language ranks, release thresholds and score margins therefore had the same inputs. Every pair differed in its four-sign counts in both segments. An independent observation of a differing four-sign count or an aligned position could separate these particular orders. Whether the rearranged text remains meaningful was never graded. The established n-gram limitation comes from E102 and E1137. This pass establishes its consequence for this decoder's fitted keys and later decisions on these eight practice cases.

Per-case movement, unchanged runs and evidence digest · Resource receipt · [Reproduction script](../tools/practice_passage_twins.py) · [Original calibration](FRENCH_LATIN_FURTHER_PASSAGE_PRACTICE.md)

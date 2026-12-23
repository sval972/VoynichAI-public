_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# The Chinese paragraph proposals did not yield a reliable spelling test

**Decision, 26 November 2026.** Close E2367 at known-answer calibration. All 24 Voynich target positions remain ungraded. The method could recognize two fixed modern pronunciations. Once a character could take a different documented reading, it frequently missed the true position and accepted a displaced one. This outcome concerns the test's resolving power. It provides no manuscript evidence for or against Stolfi's proposed paragraph identifications.

Stolfi proposed that particular starred paragraphs correspond to entries in the Shennong Bencao Jing, using clues about words and their spacing. We excluded the characters in those clues and asked whether the same remaining character would have similar spelling on another leaf. Its competitor was the reflected position within the same gap. Eight training entries and eight potential validation entries supplied 24 comparisons in seven held entries on five physical leaves. The experiment concerns a preferred projected position, with no verified word alignment or translation.


| Control | Mandarin | Cantonese | Required separately |
|---|---:|---:|---|
| Correct, one fixed reading per character | 90.3% credit | 78.6% credit | Both pass the full rule |
| 95th percentile of 1,024 position-matched wrong-reference draws | 61.9% credit | 67.8% credit | Correct credit strictly higher |
| Correct order, variable readings | 91/200 pass | 113/200 pass | At least 160/200 |
| One position left, variable readings | 7/200 pass | 95/200 pass | At most 10/200 |
| One position right, variable readings | 0/200 pass | 0/200 pass | At most 10/200 |
| Shuffled order, variable readings | 7/200 pass | 7/200 pass | At most 10/200 |
| Shuffled order, fixed readings | 8/200 pass | 8/200 pass | At most 10/200 |

The new positional check worked on both fixed positive controls. Wrong-position references crossed the primary support threshold in 8/1,024 Mandarin draws and 4/1,024 Cantonese draws. For the 15 original pairs on opposite sides of their gaps the mean advantage was positive in both languages. Both fixed left and fixed right shifts failed the primary support rule. The failure appeared when known pronunciations varied across occurrences: 60 Mandarin and 46 Cantonese character types had alternative normalized readings. The left-shifted Cantonese control exceeded the false-positive allowance by 85 trials. This is a stress test of documented permissible spellings, not an estimate of their frequency in medieval speech.

A second program independently parsed the documentary readings and gap boundaries, rebuilt the windows, computed substring comparisons, and reproduced every case credit and all gate quantities for 2,006 panels and 2,048 position-matched draws. It ran with Python assertions disabled. The r01 verifier's assert dependency was corrected. A separate source-free packet permits independent reproduction from synthetic windows alone. The native entry point refuses to score after the calibration failure. E2359–E2366 remain closed; H001–H004 stay 2/5, 3/5, 3/5 and 3/5. All revised trial outcomes · [Independent replay](../tools/sbj_r02_audit.py)

A linked r02 review is requested only for this closure. No manuscript score can follow from that packet. The next candidate asks whether the ends of two pages share enough local wording to discriminate reading across one folded sheet from reading across the current opening. Eleven eligible places distinguish the two orders, and two historical recipe collections provide plausible wrong continuations with at least as much overall vocabulary overlap. [Admission evidence](../literature/notes/COLLATION_AND_TALLY_2026-11-26.md)


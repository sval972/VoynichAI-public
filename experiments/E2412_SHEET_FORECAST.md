_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2412 | Predicting the next complete spelling on another sheet


## Prediction and opportunity

Does learning which complete predecessor precedes which successor on other sheets improve the probability of the actual next word beyond edges, layout and a shared repetition process? [E2190](../reports/E2190_LEARNED_LEXICAL_TRANSITIONS_REPORT.md) transported spelling within predicted shapes on same-role page sequences. Pair counts added little and immediate returns were badly underpredicted. [E017](../reports/E017_MATCHED_PREDICTION_REPORT.md) predicted initials given approximate lengths. [E1264](../reports/E1264_LINE_INVENTORY_ORDER_REPORT.md) kept word inventory and several features fixed, severely restricting order. [E2274](../reports/E2274_HIDDEN_WORD_CONTEXT_REPORT.md) supplied the two possible answers. Here neither the candidates nor target length are given. We ask about adjacent original positions with page history available, testing a nested forecast on unseen sheets.

[Prior to registration](../reports/SHEET_PAIR_COVERAGE.md), the strict frame had 19,502 IT and 7,640 ZL events on 46 and 45 sheets. Of those events, 3,069 and 747 pairs reappear outside their evaluation fold, and 3,186 and 1,632 targets have no fitting token. This supports a direct contrast with nontrivial opportunities for improvement and losses. Practical sensitivity remains to be calibrated.

## Single endpoint and decisions

Use the five physical folds fixed at e6635da0b7. Retain original split labels for reporting. Keep IT and ZL separate. On identical strict events take the mean log base two probability ratio of added to baseline within each sheet, then average sheets equally. No borrowing across witnesses. Use the single local sensitivity and matched ordinal diagnostic fixed at intake. Report component scores, whole-sheet uncertainty and omission influence, repeat calibration, page reuse and fresh words, with supported hand and variety breakdowns. Test reassigned identities and report how much can move.


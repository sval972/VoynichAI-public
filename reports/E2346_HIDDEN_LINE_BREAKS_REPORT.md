# Spelling improves hidden-break predictions, with uneven gains over line width

## Plain-language account

We erased the break between two lines while keeping the words in their original order. The task was to distinguish the true break from one moved by a single word. We tried moving it left and right. One model used lengths, available space and the typical widths of other recorded lines on the page. A second also used the spellings at either side of a proposed break. Neither model fitted the leaf on which it was tested.

| Reading on 196 shared breaks in 33 leaf groups | Width and word lengths | With boundary spellings | Accuracy gain | Reduction in prediction loss |
|---|---:|---:|---:|---:|
| FSG | 79.9% | 89.7% | 9.8 points | 0.219 bits |
| ZL | 86.8% | 89.3% | 2.5 points | 0.116 bits |
| IT | 87.2% | 91.0% | 3.8 points | 0.189 bits |

Spelling improved the probability assigned to the correct break in all three readings. Its log-loss advantage remained above 0.10 bits after removal of any single physical group. The registered test also required five percentage points more *correct choices* throughout. FSG met that requirement. ZL and IT did not. In those two readings the width model was already correct more than 86% of the time. Even in a corpus with explicit line conventions, a model can improve its confidence without changing many choices.

This is held-leaf prediction within previously used TRAIN material, using two supplied alternatives and other line widths from the same page. It does not reconstruct free-running layout or identify the writer's reason for breaking a line. The joint decision failed; no decipherment breakthrough or linguistic reading follows. Park the line-break series. The next study will ask how much actual ordered German text can be recovered from the previously frozen Copiale page-only keys, using incorrect answer lines as a control.

[Protocol](../experiments/E2346_HIDDEN_LINE_BREAKS.md), freeze `6126ad19febce218ac67042011c9e34da492a1aa`. FSG, ZL, IT and audit. The two fits agreed on every discrete prediction and their reported aggregate digest `29a26d98e97ada4568435b4af9f994716bac696540123ed55ffdfa8e072c594f`. Six TRAIN admissions closed.

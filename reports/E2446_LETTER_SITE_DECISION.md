_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2446 | No special joint flag for a differing letter and its neighboring spaces

22 December 2026 · **Closed, descriptive development only.** On 119 strict rows the two editions disagreed at three of 238 positions touching the differing letter and two of 238 positions three steps farther out. The prespecified equal-sheet difference was **−0.99 percentage points**, below +5. All three conditions failed. Retain separate counts. Five disagreements do not establish independence or the absence of a local association.

[Question and prior exposure](letter_site/E.md) · [coverage](letter_site/support.md) · [methods](letter_site/G.md) · assignment extension · complete tables and omissions · verification

## Counting the same four places in each edition

Keep only equal-length ordinary IT and ZL rows with one differing letter and at least four letters on each side. A discrepancy means a division in exactly one edition at the same count of preceding letters. Each row contributes the adjacent fraction minus the far fraction. Average rows within physical sheets, then sheets equally. The 35 strict sheets span 13 gatherings. The 103 further rows with spacing doubt span 25 sheets. Together there are 38 sheets.

|Near count, far count per row|Strict rows|Doubt rows|Combined|
|---|---:|---:|---:|
|0,0|114|79–99|193–213|
|0,1|2|1–10|3–12|
|0,2|0|0–1|0–1|
|1,0|3|2–14|5–17|
|1,1|0|0|0|
|1,2|0|0|0|
|2,0|0|0|0|
|2,1|0|0|0|
|2,2|0|0|0|

Each uncertain range is attainable separately. Assignments attaining different cells can conflict. The calculations for the contrast use whole attainable rows.

|Panel|Near total / slots|Far total / slots|Near IT-only, ZL-only|Far IT-only, ZL-only|Equal row, pp|Equal sheet, pp|
|---|---:|---:|---:|---:|---:|---:|
|Strict|3/238|2/238|1, 2|2, 0|+0.42|−0.99|
|Doubt|2–14/206|2–11/206|0–5, 2–9|2–8, 0–3|−4.37 to +5.83|−6.12 to +2.68|
|Combined|5–17/444|4–13/444|1–6, 4–11|4–10, 0–3|−1.80 to +2.93|−3.29 to −0.35|

The strict raw rates are 1.26% and 0.84%. Weighting explains the reversal. Three near differences fell on sheets with 3, 6 and 7 admitted rows. Two far differences fell on sheets with 3 and 1 rows. The contrast is (1/3 + 1/6 + 1/7 − 1/3 − 1)/70 = −29/2940. Excluding the singleton would change the sign. It stays in.

Adding the doubt rows with every uncertain mark treated as no division changes the equal-sheet contrast from −0.986 to −2.499 points, a membership and weighting difference of −1.512 points at that convention. Holding membership fixed and assigning every uncertain mark a division gives −1.143 points. Allowing mixed choices gives the wider combined interval above. Even its upper endpoint is negative.

## Robustness and limits

* **Threshold missed.** TRAIN has one near and one far discrepancy on 75 strict rows (equal-sheet difference zero). Released VAL has two near and one far on 44 (−7/510). Five physical sheets contribute to both. By shorter flank of 4, 5, 6 and ≥7 letters the strict counts near/far are 1/0, 0/0, 0/0, 2/2 and equal-sheet differences +1/20, 0, 0, −2/155. These are coverage diagnostics.
* **Deletion rule missed.** 34/35 sheet and 12/13 gathering deletions are nonpositive. Ranges are −43/2856 to 13/2856 and −1/70 to 13/2772. Without gathering 20 the strict estimate is −1/84. All individual deletions are saved under omit_sheet and omit_q.
* **Combined lower bound missed.** −1897369/57700720 is below zero. Neither resolving doubt nor changing the denominator supplies independent corroboration.

An editorial convention, shared processing or difficulty at a location can affect both forms of disagreement. A plain-letter difference need not represent one physical sign. Admission already depends on the edition's division and quality choices. Neither actual spacing, causation, significance nor a wider population effect is established.

## Custody and restart


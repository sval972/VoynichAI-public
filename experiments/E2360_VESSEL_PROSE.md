_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Does prose on a different leaf predict a visible vessel feature?

Internal prospective text–image comparison, fixed after examining the six authorized pharmaceutical panel interiors and their prose coordinates, before evaluating their vocabulary. A single observer classified a vessel as footed when separate toes project from its base. A plain disk or pedestal without separate toes belongs in the other class. One observer supplied all classifications. The comparison tests an illustration–prose association, not a translation. Painted decoration, colour and word readings were not predictors.

| Panel | Consecutive prose line ranges following each illustrated row, top to bottom | Projecting toes, in the same order |
|---|---|---|
| f88r | 7–11, 18–22, 26–31 | yes, yes, no |
| f100r | 12–15, 22–27 | no, no |
| f102v1 | 7–14, 19–24 | yes, no |
| f102v2 | 17–23, 30–39 | yes, yes |

All six panels have editor's section P and hand 1, with a left vessel, plant drawings, and a prose block. Compare ZL and IT separately. On each block use the first twelve interior words from strict E002-eligible lines in ordinal order. Drop a block with fewer than twelve. Report losses. Never train on either side or panel of the held physical leaf. Use other eligible blocks in this fixed set as training. Estimate whole-word probabilities conditional on exact EVA length. The prior within a length is the pooled distribution with a half-count for each known type and one unknown bucket. Give each class twelve prior observations per length. Omit lengths absent in either training class and require at least six scored words per retained block.

For each scored block take the mean log odds of its words under the footed versus plain-base class. Within a held page compare every footed block to every plain-base block. Score wins, half-ties and losses and weight pages within physical groups equally, then groups equally. A page with one visible class cannot supply its own contrast, but supplies appropriate training and absent-class coverage. Compare observed performance to the exact distribution obtained by permuting all assigned classes within each of the six original pages with class counts fixed, including the same group-held-out refit for each permutation. All text, lengths, page, relative block position, section, and hand stay fixed. Vessel placement can still covary with row position or plant subject. Report the upper-tail probability and each leaf's result. Require at least three mixed held groups with a scored contrast, >0.5 accuracy in both documentary readings, and permutation p≤0.05 in both to support transfer. A support failure or error in either reading withholds the claim. The historical same-leaf effects E2268–70 and E2291 do not count toward cross-leaf prediction.

_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Most of the AM 302 difference comes from which words can be compared


**Requiring exactly the same ending words, body words and weights reduced the difference between renderings from 6.28 to 0.35 percentage points.** The ending itself remained less familiar than the matched body in both renderings, by 5.47 points in facsimile (F) and 5.12 in diplomatic (D). Most of the change came when we required a body word to match the end in **both** widths. Changing which lines and fitting tokens were available made much less difference.

**There is insufficient evidence that placement predicts the individual spelling.** Only one page allowed its gap to change under within-page reassignment. Across the work just 54 scored occurrences could change score. In the separate prediction exercise only four forecasts changed when given the position. These observations do not distinguish a genuine role preference from the inventory and selection effects. Keep the descriptive calibration. Do not use the gap as a spelling reader.

## Address and exposure audit

Used the two already exposed layers of [Menota AM-302-fol, Anna C. Horn, version 0.9.7, CC BY-SA 4.0](../literature/notes/MENOTA_TRANSFER_SOURCES.md), Landslǫg Magnúss Hákonarsonar and amendments. Rechecked the edition, entity declarations and prior method digests. See the [source check](../tools/am302_positions.py) for the pins. No new intake, other book, historical score files, images or prior answer lists. Retained only aggregate results. Neither rendering is an independent witness.

The [earlier reflow rule](HISTORICAL_LINEATION.md) was used unchanged for selection. The original gap, end and body means, line, token, comparison, run and window counts and alternating margins all reproduced at published precision. The two views have identical sequences of 174 physical page events and 5,011 manuscript line starts. Page labels were unique. There were **432 repeated line labels within pages** in each view. We mapped the source XML elements in preorder before filtering. The 24 replicated page starts and 1,085 replicated line starts inside words had the same enclosing word, ordered milestone position, type and label on both sides. All other physical events shared the same XML element.

The [alignment](../tools/am302_positions.py) both tagged each accepted word at extraction and independently checked all elements between the bounding starts. No accepted word was counted twice. Each layer supplied 2,374 bounded lines, including 2,372 common intervals before run selection. After the run rule 1,196 lines remained in each. Exactly **1,192 whole lines on 139 pages with 13,242 common word elements** shared the same physical event, external boundary elements and ordered word IDs. Four retained lines were unique to each selection (37 F tokens and 35 D). No line was joined across a gap.

F and D are recorded editorial surfaces. On the common words, 1,872 F elements included an abbreviation mark, 1,861 D elements an explicit expansion and eight D elements an abbreviation mark. All 1,861 with expansion also had a marked F counterpart. Of 1,865 unequal surface pairs none lacked both kinds of markup. This association does not make every difference an identified expansion. A mark can coexist with other changes and D is not a normalized headword or a guaranteed complete expansion.

## Where the difference goes

Bridge data. Unfamiliarity is the probability of absence in 3,000 tokens sampled without replacement outside the entire receiving page. With f occurrences in N tokens it is C(N−f,3000)/C(N,3000). Common fits have 12,945–13,208 tokens, including unscored words. On lines of at least three words compare the end to the mean of **all** matching noninitial, nonfinal occurrences. Average scored lines within page and participating pages equally. All steps exceed 30 pages and 150 lines. Brackets give ranges after omitting one page contribution with fixed fits, removing it wherever present on both sides of a difference. They measure sensitivity, not sampling uncertainty. Rates in percent, differences in percentage points. Unequal counts lines with at least one unequal score.

| Step | Layer | Pages | Lines | Body slots | Unequal | End | Body | Gap [omit] | Change [omit] |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Published | F | 139 | 901 | 2037 | 864 | 30.8663 | 21.3131 | 9.5532 [9.0792, 9.9023] | — |
| Published | D | 140 | 937 | 2020 | 898 | 25.5225 | 22.2505 | 3.2720 [2.8658, 3.7897] | — |
| Common lines | F | 139 | 897 | 2028 | 860 | 30.8065 | 21.3111 | 9.4954 [9.0209, 9.8441] | -0.0578 [-0.0582, 0.0000] |
| Common lines | D | 139 | 934 | 2012 | 895 | 25.7054 | 22.3401 | 3.3653 [2.9569, 3.8875] | 0.0934 [0.0000, 0.0978] |
| Common fit | F | 139 | 897 | 2028 | 860 | 30.7919 | 21.3147 | 9.4772 [9.0026, 9.8262] | -0.0182 [-0.0278, -0.0090] |
| Common fit | D | 139 | 934 | 2012 | 895 | 25.6806 | 22.3389 | 3.3417 [2.9329, 3.8631] | -0.0236 [-0.0244, -0.0096] |
| Both widths | F | 138 | 668 | 1358 | 631 | 27.3742 | 21.9004 | 5.4738 [4.7840, 5.8524] | -4.0035 [-4.2186, -3.6058] |
| Both widths | D | 138 | 668 | 1358 | 630 | 25.8601 | 20.7407 | 5.1194 [4.4271, 5.4979] | 1.7777 [1.2779, 2.1819] |

| Step | F gap minus D gap [omit] | Change |
|---|---:|---:|
| Published | 6.2813 [5.6564, 6.5666] | — |
| Common lines | 6.1301 [5.5004, 6.4159] | -0.1512 |
| Common fit | 6.1355 [5.5064, 6.4208] | 0.0054 |
| Both widths | 0.3543 [0.2362, 0.4738] | -5.7812 |

The first restriction keeps each original fit and matching rule. The second also shares training occurrences, still counting each spelling in its own layer. The third requires both widths. The comparison loses 229 F and 266 D scored lines at that step, and surviving lines can acquire different weights and fewer comparison words. In unrounded arithmetic, 6.281261 − 0.151158 + 0.005436 − 5.781201 ≈ 0.354338 points. **94.36%** of the initial contrast disappears across this path. The increments depend on order. In particular, the final step changes which ends qualify as well as which body controls remain. It does not measure a causal effect of width.

With both widths fixed, F exceeds D at ends by 1.5141 points [1.3802, 1.5674] and at controls by 1.1598 [1.0261, 1.1682]. Their difference stays positive through every contribution omission.

### What merging spellings hides

Treat the ordered spelling pair as a form on exactly the same slots. A pair's outside frequency cannot exceed either component's. Its absence is therefore at least each component's, checked on every token. Of 3,026 distinct pairs there are 3,018 distinct F forms and 2,801 D forms. Eight F forms with 103 occurrences have multiple D counterparts, and 180 D forms with 4,899 occurrences have multiple F counterparts. All other forms have one counterpart. Strictly higher pair absence occurs 103 and 4,860 times respectively. A second counterpart confined to the omitted page need not affect the fit.

Pair absence is 27.4161% at ends and 21.9008% at controls, a 5.5154-point gap [4.8259, 5.8944]. Define the loss for one layer as pair absence minus layer absence. Mean losses in points are 0.04191 at ends and 0.00031 inside for F, 1.55602 and 1.16008 for D. The F−D gap difference equals the end-minus-body loss for D minus that for F, 0.39594 − 0.04161 ≈ 0.35434 points. Each individual loss is nonnegative, but its end-minus-body contrast need not be. A bijective relabeling forces every loss to zero. Such counts do not establish underlying lexical identity.

## Can other placements produce that gap?

Permute complete F forms uniformly without replacement in each exact D spelling × F width group, including positions that score zero. Preserve all D spellings, both widths, and the complete joint inventory. On a page with L scored lines the end weight is 1/L and each of its m matching controls has weight −1/(L m). The observed F gap is 5.4738 points. In each row the last two columns sum to the observed 0.3543-point difference before rounding.

| Restriction | Expected F gap [omit] | Observed F minus expectation [omit] | Expectation minus D [omit] |
|---|---|---|---|
| page | 5.4483 [4.7584, 5.8268] | 0.0255 [0.0000, 0.0256] | 0.3289 [0.2105, 0.4481] |
| work | 5.5143 [4.8249, 5.8933] | -0.0406 [-0.0665, 0.0739] | 0.3949 [0.2785, 0.5146] |

**Within each page.** Outside counts stay fixed. In a group of size n with score vector x and weight vector w the expected contribution is mean(x) × sum(w). Distinct draws have covariance −population variance/(n−1). Thus variance is the product of the two sums of squared deviations from their means divided by n−1, zero for singletons. Sum independent group variances, then divide by the square of the page count. Total variance is 4.32089 × 10⁻⁸ in proportion units, standard deviation 0.02079 points. Pair sorted weights with sorted scores for the maximum, reversed scores for the minimum. An inverted pair improves by the product of the two sorted differences when exchanged, proving sharpness even with ties.

Of 9,453 groups on contributing pages, 1,697 touch a scored slot. Only **one group, one page, one line and two scored occurrences** have actual score movement. Unequal weights there allow the gap to move. The exact attainable extremes for the mean F gap round to 5.42284 and 5.47376 points. Observed is at the maximum to numerical precision. Even the most adverse reassignment removes only 0.05092 points and leaves 0.30342 above D. Omitting the sole movable page leaves zero assignment effect. The positive residual is mainly fixed by the inventories and slots.

**Across the work.** For a focal slot in group a, condition on drawing form x with its group proportion. In each group b let n be its size, r its count of x, and u the number of outside-page slots. Subtract one from n and r in a only. The outside x count in b has probability C(r,i) C(n−r,u−i)/C(n,u) at i. Convolve these independent distributions across **every** group containing x, average the absence function at each summed count and then average over x. The independent audit instead counts unconditioned allocations to inside-page slots, weighting each by the inside fraction of x in a. This is the probability of assigning x at the focal slot given those inside counts. The two calculations agree. No mean frequency substitution or frozen fit under reassignment.

The first conservative certificate gave ≥34 pages and ≥35 occurrences. Since that left the support gate open, a [separately documented precision check](../experiments/AM302_MOBILITY_AUDIT.md) at `30cf34c1ff` after observing the means resolved the same rule, without repeating either contrast. For each possible x and conditional group, outside counts range from max(0,r−(n−u)) to min(r,u). Sum bounds independently across groups and take the union over x. Absence strictly decreases up to frequency N−3000+1 and then stays zero. Capping there distinguishes exactly which slots can change score. [Enumeration of attainable inside counts](../tools/am302_support_audit.py) agreed. **54 of 2,026 scored occurrences on 34 pages** can change. An explicit legal exchange changed the refitted page gap on each of these 34 pages. The pages need not be jointly movable by one assignment. Neither conditional reference meets both 30 pages and 100 movable scores. Both remain descriptive.

## Predicting a particular form

Choice data. Independently offer every noninitial position on a common line with at least three words. Supply D and F width. Train only on such positions outside the page. Exclude cells with fewer than two possible F forms in training, then those lacking either role. Compare the overall mode with the maximum of role count plus twice overall cell proportion. Break ties by overall count, then ascending spelling tuples. Unseen answers count as two misses. Wins and losses refer to giving the role.

| Scope | Role | Offered | Few forms | Missing role | Predicted | Unseen | Changed | Both correct | Both wrong | Wins | Losses |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| raw | Interior | 10859 | 10456 | 57 | 346 | 1 | 0 | 326 | 20 | 0 | 0 |
| raw | End | 1184 | 1120 | 5 | 59 | 0 | 4 | 47 | 8 | 3 | 1 |
| balanced | Interior | 4016 | 3858 | 15 | 143 | 0 | 0 | 139 | 4 | 0 | 0 |
| balanced | End | 444 | 389 | 3 | 52 | 0 | 4 | 43 | 5 | 3 | 1 |

Of 12,043 positions on 139 pages, 11,638 were excluded. On 405 predictions across 117 pages, raw correct totals were 374 versus 376. Just **38 pages** have predictions for both roles. On their 195 positions the raw counts are 183 versus 185. Averaging roles equally within each page then pages equally gives 90.68% versus 92.66%, a +1.97-point change [+0.68, +3.38]. Only four predictions changed, all at ends, well below 50. **Insufficient** even though the signed average stays positive. No evidence of a dependable individual gain follows.

An invented example makes the distinction sharp. Three pages each have one line with an initial, one shared interior spelling and a different page-private ending. All noninitial words have the same D and F width, with a common D spelling. Draw all six outside tokens. Every F end is absent and every body familiar, while D has zero gap. Both forecasts still pick the shared spelling on every query, missing every unseen end. In another tiny case exchanging the end with the sole outside token changes the training answer itself. The correct expected gap is zero, against −50 points if fits are incorrectly held fixed.

## Prior evidence and decision

[E014](E014_VARIANT_PLACEMENT_REPORT.md) conditioned on expanded identity for adjacent edges. [E1792](E1792_HISTORICAL_EDIT_PLACEMENT_REPORT.md) had only 272 movable cross-line pairs. [E1847](E1847_HISTORICAL_FINAL_NOVELTY_REPORT.md) motivated the absence score and simultaneous widths, [E1848](E1848_TAIL_REMOVAL_NOVELTY_REPORT.md) left localization open and [E1854](E1854_PAGE_BALANCED_ROLE_NOVELTY_REPORT.md) balanced fitting pages. [E2017](E2017_HISTORICAL_WRAP_INTERVENTION_REPORT.md) studied possible artificial wraps after expansion. [E2168](E2168_HELD_ABBREVIATION_CONTEXT_REPORT.md) and [E2362](E2362_BAR_TRANSFER_DECISION.md) tested exact restoration in another direction. The [Psalm comparison](PSAUTIER_LINE_FINAL_VARIANTS.md) used corresponding Latin positions across copies and explicit abbreviation. None supplies the same choice task. Here the supplied editorial identity and width do most of the work. Earlier published manuscript comparisons do not establish an equivalent independently keyed identity or spelling menu.


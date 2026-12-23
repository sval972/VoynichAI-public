# What the historical controls and the herbal roster can measure

**5 December 2026.** E2359’s finite grille makes the original IT unseen-word statistic undefined for a specific reason. Across the 20 control books there are **592,968 eligible IT word occurrences and zero unfamiliar words** under the original two-fold training masks. In ZL, the same books have 691 unfamiliar occurrences and 2,381 junctions in them. The observed difference arises when the two editorial masks expose different numbers of generated words to training. [Original control](E2359_MECHANISM_DECISION.md) · Counts by stage and family

## A common opportunity for finite and open vocabularies

For each held physical group, take the original sum of log predictive gains over internal sign junctions of unfamiliar words. Divide by **all eligible held word tokens in that group**, then average the group rates. Its units are bits per eligible word. The decomposition is the fraction of novel tokens times junctions per novel token times gain per novel junction, at group level wherever those terms exist. Familiar words contribute zero to this joint measurement. When the denominator is positive and no word is new, the joint gain is exactly zero. The gain conditional on encountering a novel junction remains undefined. The archive retains both measures. Each book's exact novel-junction denominator was independently reproduced group by group from the generated tokens. Invented zero, rare, and abundant examples passed.

Substitute this one measure for statistic 14 and recompute all four original group-omission views, scales, adequacy bands and decision margins. True-family-absent offers calibrate anew without that family. This is a descriptive replay on previously opened controls. Every control book now has full-panel support in both masks. The table gives correct calls on the ten full offers and any admissions on the ten true-family-absent offers. [Replay](../tools/phase1_novel_opportunity.py)

| Generator | IT correct | IT absent admission | ZL correct | ZL absent admission |
|---|---:|---:|---:|---:|
| Naibbe | 10 | 0 | 10 | 0 |
| Self-citation | 10 | 0 | 10 | 0 |
| Coordinate code | 10 | 0 | 9 | 0 |
| Grille surrogate | 7 | 0 | 10 | 0 |
| Abbreviated script | 1 | 7 | 2 | 8 |
| Plain script | 0 | 10 | 0 | 10 |

On the reduced panel Naibbe scored 8 correct in each reading. Self-citation and coordinate code scored 10 each in each reading. IT grille scored 9 on the reduced panel but only 7 on the full one. Plain and abbreviated script both failed on the reduced panel as well. This version makes the finite-vocabulary control gradeable and preserves several established contrasts. Carry plain versus abbreviated forward as unresolved. New tournament challenges would need fresh controls. E2359’s published native and historical decisions stand.

## Herbal sheets and possible exchanges

The released census verifies **80 herbal-coded sides, 41 leaves, 25 represented sheets**, including 47 TRAIN and 33 VAL sides. Each has an individually identified Yale canvas and matching IT/ZL hand and Currier metadata. Seventy-nine already appear in the old palette acquisition ledger. A canvas name establishes a single-side address. Neighbor slivers, title leakage, cropping and whether the figure owns a specific prose passage still require separate admission. P0 provides an ordinary prose field; the SQL counted only the number of its recorded segments in each witness. These are pre-crop upper bounds. Geometry and input hashes · [Sheet source](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md)

For each side require both witnesses to have at least the indicated number of segments. A whole-sheet exchange must match the unordered configuration of leaves; within each leaf preserve recto/verso, hand, variety and the 44-segment width bin. The primary inventory also preserves original split. The sensitivity pools TRAIN and VAL labels in constructing exchange strata but still preserves the physical sheet. A change in the minimum can make formerly distinct blocks exchangeable by dropping one side.

| Minimum segments | Sides | Sheets | Split-preserving swappable sheets | Disjoint swaps | Distinct sheet permutations | Permutations pooling development splits |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 80 | 25 | 10 | 4 | 144 | 13,824 |
| 44 | 78 | 25 | 10 | 4 | 144 | 13,824 |
| 64 | 65 | 25 | 9 | 4 | 288 | 20,160 |

At 44 segments four binary exchanges alone have only 16 assignments. Even a unique most-extreme assignment gives one-sided probability 1/16. Using all matched permutations could in principle reach 1/144, with ties reducing resolution. These counts do not establish power at a historical effect size. That needs independently gradeable traits, actual visibility and a frozen statistic. No text value or image entered the census. Metadata projection

## How much prose survives a stricter title exclusion?

The archived E2359 line layout supplies a second, conservative field definition. Exclude the first numbered line, every marked paragraph start and end, and all lines outside E2359’s complete ordinary-line cohort. Match the remaining physical line locators and sum the smaller recorded word count at each common address. This can combine separate lines on a side. A passage’s subject and the completeness of its accompanying drawing still require independent evidence. [Archived layout producer](../tools/campaign_development_layout.py) · Counts and source digest

| Minimum interior words per side | Sides | Sheets | Swappable sheets | Disjoint swaps | Matched sheet permutations |
|---|---:|---:|---:|---:|---:|
| 1 | 54 | 22 | 11 | 4 | 432 |
| 44 | 3 | 2 | 0 | 0 | 1 |
| 64 | 1 | 1 | 0 | 0 | 1 |

An independent SQL join verified all 195 paired line addresses and their widths. At 44 words, 30 sides qualify in IT alone and three in ZL alone. The stricter two-reading comparison therefore has no alternative sheet placement at this width even before judging a drawing. Exact exposure subtraction is unavailable from E2377’s published ten pairs alone. If all twenty distinct E2377 sides were withheld, zero to three of these three sides could remain. Identifying their overlap by searching for the earlier flower spellings would disclose protected information. The result closes this matched comparison on the archived strict interior fields. [Interior census](../tools/phase1_herbal_interior.py) · [Earlier flower admission](../experiments/E2377_FIXED_FLOWER_READING.md)

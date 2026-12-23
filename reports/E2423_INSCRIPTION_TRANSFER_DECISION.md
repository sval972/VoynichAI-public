_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2423 · Did isolated inscriptions help recover a space in prose?

**21 December 2026 · Retire this fixed list intervention.** In both transcriptions, giving extra weight to pieces seen as complete inscriptions on other sheets made the recorded division less probable on average in log units. Neither reading passed any of the four requirements. No grounding proposal, rating change or confirmation. The small number of changed first choices and weak artificial sensitivity leave broader questions about spacing open.

## What was predicted

Remove the space between two intact interior words. Supply their concatenation alone. Try every cut leaving at least two letters on each side. A prose forecast combines whole-word counts with smoothed character transitions. The list version doubles the weight of each proposed word seen as a complete inscription, counting both occurrences for an equal pair, then renormalizes. All fitting material comes from the other four of five physical-sheet folds. Each of 99 comparison lists reallocates membership among candidate types matched on length, first and last sign and binned training frequency. A spelling keeps one assignment throughout a fold. Every question stays in every comparison.


## Decision

Each question earns log₂ of the ratio of list to prose probability at the recorded cut. Average within each sheet, then equally across sheets. All gains, losses and ranges below use bits per problem. Higher gain and lower loss are better.

| Measure | IT | ZL |
|---|---:|---:|
| Questions / sheets / possible cuts summed | 7,750 / 46 / 57,531 | 5,993 / 45 / 45,858 |
| Questions with any probability change / affected sheets | 873 / 44 | 958 / 42 |
| Prose → list loss | .244951 → .245370 | .177864 → .180041 |
| **Gain, required ≥+.001** | **−.000420** | **−.002177** |
| List strictly beats reassignment, required ≥95/99 | 6/99 | 1/99 |
| Positive after dropping each assessed sheet, required all | 0/46 | 0/45 |
| Positive after removing each inscription supplier, required all | 1/10 | 0/9 |
| Prose → list first-choice accuracy | 94.821% → 94.890% | 95.565% → 95.680% |
| Fixed-fit sheet resampling, central 95% | −.001845 to +.000890 | −.005533 to +.000362 |

No top ties. Of three changed IT winners, one corrected a mistake and two introduced mistakes. The correction had more weight because sheets have different sizes. In ZL three improved and two worsened. A top choice can stay fixed even when probabilities change. Positive and negative contributions to the mean were +.002762 and −.003182 in IT, +.001528 and −.003705 in ZL. Larger penalties outweighed more frequent improvements. Bootstrap ranges use 2,000 resamples with predictions fixed. Shared fitting material and repeated items preclude treating them as independent replications.

| Diagnostic | IT range | ZL range |
|---|---:|---:|
| Delete one assessed sheet | −.000636 to −.000019 | −.002680 to −.001013 |
| Delete one of 16 assessment gatherings | −.000741 to +.000209 | −.002763 to −.001053 |
| Remove one supplier from all fitting lists | −.001061 to +.001017 | −.002177 to −.000598 |
| Reassigned lists | −.001195 to +.001910 | −.002251 to +.000991 |

Two IT and three ZL supplier deletions left predictions unchanged. Largest upward shifts were +.001436 IT and +.001579 ZL on removing the same supplier, which changed 322 and 333 forecasts. No stress score tied the observed gain within 10⁻¹². Median stress gains were +.000518 and −.000098. Dropping the five most often offered listed types one at a time gave these shifts from the full gain, in descending offer order.

| Rank | IT offers / shift | ZL offers / shift |
|---|---:|---:|
| 1 | 128 / −.000011 | 126 / −.000014 |
| 2 | 123 / +.000154 | 122 / −.000049 |
| 3 | 90 / −.000163 | 97 / +.000001 |
| 4 | 63 / +.000210 | 79 / +.000166 |
| 5 | 59 / +.000097 | 75 / −.000587 |

### Where the differences occurred

Reweight each diagnostic separately over its represented sheets. Split means therefore need not combine into the overall mean. Some sheets contribute to both original splits. Both are development material. Common position requires the same address, role, original ordinal, sheet, split and fold. It cannot establish the same written span.

| Subset | IT questions / sheets / gain | ZL questions / sheets / gain |
|---|---:|---:|
| Both words known from fitting prose | 5,470 / 46 / +.000468 | 4,231 / 45 / −.000168 |
| At least one new | 2,280 / 45 / −.001514 | 1,762 / 45 / −.006063 |
| Exactly one new | 2,006 / 45 / −.001692 | 1,558 / 45 / −.004907 |
| Both new | 274 / 35 / −.000800 | 204 / 34 / −.007894 |
| Common position | 5,772 / 45 / −.000140 | 5,772 / 45 / −.002276 |
| TRAIN | 5,098 / 37 / +.007393 | 3,996 / 36 / −.000869 |
| Probability changed | 873 / 44 / −.008126 | 958 / 42 / −.025281 |
| Unchanged | 6,877 / 46 / 0 | 5,035 / 45 / 0 |

Among 51,259 IT and 42,213 ZL fold-specific candidate types, 873 (1.70%) and 569 (1.35%) could exchange membership. These include 134/182 and 90/135 listed type-fold entries. Distinct listed spellings in changeable offers were 67 and 56, with 61 and 49 movable in such offers. Across types, 7,464 and 6,022 spanned multiple evaluation sheets within a fold, including 234 and 148 movable types. Reassignment actually flipped 172–210 and 104–138 type-fold flags per draw, counting both directions, including 66–100 and 38–68 multi-sheet entries. It changed 414–701 and 444–938 forecasts relative to the true list, 741–889 and 805–1,026 relative to prose. Fixed cells, shared types and a candidate pool derived from the assessment strings limit this comparison. There is no randomization p-value.

## Sensitivity and interpretation

Before joining answers we computed each possible gain as the number of listed pieces at that cut minus log₂ of the prose-weighted mean of two raised to this count across cuts. For independent invented cuts, sum question means with sheet weights and variances with squared weights. [Exact tiny checks](../tools/inscribe_fixtures.py) enumerate cuts jointly. The screen here is the gain minimum alone.

| Reading and artificial answer law | Mean | Variance | Reached +.001 in 100 draws |
|---|---:|---:|---:|
| IT prose | −.000808 | 1.648 × 10⁻⁶ | 12 |
| IT list | +.000776 | 1.406 × 10⁻⁶ | 42 |
| ZL prose | −.000605 | .950 × 10⁻⁶ | 5 |
| ZL list | +.000601 | .863 × 10⁻⁶ | 38 |

Even a perfectly specified list model here has expected gain below the practical minimum. This limits exclusion. Repetition further weakens the calculation. For two equally likely cuts with one extra listed word, gains differ by one bit. The mean of eight independent such answers has variance .03125. Eight copies of one answer retain variance .25. Shared spellings alone need not force copies.

[Two checked counterexamples](../tools/inscribe_examples.py) use five signs and two equiprobable cuts. Equal training counts of single letters only make the two prose products equal. The break-even probability for a favored cut of initial probability p is log₂(1+p), since its realized gain is its indicator minus that term.

* A layout convention reuses a two-sign stock item in headings and cuts after that item in two thirds of identical running strings. The list doubles the first cut alone and gains .081704 bits on average. No object is named.
* Each isolated record and prose prefix independently draws a middle sign from four possibilities with the same fixed outside signs. Two further signs finish the prose string. An editor always groups the first three. An accidental exact match favors that cut one quarter of the time and otherwise neither cut changes. Average gain is .103759 bits. Cycling the isolated middle signs gives the same expectation. Thus a matched control can expose this edge convention, but a shared stock can carry real predictive information without identifying a referent.

The abstract four-type binary comparison gives mean ln(.64)/6 over six two-member allocations. It does not replace the variable-length choice set here. A single listed flag across two disjoint binary questions affects precisely one at a time, so conditioning the comparison on originally affected questions would change the opportunities.

## Source and visual capacity

The role ledger retains subtype, original split, sheet, exclusions, source lines and type counts. Of 601 IT and 748 ZL L records, 188 and 150 passed. In first-failure order the counts include 382/387 linked, 12/66 flagged, 0/133 annotations, 14/10 divided, 5/0 short, plus two extraneous ZL Lx headers. No unknown L codes. IT supplied 177 TRAIN and 11 VAL records, 182 distinct spellings (176 singleton and six repeated). ZL supplied 146 and four, 145 distinct (141 singleton and four repeated). A shared address requires admission in both and matching subtype. All 106 intersecting addresses agree on the category. The union has 232 addresses.

IVTFF 2.0.2 Tables 8–9 and [E369](E369_TOP_MARK_SOURCE_ROLE_AUDIT_REPORT.md) distinguish relative placement from editorial attribution. The retained locators describe independent or unspecified position, below, or below at the margin. L0 lacks a clear nearby drawing. The other retained categories suggest a class of drawing but no unique object ID, independent ownership or name. [E2314](E2314_LABEL_ROLE_SUPPORT_REPORT.md) and [E2360](E2360_ATLAS_DECISION.md) addressed different populations. Several inscriptions can relate to one object and several objects can be plausible. No older atlas input was used.

The table gives record counts in IT, ZL, either and both, then the maximum number of disjoint known same-section, same-hand sheet pairs before → after losing the largest contributor in each frame. Each shared distribution lists section, hand and counts per physical sheet. A question mark indicates unavailable or unresolved metadata.

| Role | Records IT / ZL / either / both | IT | ZL | Either | Both | Shared distribution |
|---|---:|---:|---:|---:|---:|---|
| L0 unclear | 11 / 48 / 50 / 9 | 0→0 | 0→0 | 0→0 | 0→0 | ? hand 4 q9-1 ×5, ? hand ? q8-1 ×4 |
| La other celestial | 3 / 3 / 4 / 2 | 0→0 | 0→0 | 0→0 | 0→0 | ? hand 4 q9-1 ×2 |
| Lc container | 11 / 7 / 12 / 6 | 1→0 | 1→0 | 1→0 | 0→0 | P hand 1 q15-2 ×6 |
| Lf plant fragment | 90 / 34 / 92 / 32 | 1→1 | 1→0 | 1→1 | 1→0 | P hand 1 q15-2 ×18, q19-2 ×14 |
| Ln nymph | 9 / 4 / 9 / 4 | 1→1 | 1→0 | 1→1 | 1→0 | B hand 2 q13-3 ×3, q13-5 ×1 |
| Lp whole plant | 0 / 1 / 1 / 0 | 0 | 0→0 | 0→0 | 0 | none |
| Ls star | 55 / 52 / 55 / 52 | 0→0 | 0→0 | 0→0 | 0→0 | ? hand 4 q9-1 ×52 |
| Lt tube or tub | 9 / 1 / 9 / 1 | 1→1 | 0→0 | 1→1 | 0→0 | B hand 2 q13-3 ×1 |
| Lz zodiac | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 | none |

Capacity uses [recursive matching and exhaustive edge subsets](../tools/inscribe_capacity.py), checking each tied largest supplier separately. Unknowns cannot certify a match. Letting them match any compatible value raises only L0, at most 1→1 IT, 1→1 ZL, 2→1 either and 1→0 common. That category lacks a clear depicted subject. Counts across roles cannot be added because sheets recur. Both genuinely available shared-role comparisons lose their sole pair on largest-sheet omission. Independent evidence would require a position-based mapping of all plausible objects and no-match alternatives, made without wording or editor categories, on additional independent sheets, with ambiguity and agreement recorded. No such grades obtained here.

## Record and restart


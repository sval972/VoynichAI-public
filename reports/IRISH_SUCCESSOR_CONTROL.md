_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can the next word identify a shared headword?

20 December 2026 · **Park this diagnostic.** On exposed Irish training material, only two matched shorter spellings per headword class survived in one transfer and none in the other. The minimum was 20 per class in each. Moreover, words with the same headword did worse than their controls in the reverse transfer even before matching classes. Neither scarcity nor a negative contrast proves that context is irrelevant.


## What was offered?

Only the already exposed [Irish IDT r2.19 TRAIN of Lynn and colleagues](../literature/notes/IRISH_IDT_TRAIN_2026-12-20.md), CC BY-SA 3.0. The note records original sources, attribution, hashes and editorial limits. N is earlier NCII (2,019 sentences, 33,911 ordinary adjacencies, 6,938 predecessor forms). A is public administration (1,986, 40,707, 5,441). N→A fits on N and evaluates in A. These broad pools need not be independent documents.

Start with lowercase NFC ordinary adjacent words within sentences, retaining repetitions and the existing structural, spacing and punctuation barriers. Compare **predecessor** spellings differing by a single added first character. L means the receiver is longer and S means it is shorter. Require eligible successors for both. Each directed spelling pair gets one vote.

Each alternate donor gets all other donor forms matching length, final character and frequency band (integer floor of log₂ eligible count), at exactly one substitution. Remove the receiver itself and all its other one-initial relatives. No label, linguistic class or attached successor selects a donor. A successor may separately occur as a predecessor, so the observed spelling inventory and its counts remain shared information. The controls apply to entire forms.

| Transfer | Role | Receiver long enough | With relative | Pairs | Length | Final | Band | Substitution | Exclude receiver | Exclude other relatives |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| N→A | L | 5,432 | 515 | 515 | 515 | 468 | 409 | 86 | 86 | 86 |
| | S | 5,441 | 362 | 492 | 492 | 491 | 453 | 120 | 120 | 42 |
| A→N | L | 6,922 | 492 | 492 | 492 | 439 | 335 | 47 | 47 | 47 |
| | S | 6,938 | 423 | 515 | 515 | 513 | 453 | 54 | 54 | 15 |

The first two count forms. From “Pairs” onward each column counts surviving pairs with at least one possible control at that step. A one-letter donor cannot change one letter while preserving its final. For S a two-letter donor can only change its first character, producing another excluded relative. Excluding the receiver itself never costs anything because the lengths already differ. The same 1,007 initial links arise in reverse before control matching. Do not count the two transfers as 2,014 independent links.

## Did the successors coincide?

Draw one successor occurrence from the receiver and one from the alternate, both uniformly. Compare the exact match probability to that from choosing a control **form** uniformly, then one of its successor occurrences uniformly. Equivalently take the inner product of the receiver histogram of proportions with the alternate proportions minus the mean control proportions. Unseen answers get zero on both arms. No logarithm, smoothing or exclusion of failures. The table gives equal-pair means in percent and differences in percentage points.

| Transfer | Role | Pairs | Receiver / donor forms | Alternate | Control | Difference | Positive / negative / zero | Neither matches |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| N→A | L | 86 | 86 / 71 | 2.771 | 1.479 | +1.293 | 16 / 10 / 60 | 59 |
| | S | 42 | 36 / 42 | 0.719 | 3.000 | −2.281 | 3 / 5 / 34 | 34 |
| | Both | 128 | 122 / 107 | 2.098 | 1.978 | +0.120 | 19 / 15 / 94 | 93 |
| A→N | L | 47 | 47 / 36 | 1.016 | 3.406 | −2.390 | 7 / 7 / 33 | 33 |
| | S | 15 | 14 / 15 | 0.810 | 3.097 | −2.288 | 1 / 4 / 10 | 10 |
| | Both | 62 | 61 / 48 | 0.966 | 3.331 | −2.365 | 8 / 11 / 43 | 43 |

* Only 34 and 19 contrasts differ from zero. One N→A pair ties with nonzero support. A zero from two absent matches offers no preference. Negative entries favor the controls.
* Before exclusions 51 and 46 short receiver forms had multiple longer alternatives. Afterward five and one still did, with up to three and two. This affects 3,339 and three receiver positions. The 6,515 and 1,729 distinct positions generate 9,887 and 1,732 position–pair uses. Of those 9,681 and 1,711 have successors absent from both offers. These occurrence denominators do not determine the means.
* There were 171 and 70 pair–control links to 133 and 53 distinct controls. Respectively 27 and nine controls recur, with maxima of five and four uses. Alternate and control successor sets intersect on 22 and 21 spelling pairs. On nine and four pairs the receiver has some match with each arm, possibly on different words. Reused spellings and overlapping adjacencies prevent independent-trial interpretations.

## When the dictionary entry is known

After saving the surface results, require one nonmissing normalized lemma for each linked form across **all ordinary occurrences** in its own pool, including positions without successors. Nine N→A and eleven A→N pairs had ambiguous forms. Five / two and six / three distinct receiver / donor forms were ambiguous. No missing lemma affected these decisions. Controls sharing the receiver lemma were retained. The 171 links split into 11 same, 134 different and 26 ambiguous. The 70 split into seven, 46 and 17. These include 11 and seven distinct pairs with at least one known shared-headword control.

| Transfer | Role | Same pairs / short forms | Different pairs / short forms | Ambiguous pairs | Same gain | Different gain | Separation | Mixed / all strata |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| N→A | L | 41 / 40 | 43 / 32 | 2 | +2.083 | +0.628 | +1.455 | 2 / 80 |
| | S | 15 / 15 | 20 / 17 | 7 | −4.511 | −1.674 | −2.837 | 0 / 33 |
| | Both | 56 / 52 | 63 / 47 | 9 | +0.317 | −0.103 | +0.419 | 2 / 113 |
| A→N | L | 18 / 18 | 22 / 15 | 7 | −6.297 | −0.438 | −5.859 | 0 / 39 |
| | S | 7 / 7 | 4 / 3 | 4 | −4.456 | 0 | −4.456 | 0 / 10 |
| | Both | 25 / 23 | 26 / 18 | 11 | −5.781 | −0.371 | −5.411 | 0 / 49 |

Unmatched percentage points, calculated before rounding. In the same class, 12 positive, six negative and 38 zero pairs in N→A compare with two, six and 17 in A→N. Across all survivors h/g additions account for 7/21 and 4/15 pairs respectively. Among same-headword pairs the counts are 7/17 and 4/10, among different-headword pairs 0/4 and 0/3.

**Like-for-like comparisons.** Match addition character, length direction, shorter length and both occurrence bands. Only 4/119 graded pairs in N→A and 0/51 in A→N have the opposite class in the same stratum. Each of two N→A strata contains one pair per class, both in L. There are two different shorter forms per class with none shared across classes. One per class involves g and none h. Three of four contrasts are zero with neither offer matching. With equal stratum weight the same class averages −1/6, different zero, separation **−16.667 points**. The reverse has zero mixed strata and **undefined** separation. Even before matching it has only 18 distinct shorter forms in the different class.

**Omissions.** Remove every graded pair using one shorter spelling in either direction of length change, retaining original controls. Over 95 N→A deletions the unmatched same-class mean ranges from −0.587 to +0.928 points, nonpositive once. One or two mixed strata remain with one or two shorter forms per class. Matched separation ranges from −33.333 to zero points. Across 39 A→N deletions, the unmatched same-class mean is always negative (−6.532 to −1.855 points), and matched support remains empty. Neither transfer ever meets the required 20 per class. No relaxation.

## Why a collision is insufficient

* Two identical 90/10 successor distributions collide with probability .82. An equally frequent control gives the same .82 even if none of the words are related.
* Shared-headword forms tied to disjoint syntactic roles can have disjoint successor sets. A control in the receiver's role can give a perfect match, for contrast −1. Two unrelated words constrained to the same successor and a disjoint control give +1.
* Under a 90/10 receiver, a 99/1 alternate beats the exact 90/10 control by .072 in collision probability, yet loses .20844 bits in mean log score. The rare event costs log₂(10) when it occurs. A collision rewards concentrated predictions of frequent words and need not favor the true distribution. It cannot substitute for [E1833's log comparison](SUCCESSOR_CALIBRATION_LIMITS.md).

**Decision.** Meaningful calibration needs sufficient matched shorter forms in both classes with informative successor overlap and stable separation. These pools do not supply that evidence. Lemmas are editorial checks from the same material and do not guarantee a single meaning. The result supplies no language inference or manuscript test.

## Reproduction

From the project root with the previously pinned TRAIN only. Both surface passes agree on every spelling pair and every control. A deletion-signature index checked the comparison roster. Cartesian occurrence enumeration checked the histogram calculations. Independent lemma tables, strata and omission ranges agree. The inventions cover frequency bands, repeated controls, absent alternatives, hidden answer changes, homographs, missing labels and ties. Local outputs retain aggregate values only.

```
python -I -B -S tools/successor_calibration_limits.py
python -I -B -S tools/check_irish_successor.py invented
python -I -B -S tools/irish_successor.py surface
python -I -B -S tools/check_irish_successor.py surface
python -I -B -S tools/irish_successor.py lemma
python -I -B -S tools/check_irish_successor.py lemma
```

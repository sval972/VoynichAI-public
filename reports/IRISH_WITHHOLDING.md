_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Does the ending still help when both words are withheld?


**A separate result survived.** Both pools independently recovered the ten vowel openings for h. Restricting the predictor to those letters made exactly the same predictions as allowing every opening. In contrast, the restrictions learned for g improved both full transfers. Nearly all the benefit concerns one spelling change, g before c. Neither result identifies a process from spelling alone.

Sources and scope · [Irish IDT TRAIN r2.19, Lynn and colleagues, CC BY-SA 3.0](../literature/notes/IRISH_IDT_TRAIN_2026-12-20.md), [previous exposed selection](IRISH_PREFIX_DISCOVERY.md), [new freeze](../experiments/IRISH_WITHHOLDING.md) `9b840839e4`, donor decisions `8d2d311efa`, verified surface comparison `f2e6f08be0`, annotation checks. Existing TRAIN only. Exploratory, no new registration.

## Removing words from fitting

N is earlier NCII and A public administration. N→A means learn on N and evaluate on A. Keep h and g fixed from prior discovery. Normalize to lowercase NFC and preserve the original sentence, adjacency, spacing and barrier rules. Strip at most one copy of the candidate initial from **each** word. Keep only ordered pairs seen once in their own pool, excluding an empty right remainder. The stripped left spelling is a and the stripped right spelling is b. Use the same receiver throughout. For each slot eliminate from the other pool every retained pair containing a, b or both as requested, **in either role**. Recompute within-base counts and proportions. No new adjacencies, pair promotions or pooling.

Following an ending with positive total centered mark count doubles the odds of the candidate mark. The ending is the original final letter of the predecessor. For a receiving base with n slots and m marks, the slot-specific fits together give one fixed vector with y positive cues and t marked hits. Divide 2ᵗ by its mean over the C(n,m) equally likely placements. Sum log₂ ratios across bases. This predicts placement **given the count**. It never predicts the count. Equal-score bases can have different distributions.

| Fit → receiver | Mark | Slots / marks | Bases | Different stripped predecessors | a=b | Ending absent in fit |
|---|---|---:|---:|---:|---:|---:|
| N → A | h | 16,290 / 142 | 4,813 | 4,958 | 0 | 0 |
| A → N | h | 19,709 / 166 | 6,972 | 6,729 | 7 | 7 |
| N → A | g | 16,248 / 714 | 4,803 | 4,936 | 1 | 0 |
| A → N | g | 19,588 / 1,048 | 6,939 | 6,695 | 9 | 7 |

Absent counts are slots, unchanged across the four modes. Zero empty banks, empty left keys or forced repeated initials in these retained receiver tables. The last two columns count different events. No inference of overlap.

In the next table **on/off** counts switches from the original prediction in that row's direction. Signs count bases. Variable requires both cue and mark variation. “Base out” removes the largest positive contribution. “Left out” gives the **minimum** after deleting all receiver uses of any single stripped predecessor, recalculating margins without refitting. These are separate challenges.

| Direction, mark | Removed from donor | On/off | Variable | + / − / zero | Bits | Base out | Left out |
|---|---|---:|---:|---:|---:|---:|---:|
| N→A h | none | 0/0 | 71 | 70/1/4742 | 41.115 | 39.546 | 22.296 |
| | a | 101/492 | 60 | 34/25/4754 | 10.141 | 8.573 | 0.269 |
| | b | 114/30 | 70 | 68/2/4743 | 38.596 | 37.224 | 19.777 |
| | both | 212/521 | 59 | 33/25/4755 | **8.441** | 7.069 | **−1.431** |
| A→N h | none | 0/0 | 57 | 52/5/6915 | 26.795 | 25.651 | 17.615 |
| | a | 1/586 | 44 | 28/16/6928 | 9.760 | 8.875 | 0.460 |
| | b | 16/23 | 57 | 52/5/6915 | 26.795 | 25.651 | 17.615 |
| | both | 16/609 | 44 | 28/16/6928 | **9.760** | 8.875 | **0.460** |
| N→A g | none | 0/0 | 64 | 55/9/4739 | 16.329 | 14.706 | 8.307 |
| | a | 79/905 | 51 | 18/33/4752 | −15.317 | −16.853 | −18.215 |
| | b | 108/482 | 63 | 53/10/4740 | 15.115 | 12.574 | 7.093 |
| | both | 193/1373 | 50 | 17/33/4753 | −14.837 | −17.282 | −17.775 |
| A→N g | none | 0/0 | 63 | 49/14/6876 | 8.489 | 7.271 | 2.413 |
| | a | 8/1024 | 59 | 41/18/6880 | 2.159 | 1.022 | −5.076 |
| | b | 24/120 | 63 | 50/13/6876 | 10.814 | 9.680 | 4.738 |
| | both | 36/1136 | 59 | 41/18/6880 | 3.948 | 2.810 | −3.287 |

The main loss came from blocking the predecessor. An entire-word category has **zero** observations after a is blocked. Its score is exactly zero in either a-blocked arm. The supplied vowel-ending rule requires no fitting, so its h gains stay 37.202 and 26.432 in every arm (minimum after one predecessor removal 20.878 and 18.596). This cue was supplied from Irish knowledge. It has a large advantage when evidence for learning the cue is scarce.

The earlier *natural* unfamiliar-predecessor subsets had 4,523 and 6,203 slots but zero bases showing both marks. The present intervention keeps familiar words in evaluation while removing their direct uses in fitting. It leaves other words from the same sentences and the earlier nomination intact.

## Which opening classes matter?

Separate branch, **original unblocked cues**. In each donor multiply the original held-base ratios within each stripped opening letter. Select precisely products above one. Commit both sets before applying donor endings to the receiver. Only included openings get doubled odds. All others receive uniform placement.

| Mark | N selected openings | A selected openings | N ending set | A ending set |
|---|---|---|---|---|
| h | a e i o u á é í ó ú | a e i o u á é í ó ú | a e i o á é ú | a e o á é |
| g | c l n o u á í | c r | a c d i n í | a i m n o r |

Below, “outside” is what the **unrestricted** predictor earned on the omitted classes. Restricting changes its sign to compute the improvement. Each support entry gives slots / bases / variable bases. “After” drops the best included base. New bases exclude all eligible donor remainders, even on repeated pairs.

| Direction, mark | Receiver | Included support | Outside support | Included bits | After | Outside bits | Change |
|---|---|---:|---:|---:|---:|---:|---:|
| N→A h | full | 5623/801/71 | 10667/4012/0 | 41.115 | 39.546 | 0 | 0 |
| | new | 655/448/22 | 3293/2430/0 | 10.949 | 10.142 | 0 | 0 |
| A→N h | full | 6557/1004/57 | 13152/5968/0 | 26.795 | 25.651 | 0 | 0 |
| | new | 894/646/15 | 5384/4270/0 | 5.193 | 4.456 | 0 | 0 |
| N→A g | full | 4553/1391/61 | 11695/3412/3 | 23.513 | 21.890 | −7.184 | **+7.184** |
| | new | 1127/786/16 | 2798/2080/0 | 6.547 | 5.869 | 0 | 0 |
| A→N g | full | 2353/1354/50 | 17235/5585/13 | 18.877 | 17.659 | −10.388 | **+10.388** |
| | new | 1130/911/18 | 5091/3973/1 | 5.477 | 4.799 | +0.415 | −0.415 |

The g improvement passes on the specified full inventories. There is no corresponding improvement on novel bases. In the unrestricted comparison c alone contributes 23.808 and 20.114 bits (53+/5− and 43+/3− bases), leaving −7.479 and −11.625 pooled across the other openings. Some others gain individually. Even **inside** the selected sets, non-c contributions net −0.295 and −1.237. This is a descriptive decomposition after locking the predictions.

**Identifiability.** A toggle changes the conditional law exactly when some base with that opening has 0<m<n and 0<y<n. Then swapping a cued and uncued mark assignment is possible and changes relative weight by two. Otherwise the weight is constant. Different openings affect disjoint cells, so any subset of silent toggles leaves every law unchanged. For each fixed cue vector the selected set is distinguishable from any change on informative openings. The maximizing *observed score* need not identify that law. Two invented bases with (n,m,y,t) equal to (3,1,1,1) and (2,1,1,0) give 3/2 and 2/3. The product equals one despite two law changes. No such aggregate tie occurred among active opening classes here.

| Direction, mark | Receiver active | Silent among observed receiver openings | Silent over union of 29 | Silent on both donor and receiver |
|---|---|---:|---:|---:|
| N→A h | ten vowels | 18/28 | 19 | 19 |
| A→N h | ten vowels | 19/29 | 19 | 19 |
| N→A g | a c n r á í | 22/28 | 23 | 19 |
| A→N g | a c l n o r u á é í | 19/29 | 19 | 19 |

Donor held-base laws have ten active openings in each h pool and ten in N and six in A for g. Their silent union counts are 19, 19, 19 and 23 respectively. For h even using both data sets gives 2¹⁹ equally predictive opening sets including the selected one. Recovering the vowel inventory as a list of positively supported classes does **not** show a prohibition elsewhere.

## What the annotations say

After saving predictions, compare the written changes with the existing [Irish Form documentation](https://universaldependencies.org/ga/feat/Form.html#ecl-eclipsis). It describes several eclipsis changes, including the voicing relevant to c. HPref concerns an h before a vowel. These observations concern only the selected written marks, with punctuation and hyphens subject to the original barriers.

Each entry gives occurrences / flagged occurrences. Flag means HPref for h and Ecl for g. “Attested” requires a literal stripped lemma and an ordinary plain token with that lemma in the receiver. “Missing” lacks the plain attestation. “Lexical” has the full marked spelling as lemma. All other cases remain separate.

| Receiver | Written context | Attested | Missing | Lexical | Other |
|---|---|---:|---:|---:|---:|
| A | h before vowel | 54/54 | 12/12 | 12/0 | 63/62 |
| A | other h | 0/0 | 0/0 | 0/0 | 1/0 |
| N | h before vowel | 48/48 | 20/20 | 38/0 | 58/58 |
| N | other h | 0/0 | 0/0 | 2/0 | 0/0 |
| A | g before c | 64/64 | 31/31 | 3/0 | 59/59 |
| A | other g | 0/0 | 0/0 | 364/0 | 193/0 |
| N | g before c | 57/57 | 49/49 | 1/1 | 71/71 |
| N | other g | 0/0 | 0/0 | 607/0 | 263/0 |

All 154 and 178 Ecl flags on these g marks were before c. One N lexical case was flagged. Learned g classes include 476 and 222 marks respectively, including **252 and 36 lexical controls**. There were multiple lemmas on either spelling for 49/714 and 404/1,048 g marks, and 1/142 and 3/166 h marks. Neither a written initial nor a learned opening class identifies a morphological analysis. Features are automatic with corrections. Even reviewed lemmas share the underlying spelling evidence.

## Why this can succeed or fail for the wrong reason

* **Lexical success.** In each invented pool four objects have pairs of fixed whole-word names. Two objects recur across pools. For each object two preceding words ending in a select the longer name by lookup and two ending in s select the shorter. There is no instruction to change the spelling of a new name. Removing either word type in both donor roles leaves another trigger and other objects. Each receiver base has n=4, m=y=t=2 and ratio 24/13. The product (24/13)⁴ survives both directions, and stays positive in bits after each required deletion.
* **Productive failure.** Now one specific word triggers a true addition to any base. Each object occurs after that word and two nontriggers with a different ending. Unblocked transfer gives (3/2)⁴ each way. Whenever the trigger is needed, it has been withheld and no marked donor remains. The two-word intervention gives a ratio of exactly one both ways. The fixed effect can be real even when the cue cannot be estimated.
* **What stays fixed.** With the candidate fixed, moving a permissible mark preserves the right key. A nonempty base keeps its last character and stripped identity if used as the next left word. A remainder starting with the candidate can only be marked. A lone candidate on the right is excluded, and as a predecessor gives an empty key and its literal ending. Thus every allowed reassignment preserves keys, singleton decisions, blocking sets and the entire cue vector. Reassignments do not retokenize text. A=b causes one exclusion. A different donor base that loses its left neighbor still needs its denominator recomputed. Earlier discovery saw all donor words, and the reverse direction previously exposed the receiver. Overlapping positions, common sentences within pools and repeated fits preclude treating this as independent trials.

## What the earlier comparisons actually constrain

Published summaries and static methods only. ZL precedes IT.

* [E1109](E1109_Q_PREFIX_REPORT.md) had 420/1,598 variable occurrences in 94/273 variable page × role × base strata on TRAIN. The [method](../src/statistics/q_prefix_conditioning.py) removes one leading q from the target and uses a fixed preceding y. No reported empty target base. Its conditional gains of 33.944/102.496 bits do not partition by remainder initial or predecessor novelty. [E1114](E1114_TWO_SIDED_REMAINDER_REPORT.md) additionally matched the preceding spelling **minus its last unit**. Zero variable ZL and 17 variable IT occurrences failed support. That is a measured zero for a different control.
* [E1116](E1116_UNSEEN_BASE_TRANSFER_REPORT.md) classified an unfamiliar **right** remainder on 1,212/2,379 targets, with positive point gains and intervals spanning zero. [Its classifier](../src/statistics/unseen_base_transfer.py) consults fitting vocabularies across roles, checks familiar surface first and treats a lone or doubled leading q specially. No deliberate removal of both words. [E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) required both pieces familiar but the ordered combination unseen, yielding 1,028/3,543. The [mask](../tools/E1444.py) strips terminal y on the left and initial q on the right. The [model](../tools/E1449.py) uses the right remainder initial in its margins. Changing joint odds while preserving those margins gave no established improvement. Its individually unsupported counts cannot locate unseen predecessors.
* [E1448](E1448_NOVEL_BASE_TERMINAL_Y_REPORT.md) **did** isolate unfamiliar preceding forms, [stripping terminal y](../tools/E1448.py). Of 1,199/2,277 opportunities, 623/1,468 were supported. It predicted terminal y **from** following q, with gains −.01389/−.02972 bits. [E1107](E1107_WORD_SCREENING_REPORT.md) had lexical fitting context for 2,673/4,318 and 7,880/11,101 EVA targets, with backoff otherwise. Adding word identity did not reliably improve prediction. Neither estimates the forward blocked effect. [Group holdout and full initial forecasts](JUNCTION_PREDICTION_AUDIT.md) also do not imply a new predecessor.
* The [unique-pair design](UNIQUE_JUNCTIONS.md) would strip leading q on both sides and count keys **per complete side**. It remains parked without a verified eligible input. [The earlier opening audit](STRIPPED_OPENING_SUPPORT.md) also distinguishes the stripped opening from the second sign for all words. The missing distribution is which openings have both mark and cue variation. Unknown is not zero.

Dominance by count alone cannot identify a restriction. Add arbitrarily many deterministic bases under one opening and a single rare base with two slots, one marked and one cued. Toggling the rare opening changes the relative weights from 1:1 to 2:1. With constant cues there instead, any setting for that rare class gives the same law. More generally one can assign different initial letters injectively to abstract base names while preserving their equality pattern and endings. The E1109 matched tables cannot distinguish these assignments. No actual joint counts or prediction about an unknown writing system follow.

## Verification and decision

The fast method keeps integer numerators on a common scale. An undeleted donor base loses at most two slots by singleton uniqueness. Constant cells stay constant or vanish. Independently the centered contribution times cell size equals the sum over unordered slot pairs of (mark difference) × (ending-indicator difference). Remove all incident pair contributions, restoring the pair between two deleted slots once, and divide by the surviving size. This checked every changed mixed cell and every cue. Literal refits also agreed at 13 evenly spaced slots per arm and direction and candidate. A separate hypergeometric recurrence verified products, signs and deletion extrema. The original unblocked h figures matched exactly. The post-selection checker independently reconstructed both annotation tables.

The invented checks enumerated 256 donor panels, 64 overlapping mark assignments, all conditional laws through eight slots and both example directions. From the project root with the existing pinned TRAIN copy, use the following order. Separate saved files must agree byte for byte.

```
python -I -B -S tools/check_irish_withholding.py invented
python -I -B -S tools/irish_withholding_evidence.py invented
python -I -B -S tools/irish_withholding.py classes
python -I -B -S tools/irish_withholding.py surface
python -I -B -S tools/check_irish_withholding.py verify
python -I -B -S tools/irish_withholding_evidence.py evidence
python -I -B -S tools/check_irish_withholding_evidence.py
```


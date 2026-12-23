# Does training cognate overlap explain the SEABOR recovery?

**The same historical pair sometimes yielded more correct words with more cognates in its fitting lists. The improvement depended on the other fitting words and did not consistently improve language identification.** Keep the explanation parked. E2385’s original verdict stands.

The query was Gangbei Zhongli and the candidate relative was Wuxuan Huangmao. Each comparison used the same seven held query words. Five had a source-keyed counterpart, and two had none anywhere in the relative list. We froze the rule at `eb2f914d4e` and committed all eight input digests at `f78f590965` before scoring. No fitting pairings or source labels went to the estimator. All unrelated foil lists, spellings, alphabets, held word order, list cutoffs and one-to-one tie rules were fixed. [Frozen design](../experiments/feasibility/FIT_OVERLAP_EXPOSED_20261130.md) · Source construction

## How many held words could be read?

Each triplet gives **right / wrong / abstained**, with denominator seven. “Given the relative” supplies the reader with the correct language. End-to-end reading requires the reader to select it from the two-list offer.

| Fitting condition | Linked words of 11 | Meanings shared with query | Given the relative | Wrong on the two absences, given the relative | Genuine list decision | End-to-end words |
|---|---:|---:|---|---:|---|---|
| Original query, original fitting words | 11 | 11 | 5 / 2 / 0 | 2 | Accepted | 5 / 2 / 0 |
| Original query, replacement words | 0 | 0 | 3 / 0 / 4 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 1, high | 4 | 4 | 2 / 1 / 4 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 1, low | 0 | 4 | 0 / 0 / 7 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 2, high | 4 | 4 | 0 / 0 / 7 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 2, low | 0 | 4 | 0 / 0 / 7 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 3, high | 4 | 4 | 1 / 1 / 5 | 0 | Declined | 0 / 0 / 7 |
| Mixed query, filler set 3, low | 0 | 4 | 0 / 1 / 6 | 0 | Declined | 0 / 0 / 7 |

The first row reproduces the exposed E2385 observation. Replacing all eleven relative fitting words reduced conditional recovery by two correct words and eliminated two false readings. Right minus wrong therefore stayed at three. End-to-end recovery fell to zero when the related list missed the original cutoff. That comparison changed both cognacy and the meanings represented in the relative fitting list. The three balanced contrasts retain four shared meanings on each side, with the same seven filler words within each comparison. Correct recoveries increased in two contrasts, were flat in the third and produced no end-to-end gain. None of the eight conditions admitted an unrelated-only or scrambled offer. These comparisons reuse one language pair and one set of held answers.

A unique optimal one-to-one assignment fills every query position. This can force a false reading when a counterpart is absent, as happened twice in the original condition. The frozen algorithm abstains on an individual word only when equally good assignments give it different partners. It has no option to leave that query unmatched merely because the true counterpart is missing. Per-condition grades and losses

## Matched reference methods

All three simpler methods declined the genuine language in every condition, giving **0 / 0 / 7** end to end and zero end-to-end false words on the two absences. The table reports their conditional results on the supplied relative. A parenthesis gives the number of definite errors on truly absent words.

| Condition | Position profile | Frequency profile | Length only |
|---|---|---|---|
| Original, 11 links | 1 / 1 / 5 (1) | 1 / 1 / 5 (1) | 0 / 0 / 7 (0) |
| Original, 0 links | 0 / 1 / 6 (0) | 0 / 1 / 6 (0) | 0 / 0 / 7 (0) |
| Filler 1, 4 links | 1 / 2 / 4 (0) | 1 / 2 / 4 (0) | 0 / 0 / 7 (0) |
| Filler 1, 0 links | 1 / 1 / 5 (0) | 1 / 1 / 5 (0) | 0 / 0 / 7 (0) |
| Filler 2, 4 links | 0 / 2 / 5 (0) | 0 / 2 / 5 (0) | 0 / 0 / 7 (0) |
| Filler 2, 0 links | 1 / 2 / 4 (0) | 1 / 2 / 4 (0) | 0 / 0 / 7 (0) |
| Filler 3, 4 links | 0 / 0 / 7 (0) | 0 / 1 / 6 (0) | 0 / 0 / 7 (0) |
| Filler 3, 0 links | 0 / 0 / 7 (0) | 0 / 0 / 7 (0) | 0 / 0 / 7 (0) |

## What the inputs can tell us

Every relative fitting list has exactly two three-segment and nine four-segment words. The mixed query retains seven original meanings, with four additional same-meaning noncognates. Changing the four focal terms necessarily changes the individual meanings and sign frequencies even when the number of shared meanings is fixed. The absolute differences in per-sign training counts sum to 30 in the original-query contrast and 22 in every balanced contrast.

| Comparison, high then low | Relative held sign types covered, of 16 | Held sign occurrences covered, of 25 | In-sample word assignment loss, lower is better |
|---|---|---|---|
| Original query | 11 / 13 | 19 / 21 | 0.076 / 0.318 |
| Filler 1 | 10 / 11 | 17 / 18 | 0.326 / 0.379 |
| Filler 2 | 7 / 9 | 11 / 15 | 0.311 / 0.356 |
| Filler 3 | 12 / 12 | 18 / 18 | 0.356 / 0.333 |

In filler set 3 both arms cover exactly the same held sign identities. One extra correct conditional reading accompanied the four cognates there, so the presence or absence of a held sign alone cannot explain that difference. The exact replacement words, sign counts and fitted map still differ. The fitting loss uses anonymous training words alone. It favored the higher-overlap list in the original comparison and two balanced comparisons, but reversed in filler set 3. In filler set 2 the better training fit yielded no additional correct held word. This diagnostic supplies neither a validated way to detect cognates nor a minimum operating threshold. The only full end-to-end success was the previously observed original vocabulary. Input commitments, term counts and per-sign checks

## Limits on a second historical comparison

Neither original relative supplied an eligible alternative spelling or synonym within the eleven original fitting meanings. SEABOR provided 45 eligible pair concepts, including the original eleven, 30 additional concepts whose own same-meaning forms were linked and four whose forms were noncognate. We checked each replacement against the complete query-fitting vocabulary and excluded the held roots. Thirty eligible words could supply the three disjoint filler pools. Each of the four focal substitutions and all test words recur across those three contexts.

For English/Albanian, the full collection had 20 same-concept expert class matches. Eight survived the full-form, loan, uncertainty and reciprocal-link checks; seven survived the previous-root exclusion. Five were the very answers under test, one had been used to fit an earlier pilot and one belonged to the SEABOR fitting material. The retained English/Albanian inventory had 30 eligible pair concepts, including 19 unused meanings, with zero additional linked roots. The seven held words still had five available and two absent counterparts. That inventory cannot supply a high-versus-low fitting contrast; no new English/Albanian score was computed. The SEABOR result therefore cannot explain the earlier difference between collections. Inventory · Source exclusions

The independent replay matched 160 list losses, 1,120 word choices or ties, 64 conditional word-count summaries, 128 offer grades and all 16 fitting-loss calculations. It used the same frozen sign fitter and separate distance, assignment and grading code. This closes the exploratory diagnosis. New evidence would have to isolate overlap from vocabulary composition in an independently supported pair before attributing the previous result to overlap. E2385’s decision and the restrictions on uncurated historical text and manuscript scoring stand. Independent audit · [Original decision](E2385_HISTORICAL_WORD_CHALLENGE_DECISION.md)

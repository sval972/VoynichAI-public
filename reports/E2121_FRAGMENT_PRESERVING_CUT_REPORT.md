# E2121 — Pair evidence survives when both cuts preserve the fewest fragments

## In plain language

We revisited the two-choice space prediction. From
other training groups, we listed sign fragments found
in the transcription's documented grouping. For a
joined string, we found the smallest number of those
fragments needed to account for every sign. A possible
space was marked as costly if enforcing it required
extra fragments.

Every recorded cut was compatible with a smallest
cover. Roughly one in four of the alternate cuts
required extra fragments, always on the alternate side
when the costs differed. When both cuts were equally
compatible with a smallest cover, how the signs
combine inside words still improved the score in both
transcriptions. Minimizing the number of fragments
on its own therefore leaves some of the prediction
unexplained.

The two choices still come from supplied word
lengths. The fragments come from a documented
transcription convention and fitted spellings.
This evidence does not identify physical signs
or meanings. A new test will hide every ordinary
space in the line's noninitial text and check
whether the rule preserves the recorded partition
when word widths and count are unknown to it.

## Frozen results

**PAIR_GAIN_AT_FRAGMENT_PRESERVING_CUTS.** Both
ZERO-cost candidate panels pass the planned support
and E2119 full-law replay checks. A zero cost at each
candidate does not require the same fragment cover
at both. The score compares two fully normalized
binary candidates with the same tape and widths.

| Panel, full over single edges in bits per assignment | ZL pairs/groups and [paired range] | IT pairs/groups and [paired range] |
| --- | --- | --- |
| FULL | 2278/42, 0.03827 [0.01541, 0.06289] POSITIVE | 6219/45, 0.02698 [0.00797, 0.04643] POSITIVE |
| BOTH_UNFRACTURED | 1720/41, 0.06357 [0.02135, 0.12119] POSITIVE | 4722/45, 0.03766 [0.01144, 0.06451] POSITIVE |
| ASYMMETRIC_COST | 558/40, 0.00004 [-0.00006, 0.00015] EQUIVALENT | 1497/42, 0.00080 [0.00004, 0.00198] EQUIVALENT |

All delete-one-group points for the primary are
[.04395, .07010] and [.02904, .04558], above .02.
FULL versus FAIR passes both at +.92647 and +.88647
bits. Single edges pick the reported cut at 95.25%
and 95.92% on the primary panel. Adding pairing
takes accuracy to 98.56% and 97.33%. In asymmetric
pairs, both FULL and EDGES reach 100% and their
score difference is equivalent. Fixed-fit physical
group ranges omit fit and earlier selection
uncertainty. Transcriptions are related.

| Forced cost at the observed and alternate cuts | ZL | IT |
| --- | ---: | ---: |
| 0,0 | 1720 | 4722 |
| 0,1 | 482 | 1285 |
| 0,2 | 76 | 204 |
| 0,3 | 0 | 8 |

Fitted fragments come only from the distinct
off-fold INTERIOR words with exact checked E008
spans, plus single-sign fallback. No held
segmentation of the concatenation enters fragment
identification. Alternative pruning of 558/2,278
and 1,497/6,219 is a prespecified companion census
and describes selected two-cut opportunities.
No recorded cut in that roster incurs extra cost.
The stronger whole-tail question remains open.

## Verification and closure

Distinct minimum-cover calculations, whole-word
cut scores, input journals, exact fold and fragment
identities, full roster replay and count conservation
pass. Both invented routes and all 84 regressions
pass. Producer 7.492 s, audit 8.363 s, 188,186 encoded
bytes and maximum difference 1.421e−14. Both strict
E008 phases close. No protected, raw, historical,
image or external source use. No certified
intermediate breakthrough.

[Protocol](../experiments/E2121_FRAGMENT_PRESERVING_CUT_PROTOCOL.md) |
Closure

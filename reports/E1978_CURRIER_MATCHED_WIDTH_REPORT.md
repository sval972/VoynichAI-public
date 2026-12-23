# E1978 - Same-page width prediction after matching recorded Currier category

## In plain language

The earlier model predicted how many typed signs a familiar word
contains using other lines on the same page. We asked whether
unrelated groups with the same recorded Currier category give
equally good clues. Both sets of clues received the same weight.
The same-page clues still improved predictions in both
transcriptions. The recorded category explains part of the
comparison in IT, but does not absorb the local gain. A useful
next test is whether word lengths also show organization inside
a line once the page, word count and role are held fixed.

## Frozen evidence

**CURRIER_MATCHED_WIDTH_LOCAL_BEYOND_CURRIER**, exact audit.
After first-word removal, all 682/1,575 lines and 5,000/12,676
slots match the original TRAIN projection. Eligible recorded
groups classify as A/B/unknown at 24/15/4 in ZL and 26/16/3
in IT. Unknown and mixed groups remain visible in the original
dispositions and contribute only to the unconditional fit.

| Witness | Same page minus same Currier | Same page minus broad | Same Currier minus broad |
| --- | ---: | ---: | ---: |
| ZL EVA | .04806 [.01642,.08189] | .06479 [.02826,.10289] | .01673 [.00721,.02720] |
| IT EVA | .05419 [.02797,.08131] | .07759 [.04781,.10886] | .02340 [.01425,.03295] |

Numbers are equal-group bits per familiar word with fixed
95% group ranges. All four same-page comparisons pass
the .02 point and deletion thresholds with positive lower
endpoints. IT's Currier comparator also beats broad by the
frozen rule. Its score gain in ZL misses the .02 criterion.
Width support is 3,151 slots in 28 groups and 9,854 in 39.

## Verification and limits

Freeze 94ff3d66d5. Both result archives match exactly.
The original E1723 annotation join checks locus, legal
classification, page, group, source index and fold before
scoring. Two E008 strict TRAIN passes and two E1142 annotation
passes close. Producer 1.78 and auditor 1.73 seconds, each
about 101 MiB peak. No protected result, raw annotation, image,
historical or other outside source entered. This question was
preselected before the earlier reused evaluation.

The test controls the recorded broad category and original
role. Scribe, section, layout and subject can vary within
that category. Width is the typed codepoint count, and
the model still receives familiar status and actual donor
widths. The result is conditional TRAIN evidence. It does
not distinguish a language or recover a meaning.

[Protocol](../experiments/E1978_CURRIER_MATCHED_WIDTH_PROTOCOL.md) |
Closure

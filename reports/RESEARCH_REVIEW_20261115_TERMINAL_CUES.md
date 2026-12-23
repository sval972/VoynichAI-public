# Six-block review - From predicting spaces to checking repeated words

## In plain language

Voynich's recorded spaces are particularly predictable from
the sign just before them. A spelling model does better
than facing signs on two known prose samples. Moving invented
letter variants to word endings makes the two approaches
closer on the prose but leaves spelling ahead. This shows that
a reversible ending convention can affect the statistic. The
tested convention accounts for only part of the contrast.

The next question is whether the strongly scored Voynich cuts
recover another feature of the recorded text, the repeated
words across lines. An earlier study recovered the amount of
repetition when given both the original unspaced letters and
the actual word counts. We can now hide the counts and calculate
how many matches the existing models predict over all ways to
divide each line. This can tell us whether the local rule is
adequate for the repeated-word pattern or still leaves a gap.

## Decisions

- Preserve the separate outcomes. E1905 finds stronger spelling
  forecasts in the two prose sources. E1906 isolates the
  stronger preceding-sign component and misses joint
  improvement and single-side equivalence. E1907 establishes
  the count-matched placement effect and misses reversal.
- Park further weights, ending-letter lists and artificial
  variant strengths. A new grid would add sensitivity details
  without testing a new manuscript requirement.
- Select a conditional adequacy comparison on eligible E008
  TRAIN. With ordered glyph strings supplied and true counts
  hidden, compare the width prior, before-cut rule and
  productive spelling. Use exact posterior expected word
  counts, repeated words across lines and off-fold word
  novelty. Hold the laws fixed and verify their complete
  partition scores against the existing results. Require
  calibration across both witnesses. A separate finding for
  only repetition or only count cannot carry the joint claim.
- E1136 supplied counts and found no repetition shortfall.
  E1122 hid counts and examined mask likelihood, count errors
  and cut calibration. The selected decision asks whether
  the later predictive laws also cover repeated-word and
  novelty rates jointly under the weaker information budget.
- Physical anchoring remains a separate opportunity when
  an eligible controlled roster becomes available. The old
  physical closures and the censored E1904 scope are intact.

[Prose controls](E1905_PROSE_PARTITION_CONTROL_REPORT.md) |
[Manuscript sides](E1906_FACING_SIDE_SEGMENTATION_REPORT.md) |
[Reversible ending variants](E1907_TERMINAL_VARIANT_PLACEMENT_REPORT.md)

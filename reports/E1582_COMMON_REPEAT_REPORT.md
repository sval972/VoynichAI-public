# E1582 — Most repeat targets remain shared under alignment ambiguity

## Plain-language account

**Question.** Do the two transcriptions record repeats at corresponding
positions, or can similar repeat totals come from different occurrences?

**Approach.** For each common line, consider every minimum-edit alignment of
the tail characters. Count a repeat as shared on a path only when its whole
target word and a whole earlier copy both correspond to words in the other
transcription. Keep both readings and all tied alignments.

**Finding.** ZL has 162 guaranteed shared repeats out of 174, and IT has 162
out of 181. Two additional targets per witness are shared in some alignments.
The guaranteed counts exceed the earlier six-model expectations on average
in all four fit/reading comparisons. All group ranges stay positive, but their
lower ends fall below the registered margin of two repeats per 1,000 targets.
The result passes the cohort rule and falls short of the stronger group rule.

**Limit.** These are guarantees within the recorded spellings and the chosen
edit costs. Both transcribers could share mistakes. The earlier model families
remain fixed and the evidence does not identify a copying process or meaning.

**Next step.** Check the same guaranteed-target rule on the 17 already reused
validation groups, using only the standing spelling-ledger scope and a frozen
full-TRAIN repetition bound. A new frozen protocol must establish support and
keep the reused evaluation distinct from fresh confirmation.

## Exact results

`COMMON_POSITION_COHORT_OBSTRUCTION`, exact `AUDIT_PASS`, freeze `92fa841cdb`.
All 679 common lines in 43 physical groups and 9,991 retained tail words.
The original ledger also retains 3 unmatched ZL and 896 unmatched IT lines.
There were 39 common lines with multiple optimal alignments. Guaranteed and
possible counts are sums of targetwise extrema. The possible targets need not
all occur in one alignment. Equal numbers of guaranteed targets in the two
views do not imply a unique pairing of every target.

| Reading | Ordinary / guaranteed / possible | All later targets | Equal-group guaranteed rate per 1,000 |
| --- | ---: | ---: | ---: |
| ZL EVA | 174 / 162 / 164 | 4,289 | 31.446 |
| IT EVA | 181 / 162 / 164 | 4,344 | 31.155 |

| E1551 fit / observation | Guaranteed-minus-six lower gap [central 95% range] |
| --- | ---: |
| ZL / ZL | 9.412 [0.455, 18.617] |
| IT / ZL | 9.432 [0.485, 18.681] |
| ZL / IT | 9.203 [0.512, 18.183] |
| IT / IT | 9.183 [0.540, 18.136] |

The gaps are per 1,000 **original** later-tail targets, with 2,000 common
fixed-fit group resamples. Original E1551 used ordinary repeat counts and its
stronger four-cell result is unchanged. The new bound reduces what can be
certified to corresponding occurrences. Some repeats outside that bound
could still reflect actual writing. No new threshold, refit or alternate
alignment enters the result. No intermediate breakthrough is certified.

## Verification and closure

The two counting methods matched 2,099 exhaustive owned paths across 1,091
invented pairs. The corrected hand fixture retains its original mistaken
partner count. Owned native-format gzip decoding, role and join corruption
checks and saved audit candidate all passed. Native checks agreed exactly
on path counts, event identities, original envelopes and bootstrap integers.
The saved candidate and producer archives are byte-identical. The largest
alignment grid had 5,329 cells, with 1,162,349 cells across all common loci.
Producer 4.821 s / 76,423,168 bytes peak; audit 5.032 s / 76,898,304 bytes.
Six exact TRAIN or fixed numerical result passes consumed and closed. No
raw transcription, protected text, images, external access or retry.
[Protocol](../experiments/E1582_COMMON_REPEAT_PROTOCOL.md) and
closure.

# E1579 — The line production-state study fails its final audit

## Plain-language account

**Question.** Do words on the same line share a preference for a documented
grammar choice, even when their spellings differ?

**Approach.** Compare a preference that lasts for a line, an equally sized
preference for an unrelated partition of spellings, and an ordinary word model.
The alternatives share the same length and edge-mark probabilities at each
step. They have to predict each complete word from earlier words.

**Finding.** The producer found no winner and all three models missed four of
the five generation checks. The audit independently reproduced support, fitted
strengths and generated-cohort hashes. Its final comparison failed because one
summary counted 21 negative groups and the other counted 20. The study's formal
outcome is **UNASSESSABLE_AUDIT**.

**Limit.** The completed producer scores are descriptive only. The discrepancy
is consistent with roundoff at zero, but the complete audit scores were lost at
the comparison failure, so the exact cause remains unverified. The comparison
does not establish a grammar, word meaning or language.

**Next step.** Preserve the failed study without reopening inputs. A separate
test of repeated, nonadjacent word order can compare stable word-pair ordering
with ordinary word-position preferences.

## Retained producer result

Freeze `d389d47ff3`. The support gate passed for 604 ZL lines in 42 physical
groups and 1,485 IT lines in 45 groups. All 2,257 original lines and 17,676 tail
words remain. ZL fitting strengths were `.25, .50, .75, .50, 0` across its five
folds. IT selected `.50` in every fold. The table gives the producer's
equal-group bits per tail word and fixed-fit central 95% intervals. These are
not audited study effects.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Grammar − placebo | −.000352 [−.002092, .001296] | +.000548 [−.000535, .001755] |
| Grammar − baseline | −.001039 [−.002977, .000514] | +.000364 [−.000619, .001366] |
| Placebo − baseline | −.000687 [−.002395, .000795] | −.000184 [−.000840, .000498] |

Unfamiliar-word score differences were exactly zero in the saved producer rows
by design. All laws passed the joint-length order screen and failed unfamiliar
frequency, cross-line page repeats, within-line repeats and one-substitution
relatives. The descriptive agreement of the documented feature in nonadjacent,
non-near pairs was 558.783 ZL and 542.559 IT per 1,000 eligible pairs. Cohort
means were about 528–531 and 515–519, respectively. That measure has unmatched
observed and generated lexical frequencies and supplies no separate decision.

## Verification, failure and closure

Owned probability and generation checks passed, including 10,000 direct prefix
comparisons, truth-recovery controls and the two output finalizers. Both native
progress files are byte-identical, covering two supports, ten scored-fold
strength checkpoints and 190 fold/cohort records. These records independently
verify 570 prefix cohort hashes, including all 114 final cohort hashes. They
do not contain the final score arrays.

The finalizer compared the independent score archive in memory before writing
it. It stopped at the `negative_groups` summary for IT, all words, grammar
minus placebo, with auditor 21 and producer 20. The producer's group means
include two exact zeros. The analysis used a raw `< 0` sign tally without the
prospectively fixed near-zero diagnostic convention used in E1575/E1577. That
was a preventable verification weakness. The missing audit values prevent
identifying which group or verifying a numerical explanation. The frozen
protocol's recovery applies only to complete saved outputs. It is unavailable.
Future unrelated studies should save their completed audit candidates before
comparison and qualify their diagnostic sign convention before payload.

Producer runtime was 170.219 s and its peak was 186,793,984 bytes. The failed
auditor retained no final runtime or peak receipt. All ten exact new TRAIN or
derived configuration passes were consumed and are closed. The failure record,
source journals, complete producer and both progress files are preserved. No
rerun, raw transcription, protected data, image, network or old grammar source
access. No intermediate breakthrough. Closure.

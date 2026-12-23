# E1915 - Short-sequence counts retain predicted word repetition

## In plain language

We asked whether a model infers many more repeated words
from the Voynich manuscript's original sign order than it
does from shuffled lines with the same counts of short
sign sequences. We erased spaces, made three versions of
each line that preserve every three-sign sequence count,
and used the same model to infer divisions in all versions.
The shuffled strings differed from the originals in most
lines in both transcriptions. Their predicted repetition
rates stayed close to the original model rates. The
model itself still predicts fewer repetitions than the
recorded transcriptions have. The next question is how
much of the short-sequence composition can be predicted
from a preceding line without seeing any of the new
line's signs. The shuffles cannot answer that question
because they were constructed from each line's own counts.

## Observation and decision

Rates below are exact word-form matches per 1,000 cross-line
opportunities, averaging physical-group ratios equally.
The recorded rate uses transcription words. Each predicted
rate integrates possible divisions without using the true
word count or cuts.

| Witness | Recorded | Ordered prediction | Three shuffled predictions | Ordered minus shuffled mean | Group interval |
|---|---:|---:|---|---:|---|
| ZL EVA | 7.610 | 6.351 | 6.453, 6.761, 6.271 | −0.144 | [−0.615, +0.307] |
| IT EVA | 7.160 | 6.026 | 6.670, 6.719, 6.328 | −0.547 | [−0.902, −0.259] |

Every cohort point, the mean, every group deletion and
both group intervals meet ±1 per thousand. Deletion
ranges are [−0.248, −0.017] ZL and [−0.597, −0.426] IT.
The registered result is
UNSPACED_TRANSITION_RECURRENCE_LOCAL_COUNTS_RETAIN_RECURRENCE.
Count and novelty contrasts also meet their separate
margins. On average, shuffles add .064 and .088 inferred
words per line and increase predicted unfamiliar-word
share by .59 and 1.12 percentage points. Original
predictions equal E1912 LINE, which underpredicts observed
repetition by 1.259 and 1.135 per thousand. The differences
in IT point toward slightly greater predicted repetition
after reordering even with that retention tolerance.

All 682 ZL lines and 1,575 IT lines were included. Of
these, 637 ZL lines changed across 43 groups and 1,485 IT
lines changed across 45 groups, above the 150/25 gate.
There were 642 and 1,497 classes with more than one
possible string. Of the fixed draws, 1,804 and 4,260 change
the original order. The independent audit reproduces all
6,771 draws' sequence conservation, exact class sizes,
and per-line combined draw identities. Identical
continuations, immovable strings and single-line groups
remain in the ledgers. Both phases took about 230 seconds,
peaking at 191 and 180 MiB. The largest numerical
difference was 3.98e−12. The ordered and recorded rates
and word-count and novelty diagnostics reconcile to the
archived E1912 LINE results.

## Inference and scope

Longer order beyond exact local counts and fixed endpoints
can change individual candidate words. The frozen
partition model's group-level repetition is similar
on these three shuffled cohorts. Exact local composition
is supplied separately for every line, including any
short-sequence marks of shared group style. The fixed
group intervals do not cover all possible random
shuffles. E1137's conditional shuffles supplied space
transitions and counted resulting literal words. That
earlier result has a different information budget and
readout. The present study removes the direct supply
of spaces and remains conditional on glyph composition.

This provides a scoped explanation of the model's
repetition predictions. It does not meet an intermediate
breakthrough standard. Language, intentional divisions
and meaning remain unresolved.

Freeze ca2d8146d35514c7eb528502149c487e5966fab3.
The exact E008 TRAIN producer and auditor passes are
closed. No protected, raw, image or external source
was opened. No rerun or backfill was used.

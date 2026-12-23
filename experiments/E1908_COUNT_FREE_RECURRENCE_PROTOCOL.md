# E1908 - Can hidden-space forecasts recover repeated words without true counts?

## Decision

E1126's two free line generators underproduce exact repeated
words across lines. E1136 finds no flag when supplying both
ordered characters and the actual count per line. E1122 tests
count and cut prediction from characters alone, leaving a
different question open. Can models that forecast complete
divisions also reproduce the observed repeated-word rates and
word novelty when the actual count is absent? E1900 and E1906
provide distinct fitted laws and an exact common graph.
A boundary rule may reproduce those statistics through cut
placement in the supplied characters. Alternatively, a
spelling law may better recover the word inventory, or both
may miss enough to require additional information. Further
ending-variant tuning and a new physical source screen do
not answer this conditional question.

## Scope and laws

One producer and one auditor pass of exact E008 derived TRAIN
records under the registered SHA256. The bounded history
reports UNKNOWN. Reconcile the source and prior scope with
E008, E1122/E1126/E1136 and E1900/E1906. Use the same strict
literal lines, original physical groups and five folds as
E1906, fitting separately in ZL and IT. Earlier exact passes,
protected sets, historical editions, images and raw material
remain outside this study. No retry or backfill.

WIDTH uses E1900's fitted width and count-continuation factors.
BEFORE adds the E1906 preceding-sign odds at each candidate
break. SPELL adds the E1900 productive spelling weight to
WIDTH. All receive only the original unspaced characters and
the common three-word minimum. They receive neither actual
word counts nor cuts. Freeze widths, alphabet rule, odds and
smoothing unchanged. Verify complete log scores against the
matching E1900 and E1906 published numerical results at
closure. Verify the observed cross-line repetition baseline
against the documented E1136 native result. These earlier
results are closure checks and supply no data to the fits.

## Estimands and evidence rule

Word count is the posterior mean number of words per line.
Novelty is the expected number of unseen literal words
divided by total expected count, within each held group.
Unseen means absent from every fitting line in that fold.
Each line contributes expected occurrence counts by literal
substring, pooling repeated positions. Per physical group,
enumerate all pairs of different lines through the exact
moment identity. For each pair multiply same-type expected
occurrence counts under the product of the two conditional
partition distributions. Sum these quantities for the
expected numerator, and sum products of total expected word
counts for the expected denominator. The primary recurrence
statistic is the ratio of these expectations. Report the
observed counterparts from unchanged strict tokenizations.
Single-line groups have undefined cross-line recurrence and
remain in count and novelty.
Report expected counts in per-line or per-line-pair units
alongside the exact line or line-pair denominator. This keeps
the inherited absolute software audit meaningful for group
totals. The first invented phase pair exposed a difference
of 4.07e-10 on about 62,235 expected opportunities. That
original audit failure is preserved. Scaling these quantities
does not change the recurrence ratio or scientific thresholds.

Require at least 200 held lines, 25 multiline physical
groups and 500 paired fitting edge opportunities per fold
in both witnesses. Assign equal weight to groups in each
metric. Use all single-group deletions and 2,000 fixed group
resamples with seeds 1908000 and 1908100 plus fixed metric
offsets. A joint match requires the point, deletion range
and entire group-resampling interval for predicted minus
observed to fall within each margin in both views. The
margins are 1 exact word match per 1,000 cross-line word
pairs, .25 expected words per line and .03 novelty fraction.
Report reliable departures beyond a margin and unresolved
equivalence separately. Complete probability remains a
diagnostic. A joint match concerns conditional calibration
once the original letter strings are supplied.

Qualify exact expected occurrences against exhaustive short
partitions. Use forward/backward edge probabilities and
a separate normalized path-visit auditor. Check character
count conservation and cross-line moment arithmetic. Require
both full-size invented runs and audit before freezing.
Expected under four minutes and 4 MiB of output per phase.
Hard 300 seconds and 512 MiB, with progress by fold and
cache lifetime limited to a fold. Preserve any failure.

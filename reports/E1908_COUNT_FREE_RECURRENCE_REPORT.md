# E1908 - A good forecast of spaces can miss repeated and unfamiliar words

## In plain language

Earlier tests found signs that help recover recorded spaces.
Here we asked whether those models also recover how often
words repeat across lines, how many words a line contains,
and how many spellings are unfamiliar. We used the original
letters in order and hid all the spaces and word counts.
We added up the predictions over every possible division.
The model based on signs before a cut predicted too many
unfamiliar words. The spelling model came much closer on
repetitions but predicted too few unfamiliar words. Neither
passed all three checks in both transcriptions. Next we will
give these same two models the actual word counts to find out
whether guessing the count caused the differences.

## Frozen evidence

**COUNT_FREE_RECURRENCE_JOINT_MATCH_NOT_ESTABLISHED**, freeze
`49b5a8588750ccde95212318a06b3728f5ba1cfd`.
All 682 ZL and 1,575 IT strict lines enter the count and
novelty comparisons, in 43 and 45 physical groups. Cross-line
recurrence uses 42 and 44 groups with more than one line.
The rates below give equal weight to physical groups. Expected
repetition uses the ratio of expected matches and expected word
pairs, with separate line partition draws conditional on their
observed letter strings.

| Model | ZL repeats per 1,000 | IT repeats per 1,000 | ZL words/line | IT words/line | ZL unfamiliar | IT unfamiliar |
|---|---:|---:|---:|---:|---:|---:|
| Recorded | 7.610 | 7.160 | 7.499 | 8.267 | 28.47% | 23.38% |
| WIDTH | .541 | .532 | 7.307 | 8.107 | 84.46% | 81.23% |
| BEFORE | 5.909 | 5.698 | 7.279 | 8.067 | 37.44% | 29.87% |
| SPELL | 7.432 | 6.856 | 7.755 | 8.400 | 24.27% | 19.73% |

- BEFORE puts 8.97 [7.57, 10.44] and 6.49 [5.39, 7.65]
  percentage points too much mass on unfamiliar words. Both
  intervals and all deletions exceed the 3-point margin.
  Repeat rates fall by 1.70 and 1.46 per thousand at the point.
  Both group intervals include shortfalls smaller than one.
- SPELL's unfamiliar fractions fall short by 4.20 and 3.65
  points. The intervals lie below zero and extend inside the
  3-point margin. Repetition and count both pass equivalence
  in IT. In ZL the observed word count is lower by .256 words,
  and the recurrence interval reaches 1.066 per thousand
  below observed. Neither passes ZL equivalence.
- WIDTH yields fewer repeats and more unfamiliar words outside
  both margins in both readings.

E1136's older models recovered the repetition rate when they
also received actual counts. Their different model rules keep
that result from isolating the effect of the extra information.
This study supplies the letter strings, so any calibration is
conditional on those strings. The latest results leave the
origin of the words and their physical interpretation open.
They fall below the intermediate-breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 6.09e-12. Verified observed rates
against E1136 and all complete score baselines against E1900
and E1906 by group, maximum score difference 4.00e-15.
Producer 87.5 seconds and auditor 85.0, below 170 MiB.
The first invented audit hit an absolute threshold on an
unscaled expected total. Its actual numerical difference and
original partial are preserved. Retaining exact denominators
and per-line units passed the full audit before input use.
Both exact E008 TRAIN passes closed.
[Protocol](../experiments/E1908_COUNT_FREE_RECURRENCE_PROTOCOL.md) |
Closure

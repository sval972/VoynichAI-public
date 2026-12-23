# E2148. Word-spelling direction survives the observed reading differences

## In plain language

The two Voynich transcriptions sometimes spell a word
differently. We matched lines where they recorded the
same number of signs at every word. For each of two
independently trained transcription models, we compared
one spelling predictor that can use the order of
neighboring fragments with a reversible counterpart.
At each line we let whichever complete transcription
gave the smaller directional advantage count.

The advantage survived across all matched lines and
among the 125 words that the two transcriptions spell
differently. That makes it harder to explain the earlier
result as a peculiarity of one of these two readings.
The simpler frequency-based reference still forecast
the disputed words better in the unfavorable case.
Another directed spelling model also beats the current
fitted model on the full roster.

We will now check whether the result depends on how we
fit a reversible comparison. The existing method joins
each word's last fragments back to its beginning for
counting purposes. The next method instead balances
the observed fragment choices across different words,
with as few extra transitions as possible.

## Frozen evidence

**DIRECTION_SURVIVES_INTACT_READING_CHOICES**. The 679
common strict loci have 95 count mismatches and 30
typed-width mismatches after checking every noninitial
slot. The admitted 554 lines in 43 physical groups
contain 3,988 word slots. 113 lines in 30 groups have
one or more typed spelling differences, totaling 125
changed words and 925 slots on those lines.
The two fitted libraries use exactly the same other-
fold training locations and their own separate recorded
spellings and documented unit sequences.

| Equal-group bits per original slot | ZL-fitted lower result | IT-fitted lower result |
| --- | --- | --- |
| Full directed over reversible | +.15908 [.12874, .18894] POSITIVE | +.15831 [.12875, .19045] POSITIVE |
| Changed words only | +.16389 [.03729, .28838] POSITIVE | +.17472 [.04277, .30488] POSITIVE |
| All slots on disagreeing lines | +.18829 [.14465, .23390] POSITIVE | +.19299 [.15171, .23271] POSITIVE |
| Full direction with independent position choice | +.15883 [.12782, .19039] POSITIVE | +.15803 [.12890, .18981] POSITIVE |
| Changed direction with independent position choice | +.16012 [.02667, .28527] POSITIVE | +.17004 [.03309, .29737] POSITIVE |
| Full directed over CAL_CLOCK | +.36694 [.25236, .47204] POSITIVE | +.33572 [.23136, .43758] POSITIVE |
| Changed directed over CAL_CLOCK | −1.61783 [−2.60952, −.80385] NEGATIVE | −1.46660 [−2.42833, −.67282] NEGATIVE |

Each intact line minimum is the smaller of the two
whole-reading bit differences under a fixed fit.
Exactly one original line alternative enters each
numeric bound. The positionwise minimum permits more
variation and gives a descriptive extra check. Neither
constructs a merged transcription. Different contrasts
may choose different minima.

The full noncyclic directed improvement over the cyclic
directed model passes with both fits, +.19408 and +.20528
bits at the intact-line floor. TYPED2 also beats the
cyclic directed law at the unfavorable full comparison.
The positive direction result is a relative statement
about two controlled laws, with absolute adequacy mixed
across cohorts and other benchmarks. No entire
production mechanism is identified. The limits are
the two recorded readings, selected common layouts and
fixed fits on extensively reused TRAIN. The evidence
does not meet the independent intermediate-breakthrough
standard and supplies no language, physical direction
or meaning.

## Verification and closure

Both exact derived strict E008 passes close.
Producer 17.199 s, auditor 19.777 s, maximum
difference 2.132e−13 and 1,883,057 encoded bytes.
Independent checks replay alignment counts, the line
minima, the wider position bounds and every reported
decision. Both full owned paths, change support and
84 regressions pass. No raw, protected, historical,
image or external scope entered.

[Protocol](../experiments/E2148_WHOLE_WORD_DIRECTION_READING_FLOOR_PROTOCOL.md) |
Closure

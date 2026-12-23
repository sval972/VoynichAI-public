# E1909 - Giving the word count helps spelling novelty more than repetition

## In plain language

The earlier spacing models made different mistakes when they
had to guess how many words were in a line. Here we supplied
the recorded count, held the two models fixed, and hid every
word division. With the count supplied, the spelling model
agreed with the recorded rate of unfamiliar words in both
transcriptions. Its repeated-word rate met tolerance in one
transcription and remained open in the other. The preceding-sign
model still predicted too many unfamiliar words. Next test a
model that can switch between the two rules while predicting
the count itself. We will check whether repetition favors
switching on each line or sharing the same rule across lines.

## Frozen evidence

**FIXED_COUNT_RECURRENCE_JOINT_MATCH_NOT_ESTABLISHED**, freeze
`ab65e037eb5efdab2edb8019e6af0556da2248dc`. Same strict E008
geometry as E1908. 682 ZL and 1,575 IT lines with 42 and 44
multiline physical groups. Conditioning fixes the recorded
count for every line. The estimands retain equal physical-group
weight with unseen types defined by each off-fold literal stock.

| Model | ZL repeats per 1,000 | IT repeats per 1,000 | ZL unfamiliar | IT unfamiliar |
|---|---:|---:|---:|---:|
| Recorded | 7.610 | 7.160 | 28.47% | 23.38% |
| WIDTH | .607 | .595 | 83.16% | 79.97% |
| BEFORE | 6.366 | 6.008 | 35.70% | 28.80% |
| SPELL | 6.971 | 6.792 | 27.47% | 21.78% |

Compared with the E1908 count-free fits, SPELL's novelty
rises by 3.21 [1.88, 4.61] percentage points in ZL and
2.06 [1.06, 3.08] in IT. The remaining novelty discrepancies
pass equivalence in both sources. The resemblance in repeated
words remains within tolerance in IT. In ZL the predicted
minus observed difference is -.639 [-1.595, .050] per
thousand, leaving equivalence and a material shortfall open.
The count change shifts ZL SPELL recurrence by -.461
[-1.254, .308] per thousand.

BEFORE's novelty excess shrinks by 1.74 and 1.07 percentage
points and remains beyond three points in both views. Its
repeat rate rises by .457 and .310 per thousand. Both changes
are positive over the matched group intervals, yet the
remaining rates miss equivalence. WIDTH's low repetition
and high novelty persist beyond both respective margins.
True counts help one part of the spelling comparison.
A single law matching both rates across readings remains open.
The test leaves the physical divisions and interpretation of
the manuscript unresolved. It falls below the intermediate-
breakthrough standard.

## Verification and closure

AUDIT_PASS, maximum difference 1.71e-13. Reproduced E1908
geometry, fitting opportunities, observed moments and all
unrestricted log scores by group exactly. The two independent
paths conserve the prescribed number of words and the original
character count. Verified journals and hashes. Producer 99.5
seconds and auditor 118.0, below 171 MiB. Both exact E008
TRAIN passes closed.
[Protocol](../experiments/E1909_FIXED_COUNT_RECURRENCE_PROTOCOL.md) |
Closure |
[Count-free reference](E1908_COUNT_FREE_RECURRENCE_REPORT.md)

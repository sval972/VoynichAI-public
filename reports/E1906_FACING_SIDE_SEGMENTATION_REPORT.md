# E1906 - The sign before a recorded cut carries most of the score gain

## In plain language

Do Voynich transcriptions favor particular word endings, word
beginnings, or both? We hid all recorded spaces and tested the
two neighboring signs separately. The sign before a possible
cut was the stronger cue in both transcriptions. The sign
after it also helped on its own. Combining them did not
reliably improve the probability assigned to the complete
recorded divisions. One transcription recovered more whole
lines using the before-cut sign alone. We will test whether
marking word endings in known prose can produce the same
advantage over a spelling model. The current results leave
the history and physical interpretation of the sign shapes open.

## Frozen evidence

**FACING_SIDE_SEGMENTATION_OPEN**, freeze
`580a257a44c8ac62c00cb1cef7dfda15cd7b67d9`.
All strict E008 development lines from E1903 were scored,
682 ZL and 1,575 IT in 43 and 45 physical groups respectively.
The score is bits per recorded word, with groups weighted
equally. Actual word counts and breaks were hidden.

| Model | ZL bits/word | IT bits/word | ZL exact | IT exact |
|---|---:|---:|---:|---:|
| WIDTH | -2.39237 | -2.47312 | 1.61% | 0.53% |
| BEFORE | -.77837 | -.87707 | 32.38% | 27.19% |
| AFTER | -1.46362 | -1.58735 | 12.43% | 7.60% |
| BOTH | -.74719 | -.87621 | 34.30% | 23.51% |

BEFORE over WIDTH gains 1.61400 [1.50709, 1.70269] ZL
and 1.59605 [1.49998, 1.68098] IT. AFTER over WIDTH
gains .92874 [.83981, 1.01064] and .88577 [.82077, .94921].
Adding BEFORE to AFTER improves scores by .71643
[.62909, .79802] and .71115 [.64405, .77540]. Adding AFTER
to BEFORE gains .03118 [-.00621, .06886] and .00087
[-.02917, .03450]. Both latter intervals cross zero and the
smallest group deletions, .02082 and -.01033, fall below .025.

BOTH minus BEFORE exact recovery is +1.92 percentage points
[-1.41, 5.35] for ZL and -3.67 [-5.48, -1.90] for IT.
The added-after benefit misses the joint gain rule. The
before-only model also misses the equivalence rule on score
intervals and on exact recovery. The positive stand-alone
effects and dominant before-cut contribution still hold.
The two witnesses share manuscript material, and the contrast
concerns their recorded divisions under the tested model.
Physical segmentation and a meaning-bearing interpretation
remain open. This is below the intermediate-breakthrough
standard.

## Verification and closure

AUDIT_PASS, maximum difference 8.88e-16. Both baselines
reproduce E1903 exactly for score, exact recovery and Brier
error by physical group. Verified geometry and training
opportunities, source policy counts, journals and output
hashes. Producer 87.9 seconds, auditor 80.9, below 97 MiB.
The initial invented control failure and the corrected
source-free qualification are preserved. Both exact E008
TRAIN passes are closed.
[Protocol](../experiments/E1906_FACING_SIDE_SEGMENTATION_PROTOCOL.md) |
Closure

# E1899 - Historical space detection misses the manuscript control

## In plain language

We deliberately removed some recorded spaces in the two strict
Voynich training transcriptions. One of the two original words
was unseen during fitting. The altered string and an intact
control from the same page had the same width and the same
number of possible cuts into familiar words. We used the detector
that worked on the historical edition, with its weights fixed.

One transcription contained too few matched examples for the
decision rule. In the other, productive spelling chose the right
candidate about 76% of the time. Its probability forecasts scored
worse than blind guesses on average, with uncertainty on the
difference. This can happen when confident wrong answers lose
more score than correct answers gain. Only about 72% of its
high-confidence cases got both the candidate and cut right.

The result limits the transfer of the historical detector.
The next boundary question should compare complete editorial
segmentations, with every cut hidden, using the established
native edge-sign cue as a separate source of information.

## Frozen evidence

The ZL cohort supports 28 physical groups and 48 pages, with
179 assignments against the minimum of 200. The IT cohort
supports 38 physical groups and 61 pages, with 420 assignments.
Both views reproduce the E1893 strict geometry and slot counts.
ZL values below are descriptive.

| Witness / detector | Assignment accuracy | Mean log probability, bits | Correct / accepted |
|---|---:|---:|---:|
| ZL FUSE | .54602 | -.94583 | 0 / 16 |
| ZL SPELL | .78003 | -1.34135 | 99 / 133 |
| ZL MIX | .78327 | -1.29324 | 91 / 130 |
| IT FUSE | .48251 | -1.35524 | 0 / 62 |
| IT SPELL | .75968 | -1.15275 | 177 / 247 |
| IT MIX | .74229 | -1.17864 | 167 / 248 |

Scores weight physical groups equally. Blind always scores -1 bit.
In IT, SPELL minus blind is -.15275 [-.53495,.18590].
SPELL minus FUSE is +.20250 [-.04889,.42557].
MIX minus blind is -.17864 [-.61483,.16557], and MIX minus
FUSE is +.17661 [-.06634,.39232]. All IT deletions keep the
negative point direction against blind for both productive laws.
The producer's accepted decisions include confident wrong
assignments as well as incorrect cut positions. The benchmark
has zero probability for the true cut, by construction.

The frozen outcome is **EDITORIAL_SPACE_UNASSESSABLE** because
one witness lacks pair support. The supported IT comparison also
misses all detector and localization screens. The study uses
deliberate edits of recorded editorial choices in repeatedly
studied TRAIN material. No natural disagreement or original
physical boundary was evaluated.

## Audit and closure

Independent AUDIT_PASS with maximum difference 1.78e-15.
Producer 5.6 seconds and auditor 6.1, both below 106 MiB.
Verified exact source journals, output hashes and E1893 geometry.
Both TRAIN passes closed. No protected data entered.
[Protocol](../experiments/E1899_EDITORIAL_SPACE_CONTROL_PROTOCOL.md)
and closure.

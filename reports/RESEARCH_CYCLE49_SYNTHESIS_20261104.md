# Cycle 49 review — Spelling profiles after word lengths are supplied

4 November 2026. Six-block strategy boundary.

## Plain language

The spelling profile of a leaf predicts its words better
than a single profile shared across a batch, even when
every word length is given. The recorded Currier groups
accounted for most of that gain. Grouping by word lengths
alone helped less. One calibration line per leaf improved
prediction on the remaining training lines. On reused
validation the gains pointed in the same direction, with
uncertainty that includes zero in both transcriptions.

| Block | Evidence and decision |
| --- | --- |
| 1, E1316 | Leaf profiles gained about .323 bits per word over a common cohort at fixed word lengths. |
| 2, E1317 | Currier grouping recovered most of that gain. The residual comparison was unresolved. |
| 3, E1318 | Length grouping helped, while annotation grouping beat it by .260 and .203 bits per word. |
| 4, E1319 | One calibration line improved spelling prediction on remaining TRAIN lines. Equivalence to the annotation grouping remained uncertain. |
| 5, E1320 | Reused VAL point gains were +.326 and +.276. Both ranges include zero. Preserve the frozen result. |
| 6, review | Close the tested cohort and calibration sequence. Screen whether local context adds spelling information once exact lengths are given. |

## Next cycle

Screen a new conditional comparison of FULL_PROFILE against
the existing EMISSION_MAIN_EFFECT rival. E1149–E1151 measured
a full spelling advantage under related observations, but
those scores allowed word lengths to contribute. E1316
conditioned on lengths to compare how the same profiles are
shared. It did not compare the two ways of modeling signs.
The proposed question is whether context rules still help
once both mechanisms receive exact lengths. First check the
completed scopes and whether both exact length normalizers
can be obtained on the same eligible records. If the old
records already answer the question or exact normalization
is infeasible, park it and select a distinct candidate.
Keep all cohort, anchor and protected scopes closed.

These tests distinguish fixed predictive laws. The Currier
annotations and fitted profiles share provenance. The cause
of the profile difference and its relation to meaning remain
open. No intermediate breakthrough is certified. Weekly core
allowance was 47% used and 53% remaining. No secondary window
was available. The goal remains active.

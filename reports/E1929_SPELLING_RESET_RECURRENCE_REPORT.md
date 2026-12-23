# E1929 - Recorded spelling cuts increase recurrence and leave a large deficit

## In plain language

We generated new unspaced lines in two ways. One
spelling model learned from recorded word divisions.
The other learned from the same letters with internal
divisions moved. Both models drew exactly the same
word lengths for each line. The first generated
substantially more repeated forms. It still fell
well below the recorded rate, even when we kept
the generators' own divisions visible. Hiding those
divisions and inferring them accounts for a much
smaller gap. The main shortfall is in generation.

## Evidence

Both exact fits reuse E1924's recorded and relocated
training views. The width, role and sign inventories,
held pages and lengths are matched. Each model generates
every sign and each latent segment, without the query's
actual signs, counts or cuts. E1912's frozen partition
law divides its generated unspaced form independently.
The observed and ordered references agree with E1912.

| Witness | Recorded transcription | Ordered sign forecast | Recorded-fit emitted | Relocated-fit emitted | Recorded-fit inferred | Relocated-fit inferred |
|---|---:|---:|---:|---:|---:|---:|
| ZL EVA | 7.610 | 6.351 | 3.242 | .605 | 2.979 | 1.072 |
| IT EVA | 7.160 | 6.026 | 3.436 | .605 | 3.242 | 1.505 |

Rates are exact word matches per thousand cross-line
pair opportunities, with equal physical-group weights.
The inferred placement gains are +1.907 [1.538,2.304]
and +1.737 [1.519,1.956]. With the emitted divisions
they are +2.637 [2.205,3.046] and +2.832 [2.573,3.093].
Every cohort and deletion meets the directional rule
in both readings. The registered result is
SPELLING_RESET_RECURRENCE_RECORDED_ADDS. Even the
recorded-trained generator with visible divisions
underpredicts by 4.369 and 3.724 per thousand. The
additional difference after inference is .262 and
.194 per thousand at the point.

Emitted word counts match exactly between paired
generators. Inferred counts meet their mutual
equivalence margin. Neither generator jointly
matches the manuscript word count, novelty and
recurrence. With visible divisions the relocated
fit generates about 43–46 percentage points more
unfamiliar forms than the recorded fit. Inference
reduces that gap to about 27 points. All three
cohorts, deletions and 2,000 group draws remain in
the ledgers. The intervals condition on these
finite generated draws and repeated TRAIN panels.

## Verification and next research step

Both exact integer width sequences and all 13,542
generated word-sequence identities replayed. E1924
training relocation and all E1923 page identities
match. The independent rational audit agrees within
8.30e−12. The runs took 426 and 634 seconds and
used under 305 MiB. The auditor exceeded the
ten-minute estimate and finished within the
twenty-minute cap. Freeze
c45b3caff5a339345b4c726feb6a9f85e5a027c0.
Both exact E008 TRAIN passes closed. No new raw,
protected, image or external access and no retry.

Precise training positions support a substantive
mechanism difference at matched widths. Neither
spelling generator reproduces the native recurrence.
This remains below a certified intermediate breakthrough.
Select a distinct ordinal test of the first sign pair
at an actual conservative line jump. Compare predictions
from its immediate predecessor against the same
model averaged over older eligible lines on the page,
with a matched reset and literal wrap reference.

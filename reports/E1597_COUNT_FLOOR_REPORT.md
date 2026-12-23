# E1597 — Identical local inputs can conceal different word counts

## Plain-language summary

We asked whether the earlier word-count forecasts failed because they had too
little information. We grouped together passages with identical joined signs
in both transcription conventions, the same position relative to the ends of
the line tail, and the same training-fold model. The groupings included four
cases where different manuscript groups recorded different word counts. For
example, both readings give the joined signs `raiin` as one word in f106r and
as `r aiin` in f105r and f76v.

This limits any rule that has to assign one count from just those inputs.
However, the minimum error forced by these cases was only 0.39% when the
two observed counts and their manuscript groups received equal weight. The
three earlier forecasts missed 49.1–50.0% on that same measure. Roughly
26–27 percentage points of error came from cells whose observations all had
the same count. The local ambiguity is real in the transcriptions. Its
measured minimum cost accounts for little of the earlier forecast error.

The 0.39% uses the answers to choose the best count in each cell. It gives
no assurance that a new forecast could reach that accuracy on unseen
pages. The transcriptions also do not settle whether the manuscript marks
an intended boundary in each example. A useful next comparison would
ask whether already-written words on the page favor one parse over the
other, against controls with the same lengths and opportunities for reuse.

## Exact finite-set result

E1597 used 1,096 scored E1596 TRAIN spans. Seven of 554 primary cells have
both observed counts, with four spanning different physical groups. The
seven contain ten observed-one and ten observed-two spans. The pooled floor
is 8/1,096 (0.730%). The group- and count-balanced floor is
697131997/178607894920 (0.390%). Pooling across folds raises the floor to
0.874% balanced and 15/1,096 pooled, with ten mixed cross-group cells
among 274 cells.

| Forecast | Balanced loss | In mixed cells | In pure cells | Above floor |
|---|---:|---:|---:|---:|
| COUNT | 49.118% | 22.879% | 26.239% | 48.728 points |
| LENGTH | 50.000% | 22.879% | 27.121% | 49.610 points |
| SPELL | 49.735% | 22.879% | 26.856% | 49.344 points |

The primary partition binds the exact joined literal and both grouped
sequences through E1596's previously audited stream digest. Each forecast's
posterior is exactly constant within every cell. The oracle may assign
different outcomes to rare cell types without learning a rule that predicts
them. Group balance emphasizes recovery of the rare two-word observations.
The few mixed cases establish an exact local obstruction under the frozen
information budget, with limited practical reach in this corpus. No
population estimate, predictive discrimination between historical mechanisms,
or certified intermediate breakthrough follows from the floor.

Both exact archive passes are closed. The producer and auditor independently
accumulate cell masses by row and by group multiplicity, respectively. Their
full results agree exactly, including every recorded mixed-cell identity.
Runtime was 0.354 and 0.333 seconds, with peak memory below 57 MB. The study
used neither upstream payloads nor protected data.

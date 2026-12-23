_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1596 · Can a joined span reveal whether it contains one word or two?

## In plain language

We took spans whose recorded cuts agree across two transcriptions. Each
span could be read as one word or two using the supplied vocabulary. The
forecasts received the same outer positions and the same three versions of
the joined signs. They had to estimate the count without being told it.

All three forecasts recognized nearly every observed one-word span. They
almost always missed observed two-word spans. The spelling forecast assigned
more probability to two-word spans than the length-composition forecast did,
but that gain was insufficient to choose the correct count in almost all
such cases. Neither forecast beats both rivals in both count categories.

This limits the earlier equal-count recovery result. Giving the true count
removed a hard part of the problem. Next check how much of the error is
unavoidable when two actual spans have identical supplied information but
different recorded counts. Related recordings, a supplied vocabulary and
known outer boundaries remain part of the test. No language or reading follows.

## Frozen evidence

`UNRESOLVED_HIDDEN_SPAN_COUNT`, `AUDIT_PASS`, freeze
`e863dca0dfd9f68e69d8e2d333feca885d597e75`. All 5,661 source spans are
accounted for. Of these, 1,096 have both counts and their recorded mask in
the fixed 338-type vocabulary. No ambiguous matched span is missing its
recorded mask. There are 1,073 observed-one windows in 41 physical groups
and 23 observed-two windows in 11 groups. Both frozen support gates pass.

| Correct count | COUNT | LENGTH | SPELL |
| --- | ---: | ---: | ---: |
| Observed one, 1,073 cases | 1,057 | 1,073 | 1,071 |
| Observed two, 23 cases | 1 | 0 | 1 |

No top-count ties. The best individual mask and the aggregated best count
can differ. Neither score should be substituted for the other.

| Gain in correct-count bits per span | Observed one [95% group range] | Observed two [95% group range] |
| --- | ---: | ---: |
| SPELL minus LENGTH | −.041970 [−.068659, −.017694] | +2.507984 [1.484791, 3.567471] |
| SPELL minus COUNT | +.137115 [.094346, .173621] | −.708051 [−1.848735, .403453] |
| LENGTH minus COUNT | +.179085 [.155541, .201227] | −3.216035 [−4.117838, −2.307086] |

Each contrast is an equal-group mean within its count category. The frozen
criterion requires both categories and both rivals. The full length
normalizers are shared by SPELL and LENGTH so the total lengths are charged
only once. The extreme imbalance between observed counts remains visible.
These fixed models do not recover count reliably across both kinds of span.
No wider decoder or calibrated language inference was tested.

## Verification and closure

Exact candidate probabilities, identities and ranks pass the independent
audit. Maximum difference 1.333e-15. Producer 2.115 s and auditor 2.319 s,
both below 99 MB. All four derived TRAIN passes consumed and closed. No
No certified intermediate breakthrough or decipherment.

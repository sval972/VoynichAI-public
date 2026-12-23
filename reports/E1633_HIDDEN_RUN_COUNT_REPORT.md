# E1633 — The same visible word pattern can have different run counts

## In plain language

We covered one complete run of `i` or `e` at a time and kept
the rest of the word visible. The models knew which sign had
been covered, but they had to guess how many times it appeared.
We compared a shape-based forecast, one using the immediately
neighboring signs and one using the complete visible pattern.

The nearby signs helped recover `e` counts in both readings,
including where the complete visible pattern was unfamiliar.
The `i` result was positive on unfamiliar patterns in both
readings, but its overall IT range includes zero. The complete
pattern lookup added no qualified gain for either sign.

Identical inputs sometimes have different recorded counts. Even
a rule allowed to memorize this entire sample would miss about
one quarter of the literal `i` counts if it had to give a single
answer for each input. That is a bound on the recorded sample,
not a forecast of errors on another manuscript. It leaves room
for information outside the visible word. Next test the joint
prediction of the count and the sign immediately after it.

## Frozen results

`HIDDEN_RUN_COUNT_DECISIONS`, `AUDIT_PASS`, freeze
`f53a9edfe7015c5c123131764552b66a12a15ffe`. All support gates
pass. Equal-group FLANK minus ROLE gains in bits per count follow.

| Sign and view | All | Unseen complete shell |
| --- | ---: | ---: |
| i, ZL | +.097958 [.064534,.134588] | +.084023 [.044156,.123198] |
| i, IT | +.068609 [−.009393,.122605] | +.080948 [.025679,.139271] |
| e, ZL | +.133115 [.095817,.170710] | +.048664 [.017876,.077812] |
| e, IT | +.125184 [.089248,.163220] | +.032922 [.009801,.057241] |

The productive flank flag passes for e only. No whole-shell gain
passes, and its unseen-shell scores equal FLANK exactly. There
are 912/2,318 i runs and 2,239/5,397 e runs, including 248/509
and 754/1,356 respective unseen-shell runs.

| Sign and view | Mixed count cells | With different groups | Minimum forced misses |
| --- | ---: | ---: | ---: |
| i, ZL | 62 | 57 | 225 / 912 |
| i, IT | 103 | 97 | 594 / 2,318 |
| e, ZL | 120 | 115 | 367 / 2,239 |
| e, IT | 256 | 247 | 1,005 / 5,397 |

These certificates condition on the complete literal remainder,
sign, run placement, visible size and word role. They do not
assume different recorded counts are physically different units.
The actual total word length was withheld. No physical alphabet,
language, meaning or certified intermediate breakthrough.

Maximum audit difference 8.327e-17. Producer 5.18 s and auditor
5.42 s, under 134 MB. Two exact TRAIN passes consumed and closed.
No raw, protected, images, outside input, earlier payload or retry.

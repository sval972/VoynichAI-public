# E1741 — Matched same-page donors improve complete-word forecasts

## In plain language

We withheld a whole line and tried to predict its words. One
model received exact donors from other lines on the same page.
The other received donors from companion pages in the same
physical group. They received the same number in each matching
role, run class and familiarity category. Neither saw the
target length or spelling. A third model used no donors.

Same-page donors improve complete-word forecasts over both
comparisons in the two transcriptions. The result supports
word reuse tied to the page under these matched contexts.
The gain does not carry clearly to unfamiliar spellings.
Both donor laws assign too much probability to matching an
unfamiliar donor, although they still underestimate matches
across all words. The same-page effect therefore does not
establish a general rule for new vocabulary or historical order.

Next check the fixed score comparison on the exact reused
validation roster. Separately freeze a later training question
that isolates donor-pool membership from the choice of exact
word inside that pool.

## Frozen evidence

`PAGE_ADVANTAGE`. Equal-group complete-word bits per target
and paired fixed-fit ranges for COMPARABLE follow. Selection
requires any matched donor cell at the site before its target
word is known. All support passes.

| View | Comparable / active targets | PAGE − BASE | PAGE − COMPANION |
| --- | ---: | ---: | ---: |
| ZL | 4,526 / 4,282 | +.061069 [.001225, .117955] | +.053352 [.005862, .103448] |
| IT | 11,901 / 11,557 | +.062393 [.021717, .102920] | +.035502 [.006062, .064028] |

The comparable panels cover 35/40 physical groups. PAGE − BASE
on unfamiliar words is −.060820 [−.088178, −.031973] in ZL
and −.031502 [−.071411, .014338] in IT. No unfamiliar-word win.

| View and panel | Observed donor-union rate | BASE estimate | Matched donor estimate |
| --- | ---: | ---: | ---: |
| ZL all | .17814 | .07980 | .14988 |
| IT all | .22826 | .12068 | .19602 |
| ZL unfamiliar | .01311 | .00146 | .06664 |
| IT unfamiliar | .01868 | .00147 | .07257 |

Both donor models have exactly the same donor-union mass in
each cell. Only its allocation across spellings differs. The
scope supplies complete other lines and equal donor counts.
The result is conditional prediction in reused TRAIN and gives
no chronology, meaning or certified intermediate breakthrough.

## Verification and closure

`AUDIT_PASS` maximum difference 2.132e−14. The initial
registration pointed to an older receipt's wrong filename.
The path was corrected before a registration or native read.
The original note is preserved. The phases took 18.14 and
21.04 seconds under 159 MB. Two exact derived TRAIN passes
closed. No raw, protected, image, outside access or retry.
[Protocol](../experiments/E1741_MATCHED_PAGE_CONTEXT_PROTOCOL.md)
and closure.

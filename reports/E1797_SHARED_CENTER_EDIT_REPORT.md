# E1797 — The shared-center edit product leaves a static vocabulary open

## In plain language

We counted three words on different lines, with one word designated
as the center. We asked how often both other words differ from it
by one edit. A single shared vocabulary with independent draws makes
a specific prediction. After subtracting the same reference chance
from both edit indicators, their average product cannot be negative.
An editing rule that allows at most one relative could give a
negative product even at the same single-relative rate.

All four estimated products were positive. The test leaves the
static explanation open. It does not show whether the observed
two-relative rate is attainable under the specific model that
mixes exact copies and disjoint edit links. That is the next test.

## Frozen evidence

**NO_ROBUST_NEGATIVE_EDIT_RELATIVE_PRODUCT**, **AUDIT_PASS**.
All fitting and evaluation support gates pass. There are
4,485,435 center contexts over 36 physical groups, exactly
three per eligible triple. EVA has 597,372 single-leaf hits
and 33,246 double hits. STA1 has 660,618 single-leaf hits
and 36,903 double hits. The reported rates weight groups equally.

| Reading and units | Leaf edit rate | Double edit rate | Mean fitted reference | Product [group range] |
| --- | ---: | ---: | ---: | --- |
| ZL EVA | .057884 | .005322 | .042726 | +.001845 [+.000298,+.003658] |
| ZL STA1 | .086506 | .014420 | .053878 | +.007793 [+.000238,+.021323] |
| IT EVA | .057884 | .005322 | .045545 | +.002133 [+.000340,+.004237] |
| IT STA1 | .086506 | .014420 | .057110 | +.008173 [+.000134,+.022309] |

The smallest deletion products are +.001285, +.001665,
+.001490 and +.002108 in table order. The positive ranges
are descriptive. The frozen rule tested only whether a
negative product contradicts identical static vocabulary
laws. The single-leaf reference underpredicts its average
rate in all four panels. Neither sign alone identifies
dependence, writing order, language or meaning.

Both derived E008 TRAIN passes closed. Producer 19.14 seconds,
auditor 37.16 seconds, under 102 MB. Maximum audit delta
3.47e−18. [Protocol](../experiments/E1797_SHARED_CENTER_EDIT_PROTOCOL.md)
and closure.

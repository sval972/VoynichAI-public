# E1734 — Earlier word identity gives no reliable width forecast gain

## In plain language

We asked whether a word two retained lines earlier helps predict
the width of an internal i run. The exact target scaffold was
already given. One model used the earlier word's visible shape.
A second also used its exact spelling. A third used only the
target scaffold and role. Close spelling relatives were excluded
from the context cue.

Neither contextual model gives a reliable improvement. Exact
earlier spelling also slightly worsens the average score relative
to shape alone in both transcriptions, with ranges that include
zero. This leaves other kinds of context open and gives no
evidence of a meaning-bearing association in the tested cue.

Next compare two explanations for width persistence directly.
One gives earlier words on a page a shared width tendency. The
other shares that tendency only within the same exact scaffold.
Keep each word's marginal predicted rate fixed across the rivals.

## Frozen evidence

`UNRESOLVED`. Both views pass the overall and exact donor effect
support requirements. Equal-group bits per supplied binary target
and paired fixed-fit ranges follow.

| View | Targets / groups | Active word cue / groups | GEOM − BASE | WORD − BASE | WORD − GEOM |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 664 / 32 | 124 / 18 | −.000449 [−.015088, .012736] | −.002730 [−.025693, .015604] | −.002281 [−.011846, .005221] |
| IT | 1,922 / 41 | 716 / 35 | −.014855 [−.048492, .010278] | −.022933 [−.070960, .010151] | −.008078 [−.024771, .002274] |

The active-word diagnostic does not change the decision. BASE
has the lowest equal-group Brier loss on both full panels, .20625
and .19737. WORD gives .20793 and .20506. The full observed
doubling rates are .71282 and .69697, against WORD estimates
.69101 and .66720. The model conditions on an earlier donor
and the one/two target class, with no complete generation,
historical unit, language or certified intermediate breakthrough.

## Verification and closure

`AUDIT_PASS` maximum difference 1.388e−17. Invented data with a
same-geometry lexical effect pass, and the real comparison keeps
all selected identities and off-fold supports. Both exact derived
TRAIN passes closed under 2.49 seconds and 99 MB. No raw, image,
protected, outside input or retry.
[Protocol](../experiments/E1734_LEXICAL_CONTEXT_WIDTH_PROTOCOL.md)
and closure.

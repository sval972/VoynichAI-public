# E1782 — Cross-role one-edit excess is sensitive to one group

## In plain language

We tested words on different lines that also have different
line roles. An equality link can draw the same word only
from spelling probability shared by both roles. We let the
leftover probability in each role produce additional one-edit
neighbors by independent draws. The model also received
separate generous link budgets for every role pairing.

Both full views have more one-edit neighbors than this model
can supply. One group contributes just one eligible pair,
which is a one-edit match. Omitting it makes the IT excess
too small for the frozen rule. The full joint result remains
unresolved. Next test the effect of allowing any coupling of
the leftover words while keeping maximal equality.

## Evidence and limits

Both views share 40,843 cross-role pairs in 42 physical
groups, with 697 exact and 2,257 distinct one-edit matches.
Equal-group observed rates are .02181869 exact and .06934103
one edit. The ranges below already match the exact rate
within the registered tolerance.

| View | Independent one-edit rate | Maximal equality link interval | Full observed minus upper | Smallest full or deletion gap |
| --- | ---: | ---: | ---: | ---: |
| ZL | .03970675 | [.03724713,.03907416] | .03026688 | .00751294 |
| IT | .05146746 | [.04862864,.05099944] | .01834160 | .00203388 |

All 43 ZL panels exceed the .005 margin. In IT, 42 of 43
panels exceed it. The f2 deletion is the sole open IT panel.
Its effect is retained, with no deletion or weighting rescue.
The bound lets slots be reused across separately assessed
role pairs. It tests the specified residual independence,
separate marginal laws and exact shared cohort. It supplies
no whole-page construction, historical link identity,
language or meaning.

Byte-identical AUDIT_PASS. Both E008 derived TRAIN passes
closed. Producer 28.33 s and auditor 30.65 s, each under
100 MB. No protected, raw, prior outcome or outside access.
[Protocol](../experiments/E1782_CROSS_ROLE_ONE_EDIT_CAPACITY_PROTOCOL.md)
and closure.

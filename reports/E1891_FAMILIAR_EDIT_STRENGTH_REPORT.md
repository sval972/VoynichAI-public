# E1891 - A learned edit link gets close on edits and worsens repeats

## In plain language

E1890 showed that the neighbor rule had enough capacity to reproduce
the rate of adjacent familiar words that differ by one sign edit.
Here we learned the strength using separate training groups. One
method aimed to predict complete spellings, and the other aimed to
match the one-edit count. Both received the same widths and the same
familiarity labels.

Both methods roughly recovered the one-edit rate in held groups.
Neither improved complete forecasts by the required amount.
Moreover, the spelling model already generated too few exact
repeats, and emphasizing edits made them slightly rarer.
A next comparison should let exact repeats and one-edit relatives
vary separately, then require both rates and a forecast improvement.

## Frozen comparison

All five calibrations and held support gates passed in each witness.
The 2,560 ZL and 7,481 IT familiar edges match E1890, including
group counts, geometry and independent predictions. Rates weight
each physical group equally.

| Witness and event | Observed | IID | SCORE | RATE |
|---|---:|---:|---:|---:|
| ZL one edit | .06769 | .03569 | .06919 | .06594 |
| IT one edit | .06268 | .03585 | .06472 | .06495 |
| ZL exact repeat | .02003 | .00760 | .00638 | .00649 |
| IT exact repeat | .01843 | .00778 | .00676 | .00680 |

SCORE passes the one-edit rate screen in IT only. Its smallest
ZL deletion gap is -.00592 against the .005 tolerance. RATE
misses in ZL and IT on individual deletions, +.00561 and -.00507
respectively. All four point gaps are within .0023, and all four
group intervals cover zero. The exact-repeat shortfall persists
and grows for both strengths in both witnesses.

| Forecast gain relative to IID | ZL | IT |
|---|---:|---:|
| SCORE | +.01274 [.00213, .02446] | +.00880 [.00171, .01672] |
| RATE | +.01135 [.00022, .02366] | +.00884 [.00094, .01764] |

Gains are bits per original noninitial word. Neither reaches .015.
Both RATE-minus-SCORE intervals cross zero. The frozen study
decision is **FAMILIAR_EDIT_STRENGTH_OPEN**, with neither the joint
pass nor the tradeoff criterion satisfied. The per-gap generic
helper flag uses its own historical numerical margin. The protocol's
joint result is recorded separately. This test conditions on actual
familiarity and widths and leaves the source of the slot probabilities
and any dependence between lines unresolved.

## Verification and closure

Independent AUDIT_PASS, maximum difference 1.11e-16.
Producer 39.1 seconds and auditor 51.4, both below 114 MiB.
Both source journals and all receipt hashes verified. Both exact
TRAIN passes closed. The witnesses are two readings of the same
material. No protected data entered.
[Protocol](../experiments/E1891_FAMILIAR_EDIT_STRENGTH_PROTOCOL.md)
and closure.

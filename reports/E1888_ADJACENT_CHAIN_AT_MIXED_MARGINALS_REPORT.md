# E1888 - The centered chain still misses one-edit neighbors

## In plain language

The earlier model used a one-edit spelling link on alternate
word pairs. Here the same link can act between every neighboring
pair. We kept the probability of each individual spelling fixed.
The chain chose a weaker link in most folds. It gave almost the
same held-out forecasts as the paired version, and both generated
too few one-edit neighbors.

Using more links does little under this particular rule. The
next comparison should locate the missing near matches. In
particular, it can ask whether the shortfall also occurs when a
neighbor is an unfamiliar word. The current links act only
between familiar words and cannot directly repair that shortfall.

## Frozen evidence

**MIXED_MARGINAL_ADJACENT_CHAIN_OPEN.** Both support gates pass.
E1887's paired weights reproduce in every outer fold. The chain
chooses .25 or .50. It uses a smaller weight in nine of ten folds.

| Witness | CHAIN minus IID | CHAIN minus PAIRED | Adjacent observed / paired median / chain median / chain maximum |
|---|---:|---:|---:|
| ZL | +.01147 [.00228, .02193] | +.00163 [-.00146, .00577] | .04470 / .02450 / .02877 / .03798 |
| IT | +.00830 [.00215, .01521] | +.00098 [.00034, .00164] | .04531 / .03467 / .03276 / .04114 |

Scores are bits per held noninitial slot with equal physical
group weight. No primary score contrast reaches .015 at the
point. Neither chain adjacency rate passes. Cross-line cross-role
chain medians .00200 and .00244 remain below .00536 and .00695,
and both miss the adequacy rule. Body novelty remains too high.
For all 19 cohorts, both local models preserve IID body/final
novelty and the whole-cut frequency among unfamiliar endings.

This comparison holds widths, line layout and spelling marginals
fixed. It has no between-line dependence and establishes no
historical production mechanism.

[Protocol](../experiments/E1888_ADJACENT_CHAIN_AT_MIXED_MARGINALS_PROTOCOL.md)
and closure.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 8.33e-17.
Producer 69.2 seconds and auditor 85.9, both below 209 MiB.
Verified both E008 source journals, output hashes and all paired
strengths against E1887. Both exact TRAIN passes closed.
No protected, raw, historical, image or outside access.

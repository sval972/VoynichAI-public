_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2415 | What cannot be learned from accurate predictions alone?

These checks use the [frozen controls](../../experiments/BLUE_SYNTHETIC.md), [stress designs](../../experiments/E2415_STRESS.md), [earlier evidence](../blue/evidence.md), anonymous counts and saved invented predictions. No fit, grade, new registration or manuscript outcome. [Recompute](../../tools/blue_sparse_limits.py) with `python -I -B -S tools/blue_sparse_limits.py`.

## Sparse spelling markers

There are 40 paired cases at each prevalence. P means less than 10% relative error reduction, D at least one nonpositive fully refitted sheet-deletion gain, Q nonpositive gathering-holdout gain. Undefined improvements also fail. Joint failure of a particular gate means either reading failed it. A combination on the joint row can therefore involve different readings. The three marginal columns overlap. The four rightmost columns are disjoint and, with passes, sum to 40. D alone, Q alone and D+Q alone never occurred.

| Prevalence | View | Pass | Fail P | Fail D | Fail Q | P only | PD only | PQ only | PDQ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1% | IT |3|37|28|13|9|15|0|13|
| 1% | ZL |0|40|32|19|6|15|2|17|
| 1% | Joint |0|40|35|23|4|13|1|22|
| 3% | IT |32|8|2|0|6|2|0|0|
| 3% | ZL |17|23|10|7|13|3|0|7|
| 3% | Joint |13|27|12|7|15|5|0|7|
| 34% | IT |40|0|0|0|0|0|0|0|
| 34% | ZL |40|0|0|0|0|0|0|0|
| 34% | Joint |40|0|0|0|0|0|0|0|

The main error requirement accounted for every failure here. There was no additional loss among cases meeting it. This coincidence holds on these draws only. The original 34% calibration and two rarer settings have independent seeds, not matched realizations. They share the same sign and noise laws. [Joint simulation intervals](pretarget.md) leave substantial uncertainty at 3%. These checks do not estimate a native marker rate.

For a side with n usable slots and independent insertion probability p, absence probability is (1−p)ⁿ. The flip changes the marker's variant, leaving insertion counts intact. Sum these probabilities over the 56 individual side lengths. For absence in both readings use (1−p) raised to the sum of the two lengths, because the two insertion streams are independent given layout. Inclusion–exclusion gives absence in either. These are expectations under the generator, not observed marker counts. The integer ranges are central 95% prediction intervals from convolution of independent but unequal absence indicators, checked against tiny exhaustive slot assignments.

| Rate | IT expected empty sides (range) | ZL expected empty sides (range) | Both absent | Either absent |
|---|---:|---:|---:|---:|
|1%|31.05 (24–38)|34.11 (27–41)|20.39|44.77|
|3%|12.06 (7–18)|15.01 (9–21)|5.06|22.01|
|34%|0.010 (0–0)|0.020 (0–0)|0.000055|0.030|

At 34% the chances of at least one empty side are still about 1.01% IT and 1.96% ZL. At 1% most faces cannot directly express the planted sign in at least one reading. A present marker can also be flipped or cancel in a difference. Absence alone does not determine the score.

## An observational equivalence

Consider two possible causes on every face. C is the subject and W is the workshop routine. Give both independent fair binary states independently across faces. Fix all visible metadata, row positions and widths, with identical background words. One position contains either an invented word A or B, equal in shape and length. In the content model C=1 gives A and 4% qualifying area, C=0 gives B and 1%. W has no effect. In the workshop model replace C by W in both rules. A is now a spelling habit, not a name. Neither model gives the token a causal effect on paint. Use the same two readings, or apply the same independent reading-error channel in each model.

| Visible pair | Signed square-root difference | Probability in either model |
|---|---:|---:|
| A, A |0|1/4|
| A, B |+.10|1/4|
| B, A |−.10|1/4|
| B, B |0|1/4|

Condition on fixed sheet membership. The entire joint law, and hence the distribution of every frozen fit, omission, error and prediction, agrees. Couple the active states realization by realization and even the actual outputs coincide. Removing nearby leaves or holding out gatherings cannot break a relation that reappears in every gathering. Common state noise and copying could complicate the example further, but are unnecessary.

One separating observation would be an independently authenticated subject for each illustrated face with **crossed** workshop attribution, such as the same catalogued subject in two documented production batches and two subjects in each batch. The subject must be determined independently of the words and color being tested. On a same-routine pair with different subjects the content model predicts opposite markers and different areas, while the workshop model predicts equality. Conversely, changing routine while holding subject fixed changes only the workshop prediction. Without such crossing even correct labels can be perfectly confounded.


## Output audit boundary

`python -I -B -S tools/e2415_output_check.py test` exercises a [separate read-only verifier](../../tools/e2415_output_check.py) on invented receipts. Only after a clean authorized completion can its completed mode consume the actual receipt. It independently reconstructs ordered recto-minus-verso values, sheet-balanced losses for both holdout regimes and each omission, ties, each view's gates and the joint decision. An undefined reduction is explicitly flagged and cannot pass. Duplicate JSON keys, unknown or missing view or omission identities, invalid ordered rosters, dimensions, count bounds, nonfinite or corrupted fields and inconsistent flags fail closed.

The receipt carries ordered arrays rather than individual page keys. The audit checks their lengths and denominators against the fixed roster. It cannot authenticate an internal misbinding of equal-denominator entries with consistently recomputed downstream fields, recover which labels a fit used, or remeasure pixels. Equal entries can be observationally identical. Trust for those operations still rests on the pinned ordering, access checks, same-decode independent counts and independent fitting checks in the reviewed producer. A verified arithmetic replay cannot replace those controls.

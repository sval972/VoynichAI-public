# Cycle 72 review — Gallows context, composition, and placement

4 November 2026. Six-block review after E1435.

## Plain-language account

The first three studies tried to predict which gallows letter occurs
using its neighbors. Rules learned from one form did not reliably
transfer to the other. Combining both neighbors gave worse point
scores than using one alone, but the losses could not be attributed
to one side or to the combination under the registered rule.

The next studies asked the inverse question. Given the gallows
letter, what characters appear around it? The wrapped-form model
outperformed a model combining the contexts of a standalone bench
and gallows. Matching word length and the exact position inside the
word substantially shrank the gap, and the advantage remained on
the cases where both forecasts had enough training data. The
remaining gap may reflect repeated word frames or a context rule
that generalizes across frames. The proposed next test separates
these explanations.

| Block | Evidence | Decision |
|---|---|---|
| E1431 | Joint-context identity transfer unresolved. | Check the two sides separately. |
| E1432 | Multiplying side ratios does not restore transfer. | Attribute the loss by flank once. |
| E1433 | Neither flank consistently accounts for the loss. | Close exact transfer and weighting variants. |
| E1434 | Wrapped neighbor model beats the independent component model by over two bits per neighbor. | Control exact placement and length. |
| E1435 | Matched advantage .419 ZL and .593 IT on common support. | Check whether reuse of word frames accounts for the remaining advantage. |
| Review | A specified component rule is disfavored on reused TRAIN. | Prioritize recurrence versus reusable context. |

## Next candidate decision

**Select a recurrence test.** E1435 accounts for exact shape but
allows donors with the same outer word frame. For each side target,
mask the focal unit and the neighbor being predicted before defining
frame identity. Keep E1435's exact shape strata. Compare estimates
whose donor pools can reuse that masked frame with ones that exclude
it. Fit both estimates off-fold at the same effective sample size
and with a shared shape-specific background. Freezing the mask
before scoring avoids selecting donors using the answer. A
persistent advantage with adequate common support favors a reusable
wrapped context rule. A demonstrable reduction to a small gap
favors a recurrence contribution on the matched subset. Insufficient
support closes this test without a threshold rescue.

E1430's disjoint panels addressed q-count sharing across spellings
and lines. E1405 predicted grouping at fixed letter inventories.
Neither tests whether wrapped context prediction survives frame
exclusion. Park further flank reweighting because it does not
address the recurrent-frame alternative. Defer physical inspection
until a specified observable and its contrasting predictions justify
an eligible sample. The context results do not establish physical
composition. This review opens no sources.

The evidence falls short of the intermediate breakthrough standard.
The two transcriptions share the same manuscript and the prospective
tests reused TRAIN. All exact scopes, source roles and original
partials are preserved. The weekly account allowance was measured
at 6% used and 94% remaining. No five-hour figure was reported.

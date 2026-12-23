# E1736 — Layered width comparison retained after an audit failure

## In plain language

We compared three ways of sharing a tendency toward single or
double forms. The models give exactly the same probabilities
within one scaffold. They differ in how strongly they link
different scaffolds on a page. The layered version sits between
page-wide sharing and no cross-scaffold sharing.

The two implementations agree closely on the forecasts and
simulations. They disagree on whether a few differences that
are mathematically zero count as negative after rounding. The
frozen audit requires those integer counts to agree. It failed.
Both original outputs remain available and the study is closed
without a retry. It contributes no certified result.

The next study changes evidence route. It will ask whether
treating single and double internal marks as equivalent can
remove the exact starting-vocabulary obstruction in a fixed
copying model. That is separate from the layered score.

## Frozen failure and archived diagnostics

Producer status `UNRESOLVED`. Auditor status `FAILED` at
`IT_EVA.forecasts.contrasts.LAYERED-BASE.negative_groups`.
Review of the two existing payloads finds six discrete
mismatches, all in negative-group counts for one of the three
state models versus BASE. Two IT physical groups and one ZL
group have zero on one path and small negative numbers on the
other, at most 2.221e−16 bits in magnitude. The maximum floating
difference anywhere in the two payloads is 2.842e−14.

All point decisions match between the existing files. The
producer's equal-group PAGE minus LAYERED gains are +.013934
[.000748, .028347] and +.008922 [−.003791, .021564]. Neither
implementation gives a score or generation winner under the
frozen thresholds. These figures are retained as unaudited
diagnostics. No subsequent tolerance or zero rule is applied.
No language, meaning or certified intermediate breakthrough.

## Scope and closure

Both exact derived TRAIN passes were consumed and are closed.
The producer completed in 3.14 seconds. The auditor's original
failure, candidate, journals and progress are preserved. No
raw, protected, image or outside access. No retry or backfill.
[Protocol](../experiments/E1736_LAYERED_WIDTH_STATE_PROTOCOL.md)
and closure.

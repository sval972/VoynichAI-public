# E1778 — Shared link strengths cannot fit the two fixed marginal laws

## In plain language

The held forecast missed the exact and one-edit rates when
it used the same link strengths for both transcriptions.
We asked whether a better fitting method could fix that.
We let each fold choose any allowed strengths using the
observed rates, then checked all requirements exactly.

Each transcription can fit the rates on its own. No shared
strengths fit both, even when we remove each physical group
in turn. This shows a restriction of the fixed model rather
than a failure of the particular fitting procedure alone.
Next test whether estimating word probabilities for the
aligned cohort improves the word forecasts and resolves
the incompatibility.

## Evidence and limits

All 41 groups and 68,600 pairs are retained in both views.
Exact and one-edit equal-group rates are .02959228 and
.08119391. We recover both exact response columns from the
positive pure strengths and reproduce every archived MIX
pair prediction and its full and deletion gaps.

The separate full witnesses give rates .02759228 exact
and .07619391 one edit, at the lower tolerance limits.
All 42 common panels are infeasible. Both separate views
are feasible in every panel. The full infeasibility
certificate is dominated by the ZL lower and IT upper
one-edit constraints. It gives a normalized weighted
right side of −.00065371 with all weighted left
coefficients nonnegative. Across all panels the same
certificate statistic ranges from −.00073485 to
−.00044246. Results are stable to the ±1e−9 margin guard.

The exact certificates apply to the supplied word
marginals, maximum-edit link kernel and uniform geometry,
with a pair of strengths shared between views in each fold.
They do not rule out other probability laws, view-specific
mixtures or alignment selection effects. The aligned
observations are shared across the two related views.
No language or certified intermediate breakthrough.

Byte-identical AUDIT_PASS. Each exact primal or
infeasibility certificate is verified directly against
the original inequalities. Two E1777 authored archive
passes closed. Producer and auditor each under 9 s and
52 MB. No original manuscript or protected access.
[Protocol](../experiments/E1778_SHARED_EDIT_LINK_RATE_FEASIBILITY_PROTOCOL.md)
and closure.

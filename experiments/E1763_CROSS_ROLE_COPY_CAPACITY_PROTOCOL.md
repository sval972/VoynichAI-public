# E1763 — Can one copy rate explain same-role and cross-role recurrence?

## Bounded decision

E1754 finds excess familiar matching across line roles.
E1760's constructive disjoint links apply within roles, and
E1761–62 leave their fixed placement forecasts unresolved.
Now allow links between different roles while preserving each
role's own spelling probabilities. A role-neutral link rate
predicts smaller excess where the role vocabularies overlap
less. A role-sensitive link law can allocate different rates
to same-role and cross-role pairs. Test their feasible ranges
without selecting a fitted forecast.

## Exact sources and models

One exact E008 TRAIN pass per phase. Bounded SHA history UNKNOWN,
manually reconciled with E008, E1697, E1754–56 and E1760–62.
Use E1756's forced exact aligned slots, common off-fold familiar
stock and separate E1740 word probabilities for each view and
role/class. Preserve E005 physical-group folds. Include only
same-class slots on different lines of the same page. Count
same-role and cross-role pairs separately. Both witnesses must
yield exactly the same observed geometry and counts.

For distinct role marginals P,Q, a linked pair couples equal
spellings with probability equal to their overlap. Put
min(P,Q) on the diagonal, and distribute the remaining mass
by the product of the two normalized residuals. The residual
supports are disjoint, and this preserves P,Q exactly. A
nonlinked pair uses the independent law.

For each class on a page, let n count all eligible pairs
and m be the exact disjoint matching capacity across all roles.
A same-role edge has link probability theta_same*m/n and a
cross-role edge has theta_cross*m/n. Both theta values are in
[0,.5]. Use the complete-graph round-robin partition to assign
each round probability .5*m/n. Remove same-line edges and
independently retain an eligible link with probability
2*theta for its role panel. The edge weights and slot marginals
are realizable without knowing any target word. The independent
reference has both rates zero. The neutral law sets them equal.

## Decisions and limits

Require 5,000 opportunities, 20 physical groups and 50 observed
matches in each panel and view. Use equal-group rates and .002
tolerance. Form separate same- and cross-role intervals using
linear pair expectations. Their intersection is the neutral
region and their product is the role-sensitive region. Report
each view, both full views and both including every one-group
deletion. Guard margins ±1e−9. Preserve common robust, common
point only, separate views only and model-inadequate outcomes.
Feasibility supplies conditional rate capacity, without fitted
prediction, triple adequacy or actual link identity.

Qualify exact role marginals and maximal equality, the
round-robin representation, interval geometry and full
invented audit. Expected under two minutes per phase.
Hard 180 s/512 MiB, 16 MiB result and 4 MiB progress.
Preserve failures and close remaining passes. No raw,
protected, images, outside access or native retry.

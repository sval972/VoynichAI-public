# E1222 — Do fitted edge weights help after accounting for both neighbors?

Cycle 31 block 2. Freeze before new inputs. E1221's direct substitution
of marginal position frequencies did not help. That substitution
can double-count information in the neighbors. This study asks
whether an extra position term earns predictive value when fitted
conditional on the unchanged two-sided probabilities. It does not
change E1221's frequency smoothing or reopen its marginal grid.

Use exactly the E1221 two-sided POOLED predictor, recovered and checked
against sealed E1221 count arrays. The new shared comparison CALIBRATED
adds one glyph intercept to its log probability before renormalizing
across glyphs. Fit that intercept by penalized conditional likelihood on
the original physical fitting groups and common interior positions,
including centers. START and END retain this shared calibration and
fit one extra intercept vector for each of their five position strata,
with the same events and position-window rules as E1221. An intercept
is a log-weight, with a penalty of 2 times the sum of squared entries
(ridge strength 4 in natural-log units). The penalty is fixed for every
vector. No fitting or selection uses held-out words. The position
increments are fitted conditional on the already calibrated common
probabilities, not taken from marginal glyph frequencies.

Under the local sufficiency version, a residual edge weight should add
no practically important held-out gain. Under the competing position
version, fitting position after controlling for neighbors can improve
held-out prediction. The two clocks have identical capacity. Score the
exact E1221 differing targets. Use the same .005 positive and
equivalence margins for START and END over CALIBRATED, with equal
physical groups and 2,000 paired draws, seeds 1222000/1. Retain the
signed END over START and CALIBRATED over original POOLED contrasts
and all-tail contributions. Neither a miss nor a pass generalizes to
every possible four-neighbor interaction law.

Use one pass per view and phase on exact E1165 TRAIN frames, sealed
E1213 numeric readiness and E1221 numeric scores and fits. Validate
identities, exact counts, original folds and exclusions, and no
leakage across groups. Frame hash history lookups missed the index;
reconcile with E1165/E1182/E1213/E1221 records. No new raw, protected,
historical or image sources. Preserve all old closures.

Optimize each strongly convex ridge problem with analytic Newton
updates and backtracking. Require gradient infinity norm below
1e-8, finite normalized scores, and a fit objective no greater
than the zero increment. The independent calculation aggregates
identical contexts before forming derivatives. Qualify the gradient
and Hessian, exact weight recovery on a finite fixture, normalized
prediction, sign and fold behavior. Forecast under one minute and
16 MiB per phase, caps 600 seconds and 128 MiB. Preserve original
partials and retire unused passes without retry.

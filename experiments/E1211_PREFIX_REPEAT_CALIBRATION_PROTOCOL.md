# E1211 — Does the fixed shared word predict enough repeats?

Cycle 29 block 1. Freeze before any new input pass.

## Decision

E1208 forecasts too few repeats at both short distances without observing
any tail words. E1209 explains much of the gap when given the full line
inventory. E1210 uses a single latent word without supplying the inventory.
Its small full-line gains missed the joint criterion. Test whether that
same law predicts enough recurrence when the preceding words are known.
BASE and REDRAW retain the same context and do not learn the anchor from
the prefix. SHARED raises the chance of previously emitted words according
to its exact posterior. This contrasts conditional calibration, while E1208
tested the unconditional expected count and E1210 scored complete spelling.
The E1207 donor grid and E1210 likelihood comparison remain closed.

## Fixed calculation

Use all E1208 targets from the third through the last tail word. Given the
already paid prefix including its recorded boundaries, forecast equality
with the one-back and two-back tail donor separately. When both donors
are identical, record both events as before. Predict before updating with
the actual target. Retain K=2 lines with no opportunities.

For donor spelling d, let p(d) be the full AGE_SEP probability of producing d
from the last glyph of the current prefix and let pi(d) be its original
probability from the supplied first word's last glyph. With r fixed at 1/12,
BASE gives p(d), REDRAW gives (1−r)p(d)+r pi(d), and SHARED replaces pi(d)
with its exact posterior weight. For a previously seen spelling, the weight
is proportional to pi(d) times the product of copy-route boosts at its
prior occurrences. Normalize over all seen spellings and all unseen
spellings' remaining prior mass. Unseen words share a unit boost. The audit
uses the ratio of the E1210 marginal for the prefix with the hypothetical
donor appended to that of the prefix alone. Compare all target-level
probabilities, line sums, and resampling results. No target is used to form
its own prediction and no unobserved inventory is supplied.

## Scope and frozen outcome

One pass per phase per exact E1165 ZL/IT TRAIN frame and corresponding E1193,
E1198 and E1210 phase output. The E1211 frame history lookups missed the index.
Manual reconciliation with E1182, E1208 and E1210 supplies exact identities,
folds, roles, prior exposures and exclusions. Verify identical E1210 cohort,
identities and event hashes. Check E1208 aggregate target and match totals
from its closure receipt without opening old result bodies. No raw text,
protected data, other corpus, new fit or rate search.

For each of the two lags, three models and two witnesses, compute observed
minus expected repeats per line, equal physical group weight. Use the
same 2,000 paired group draws for all summaries within each view, seeds
1211000 and 1211001. Underprediction means mean greater than .01 with
lower bound positive. Equivalence means interval inside ±.01. The joint
outcome is REPAIR if both controls underpredict and SHARED is equivalent
at both lags in both views. It is PERSISTENT_DEFICIT if SHARED underpredicts
in all four settings, otherwise UNRESOLVED. Preserve all signed and pooled
effects. Equivalence is calibrated aggregate mean on observed histories,
with no guarantee of conditional or free-generation adequacy. If REPAIR
misses, close this fixed recurrence route after interpreting any partial
improvements. No confirmation request or rescue weight sweep.

Check finite-alphabet probability, unseen complement, repeated prefix,
zero weight, equal donors and prefix isolation before execution. Forecast
under one minute per phase and 16 MiB output. Cap 600 seconds and 128 MiB.
Retain original partials and retire unused passes on failure.

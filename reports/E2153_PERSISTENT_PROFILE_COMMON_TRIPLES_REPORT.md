# E2153 — Persistent profiles add no material gain beyond their exact local triples

## In plain language

We compared two models that use the same two spelling
profiles. One keeps its profile across the whole word.
The other uses the last two fragments to choose the
next. Both match every probability through the first
three fragments, so a prediction can differ only
after that point. The models learn profiles from
other groups with existing Currier annotations. They
receive no annotation for the word being predicted.

Forecasts from the two models were practically
equivalent in both transcriptions and for unfamiliar
words. A separately fitted triple model did better
with the same pair frequencies. Every model predicted
too few exact repeats. Next test a limit on how many
of those repeats could be explained by two neighboring
words sharing these particular spelling profiles.

## Frozen evidence

**OPEN_OR_MIXED**. The main persistent-local
comparison reaches practical equivalence in all four
cells and has no positive cell. The local law's
unfamiliar comparison with CAL_CLOCK remains open, so
the protocol's full conjunction for preferring LOCAL
does not pass. Both tested profile laws lose to CORE
and TYPED2 throughout. CORE beats the exact pair
product in all four cells, while the local mixture
projection beats it only in ZL unfamiliar.

| Held panel | Persistent minus local | Local minus clock | Core minus pair product | Persistent minus core |
| --- | --- | --- | --- | --- |
| ZL full | −0.00690 [−0.01494, +0.00178], EQUIVALENT | +0.24538 [+0.11334, +0.37829], POSITIVE | +0.13728 [+0.09861, +0.17697], POSITIVE | −0.13010 [−0.16668, −0.09303], NEGATIVE |
| ZL unfamiliar | −0.00009 [−0.01042, +0.01123], EQUIVALENT | +0.23738 [−0.03822, +0.52433], OPEN | +0.23601 [+0.16393, +0.30868], POSITIVE | −0.20941 [−0.28825, −0.13293], NEGATIVE |
| IT full | −0.00555 [−0.01238, +0.00148], EQUIVALENT | +0.09555 [+0.01979, +0.17102], POSITIVE | +0.11097 [+0.07368, +0.14752], POSITIVE | −0.10220 [−0.13570, −0.06946], NEGATIVE |
| IT unfamiliar | −0.00587 [−0.01285, +0.00240], EQUIVALENT | +0.17440 [−0.06400, +0.40711], OPEN | +0.13767 [+0.03191, +0.24468], POSITIVE | −0.12236 [−0.23218, −0.01669], NEGATIVE |

Equal-physical-group bits per word. Full cohorts
retain 5,000/12,676 words in 43/45 groups. Unfamiliar
cohorts contain 1,300/2,557 in the same group counts.
Both annotation joins reconcile original identities,
giving A/B/unclassified 24/15/4 ZL and 26/16/3 IT.
Every role fit has at least the requested A/B support.
The smallest word count is 124 for a ZL A role fit.
Minimum physical group counts across roles and
folds are 17/11 ZL and 18/11 IT for A/B.

All short-path, numeric pair-target and width
certificates pass. Complete spelling scores integrate
group paths, profile and width and stock calibration.
The exact repeat residual for PERSISTENT is +14.70
per 1,000 same-role opportunities in ZL and +10.62
in IT. Every arm misses in that direction. Common
unfamiliar mass reaches practical equivalence. These
findings concern the two specified fitted profiles.
They leave other sources of long dependence and
recurrence open. Both transcriptions share evidence,
and fixed-score resampling omits refit and adaptive
selection uncertainty. No certified intermediate
breakthrough, mechanism identification or meaning.

## Reproduction and closure

Freeze `f2a4470e86e4ae16ba99c8799d9ee99355efab96`. Two strict E008 passes
and two derived E1142 TRAIN annotation passes consumed
and closed. Producer 33.009 s, auditor 43.341 s, peak
206,262,272 bytes, 1,876,499 decoded bytes, maximum
audit delta 1.8190e−12. Both full invented runs,
the planted fourth-fragment divergence, all 84
regressions and the two-source preflight passed.
Separate output verification reproduced support,
model certificates, group calculations, output
hashes and receipts. No failures or reruns.
No protected, raw, historical, image or outside access.

[Protocol](../experiments/E2153_PERSISTENT_PROFILE_COMMON_TRIPLES_PROTOCOL.md) |
Closure

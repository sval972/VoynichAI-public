# E2154 — Exact repeats exceed the ceiling for two fixed spelling profiles

## In plain language

Both Voynich transcriptions have more repeats than
the fitted models predict when words are drawn
independently. We kept the same probabilities for
individual words and asked how far neighboring words
could close the gap by sharing a hidden spelling
profile. For these two fixed profiles, letting both
words share the profile gives the highest possible
repeat probability. We also allowed every allocation
of the small amount of probability outside the
scored width range.

The repeat rate still exceeds the ceiling in both
transcriptions. The same gap persists when the
comparison goes back three words of the same role.
Letting the two words share a profile nonetheless
improves spelling forecasts. It captures some
dependence while leaving most repeats unexplained.
A companion also finds more one-sign variants than
the two profiles predict under its stated bounds.

The next test should give exact local recall all
qualifying earlier words on the page and ask
whether the remaining related spellings can be
explained by fresh draws from these profiles.

## Frozen rate and forecast evidence

**PROFILE_CEILING_EXCEEDED**, all gates pass.
L1 is the earlier word of the same original role
on the same literal page. L3 goes back three such
words. L1_ON_L3 uses the exact L3 target roster.
The substitution diagnostic requires a fitting-known
anchor with a finite fitting-known same-width and
marker-matched substitution set. Rates and intervals
below are per 1,000 trials, weighting physical groups
equally. SUBSTITUTION uses the nominal allocation
of overflow. All displayed residuals are positive by
the frozen point, interval and deletion rule.

| View and panel | Trials / groups | Observed | Ceiling | Excess [range] |
| --- | --- | --- | --- | --- |
| ZL L1 | 4741 / 43 | 17.918 | 3.751 | +14.167 [8.589, 20.426] |
| ZL L1_ON_L3 | 4310 / 41 | 16.427 | 3.882 | +12.545 [6.227, 20.020] |
| ZL L3 | 4310 / 41 | 11.991 | 3.550 | +8.442 [3.662, 13.902] |
| ZL SUBSTITUTION | 3465 / 43 | 22.669 | 10.187 | +12.482 [0.137, 28.613] |
| IT L1 | 12388 / 45 | 14.042 | 4.054 | +9.989 [6.449, 13.457] |
| IT L1_ON_L3 | 11868 / 43 | 14.005 | 4.009 | +9.995 [6.264, 13.839] |
| IT L3 | 11868 / 43 | 10.308 | 4.075 | +6.232 [3.489, 8.953] |
| IT SUBSTITUTION | 9788 / 45 | 24.544 | 10.356 | +14.188 [5.080, 26.530] |

The primary deletion ranges are [12.719, 14.637]
in ZL and [9.248, 10.358] in IT. Independence predicts
3.218/3.424 repeats per 1,000, replaying E2153
exactly in both views. Even the sharing ceiling
explains only a small part of that deficit. The
largest retained overflow mass across all roles and
fits is 1.684e−6. The primary allows arbitrary
allocation of it, with every in-range complete
word mass preserved.

| Held latest-anchor score | Words | Shared minus independent, bits [range] |
| --- | --- | --- |
| ZL FULL | 4741 | +0.08139 [+0.06066, +0.10211] |
| ZL UNFAMILIAR | 1199 | +0.07498 [+0.03698, +0.11245] |
| IT FULL | 12388 | +0.08161 [+0.06227, +0.10101] |
| IT UNFAMILIAR | 2447 | +0.08120 [+0.05384, +0.11085] |

Both score arms use exact original complete word
marginals and the available earlier spelling. No width,
vocabulary membership or recorded class is supplied
for a predicted word. The improvement is measured
against independence of these same profiles. E2153
establishes stronger spelling-only references and
practical equivalence within each word.

For any coupling with equal marginals, probability
mass moved off the same-state diagonal subtracts a
nonnegative squared term from the conditional repeat
probability. Over allowed overflow splits the
same-state repeat probability is convex, so its
maximum is at one of the two extremes. The upper
bound concerns conditionally independent draws given
the states and fixed component laws. It leaves direct
reuse and other spelling laws open. Related adaptive
TRAIN views and fixed-fit ranges limit independence.
There is no certified intermediate breakthrough
or established reading.

## Verification and closure

Freeze `f151c6dacbd0890bf8a3c6e5036a6c3faa984618`. Both strict E008 passes
and both E1142 TRAIN annotation passes consumed and
closed. Exact finite coupling, normalization and
overflow controls, both full invented paths, the
preflight and 84 regressions pass. The original
preparation failure incorrectly assumed unit mass
through width 48. It is preserved alongside its
initial code and protocol. The revised protocol
preserves the tail explicitly at a single overflow
event and qualified before any native access.

Producer 25.503 s, auditor 27.187 s, peak 164,593,664
bytes, decoded result 1,712,050 bytes. Maximum
audit delta 2.2737e−13. Separate output checks
verified the component masses, overflow allocations,
fit and group ledgers, all estimates and deletions,
E2153 independent-rate replay, hashes and receipts.
No native failure, rerun, protected, raw, historical,
image or outside access.

[Protocol](../experiments/E2154_PROFILE_COUPLING_REPEAT_CEILING_PROTOCOL.md) |
Closure

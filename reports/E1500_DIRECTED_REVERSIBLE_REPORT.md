# E1500 — Explicit orientation does not supply a joint word model

5 November2026, cycle86blocks1–2. UNRESOLVED, AUDIT_PASS.
Freeze f1c29652b65bb84a469ef9d2b3ca31750216b664 preceded native reads.

## Plain-language explanation

**Question.** Does directing the y/q relation improve prediction and generation
beyond a reversible model with the same word frequencies and undirected pair
associations?

**Approach.** Reuse the productive shared spelling profile and the previously
specified compact y/q construction. Compare its directed transition with an
exact symmetrization, plus independent words within the profile. Predict whole
words, including unfamiliar spellings and lengths, on excluded TRAIN groups.
Generate complete tails and check five properties together.

**Finding.** The directed version has a small average advantage over the
reversible version, but does not meet the joint forecast criterion. It produces
a positive current and overshoots observation. Every model still fails the
joint generation checks, especially variants and tails with multiple nearby
matches. Explicit orientation alone does not supply the missing explanation.

**Limitations.** These are three mathematical versions on adaptive TRAIN and
related witnesses, not all directed, reversible or copying mechanisms. Complete
length sequences differ, so score differences may include directional length
structure. E1499's observed current remains; this failed model comparison does
not erase it or prove a causal writing rule. No language or meaning inferred.

**Next step.** Test a special initial distribution for the first scored tail
word as a rival to continuing directional dependence. A source-free finite
example verifies that a reversible transition with a nonstationary start can
produce a current. Qualify/register that comparison before fresh TRAIN access;
do not adjust this coupling's strength to match the observed number.

## Matched laws and forecasts

Protocol `experiments/E1500_DIRECTED_REVERSIBLE_PROTOCOL.md`, code
`tools/E1500.py`/`tools/E1500_math.py`. All retain the same stationary B_z word
marginals and latent A/B prior. D uses B_z(b)F(y(a),q(b)); R averages that
factor and its transpose. Thus R has exactly D's symmetrized word-pair flow
and satisfies detailed balance. BASE is independent within z. All predict
lengths; no full length-vector equality is claimed.

Only fitting-fold class junctions contribute to the binary table, with the
unchanged sixteen-event independence prior. Binary terminal masses use the
proper stopped spelling law. The queried annotation, current spelling and
length are absent from the forecast. The actual first manuscript word remains
hidden; the scored tail starts at the next word. NOVEL is fitting-vocabulary
absence. Values are equal-group bits per original literal tail word, with
2000 fixed-fit group resamples and descriptive95% ranges.

| Contrast | ZL_EVA | IT_EVA |
| --- | ---: | ---: |
| D−R, ALL |.006137 [−.001695,.013400]|.007704 [.002507,.013225]|
| D−R, NOVEL |.003381 [−.010496,.017850]|.006146 [−.002435,.014915]|
| D−BASE, ALL |.019064 [.002819,.035262]|.023119 [.012539,.035221]|
| D−BASE, NOVEL |.003568 [−.016306,.023134]|.015338 [.002876,.029503]|
| R−BASE, ALL |.012927 [.000778,.025276]|.015415 [.008408,.023229]|
| R−BASE, NOVEL |.000186 [−.012736,.012910]|.009192 [−.000772,.019756]|

D−R does not exceed.01 in either stratum/view, and both NOVEL ranges cross0.
Neither rival meets its opposite joint criterion. Keep all contrary groups;
IT's positive ALL range cannot replace the primary rule.

The D−BASE means reproduce E1485's exploratory COMPACT−PROFILE means, as
expected from reusing that law. This newly frozen matched-rival study does
not retroactively repair E1485's late-commit protocol failure. Its original
UNASSESSABLE_PROTOCOL and every original artifact/pass stay closed.

## Complete generation

Means over39completecohorts, equal physical groups. First two rates per1000
unordered tail pairs; multi-match tails per1000tails; covariance/current per
1000actual tail junctions. The current includes an algebraic endpoint chord,
not an additional physical junction. All five must pass jointly.

| Witness/law | Repeats | Variants | Multi-match tails | y/q covariance | Closed current |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL observed |9.276|19.655|30.014|29.291|22.704|
| ZL BASE |5.948|10.860|6.223|.864|−1.033|
| ZL D |6.122|11.055|6.787|38.915|38.633|
| ZL R |6.328|10.795|4.798|18.644|−1.641|
| IT observed |9.843|17.847|25.340|28.504|21.118|
| IT BASE |5.971|11.037|7.018|1.822|.371|
| IT D |5.863|11.052|7.758|36.269|34.166|
| IT R |5.872|11.018|7.339|18.581|.482|

Every law fails. D's current is too large in mean by15.928/13.049, exceeding
the fixed5 tolerance; ZL observation also falls below all its current draws
[26.071,55.916]. R's expected current is0 by construction, and its observed
cohort means are near0; finite sampling gives some spread. Word frequencies,
association and orientation alone do not explain the joint observations.

## Verification, closure and status

Finite complete-word laws verify normalization, stationary marginals, detailed
balance, symmetrized pair-flow equality, whole-tail densities and independent
prefix scoring. Analytic binary absorption, independent IPF/odds balancing,
normalized initial-q/final-y generation branches, replay, query-label isolation
and protected-role refusal pass. Both generation branch types use the exact
conditional B law; failed rejection/word caps would stop, not replace samples.

All2257lines/17676words/3857novelwords,234cohorthashes,390complete seed plans,
original identities/digests and integer group statistics retained. The auditor
agrees on all hashes/plans/counts, maximum numeric difference8.201e-14.
Binary propagation converged by90steps; max total mass error5.56e-16,
relative tail bound2.62e-16 and table row/column error8.44e-15. Rates independently
recomputed from archived integers. Producer115.57s/auditor155.82s, approximately
17.6MB uncompressed each. Exactly six new TRAIN passes consumed and closed.
No teacher, raw/source/image/VAL/FINAL/providerTEST access or old native rerun.

No intermediate breakthrough or universal mechanism rejection. Park coupling-
strength/cue menus. The next study must test the explicit nonstationary-start
alternative, rather than treating a better score as meaning.

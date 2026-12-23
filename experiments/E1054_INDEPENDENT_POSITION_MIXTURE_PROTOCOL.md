# E1054 — Independence versus pooled adjacency under changing word laws

22October2026. Register and commit before implementation or execution.

## Evidence and scope

E846's completed report admits an explicit independent-word assertion but leaves
the full stochastic law incomplete. E011's tested previous-ending predictor and
E027/E108's fixed generator outputs remain as reported. No inference here repairs
them, expands their grids or establishes that the source model varies by position.
E1053's original aggregate delivery is partial and is not an input or lead.

The question is mathematical: can independent binary words with different laws
at different positions have a dependent population table after adjacent positions
are pooled? No manuscript, transcription, source body, image, online query,
holdout, old generator output, learned parameter or source algorithm is input.
Binary symbols are abstract constructed categories, not Voynich glyphs or meanings.

## Frozen family and predictions

For each n=2..6, enumerate ALL vectors k in {0,1,2,3,4}^n, lexicographically.
Word X_i is Bernoulli(k_i/4), independent of every other word. Select an adjacent
index Z uniformly from 0..n-2, independently of the words. Define X=X_Z,
Y=X_(Z+1). Compute the exact 2x2 population table, row/column marginals,
delta=Q11-r1*c1, total variation from the product marginals, and table independence.
There are exactly 19525 law vectors. No simulation, seed, sampling error, log
rounding, statistical significance or native population claim.

PRIMARY forecast: the nondegenerate n=5 law [1,3,1,3,1]/4 has delta=-1/16
and TV=1/8, hence pooled dependence despite jointly independent input words.
SECONDARY forecast: every constant law vector has delta=0 and TV=0.
Retain ALL profiles and zero/positive/negative outcomes; no selected-only report.
Report counts, extrema and exact hand-witness results; those summaries are
descriptive properties of this constructed finite family, not empirical findings.

A computes adjacent outer products and their exact rational mean directly.
B enumerates all 2^n complete sequences with integer product probabilities,
accumulating every adjacent observation before exact rational reduction.
Both retain full profile/table/marginal/delta/TV ledgers. Parent compares every
row, ordering, profile coverage, witnesses, normalization and all summary fields.
Shared Python/integers/Fraction/hash/OS are not independent physical witnesses.

## Analytic obligation and qualification

Prove Q=E_Z[p_Z p_(Z+1)^T], with pooled marginals E[p_Z], E[p_(Z+1)].
For binary words, delta=Cov_Z(k_Z/4,k_(Z+1)/4). Table independence iff delta=0;
TV=2|delta|. Conditioning on the fixed position Z restores independence.
The nondegenerate example must have strictly positive probability for EVERY full
sequence, so the result does not depend on deterministic point masses.

For arbitrary finite alphabets, show the centered joint matrix is a sum of
weighted outer products and has rank <= number_of_strata-1. This is an upper
bound, not a causal identification theorem. Also show that an unrestricted
position-specific product family contains a point-mass law for any finite string;
without restrictions or replicated predictions it cannot be falsified by fitting
one observed string. Do not install that saturated law as a Voynich model.

Before actual execution, qualify on hand tables (fair iid, deterministic
alternation, nondegenerate alternation, positive covariance, n=2), all vectors
from {0,2,4}^n for n=2..4, enumeration normalization and binary algebra, plus
malformed/range/type contracts, missing/failed actors and ledger alterations.
Freeze code/config/runtime after PASS and commit locally before actual. Actors
run in separate local processes; timeout60s each. Expected under one minute total,
artifact cap32MiB with8MiB reserve. Exclusive writes, no overwrite/retry of actual.
If refused or timed out, retain partial, do not shrink or increase caps.

## Reading, interpretation and preservation

One authored summary <=2048 ASCII bytes, emitted once with exact original tool
return retained immediately; verify full delivery before normal closure. Never
replay a truncated summary. Full scientific ledgers are artifacts, not raw bodies
or independent observations. Reports must include plain-language question,
approach, findings, limitations and next step. Local commit, state/session/seal
and checkpoint at completion; preserve original failed qualifications/partials.

A positive witness establishes only that independence does not imply identical
distribution or zero pooled dependence. It does NOT explain Voynich, vindicate a
particular generator, invalidate E011's conditional predictor, establish causal
memory/word identities, or permit new native testing. A future test needs a fixed
law/conditioning scheme and supported repeatable observations before evaluation.
No language/key/meaning/translation/decipherment. Main47TRAIN/28VAL/26FINAL,
providerTEST, all source/reading closures, 28 original partials, raw/checksums,
uncertainty/separate witnesses, frozen protocols/results, split/exposure logs,
LFS and commit mapping stay preserved. No network/publication/contact/cloud/reset.
Latest human about1% remaining governs with safe finish reserve.

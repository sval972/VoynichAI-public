# E1123 — Isolate joint cut structure with matched marginal probabilities

30 October 2026. Prospective before projection code or new native scores.
Cycle5block2; candidate decision in20261030_CYCLE5_CANDIDATE_DECISION.md. Derived
TRAIN only. E1120–E1122 outputs and exact closed model comparisons are unchanged.

## Question and two explicit laws

Does E1122STATE_FREE improve actual manuscript spacing through beneficial joint
dependence, beyond the quality of its individual cut forecasts? The earlier
GAP4 comparison changes both marginal probabilities and dependence, so it cannot
isolate that interpretation. There is no new fit, parameter or sample selection.

COUPLED is exactly E1122STATE_FREE. For each supplied unspaced glyph line s,
MARGINAL_PRODUCT is the independent binary-cut law with the SAME conditional
cut probabilities m_i=P_COUPLED(b_i=1|s). Its complete-mask probability is
product_i m_i^b_i(1-m_i)^(1-b_i). Both laws cover every binary mask and receive
no actual count in forming predictions. MARGINAL_PRODUCT's probabilities may
depend on the full glyph line through COUPLED; it is a strong matched comparator,
not the earlier locally fitted GAP4 or a claim about physical gap production.

Every expected count1+sum m_i and individual-cut Brier prediction is identical
in definition. Verify these identities, do not promote them as new support.
Only the joint distributions differ. Both can still be wrong about language
or the true physical segmentation.

## Inputs and preservation

Use only sealed E1122prediction/evaluation records and E1121same-k LM evaluation
records. Bind their full manifests, E1122codefreeze and qualified count-control
code. Preserve2257original TRAINline identities, separate ZL/IT EVA, physical
groups/folds and all original cuts. No E030/raw/source/image/VAL/FINAL/providerTEST,
old partial, new alphabet or source-history query. Source verification is reused
by hash, not newly certified. No new transcription merge or alternate mask label.

Reconstruct both log marginal probabilities from frozen two-state potentials
with forward/backward sums. Use stable binary log normalization (log-sum-exp)
to evaluate the mathematical projection, retaining rare noncut/cut log mass
even when a single displayed probability rounds to1. This does NOT rescale,
repair or overwrite E1122; its original scores and marginals remain baseline.
Projection marginals must agree with those baselines within1e-10, expected count
within1e-9 and observed Brier sum within1e-9. Any larger discrepancy stops with
an original unassessed partial, no clamp, source change or tolerance rescue.

Predict the entire count distribution of MARGINAL_PRODUCT by multiplying all
binary polynomials in log space, BEFORE reading actual cuts/count for scoring.
Do not use a Poisson approximation, truncate possible word counts or normalize
a failed probability sum. The resulting coefficient for jcuts is P_I(K=j+1).
Its mass must sum1within1e-10 and expected count agree with marginals within1e-9.
The projection API receives the frozen count-free prediction only, no targets.

## Complete mask, placement and count decomposition

For each actual mask b with kwords record:

- logP_S(b|s): original E1122 COUPLED full-mask value, reused by hash.
- logP_S(b|s,k): original E1121LM same-k value, reused by hash. E1122already
  independently verified this identity after output freeze.
- logP_S(k|s)=logP_S(b|s)-logP_S(b|s,k).
- logP_I(b|s): sum projected binary log probabilities at actual cuts/noncuts.
- logP_I(k|s): predicted count-polynomial coefficient at k-1.
- logP_I(b|s,k)=logP_I(b|s)-logP_I(k|s).

These are proper comparable probabilities. Count is used only for the placement
diagnostic/scoring, never in COUPLED or MARGINAL_PRODUCT free predictions.
In bits, total COUPLED-over-product gain must equal placement-given-k gain plus
count-probability gain, perline and all group/pooled summaries within1e-9.
Keep every negative component. No component or favorable subset rescues a failure.

## Frozen endpoints and decisions

For each physical group sum line bit gains and divide by its available internal
gap opportunities, then equally weight groups. Primary complete-mask gain>.005
bits/gap and lower2.5%whole-group bootstrap>0 in BOTH witnesses. Joint endpoint:
placement-given-k gain also>.005/lower>0 in BOTH. Use2000paired group draws
random.Random(1123), reset perview; same draws for total, placement and count
components. No refit, alternative weighting or additional threshold.

COUPLING_BEYOND_MARGINALS_AND_COUNT_SUPPORTED only if both endpoints pass both
views; otherwise CRITERION_NOT_MET. Count component is a descriptive attribution,
with its paired range retained, not an alternative success endpoint. If total
passes but placement fails, do not call the advantage specifically placement
dependence. If product improves, the earlier STATE/GAP4 success does not establish
benefit from this coupling. Failure is not independence or absence of language.

Show all groups/folds/pooled values, negative contributions, full paired ranges,
and exact total=placement+count accounting. Related views and repeatedly studied
TRAIN remain adaptive evidence, not independent confirmation. The projection
is not every possible independent law or a fitted empirical truth distribution.
This exact two-law diagnostic closes afterward, no new contexts/weights/states.

## Qualification, audit and finite execution

Register identities before new code, code/tests before native projection scores.
Source-free exhaustive small masks: exact marginal/count masses and conditional
normalization; product teacher gives identical laws; coupled teacher and reverse
expectations have the correct sign; all count/placement decompositions conserve;
single/no-gap case and rare log-mass stability; count-noninput and original
identity/fold checks; paired group/score aggregation. Reuse existing qualified
two-state and same-k instruments; no generic cipher or language benchmark.

Independent auditor uses a separately coded normalized forward filter/backward
smoother for log marginals and balanced polynomial convolution for all count
masses, not producer projection/count/score functions. Reuse qualified E1122
count-augmented control to verify the STATE same-k baseline and actual-count
mass independently. Original source audit remains reused. Every input/baseline
identity exact; new line/group bit scores within1e-9absolute, marginal/count
probabilities within1e-10, count means/Brier identities within1e-9. No post-native
code/tolerance edits or output backfills.

Expected<2minutes production/<3minutes audit,900seconds/phase and128MiB NEWoutputs,
per-line prediction-before-target checkpoints/no overwrite. Local CPU/stdlib,
no installation. Notify duration/storage/checkpoints, check actual allowance
before/after. After at most two preparation-only blocks execute or park a
concrete dependency. Plain-language report, records, local commit, next justified
action while allowance remains. No raw/protected source, image, cloud/contact/
push/publication, reset or scheduled resumption.

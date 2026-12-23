# E1144 — Fixed monotone count/style coupling fails predictive criterion

31 October 2026, cycle9block5. MONOTONE_COUNT_STYLE_CRITERION_NOT_MET; independent audit PASS.

## Plain-language explanation

**Question.** Earlier tests support a shared word-count tendency and a shared
spelling profile within physical manuscript groups. Are those two tendencies
better described as independent, or by one fixed relationship between them?

**Approach.** Keep both spelling profiles and the entire word-count distribution
fixed. In the new rival, smaller latent word-count tendencies choose the profile
whose fitting text has fewer words per line, and larger tendencies choose the
other. Choose the cutoff so both profiles retain their original prior chances.
Integrate the unseen state and score complete groups, charging all counts and
letters. The orientation uses fitting parameters only; query labels are hidden.

**Finding.** The fixed coupling does not earn the registered joint score gain.
Mean gains are negative in both views and both resampling ranges include zero.
Only11/43ZL and8/45IT groups have negative gains, but their losses outweigh the
gains elsewhere. All cases remain in the primary equal-group calculation.
The slightly positive ZL equal-group per-glyph secondary does not rescue the
failed group-level criterion. This is a negative for this hard monotone version,
not proof of independence or rejection of every possible relationship.

**Why it matters.** The independently combined count/profile model remains the
better of these two proper joint benchmarks. Simply forcing the two supported
group tendencies onto one monotone latent variable does not explain the writing
better. No reverse orientation, softer cutoff or retuned profile follows.

**Limitations.** Adaptive TRAIN and related views; no independent confirmation,
language or meaning. The two mechanisms share count-vector and class-prior
marginals and fixed conditional spelling models, but their one-line complete
text marginals can differ. No same-line-marginal claim is made. This study did
not retest the earlier recurrence and first-word-length mismatches, and a
likelihood comparison could not by itself repair them. No certified intermediate
breakthrough or historical cause follows. Original E007 causal support still
fails; no hand/section attribution is inferred.

**Next step.** Review this six-block cycle and choose a genuinely different
mechanism question. Check whether a word-placement effect can arise from
ordinary word wrapping at a length budget, without giving the first word a
special spelling state. First audit completed line-allocation/layout studies;
register only a distinct feasible mechanism, not a closed onset/grid rescue.

## Fixed proper prediction results

| View | Mean bits/group | Fixed-score resampling range | Negative groups | Equal-group bits/glyph, secondary | Pooled bits/glyph, secondary |
| --- | ---: | --- | ---: | ---: | ---: |
| ZL_EVA | -0.102224 | [-0.811996, 0.454515] | 11 | 0.000326255 | -0.000148136 |
| IT_EVA | -2.761770 | [-7.259577, 0.407349] | 8 | -0.001824368 | -0.001713446 |

Primary point margin .10bits/group and positive lower endpoint in BOTH views.
All43/45physical groups, including singletons and unclassified query groups,
were retained.2000fixed paired bootstrap draws/view, PCG64seed1144000+vi,
linear2.5/97.5 percentiles; these are fixed-score ranges, not population CIs.

## Mechanism and probability accounting

INDEPENDENT_STATE is E1142 GROUP_STYLE with unchanged E1129 shared Gamma-Poisson
word counts. MONOTONE_STATE uses the identical Gamma(shape2,rate2/mu) prior but
classifies Lambda below/above its prior-class quantile. FIT c2 SPACE/EOS counts
orient the classes by meanK=1+SPACE/EOS, tieA; no target labels or new count mean.
Posterior Lambda given all counts is Gamma(2+sum(K-3),rate2/mu+n), yielding
integrated class weights. Conditional spelling probabilities remain the original
proper E1142 profiles normalized for K. The common count density is fully charged
in BOTH models; selected class or uncharged fitted Lambda is never substituted.
No new source/fit/shape/mean/profile/initial/strength/copula menu was introduced.

Five necessary source-free checks passed: analytic integer Gamma examples/tails
versus Decimal, quantile/prior conservation, finite normalized count/class table
and count-marginal preservation, integrated accounting/orientation/symmetry,
opposed decisions and closed-source guards. Numerical bounds and precision rule
were frozen before scores. Producer uses positive lower-Gamma series/finite
log-Poisson complement; auditor independently uses Decimal exp and finite Poisson
prefix with predetermined precision. No floors or target-informed cap/precision
changes. Dominant tail rounding to one retains the small tail's log probability.

Audit checked88complete groups,2257derived prediction identities and4000paired
bootstrap draws. Maximum old baseline residual 1.82e-12
nats, new density residual 1.82e-12, posterior log-weight
residual 7.43e-13. Original E1142 factor audit is reused,
not claimed to be a new glyph/source reading. Shared source-projection code,
math and NumPy remain limitations; the new probability arithmetic and bootstrap
calculation are independently implemented.

Source-free forecasts2.007sproducer/2.137sauditor covered mathematical work;
actual source/identity/hash/I/O raises runtime to production15.122s
(launcher15.90s)/audit13.583s. All below original300s/phase and16MiB
caps; 3,345,192outputbytes before final metadata. Per-group/fold
checkpoints retained, no original native failure, censor, missing case, rerun,
model/source/seed/precision repair or selected outcome.

Only original derived TRAIN identities, immutable E1142 fit snapshots/priors,
derived evaluated LP/K records and baseline receipts, E1124/E1128 binding
metadata. Prediction JSON includes unused event details; no byte-selective
projection claim. Original E007metadata/projection/teacher frames NOT read,
semantic source budget2/2CLOSED0 unchanged. No raw/private/processed corpus,
protected VAL/FINAL/providerTEST/STA, images, retrieval, E1135VALfeatures or old
generated cohort bodies. Separate witnesses/exposures/checksums/partials stand.

Exact hard monotone orientation/cutoff/count-style/grid CLOSED, no reverse/soft/
strength/mean/shape/class/threshold/subset/resampling/normalization rescue.
Protocol/decision under experiments, registration/qualification/codefreeze under
data/metadata; original groups/draws/audit/seal under results/E1144.

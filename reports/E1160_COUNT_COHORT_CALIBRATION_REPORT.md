# E1160 — Leaf count differences survive a whole-leaf calibration control

31 October 2026, cycle13block5. LEAF_COUNT_INFORMATION_BEYOND_COHORT;
independent exact-rational audit PASS. All four new scalar-source passes CLOSED.

## Plain-language account

**Question.** Do leaves need different word-count tendencies, or could one
common tendency within a held-out batch explain the earlier sharing advantage?
**Approach.** Preserve the old count law and the full distribution for each
individual leaf. Compare independent leaf tendencies with a tendency common
to all leaves in each original held-out fold. Use existing TRAIN scalar summaries,
not spellings or new model fits. Keep every leaf, including negative cases.
**Finding.** Separate leaf tendencies improve prediction by about .302bits per
line in ZL and .343in IT. Both fixed-model resampling ranges are positive and
both points exceed the frozen .05margin. One ZL fold favors the common tendency;
it remains in the score. The independent exact-rational audit passed.
**Why it matters.** The apparent count differences survive the stronger
calibration explanation that accounted for the earlier shape-persistence scores.
This supports a bounded between-group count constraint beyond a single batch
preference, without changing each leaf's marginal distribution or fitting means.
**Limitations.** These are repeatedly used strict TRAIN counts in related
transcriptions. The comparison does not identify page width, writer, content,
physical word boundaries or a historical mechanism. Fixed-fit resampling omits
fit/adaptive uncertainty. No language, meaning or certified breakthrough.
**Next step.** Freeze the analogous test on the standing-authorized reused VAL
count scope, preserving the full five-fit mixture leaf marginals. A single
common lambda drawn from the SAME five-Gamma mixture has a closed-form cohort
count density; no new quadrature or count reset/strength tuning is needed.

## Frozen result

Pooled sum of five conditional held-out-cohort gains, divided by ALL line
opportunities; not the earlier equal-group SHARED-versus-line-IID score.

|View|Lines/groups|GROUP−COHORT bits/line|Stratified group-resampling range|Negative cohorts|
|---|---:|---:|---|---:|
|ZL_EVA|682/43|0.301695344|[0.079232911, 0.453732174]|1/5|
|IT_EVA|1575/45|0.343208993|[0.133662087, 0.518151301]|0/5|

Both points>.05/lower>0. Original fivefold group sizes14/8/9/6/6ZL and
15/8/10/6/6IT; all88groups/2257lines remain. 2000physical-group resamples per
view WITHIN fold, fixed stratum sizes/PCG64seeds1160000/1, recompute joint score
and denominator, linear2.5/97.5percentiles; all4000indices/draws retained.
Bootstrap duplicate groups are instances, not new independent manuscripts.

|View/fold|Groups|Lines|Gain bits/line|
|---|---:|---:|---:|
|ZL_EVA/0|14|229|0.311340271|
|ZL_EVA/1|8|125|0.096525401|
|ZL_EVA/2|9|106|0.721256822|
|ZL_EVA/3|6|106|-0.032644243|
|ZL_EVA/4|6|116|0.425868053|
|IT_EVA/0|15|551|0.280843157|
|IT_EVA/1|8|281|0.161645891|
|IT_EVA/2|10|236|1.040371313|
|IT_EVA/3|6|247|0.069613346|
|IT_EVA/4|6|260|0.298711395|

The negative ZLfold3 is not excluded, repaired or replaced. No selected fold,
mean, role or weight rescues a failed contrast. No population CI or whole-
manuscript posterior odds is assigned to the conditional CV sum; fits overlap
across folds and all query groups must stay within their excluded cohort.

## What changed, and what stayed fixed

Original E1129 one-leaf SHARED/INDEPENDENT laws and closed page/leaf reset,
strength/family/margin menu stay unchanged. E1144's failed count-style coupling
also stays CLOSED. This new rival tests cross-leaf calibration: one entire
old leaf distribution remains the marginal of GROUP and of COHORT. No parameter,
count mean, within-leaf reset, class label or selected rate is refitted.

beta=2/mu from the original excluded TRAIN fold. For n lines and S=sum(K−3),
T=2log(beta)+lgamma(S+2)−(S+2)log(beta+n). GROUP sums T per leaf; COHORT uses
T at pooled n/S within that fold. The count-vector factorials cancel exactly.
They are charged in each proper density, not omitted as a free-total oracle.
Source n=lines and S=observed_words−2n suffice; individual K values are unnecessary.
Full leaf marginals agree by integrating normalized omitted Poisson observations.

Global pooling across TRAIN folds would leak queries through other fits and was
not done. No spelling/class/length observations enter this comparison. E1158's
shape calibration result remains separate and unchanged; count heterogeneity is
not evidence for leaf-specific glyph-shape profiles or a causal writer label.

## Verification and source boundaries

Nine prefreeze checks cover exact rational Gamma factors/direct tiny count laws,
entire-leaf marginal identities/normalization, factorial cancellation, opposite
homogeneous/heterogeneous predictions, zero/invalid support, excluded folds,
source barriers, bootstrap and fixed decisions. Auditor computes rational powers/
factorials and independent integer logarithms versus producer lgamma, then
independent cohort aggregation, draws and quantiles. Shared scalar projection,
source definitions and runtime are disclosed; no new physical/raw-source audit.

All88group summaries/10cohort densities/4000stratified resamples agree. Maximum pooled-score residual 3.83e-15bits/line. Production 0.978s; audit 39.574s; hard300s/32MiB respected. No native failure, repair, censor or rerun.

The1.208s invented audit forecast underestimated runtime for actual frozen
rational parameter denominators; actual39.574s stayed under the original cap.
Future related qualification should use those frozen parameter denominators
with invented counts. Original forecast/receipt are retained, not overwritten.

Packet committed46b4edd42abefore scalar-query access. Only E1157 TRAIN output
frames, ZL SHAe545a86bcc91ff2a8113c2993add01238e0201e9b8ff329fa92e118893a24354,
IT SHA47380a954b5282ae9376e999a9679354f4f4fcc4fc42227acca33478b54b2967.
History lookups UNKNOWN_INDEX/manual completed provenance establishes reuse;
all original old source scopes remain0/CLOSED. Four new exclusive phase/file
markers precede single compressed read/SHA from same bytes/decompression.
Source JSON decodes unused shape scores/priors/binding metadata, not glyphs or
word lengths. No raw/private/teacher/protected/STA/image/source substitution.
All4new passes consumed/CLOSED/remaining0, no original-source hash on closure.
Exact cross-leaf control/fold/statistic/margin grid CLOSED without retuning.

The result is a useful bounded constraint, not a certified intermediate
breakthrough: prior-art novelty, independent observation and physical cause are
unresolved. No broad language/encoding/generation family or translation follows.

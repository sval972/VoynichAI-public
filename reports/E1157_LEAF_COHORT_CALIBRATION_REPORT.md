# E1157 — A shared cohort profile suffices for the TRAIN shape comparison

31 October 2026, cycle 12 block 5.
COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN; independent audit PASS.

## Plain-language account

**Question.** Do the positive word-shape scores require different profiles for
different leaves, or can one preferable profile for an evaluation batch explain
them within the registered tolerance?

**Approach.** Reuse the audited TRAIN class likelihoods without reading text,
fitting anything or changing the old results. Compare a profile drawn for each
original physical group with one profile shared by all groups in a held-out
fold. The rivals match each entire group's marginal distribution, and share
the same charged counts. All members of that evaluation batch were excluded
from its fit. Never share calibration across folds whose fits contain one
another's queries. Keep all2257lines/88groups.

**Finding.** The cohort control stays within the frozen.01bits/word margin in
both witnesses. GROUP-minus-COHORT is −.003112ZL and −.000728ITbits per observed
word; both ranges cross zero and their upper bounds are far below.01. The
point scores slightly favor the cohort control, but do not establish a decisive
reverse advantage. Independent arithmetic/source/bootstrap audit passed.

**Why it matters.** A positive GROUP-versus-line-IID score can arise when one
prototype is broadly preferable. The earlier E1155/E1156statistics remain
correct, but they alone do not establish leaf-specific length heterogeneity.
This stronger TRAIN control narrows the interpretation before another unit
transfer or a breakthrough claim is considered.

**Limitations.** Relative sufficiency is not acceptance of a true shared process.
The control chooses one profile per evaluation cohort, not one for the whole
manuscript. Models/folds differ and use reused adaptive TRAIN. The ranges are
cluster resampling with fixed fits, not independent-fold inference or a global
Bayes factor. Literal EVA units and source boundaries remain uncertain. Some
folds favor GROUP, especially ZLfold2; none is selected to rescue the overall
criterion. No language, writer, topic, meaning or intermediate breakthrough.

**Next step.** Review the cycle, then freeze the analogous direct calibration
control on the standing-authorized reused-VAL scope. It has no assigned TRAIN
fold, so a shared uniform latent rank U can couple class choices across leaves
while preserving each ensemble leaf marginal and the independent-J count law.
Qualify that extension before access, with a NEW protocol/application/pass budget.
Do not simply share J or pool TRAIN folds; those would change the question.
Park STA measurement transfer while this interpretation remains unresolved.

## Complete registered result

Positive gain favors GROUP; negative favors COHORT. The point statistic sums
five proper held-out cohort log-score differences and divides by ALL observed
noninitial words. It uses pooled weighting, unlike E1155's equal-group mean.
No causal fraction of an earlier gain is inferred.

|Witness|Groups/lines/words|GROUP−COHORT bits/word|Stratified cluster-resampling range|Negative cohorts|
|---|---|---:|---|---:|
|ZL_EVA|43/682/5000|−.003111602|[−.006711375,.000147997]|4/5|
|IT_EVA|45/1575/12676|−.000727563|[−.002340276,.000976282]|3/5|

Both points<.01 and both upper bounds<.01 meet the prospectively frozen relative
sufficiency rule. The positive leaf-specific-information criterion fails.
All fold contrasts, including positive exceptions, are retained. Group counts
per fold are14/8/9/6/6ZL and15/8/10/6/6IT, passing the>=3each/100line gates before
cohort effects. Original physical groups, including composite/foldout groups,
were not redefined as simple independent leaves.

2000paired group resamples per witness, stratified within fixed fold, PCG64
seeds1157000/1157001, linear percentiles. Each draw preserves each fold's group
count and model/prior, and recomputes joint scores and word denominator.
Duplicated clusters are bootstrap instances, not newly independent manuscripts.
Fits overlap across folds; the sum is a conditional cross-validation score,
NOT a Bayes factor or posterior for one jointly fitted whole manuscript.

## Proper calibration control and source preservation

For group g, a_g/b_g are sums of original firstword-integrated class length
log probabilities, c_g is its common charged Gamma count mass, and pi_f is the
original excluded-fold prior. Within a held-out fold:

- GROUP pays pi for each group's latent profile, then multiplies group mixtures.
- COHORT pays pi once, multiplies all groups conditional on that shared class,
  then integrates the class.

Each whole-group marginal is exactly equal in the rivals; their entire
count-vector law is also the same. Different grouping of latent choices is the
only new difference. No labels, concentration, profiles, reset strengths,
sources, units or thresholds are fitted/tuned. This tests the calibration
explanation for the new length signal, not a rescue of the old page/reset grid.

Inputs are only named E1155TRAIN scalar prediction/group records, original
E1150prior packets, split and original fit-isolation metadata. Source SHA checked
before each read; whitelist plus manifest binding rejects protected/raw/unbound
paths before I/O. Original GROUP density reproduced exactly for every88group.
Old decoded length vectors/unused fields are not new scoring inputs. No glyph
strings, raw corpus, teacher, STA, images, E1134frames, E1117partials, VAL/FINAL/
providerTEST or new page reading/source acquisition. Old records unchanged.

## Verification and closure

Eight source-free checks cover exact joint normalization/whole-leaf marginals,
homogeneous-versus-heterogeneous cases, singleton/equal components/count mass,
fold isolation, stratified bootstrap with repeated clusters, frozen decisions,
path/binding guards and source inventory role exclusion. Invented50group timing
forecasts31.552/32.265seconds passed240second admission gates.

Audit independently summed source class logs, used alternate log-add mixture
arithmetic, checked all2257records/88marginal identities/10cohort scores and
4000stratified resamples. Original GROUP residual0; pooled contrast residual
5.19333e−17bits/word. No old shape DP or raw-source audit was rerun; the prior
E1155 audits are reused. Shared sources/libraries are not new historical evidence.

Production2.032270seconds; audit2.053937seconds. Hard300seconds/32MiB respected,
no native failure/censor/repair/rerun. New scalar-input scope CLOSED/remaining0;
exact comparator/cohort/fold/statistic/margin grid CLOSED. Original positive
reports and all protected source budgets remain unchanged. Interpretation
qualification is documented separately, without overwriting original reports.

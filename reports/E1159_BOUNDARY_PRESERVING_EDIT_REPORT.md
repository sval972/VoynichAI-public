# E1159 — Finite edit production fails the frozen predictive criterion

31 October 2026, cycle13block4. EDIT_CRITERION_NOT_MET; independent audit PASS.

## Plain-language account

**Question.** Can copying and changing a past word improve complete-word
prediction while preserving the established constraint on word beginnings?
**Approach.** Compare a fixed finite copy/substitute/insert/delete channel with
exact-copy memory and the strongest frozen spelling baseline. Match each class's
conditional first-glyph distribution exactly; predict all word lengths and
spellings, including firstwords, and charge every count. Integrate an unknown
memory rate instead of choosing a favorable weight after seeing results.
**Finding.** The edit channel loses to exact-copy memory in both transcriptions.
It also fails to improve the equal-leaf average over the spelling baseline;
exact-copy memory fails its own improvement criterion. Larger leaves give small
positive pooled edit-over-baseline scores, retained below, but those cannot
replace the frozen equal-leaf criterion. All19,933words and88groups remain.
**Why it matters.** Adding finite edits while retaining useful beginning
probabilities does not supply the missing complete production explanation in
this version. The failure cannot be blamed only on overriding the known first
constraint. It does not rule out every copying, morphology, topic or language.
**Limitations.** Fixed single-edit operations, uncertain literal EVA word units,
source bookkeeping order, adaptive TRAIN and related witnesses remain. Better
or worse likelihood is not meaning, a historical procedure or a breakthrough.
Conditional first matching is not a guarantee of unconditional edge MI after
latent class posterior changes. No free-generation adequacy test was run.
**Next step.** Close this exact operator/rate/memory/control grid without changing
weights, edit actions, donors, scopes or margins. Select a separate manuscript
uncertainty; do not start another cache/edit tuning series.

## Frozen complete results

Bits per original nonspace glyph, equal ALL physical-group means,2000paired
physical-group score resamples per view, seeds1159000/1, linear percentiles.
Counts/SPACES/EOS/firstwords remain charged even though denominator excludes spaces.

|View|Contrast|Mean|Fixed-model range|Pooled|Negative groups|
|---|---|---:|---|---:|---:|
|ZL_EVA|EDIT_over_FULL|-0.007865283|[-0.014054773, -0.001657395]|0.001182352|25/43|
|ZL_EVA|EDIT_over_COPY|-0.006310047|[-0.011292879, -0.001447239]|-0.006039570|31/43|
|ZL_EVA|COPY_over_FULL|-0.001555236|[-0.008998556, 0.006385352]|0.007221921|25/43|
|IT_EVA|EDIT_over_FULL|-0.003400690|[-0.010033655, 0.001648954]|0.004305472|21/45|
|IT_EVA|EDIT_over_COPY|-0.003899371|[-0.007416310, -0.000481927]|-0.005318632|34/45|
|IT_EVA|COPY_over_FULL|0.000498681|[-0.005117350, 0.005365149]|0.009624104|21/45|

EDIT-over-FULL must exceed.01/lower>0 AND EDIT-over-COPY.005/lower>0 in BOTH views.
Neither conjunction passes. COPY-over-FULL also fails. All negative/positive
leaves, pooled exceptions and12000contrasted values from4000paired group draws
are retained. No statistical weighting, sign, unit or threshold was changed.

## Finite support and proper probability

|View|Lines/groups|Words|Empty-page fallback|Exact past form|Edit-only support|No edit support|
|---|---:|---:|---:|---:|---:|---:|
|ZL_EVA|682/43|5682|87|1354|1774|2467|
|IT_EVA|1575/45|14251|96|4822|4697|4636|

These categories partition all original words before their own memory update.
They are support diagnostics, not estimated copied fractions. A target with
zero edit support stays in the proper mixture through the positive FULL base;
none was dropped or substituted. Empty page memory gives exactly FULL.

Within each fixed class/history/remainingK, EDIT e(word)=p0(first)*Q(word)/
Q_first(first) and COPY uses first-matched exact-memory remainder or FULL
fallback if that first has no past donor. FiniteQ chooses occurrence donor,
then1/4COPY/SUB/INS/DEL, with all duplicate paths and empty deletion explicit.
Both next-word kernels are normalized, preserve conditional p0 and predict
complete length/remainder. No target length or firstword is a free input.

w~Beta(1,1) once per physicalgroup is integrated by exact polynomial identity,
not fitted or selected. Old class prior is integrated after class-specific
complete products/rate integrals. The same old shared Gamma WORD count law is
charged in every rival. Exact count-conditionals telescope back to original
FULL(line|K). Original excluded fold only; no TRAIN ensemble leakage/newfit.
PAGE memory stores only previously paid words in original source order, not
claimed physical chronology. This version is distinct from old learned edit
transducers/quarter-mixtures and alpha20 all-length caches; none was repaired.

## Verification, provenance and closure

Nine scientific checks passed before native freeze, including exact rational
forward/inverse path probabilities, first marginals/analytic infinite tail,
COPY unsupported-first fallback, Beta assignment enumeration with zeros,
conditional word telescoping, source barriers and frozen decisions. Retained
one-ulp prefreeze exact-test assertion correction changed no algorithm.

Audit independently reconstructed all2257line/19933word identities,88complete
group densities,22,900,388coefficient updates and4000paired resamples. It uses
alternate frame reconstruction, rational original word products/backward Neumann
harmonics, rational forward edit-path accumulation versus inverse target lookup,
separate exact-copy occurrence counts and unnormalized elementary polynomial
coefficients with factorial Beta weights versus normalized Bernstein recursion.
All full word/first/edit/copy/proposal/group/bootstrap records compare, including
zero support. Common source/models/runtime/library definitions are disclosed;
this is not independent scholarly or physical corroboration.

Production 39.002s; audit 57.169s. Max base-word residual 5.15e-14nats; group gain residual 2.63e-12bits; telescoping 1.42e-13nats; K normalizer 2.66e-15nats. Hard900s/128MiB/250millionupdates respected; no native failure/censor/repair/rerun.

Packet committed8f0bcf2e26before native access. Only original E1134 derived TRAIN
slot frames: ZL SHA18de378871ad74f9f274e68d223a9b99cce06d2fe992a2aabb804382dfd8f648;
IT SHAd1c9b1837828eb030435210365b3f1c790ab2189ef52db27fa312a7039eabce9.
Known-SHA history UNKNOWN/manual E1134/E1153 provenance and closures reviewed.
Full packet JSON decodes old ordinal pools/expectations/edges but they are unused;
E1134's original support failure remains parked. Source units/indices/folds/
uncertainty and separate witnesses unchanged. No raw source/teacher/image/STA/
VAL/FINAL/providerTEST/E1117partial/closed grammar access or source substitution.

Four exclusive producer/auditor source markers precede exactly one compressed
read/checksum from those bytes/decompression per file. All4NEWpasses consumed/
CLOSED/remaining0; all original scopes remain0/CLOSED. No original rehash during
closure. Exact channel/action/rate/memory/control/margin/cost/source grid CLOSED;
all earlier failures, partials and calibration qualifications remain intact.

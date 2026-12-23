# E1149 — Full context profiles beat optimized constant emission biases

31October2026 cycle10block5. CONTEXT_SPECIFIC_PROFILE_ADVANTAGE; independent audit PASS.

## Plain-language explanation

**Question.** Do the successful spelling profiles need context-specific
differences, or could a shared local writing rule with different overall
symbol preferences explain their prediction gain?

**Approach.** Keep the original full profiles fixed. Fit a simpler rival that
applies one class-wide bias per symbol to the common GLOBAL rule, preserving
its context interactions. Optimize those biases to the already frozen fitting
count margins under the declared smoothing rule. Both models integrate the
same unseen group class and pay for complete letters and word counts. Query
class labels, original metadata and new source examples are never supplied.

**Finding.** The simpler emission-bias model improves on GLOBAL by about
.0402/.0406bits/glyph. However, the full profiles improve further by
.0416/.0606bits/glyph, with positive ranges and both exceeding the registered
.005margin. All negative groups remain:11/43ZL and10/45IT prefer the simpler
rival. Its success explains part of the earlier profile gain; it cannot
replace the full profiles under this fixed comparison.

**Why it matters.** Class-wide composition shifts alone, in this optimized
smoothed version, do not account for all the predictive structure captured by
the contextual profiles. This is a discriminating constraint on two explicit
probability laws, rather than another successful score without a rival. It
does not show which physical, lexical or linguistic process created the
context-specific structure, and does not decode a word.

**Limitations.** Adaptive TRAIN and related transcription views; known Currier
prior information, unequal model capacities and no novelty certification or
independent confirmation. The bias optimum concerns the fixed smoothed raw
transition objective, not every possible composition model or a globally
optimized final conditional-count class mixture. This is no family-wide
composition rejection. The E007causal support failure remains; no writers,
topics, languages, meanings or certified intermediate breakthrough follow.
Earlier free generators still fail recurrence/onset checks; a better score
does not repair them.

**Next step.** Close the fixed smoothing/bias/context/rival grid. At the six-
block review, prioritize a frozen evidence-extension or confirmation path using
the existing models, rather than more profile variants. Check source schemas,
exposures, complete-text availability and applicable authorization before any
protected-data plan. Original closed ledgers remain closed until a concrete
new protocol and valid authority activate a separate scope. The user's standing
preference for automatic routine approvals must be assessed against the exact
data restriction; do not fabricate a new exact human reply or silently expand
the original count-only authority. An eligible TRAIN robustness path can proceed
without waiting on a source or a new protected scope.

## All proper complete-group results

Primary FULL_PROFILEoverEMISSION_MAIN_EFFECT bits/originalglyph, equal physical
groupmean. All43/45groups; fixed2000pairedwhole-group draws/view (seeds1149000+vi),
linear2.5/97.5percentiles. Fixed-score ranges, not population confidence intervals.
Positive requires mean>.005 and lower>0 BOTHviews; reverse direction and
unresolved outcome were also frozen. Secondary normalizations cannot rescue.

| View | Mean gain | Fixed resampling range | Negative groups | Pooled gain, descriptive | Emission-over-GLOBAL, descriptive equalgroup |
| --- | ---: | --- | ---: | ---: | ---: |
| ZL_EVA | 0.041636 | [0.020860, 0.062986] | 11 | 0.013991 | 0.040230 |
| IT_EVA | 0.060571 | [0.040619, 0.080185] | 10 | 0.018862 | 0.040581 |

The two equalgroup gains add to the original E1142FULLoverGLOBAL gains
.081866/.101152bits/glyph to reported precision. This decomposition is a score
identity, not a causal share of writing, information, language or decipherment.
Single-page groups and unknown query classes are retained; no page subset.

## Exact fixed mechanisms and optimization

FULL_PROFILE is the unchanged E1142A/Bprofile law with its common GLOBALc0/c1
backoff20, fixed fitting prior and one integrated group class. The new rival
uses the original GLOBAL row b_h and one outcome multiplier exp(theta_u),
normalized EVERYrow including initial glyph-only and afterSPACE glyph-only
support. Theta_EOS=0 fixes gauge. Pairwise log-odds shifts theta_u−theta_v are
constant across contexts, whereas full profiles may change interactions.
No source-defined alphabet or Stolfi class/example/rule enters this model.

Fitting data are frozen classc2 counts plus20global-context-weighted prior
events from GLOBALrows. Only outcome totals and context rowtotals determine
the fitted bias. The conditional multinomial objective is concave; iterative
proportional fitting alternates column and row margins from unshiftedGLOBAL.
Positive connected prior support, fixed10000iteration/abslogbias40 caps,
margin residual<=1e-8 and gauged logupdate<=1e-5. All20biasvectors converged,
at most172iterations. Frozen exp(theta) values are stored
as exact Fractions of their floating values; subsequent causal rows normalize
exactly in that declared model. Numerical stationarity is not exact arithmetic
proof of an optimum and is not a claim of optimal final group prediction.

Each tilted class has its OWN complete-line word-count normalizer P_c(K),
computed by the existing qualified absorption/backward machinery. Conditional
spelling=raw probability/P_c(K), then the SAMEunchanged E1129shared Gamma-Poisson
word-count mass is charged in both models. SPACE/EOSnormalization and observed
count cost are not omitted. Group class is integrated, never freely selected.
Individual line/page marginals need NOTmatch between these rival models.

## Verification, resources and scope

Thirteen source-free checks passed: seven reused count/word/sampler checks and
six new controls for constantbiasidentity, legal positive row/initial support,
context-invariant odds, known IPFoptimum/objective monotonicity, independent
source margins/original rows/count normalization, mixture/accounting/opposed
criteria, frozen inputs and source guards. No new sampler primitive or corpus.

Audit verified20biasvectors and source margins,2257lines/88proper groups,
244276eventfactors INCLUDING4514initial factors,
and4000pairedbootstrapdraws. It independently reconstructs source counts and
tilted original rows, checks the actual frozen fit's margin stationarity,
then uses those exact frozen biases for independent raw factors and original-
row Neumann count probabilities. No independently refitted model substitutes
for the evaluated one. Original FULLbaseline is reproduced, common count
integral/prequential law and all fullscore/gain/index/draw/criteria checked.

Maximum fit-margin residual9.88e-09events,
line density residual2.84e-14nats, group/gain residual
2.63e-12; Neumann at most
93iterations. Zero final increment is a floating
stopping observation, not exact error proof. Shared source projection/math/
NumPy remain; numerical agreement is not independent historical corroboration.

Source-free forecasts42.262sproducer/27.503sauditor passed750sgates; actual
production53.849s before output hashing (launcher75.75s),
audit33.635s, 12,131,223outputbytes before final metadata.
Hard900s/phase32MiB unchanged. No native failure/censor/drop/restart/backfill/
strength/solver/tolerance/cap/model/source repair. Source and fit/line/group
checkpoints, all masks/initials/SPACE/EOSprobabilities and negative cases kept.

Only original derived TRAIN lines/identities, frozen E1142classc2params/prior/
LPs/baselines and E1124/E1128/E1129metadata. New fitting is20lowdimensional bias
vectors only; original full profiles, teacher assignments and sources unchanged.
JSONdecoding includes unused legacy descriptors/event details; no byte-selective
claim. Original E1142metadata/projection/teacher scope2/2CLOSED0, no raw/private/
processedcorpus/protectedVAL/FINAL/providerTEST/STA, images, retrieval, E1135VAL
features, E1148source rules/examples/frequencies or old generatedcohort bodies.
All original partials, source identities and exposure/closure histories stand.

Exact pseudodata/bias/IPF/support/context/score/margin grid CLOSED, no new
strength/solver/init/context/outcome/subgroup/normalization rescue. Protocol/
decision inexperiments, qualification/registration/freeze indata/metadata,
all original fits/factors/counts/groups/draws/audit/seal inresults/E1149.
All artifacts/TEMP/localCPUinrepo, no install/cloud/push/publication/contact/
reset/redemption/purchase/wait/schedule. Original research objective continues.

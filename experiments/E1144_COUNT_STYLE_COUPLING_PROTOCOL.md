# E1144 — Fixed monotone count/style dependence with unchanged count marginal

31 October 2026 cycle9block5 BEFORE target reweighting or new effect scores.
TRAIN only, original 682ZL/1575IT lines,43/45 physical groups, fivefold models.
E1142 profiles A/B, common GLOBAL backoff20, fitting priors and E1128 mu frozen.
No refitting, original metadata, new labels, raw/image/protected sources or old
generated cohort bodies. E1142 original metadata semantic budget remains zero.

## Two complete group mechanisms

INDEPENDENT_STATE = original E1142 GROUP_STYLE + E1129 SHARED_WORD count law.
Lambda ~Gamma(shape2, rate beta=2/mu), K_i=3+Poisson(Lambda). Group class S~pi
independent of Lambda, same S for all lines. Conditional line spelling phi_S
is exactly frozen profile's CONT probability normalized for its word count.

MONOTONE_STATE uses the SAME marginal Gamma/count-vector law and same class
prior, but one fixed shared latent variable: choose low class L by smaller
FIT mean K from frozen profile c2 counts: 1 + (#SPACE/#EOS). Tie goes to A.
Every eligible fitting line contributes one EOS; require positive denominators.
This is an orientation only, not a fitted count mean or query-class feature.
Let q=pi_L. Find unit-rate shape2 quantile z with F_2(z)=q by exactly100
bisections, bracket[0,64], verify residual<=1e-13. Threshold t=z/beta. S=L iff
Lambda<=t, otherwise H. No reverse orientation, extra threshold/strength,
different marginal, profile, teacher or latent-state version after result.

Given complete count vector x_i=K_i-3, n lines, s=sum x, posterior Lambda is
Gamma(a=2+s,rate b=beta+n). w_L=F_a(b*t), w_H=1-w_L. Thus count probability
is EXACTLY old E1129 shared Gamma integral for both mechanisms; conditional
spelling is logsum_c[log w_c + sum_i log phi_c(line_i|K_i)] versus same with pi.
ALL observed counts and letters are charged; no uncharged best class, lambda
fit, supplied target label or word-length template. Keep both complete group
densities, count term, component sums, threshold/orientation and posterior logs.
Prior class and count-vector marginals are identical, as are conditional phi;
ONE-LINE COMPLETE-TEXT MARGINALS NEED NOT MATCH. Do not claim their identity or
equal expected positional statistic. New score does not establish C/D adequacy.

Reuse E1142 derived prediction LP/word-count records and group baseline density
receipts, not recompute/refit unchanged glyph models. Verify pinned manifests,
identity/source/fold/group/sourceindices and E1124/E1128/E1142 fit bindings.
Projection uses both component conditional LPs, K, n_gaps and source identity;
full prediction JSON decoding includes unused event details, no byte-selective
claim. Original metadata/projections/teacher frames NOT read. All groups incl
singletons/unknown query classes stay; no class-stratified target exploration.

## Primary comparison and fixed decision

Gain bits/group = [log P_MONOTONE(complete group)-log P_INDEPENDENT]/log2.
Primary equal physical-group mean, BOTH separate views; fixed2000 paired group
bootstrap draws/view, PCG64 seeds1144000+vi. Linear2.5/97.5 percentiles, all88
groups and4000draws preserved; fixed-score ranges not population CIs.

MONOTONE_COUNT_STYLE_CRITERION_MET iff mean>.10 bits/group AND lower bound>0
in BOTH views. This scale suits a single binary group-state association, whose
predictive contribution is limited to learning the group's class weights;
per-glyph margins would hide this specific group-level question. Secondary
equal-group bits/glyph and pooled bits/glyph descriptive only. Otherwise
MONOTONE_COUNT_STYLE_CRITERION_NOT_MET; retain every negative/mixed group and
view. No subgroup/pooled/one-view rescue or statistical-equivalence claim.
UNASSESSABLE on source/numerical/math/qualification/cap failure, originalpartials
retained; no original output rewrite/rerun/target-informed precision change.

## Necessary numerical qualification and independent audit

No new sampling primitive/native generations. Producer log-Gamma CDF:
for y<a+1 use positive lower-gamma series, cap10000 terms, relative increment
<=1e-15; logP=a logy-y-lgamma(a+1)+log(series). Else use finite Poisson prefix
logQ=-y+logsum_{j=0}^{a-1}(y^j/j!), complement via stable log1mexp. Require
0<y finite, positive integer a<=65536, log-weights normalization<=1e-12.
No probability floors/zeroing or renormalization of failed rows. Max10000
series terms/shape65536 are predeclared numerical bounds, never enlarged.

Auditor separately uses Decimal exp and finite Poisson prefix Q=e^-y sum,
P=1-Q, precision max(80,ceil(max(0,y+lgamma(a+1)-a logy)/log(10))+80) digits,
cap5000. This predetermined lower-bound rule preserves tiny P without using
producer results or target-dependent tuning. Independent unit-rate quantile
verification, exact count Gamma integral, scalar latent integration, identities,
orientation sufficient counts and NumPy index replay. Log density tolerance
1e-8 nats, statistic1e-10, quantile1e-13. Underflow/nonpositive Decimal tail,
cap/series/source failure is UNASSESSABLE, no higher precision rescue.

Source-free checks: analytic integer Gamma examples and tails versus Decimal;
quantile/prior conservation; finite normalized count-class joint table and count
marginal equality; opposed predictive fixtures; target-label/closed-source
guards; independent integration/accounting. Benchmark2000 invented groups each
implementation, a=82,y=65 and fixed synthetic LPs, no native model/data pilot.
Forecast=2s+3*seconds*88/2000 <=120s/phase, outputs88*25000+4000*88*16<=16MiB;
hard300s producer/auditor,16MiB. If infeasible park nativev1ABSENT, no new cost
implementation/auditor/nativepilot rescue. Freeze all helpers/tests/source reader
and qualification before first native target weight/effect. LocalCPU only.

Native partials honestly kept, per-fold/group checkpoints and source receipts.
After audit/report/plain-language interpretation/seal/records/state/localcommit,
cycle9block6 review then continue next justified cycle while actual account
remaining>~10%; check usage after thisblock/before expensive work. No cloud,
push/publication/contact/resets/purchase/wait/scheduling. No automatic extension
of any original exposure/source scope. A preparation-only failure is finite.

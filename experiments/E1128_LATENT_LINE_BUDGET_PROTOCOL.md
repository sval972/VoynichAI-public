# E1128 — Planned line extent in typed glyphs or word events?

31October2026. Cycle6block2, prospective before new count-marginal code, budget
fits or native contrasts. E1127closed, no mixture-weight/context/seed rescue.
Selection is20261031_CYCLE6_STOPPING_DECISION.md, at most three questions checked.

## Question, mechanisms and interpretive scope

E1124/E1125CONTis the strongest tested complete-line predictor. E1126shows that
its free selected lines are too long and repeat exact words too little; E1127's
existing wholeword mixture earns no predictive improvement. Compare two explicit
line-extent mechanisms while preserving the existing character process:

* GLYPH_BUDGET draws the intended number of typed EVAglyph codepoints, then draws
  a complete CONTline conditional on that amount and original≥3word eligibility.
* WORD_BUDGET instead draws the number of space-delimited word events, then draws
  a complete CONTline conditional on that amount. Counts≥3imply eligibility.
* CONTis the exact unchanged E1124line law conditional only on eligibility,
  with independently audited E1125normalizer, used as a strong baseline.

The two budgets use the SAMEfixed distributional family, one fitted mean each,
same training populations and unchanged character parameters. They predict
different full glyph/space/ending probabilities and different joint count/length
behavior. This is more discriminating than correcting a geometric mean alone.
Typed glyph amount is NOT physical ink width; a space-delimited unit is NOT an
established linguistic word. These are statistical production laws, not historical
claims, translations or models of every manuscript line. No novelty assumed.

## Data, fitting and full probability contract

Only sealed E1122derivedTRAIN stream/cut/identity records, E1124CONTmodel/full
scores, E1125eligibility masses and completed constraints E1126/E1127. All2257
eligible lines, originalfivephysical-groupfolds, separate ZL_EVA/IT_EVAwitnesses.
No rawE030/corpuscache, image, VAL/FINAL/providerTEST, closed sourcebody/private
pipeline or E1117unit. Source/count audits reused byhash, no new bodypass.

For each other-fold fitting population and amount M (typedglyph L or word K),
fit μ=mean(M-3)exactly as a Fraction. Require μ>0; otherwise preserve an
UNASSESSABLE support failure, no dropped fold or smoothing repair. For X=M-3≥0,
the budget PMF is fixed NB2(X)=(X+1)p²(1-p)^X, p=2/(2+μ). It is the sum of
two independent geometric-excess amounts. Shape2is fixed BEFORE outcomes, not
estimated or selected. Both have mean amount3+μ. No other shape, smoothing,
mixture, paragraph, section, writer or metadata covariate is tried.

Character counts/rows/SPACE/EOS restrictions remain exactly E1124. No new
spelling/character fit. Budget means are NEW TRAINfits, recorded explicitly;
only otherfold lines enter them, with complete source indices/groups/bindings.
Do not describe the new study as entirely unfitted or as pristine confirmation.

Let E={at least3words}, P0 be frozen CONT, B be L orK. Then

  P_B(line given E)=P0(line given E) * NB2(B(line)-3)/P0(B(line) given E).

Each is a proper distribution on all eligible nonempty lines: draw its latent
amount from the charged NB2prior, then use the corresponding normalized CONT
conditional. The realized target amount is used for likelihood evaluation, not
supplied as an oracle to the overall generative law. No target firstword, length,
count, unspaced glyphs or boundary mask conditions the uncharged model. No new
generation is assessed here; conditional-sampling existence follows from positive
P0support, not a claim that every physical writing choice was reconstructed.

## Required count marginals and finite calculations

All first/row probabilities use qualified exact rational instruments; numerical
kernels use fixed NumPy doubles. After a glyph context(a,b), b in25glyphs and
a in START,SPACE,25glyphs, construct675states. Qemits another glyph withoutSPACE;
Rcrosses SPACE then its forced nextglyph into one of25(SPACE,u)states; e is EOS.
Using one solve of I-Qagainst[e,R], obtain exact infinite-withinword absorption
probabilities numerically. From original first-glyph weights, obtain first-word
EOSmass t0 and transition vector r0. Restrict later starts to(SPACE,u)to obtain
25x25word-boundary kernel B and termination vector t. Then

  P0(K=1)=t0; P0(K=k≥2)=r0 B^(k-2)t.

Positive EOSensures proper absorption. Require rowmass t+B1=1 and
t0+sum(r0)=1 within1e-11. P0(E)=r0 B1 must match frozen E1125mass within1e-11.
Use scaled nonnegative vector recurrence for stable count logprobabilities,
never renormalize a finite queried count array into a new distribution.

For P0(L=l,E), propagate probability by number of emitted glyphs over rendered
contexts and SPACEcount cappedat2. Direct nextglyph leaves that count unchanged;
SPACEthenforcednextglyph increments it. At lengthl, only EOSwithcappedcount2
contributes. Sum ALLalphabetstrings/masks, not the actual target glyphsequence.
This positive forward coefficient recurrence gives each glyph-count mass.
Divide BOTH marginal families by the SAME P0(E)to obtain selected-population
amount probabilities. Any finite queried prefix mass must not exceed P0(E).

Computing to the largest requested target amount is an evaluation cache, not
pruning the generative support or conditioning on an actual count without charge.
No maximumwordlength/path pruning, target spelling/length fit or resplitting.
Save kernels, queried coefficients, old eligibilitymass, new exact budget means/
p, fitting/evaluation source indices and all densities before aggregate reports.

Independent audit uses separate exact row equations. Compute word absorption
by forward propagation until maximum remaining mass perstart≤1e-15, fixed
100000step/900s cap; mass conservation≤1e-11. Use a separate log-space recurrence
for queried Kprobabilities. Compute glyph-count coefficients BACKWARD by remaining
glyphs and required SPACEstate, rather than production's forward emitted-glyph
coefficient recursion. Count logprobabilities/fullscores≤1e-9, event/kernelfactors
≤1e-11, no post-native tolerance/support/row repair. Preserve failed/partial output.

## Frozen outcomes and decomposition

Primary target is the COMPLETEeligibleline, natural unit bits/line for this line
stopping question. Compute mean perline within physicalgroup, then equal groups.
Also show pooled and peroriginalglyph losses/gains without replacing the primary.
Positive G_over_Wfavors glyphbudget, G_over_CONTandW_over_CONTfavor each budget
overbaseline. Perline/group/pooled/paired draw,

  G_over_W = G_over_CONT - W_over_CONT,

and every full-line gain equals its corresponding charged budget logdensity
ratio. Save all original and reweighted full-line probabilities, all exact amount
targets and every group/fold/negative contribution. No new spelling likelihood
or semantic gain is claimed from a count-marginal replacement.

2000paired wholephysical-group fixed-score draws/view, Random(1128), same draws
for all contrasts. Ranges omit refitting/adaptive selection uncertainty.
GLYPH_BUDGET_JOINT_ADVANTAGE if G_over_WANDG_over_CONT equal-group points>.05bits/
line and both lower2.5%ranges>0 in BOTH witnesses. WORD_BUDGET_JOINT_ADVANTAGE if
W_over_GANDW_over_CONT points>.05/lower>0 BOTH (equivalently G_over_W<-.05 with
upper<0). Otherwise NO_JOINT_BUDGET_WINNER. These algebraically related outcomes
are mutually exclusive, not independent corroborations. Both budgetscould improve
CONTwithoutclearseparation; retain that outcome without replacing the frozen rule.

A positive prioritizes that typed-extent construction amongtheseversions, not
physicalpressure, actual semantic words, language or historical causation. A
negative closes the fixed pair without a shape/mean/seed/context search. E1126
generation results remain unchanged; no new recurrence or calibration acceptance
can be inferred solely from these full-line probabilities. Nextaction selected
from remaining physical/meaning/production uncertainty, not another budgetmenu.

## Qualification, resources and continuation

Freeze code/tests/auditor BEFORE native marginals and budget fits. Source-free
checks: exact rational toy word-absorption/count probabilities and Eidentity;
enumerate all tiny glyphstrings/spacemasks against both forward and backward
glyph-count coefficients; proper NB2mass/mean/geometric-stageidentity; no finite
coefficient renormalization; first/SPACE/EOSsupport; charged full-line identity,
bothwinner criteria/pairedconservation, source/foldisolation and target-fit refusal.
Reuse E1124/E1125row/count instruments, no new decoder/runtime stack or external
language challenge. Qualify only kernels needed for this native comparison.

CPUexpected<3minproducer/<3minaudit,900s/phase/32MiBnewoutputs, per-fold/line
checkpoint. Repository-local artifacts/TEMP, no installation/network/cloud. Notify
duration/storage/stopplan and check actualusage beforeexpensive/afterblock. Two
prep-only blocks force continue/park. Plain-language report, immutable results/
exposure, records/state/session/localcommit, then continue whileallowanceremains.
No push, publication/contact, creditpurchase/resetredemption/resetwait/scheduling.

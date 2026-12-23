# E1149 — Are class-specific context interactions needed beyond emission shifts?

31October2026 cycle10block5 BEFORE biasfit/nativeeffects. Existing derivedTRAIN
2257lines43ZL/45ITgroups/fivephysicalfolds. No newteacher/labels/originalmetadata,
nativeStolfigrammar/corpus/protected/image/oldgeneratedbodyreads.

## Exact baseline and composition-only rival

FULL_PROFILE=immutableE1142A/Bconditional CONTspelling likelihoods, samefixed
pi_A and oneintegratedhiddenclassperoriginalgroup. Its original parameters,
probabilities and proper groupdensity MUSTreconstruct within1e-8nats.

EMISSION_MAIN_EFFECT starts from SAMEoriginalE1124GLOBALmodel for thatfittingfold.
Outcomes are originalalphabet inclSPACE plusEOS, no new units. Class c's source
counts are ONLYstoredE1142profilec2counts, withGLOBALc2rowtotals andcommonc0 for
prior. No originalmetadata/projections/teacher/groupclassification read.

Let C_c(h,u) be frozenclassc2eventcounts, n_global(h) originalGLOBALc2rowtotal,
N_global=sum_h n_global(h). Legalbase b_h(u) is originalGLOBALFrozenRows.row(h),
except (START,START) uses its normalizedfirstglyphdistribution. Thus initial
and afterSPACE support onlyglyphs, allotherrows have glyphs/SPACE/EOS. Require
allclassevents legal andcontexts inGLOBAL; preserveunknownfittingclassgroups in
GLOBALbase, not force them into c. Sourceclasscounts are not newworddictionary.

Fixedpseudodata D(h,u)=C_c(h,u)+20*n_global(h)/N_global*b_h(u), totalpseudo20.
Fit a constantlogbias theta_u (gauge theta_EOS=0),
 q_c(u|h)=b_h(u)*exp(theta_u)/sum_v b_h(v)*exp(theta_v).
Samebias acrossEVERYcontext and initialrow. This preservesGLOBALcontext odds
interactions: for any legalu,v, log(q_c(u|h)/q_c(v|h))−log(b_h(u)/b_h(v))
=theta_u−theta_v, independentofh. Fullprofile neednot satisfythatrestriction.

Maximize sum_hu D(h,u)*logq_c(u|h), a concave conditionalmultinomialobjective.
Onlyclassrowtotals n_c(h) and outcome totals T_c(u) determine its bias optimum;
the full classcontext×outcome associations are not freeparameters. Pseudodata
keepspositiveconnected support. Fitby iterativeproportionalfitting fromtheta0:
rowtable n_h*b_h, alternate columnscaling to T_u and rowscaling ton_h;
accumulatecolumnlogmultipliers, subtractEOSgauge. Stopwhenmaxabscolumnmargin
residual<=1e-8 ANDmaxgaugedlogcolumnupdate<=1e-5. Max10000iterations, abs(theta)
<=40, no clipping/jitter/alternateinit/solver/strength/earlystop afterfailure.
Store sourceintegerrow/columnmargins, priorweights, allbiases, iterations/checks.
Freeze resulting exp(theta) as exact Fractionfromfloat values for positive
normalized causalrows. No changingGLOBALprofile/backoff/initial tables.

This fits a new lowdimensional rival, NOTnewfullprofiles or labels. It is an
optimum for this fixed smoothedRAWtransition objective, not claimedglobally
optimal for the final classmixture conditionalcount score. No family-wide
composition exclusion fromone smoothedestimator. Pseudomass20fixed once, no grid.

Each newclassline phi_c(line|K)=properrawcausalrowprob/P_c(K) with itsOWNwordcount
normalizer fromqualifiedConditionalWordSamplerarrays. SPACE/EOSrenormalization
cannotbeignored. EXACTsameoldE1129SHAREDWORDcountdensity/mean/shape/scope charged
in bothmodels; observedKnotfree. TargetK<=64 aspreviousprofilequalification,
no expansion/drop. Newgroupconditionalspelling=sum_c pi_c prod_linesphi_c,
integratednotMAP; fixedfitpriorpi inboth. Same classlifetime, but individual
line/page marginals NEEDNOTmatch. No newpage/groupreset/coupling model.

## Primary fixed comparison and outcomes

Gain FULLoverEMISSION_MAIN_EFFECT bits/originalglyph, equalphysicalgroupmean.
All43/45groups, negativecases/unknownqueryclasses/singletons retained.
2000pairedwhole-groupbootstrapdraws/view, PCG64seeds1149000+vi, sortedoriginal
groups, linear2.5/97.5percentiles,4000draws total. Fixed-score ranges, notCIs.

CONTEXT_SPECIFIC_PROFILE_ADVANTAGE iffmean>.005bits/glyph ANDlower>0 BOTHviews.
EMISSION_MAIN_EFFECT_ADVANTAGE iffmean<−.005 ANDupper<0 BOTHviews.
ElseUNRESOLVED_AT_REGISTERED_MARGIN. Opposeddirections preregistered, no choosing
secondary afterresult. Pooledbits/glyph/TILToverGLOBAL descriptiveonly, no oneview/
subgroup/context/outcome/negativecase/normalization rescue. No language/causal
writer/topic/grammar/meaning/surfaceadequacy/certifiedbreakthrough implication.

## Necessary qualification, audit, cost and fixed failure policy

Reuse7qualifiedword/count/samplerchecks. Newfinitechecks: constantbiasidentity;
positivelegalrow/initial normalization and context-invariantodds; knownmarginal
IPFoptimum/monotoneobjective+sourcecountreconstruction; independentoriginalrow
arrays/rawscore/countnormalizer equivalence; completeclassmixture/accounting
andopposedprimaryfixtures; frozeninput/sourceguards. No new samplerprimitive.

Auditor reconstructsfitrow/columnsourcecounts independently, verifies fitted
marginstationarity<=1e-8 andconstantbias/gauge/support, thenUSESfrozenexactbias
for independentoriginalGLOBALrows, rawfactors, tiltedarraywordnormalizers via
oldNeumannoracle, completegroup/countmixture/oldbaseline, allbootstrapindices/
draws/criteria. Gradientstationarity ofconcaveobjective is numericalfit evidence,
not exactarithmeticproof. No independentlyre-fitted floatingbias substitutes
for theactual frozen model. Density1e-8nats/statistics1e-10/rowprob1e-12;
Neumann10000iterations/1e-14rhs unchanged. Everyfit/line/fold/group checkpoint
andoriginalactivepartial retained, no rerun/drop/backfill/tolerance/cap/model
or solver repair. Math/source/NumPysharedlimits explicitly stated.

Sourcefreequalification uses old80invented25glyphlines/even-oddclassfixture
only. Perimplementation TENtwo-class fit/kernel maxK64 builds, then2000invented
two-class full-line scores atK8,40glyphs. Forecast1.5*(buildseconds+
scoreseconds*2257/2000)<=750s/phase. Output2257*13000+500000<=32MiB;
hard900sproducer/auditor32MiB. Auditor verifiesproducer'sinventedweights/fit
margins; no native model/source pilot. Failureparksnativev1ABSENT, no alternate
costdimension/auditor/implementation/solver/strength/cap rescue. Freezeallcode/
tests afterqualification beforefirstnativefittingmargins or effects.

OnlyoriginalderivedTRAIN identities/lines, frozenE1142classc2parameters/prior/
LPs/baselines, E1124GLOBALsnapshot/E1128mu/E1129density metadata. JSONdecoding
includes unusedoldfitdescriptors/eventdetails; no byte-selectiveclaim. No new
E1142metadata/projection/teacher read, budget2/2CLOSED0. E1148cachedsourceclasses/
rules/examples/frequenciesNOTINPUT; featuresderiveonlyfromtheoldfullalphabet.
No raw/private/processedcorpus/protectedVAL/FINAL/providerTEST/STA/images/
E1135VALfeatures/retrieval/source/page/wordwrap/cache orclosedprofilefitrescue.

Allartifacts/TEMP/localCPUinrepo; notifylongphases/usagebeforeandafter. No new
install/GPU/cloud/push/publication/contact/reset/redemption/purchase/wait/
schedule. Afterverify/plainlanguage/report/seal/records/state/localcommit,
cycle10block6reviewthenCONTINUEnextjustifiedresearch while actualremaining>~10%.
Onefailedexperiment/notreadybranch/block/report/commit isnotstoppingcondition.

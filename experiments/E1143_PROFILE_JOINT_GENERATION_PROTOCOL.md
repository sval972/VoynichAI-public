# E1143 — Joint recurrence and onset calibration of frozen profile generators

31October2026 cycle9block4 BEFOREnewcohorts. Fittedmodels immutableE1142;
no newfit/metadataread/source/parameter/givensoriginalwordlength/firstwordoracle.
SameTRAIN682ZL/1575ITlineopportunities/43/45groups/fivefolds, witnesses separate.

## Exact free generators and paired counts

For eachview/fold use E1142fit.json.gz componenthierarchicalsnapshotsA/B andπ_A,
verifiedbyE1142manifest; verifyoriginalfit/evaluation sourceindices andsource
bindings against unchangedE1124/E1128metadata. Use old E1128WORDpositiveμ/shape2.
OriginalE007source/projection/teacherlabels NOTread. No truequeryL provided.

Eachoriginalgroup gets commonFRESHλ~Gamma(2,μ/2), then EACHlineK=3+Poisson(λ).
Precompute thiscountvector using dedicatedcountRNG, store λ/K/identities/state.
Bothrivals receive thisGENERATEDvector; no actualK/N/G/template fed. Thispairs
theircountnoise withoutchanging either marginal oritsproperjointcountdensity.

GROUP_STYLE: sampleclassS~πONCEpergroup, generate eachline independently from
frozenCONTprofileS conditionalgeneratedK. IID_STYLE: redrawclass~πperline, same
conditionalprofilelaw. Use unchangedConditionalWordSampler for ALLglyphs,
firstword, wordlengths/cuts/EOS. Countstateindependentofstyle inbothmodels.
Classpriorprobabilitycharged once/perline respectively; no suppliedbestclass.
PositiveE1142properjointscore isnot assumedtoimply anynewgenerativepass.

NumPyPCG64 COUNTseed1143000+1000000vi+1000fold+rep;
GROUPstyle/spellingseed1243000+1000000vi+1000fold+rep;
IIDstyle/spellingseed1343000+1000000vi+1000fold+rep.
vi0ZL/1IT,fold0..4,rep0..38. Groupslexical/source_indexwithin group.
CountRNGdrawgroupGamma thenperlinePoisson first, allcounts beforeanyspelling.
GROUPstyleRNGone random()<float(exactπ_A) atgroupstart, thenprofile sampler;
IIDstyleRNGone suchdraw eachline beforeprofile sampler. Distinctstreams/no
seedselection. OriginalCDF/eventorder unchanged. Count/profileRNGstates saved.

Save BOTHprofile conditionaldensities of EACHgeneratedstring, sampledclass/
prior/conditionaltrace, commoncounts, originalidentity/bindings. Marginalcomplete
generatedgroupdensity uses integratedclasslaw (GROUPorIID) plus originalshared
countmass. Sampledclass trajectorydensity is not substituted for thatmarginal;
verify marginal>=chosenclasspath within1e−8. Sharedcountmass from qualified
nb_log prequentialGamma-Poisson; auditindependentexactintegralformula.

SampledK>256/eventcount>4096/numerical/sourcefailure =>originalpartial and
overallUNASSESSABLE, no redraw/drop/restart/backfill/cap/tolerance/seed/source/
model repair. Bothmodels own ALLletters/amounts. New176046modelstrings/88023
pairedopportunities/390pairedcohort checkpoints ifcomplete; retainALL39cohorts.

## Fixed observations, two checks and interpretation

ObservedC exactlyE1126: equalphysicalgroupmean across42ZL/44IT>=2linegroups of
equalwordpairsacrossdifferentlines/allcrosslinepairs. Singleton1each Cundefined,
retainedsecondarycounts. ObservedD exactlyE1141: firstwordlength−within-line
INTERIORmean excludingLAST, average lineswithingroup thenALL43/45groups equally.
Freshcompute fromsealedE1122originals andverifyexactoldobservedaggregatehashes;
NOoldgeneratedbody access. TypedEVAunits/wordboundaries notphysical/languageclaims.

Both countpairing models musthaveEXACTsamelineopportunities/Kvector/groupwords/
crosslinepair denominators ineachcohort. Glyphinventories/lengths NOTheldsame
betweenmodels orobserved. Reportallgroupcases/newdescriptivecounts/R; no rescue.

Eachmodel/view/observable uses39cohortlinear2.5/97.5quantiles andmedian.
UNDER ifobservation>upper ANDobs−median>margin; OVERsymmetric; elseNOT_FLAGGED.
Margins .001C and.10D unchanged. Reportall8flags/fullvalues/pointgaps/envelopes.
Primary GROUP_JOINT_CALIBRATION_CRITERION_MET onlyifobservedGROUPCANDD lie
INSIDEtheirclosedenvelopes ANDabsoluteobs−median<=correspondingmargin, BOTHviews.
Otherwise GROUP_JOINT_CALIBRATION_CRITERION_NOT_MET. Positivecriteria stronger
than nofalsificationflag, stillnotstatisticalequivalence/acceptance/meaning.

SeparateRECURRENCE_PROFILE_CONTRAST_SUPPORTED onlyifGROUP_CNOT_FLAGGEDbothviews,
IID_CUNDERbothviews, GROUPmedianC>IIDmedianCbothviews; elsecontrastNOT_MET.
ThisdoesnotrescuejointDfailure. IfCimprovesbutDmisses, recordpartialconstraint
coverage andremainingonsetproblem. Ifbothpass, retainnovelty/adaptiveTRAIN/
relatedwitness/independentconfirmationlimits. Dexpectationsamefromsameone-line
marginals, butcohortvariance/median maydiffer. No monotonicCtheoremassumed.

No end/lengthbucket/marker/role/labelsubset/weight/metric/threshold orsampling
variant afteroutcome. No newprofile/firstwordbudget/initial/c2/smoothing/Gamma/
cache/prefix/closedconditional rescue. EarlierGLOBAL/ONSETfailures remain.

## Qualification, independent replay, cost and source limits

Reuse7sourcefreequalifiedword/count/samplerchecks. Newfiniteclassenumeration
proves sameone-linemarginals/expectedD withdifferentC onexplicitteacher; exact
countpairing/state-lifetime andopposedjointcriterionfixtures; properintegrated
classdensity/sampledtrajectorybound/countintegral and source-identityguards.
Freezeallcode/tests before firstnativepair, scientificcorrectness not a new
genericdecoder/runtime/languagechallenge. No actualmodel/sourcepilot forcost.

Conservativecostbase=2*originalE1131forecast199.40086233877952+
max(E1142TENtwo-componentkernelbuildseconds producer/auditor), plus
1.5*newhelper4000inventedpairseconds*88023/4000. Must<=750s, outputforecast
176046*650bytes<=128MiB. Failureparks nativev1ABSENT/no cheaperauditor/nativepilot
orfastimplementationrescue. Hard900sproduction/900saudit/128MiB, percohort/fold
checkpoints; notifyruntime/storage/stopplan andactualusagebeforelongphase.

AuditorreconstructscountΓ/Poisson streams, sampledclass/RNGstates andallstrings
using unchangedindependentSamplingOracle perprofile. Bothprofiledirectdensities,
integratedvsclasspath/countintegral, originalopportunities/Kpairing, exactwordbag
pairC andrationalD/group/cohort/quantile/flags/criteria checked. Density1e−8nats/
transition1e−10/statistic1e−10, oldNeumann10000steps/1e−14rhsrelative unchanged.
Sharedsource/math/randomlibrarylimits explicit, notindependentpaleography.

OnlyE1122derivedTRAINoriginals, frozenE1142componentfitfiles/π/sourcebindings,
E1124/E1128countmetadata, qualifiedcode/costreceipts andE1126/E1141observed
aggregates. Metadataoriginal/projection/teacherframes andclosedgeneratedcohorts,
raw/processed/private/protectedVAL/FINAL/providerTEST/STA/images/retrieval/
E1135VALfeatures CLOSED/NOTINPUT. E1142metadatascope2consumed0unchanged.

Allartifacts/TEMPinside repo/localCPU, no install/GPU/cloud/push/contact/
publication/reset/purchase/redemption/wait/schedule. Afterverification/plain-
language report/seal/records/state/session/localcommit, undertake nextjustified
science whileallowanceremains; no stopatblock/report/review. Two-prepblocklimit.

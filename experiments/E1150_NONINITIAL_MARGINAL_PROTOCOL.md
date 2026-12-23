# E1150 — Context-profile advantage when the first word is unobserved

31October2026 cycle11block1 BEFORE newmarginal scores. FROZENmodels E1142FULL
and E1149EMISSION, sameclassprior/groupcoupling/E1129counts. No newfitting,
metadata/teacher/labels/sourcegrammar/protected/image/oldgeneratedbodyaccess.
Original2257TRAINlines/43ZL45ITgroups/fivefoldpartitions allretained.

## Observed-record marginal and exact competing predictions

Project eachoriginalTRAINline to all words AFTERfirstSPACE, tailTwithK−1words,
and totalK>=3. Actualfirstword, itsglyphlength/firstglyph/ending, previous-ybit
and originaltotalglyphcount are NOTpredictorinputs. Firstword can have any
length/spelling under eachfrozenclasslaw. Metricdenominator observedtailglyphs
only, notconditioningonthatlength. OriginalwordcountKstillcharged, not free.

For eachfrozenclass causalrowlaw and its qualifiedConditionalWordSampler,
r0[v]=first_vector @ absorb[firstSTARTglyphstates, SPACE_nextglyph_vcolumn].
This sums ALLpossible nonemptyfirstwords followedbySPACEandfirstglyphv.
It is an UNNORMALIZEDarrivalmass, sumr0=P(rawK>=2), notnewinitialdistribution.
Numerator(T)=r0[T0] * product unchangedrows along T1..EOS startingcontext
(SPACE,T0). Then phi_c(T|K)=Numerator(T)/ORIGINALclassP(rawK=K).
Because T hasK−1words, summing numeratoroverallT equalsP(rawK=K); phi is a
proper normalized observed-tail law. DoNOTrenormalize r0 or useP(K−1).

Same original E1129sharedGammaWORDcounts/allcountspergroup charged for both;
classintegratedONCEperoriginalphysicalgroup withimmutablefittingpi.
FULL/TILT individualtailmarginals neednotmatch. Sameoriginalclasscoupling,
counts/priors/sourceversions; only alreadyfittedspellingmodels differ.
This is a coarsened-data probability, NOTconditioningonactualfirstword,
bodypooledmodel, onlineprefixupdate, newrole/width/sourceclass/copy mechanism.
Marginalization is not causal ablation: unobservedinitial states can still
influence body through the causal law. Do not claiminitial-dependent causes
are excluded if body observations favor FULL.

Use existing E1122eligibleTRAINoriginals to projectT,K; do not open E1111VAL
records. Schemaavailability was learnedfromCODE ONLY. Frozenfits/priors/models
fromE1142/E1149; alloriginalotherfoldtrainingdisjointness/sourcebindings checked.
Recompute neither profiles norIPFbias. Existing full-path classLPs can verify
phi_c(T|K)>=phi_c(observedFULLline|K)within1e-8nats, but originalfirstword LP
is ONLYa sanitybound, notinput to projectedforecast. Keep all9028model/class/
linepathbound checks, including q-only/noninitialwords; no slot/body selection.

## Fixed primary, interpretation and failures

Primary FULLoverEMISSIONgainbits/OBSERVEDtailglyphs, equalphysicalgroupmean.
All43/45groups, negative/singleton/unknownqueryclass casesretained; samewholeline
counts/numberofselectedlineopportunities. Fixed2000pairedgroupbootstrap/view,
PCG64seeds1150000+vi, sortedgroups, linear2.5/97.5percentiles,4000draws. Ranges
are fixed-scoreuncertainty, notpopulationCIs. Pooledgain descriptiveonly.

CONTEXT_ADVANTAGE_IN_NONINITIAL_RECORDS iffmean>.005ANDlower>0 BOTHviews.
EMISSION_ADVANTAGE_IN_NONINITIAL_RECORDS iffmean<−.005ANDupper<0 BOTHviews.
ElseUNRESOLVED_IN_NONINITIAL_RECORDS. No oneview/subgroup/normalization/
prefixlength/marker/row/context/outcome/margin/firstword orresampling rescue.
Positiveis predictiveinformationinthisobservedprojection, notnewCurrierclass,
language/semantic evidence/physicalcause/fullgeneratoradequacy/certified
breakthrough. ReusedTRAIN/relatedviews/sourceprior/classlabels limitationsstand.

K<=64andoriginalalphabetunchanged. Source/array/count/partial/pathbound/
numerical/cost/time/outputfailure =>UNASSESSABLE, originalpartials retained,
no rerun/drop/backfill/alphabet/givens/cap/tolerance/model repair. Fullmodels
stayunchangedregardlessprojectionoutcome. No protectedtransportauthorizedhere.

## Necessary checks, independent audit and costs

Reuse7word/count/samplerchecks. Necessarynewsourcefreecontrols: analytic
IIDgeometricwordlaw gives phi_tail(T|K)=phi_old(T|K−1), with correctr0mass;
finite/exacttailnormalization and wrongnormalizer/start-indextraps; independent
denseversusoldforwardfirstwordabsorption, r0*B^(K−2)*t versuswordnormalizer;
marginal>=everyfullfirstwordpath/firstwordvalueabsence; classmixture/count
accounting and opposedprimaryfixtures; closedsource/schema guards.
No newamountsampler, inversefont/decoder, nativepilot or firstwordpredictionfit.

Independent auditor uses original-rowSamplingOracle plus existingCountOracle
forwardabsorption (old100000steps/tailmass1e-15cap) for r0, oldbackwardNeumann
10000steps/1e-14rhs forP(K). Produceruses olddenseabsorption. Verifyr0/endmass,
allrowevents/initialarrivalmass, exactoriginalidentities/projection/fitbias,
countintegral/fullgroupmixture, allpathbounds andbootstrapdraws/criteria.
Density1e-8nats/rowmass1e-10/statistic1e-10. Sharedsource/math/NumPy limits,
notindependenthistoricalwitness. Pixel/source/metadata scopes unchanged.

Sourcefreequalificationold80invented25glyphlines/evenoddclasses, models/bias
preparedonsyntheticdata ONLY; no native fit/effectpilot. Perphase TENfour-
class kernels(maxK64) includingfirstwordabsorption, then2000inventedlines of
4class tail scores at K8/7observedwords. Forecast1.5*(buildseconds+
scoreseconds*2257/2000)<=750s/phase. Outputforecast2257*26000+1000000<=64MiB;
hard900sproducer/auditor64MiB. Costfailureparksnativev1ABSENT/no fasterversion/
dimension/auditor/pilot/cohort/caprescue. Freezeallhelpers/tests/producers/auditor
afterqualification beforefirstnativeprojection score. Perfold/line/group
checkpoints and partialoriginals, notifylongphase/usagebeforeandafter.

Only E1122derivedTRAIN,E1124/E1128/E1129metadata,E1142classparams/prior/fullLPs,
E1149biasfits/fullLPs. JSONdecodeincludes unusedoldfitdescriptors/eventdetails,
no byte-selectiveclaim. E1142metadata/projection/teacher2/2CLOSED0; E1111/E1117/
E1135VALledgersCLOSED0/NOTINPUT. No raw/private/processedcorpus/protectedVAL/
FINAL/providerTEST/STA/images/E1135VALfeatures/E1148sourcegrammar/examples or
oldgeneratedcohortbodies. No newsourcehistory/retrieval/page required.

Allartifacts/TEMP/localCPUinrepo; no installs/GPU/cloud/push/publication/contact/
reset/redemption/purchase/wait/schedule. Afteraudit/plainlanguage/report/seal/
records/state/localcommit selectnextjustifiedactionwhileactualremaining>~10%.
Newprotectedprojectionwouldneedseparatenewprotocol/validauthority; original
exactcount-onlyapprovalnotexpandedbythisTRAINstudy. No stopatblock/report/commit.

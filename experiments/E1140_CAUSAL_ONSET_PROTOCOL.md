# E1140 — Does first-word production state improve proper joint text prediction?

31October2026 cycle9block1. Before newfit/code/scores. Same derivedTRAIN682ZL/
1575ITlines,43/45physicalgroups/fivefolds; witnesses/sourceidentities unchanged.
One explicit new causal spelling mechanism, not language/history attribution.

## Rivals and exact fitting constraints

GLOBAL_SHARED_WORD: exact E1129SHAREDcomplete-group law, unchangedE1124CONT
conditionalKspelling, oldcountmeans/shape/Gammareset/policies/sourcecounts.

ONSET_SHARED_WORD: SAMEproperjointcountdensity, replaceONLYconditionalKspelling
with FIRST/BODYcausalrolelaw. Firstglyphdistribution EXACTGLOBAL. RoleFIRST
for everyevent beforeandincluding firstemittedSPACE; roleBODY thereafter.
EOSbeforefirstSPACE isFIRST, afterisBODY. Context remains lasttwoemittedunits,
includingSTART/SPACE. No futurewordlength/K/G/initialwordoracle in spellinglaw.

On fittingfoldlines only, reconstruct originalGLOBALc0,c1,c2/eventtotal andverify
EXACToldE1124snapshot before anyrolefit. Split c2 emissions byrole above,
includingfirstglyph at(START,START), so c2FIRST+c2BODY equalsGLOBALc2 percell.
Do not refitc0/c1/backoff/initialfactor. For everyunitu in oldglyphs+SPACE+EOS,
p0=(10c0(u)+1)/(10n0+len(options)); p1=(c1(last,u)+20p0)/(n1+20);
pRole(u|h)=(c2Role(h,u)+20p1)/(n2Role(h)+20).
Use originalvalidSPACEconditioning: afterSPACE, glyphs only; otherwise glyphs/
SPACE/EOS. FirstglyphfactororiginalGLOBAL, not newlyestimated. No otherroles,
prefixlengths, contextorders, paragraphmarkers, weights or strength fit/search.
Report role/globaleventcounts/nonemptyrows andnegativegroups/capacitylimitations.

All rows positive; finitecontexts and EOSreachablewithin2events ensure proper
stopping. AfterFIRSTemitsSPACE, the nextglyph uses BODYrow(b,SPACE), notFIRST.
No observed targetspelling feeds fitting; class assignments dependonlypast.

## Conditional count normalization and proper complete-group score

For eachrole, overafterglyphstates(a,b), directglyphmatrixQRole; EOSvectorERole.
SPACE-jump RRole uses pRole(SPACE|a,b)*pBODY(u|b,SPACE), includingFIRSTexit.
Only BODYrepeats. Reuse qualified E1131ConditionalWordSampler.setup for the
two finiteabsorption solves: (I−QRole)^−1[ERole,RRole].

BODYwordharmonics H_B(1)=(I−QB)^−1EB;
H_B(k)=(I−QB)^−1 RB * H_B(k−1)[SPACE,u].
FIRSTH_F(1)=(I−QF)^−1EF;
H_F(k>=2)=(I−QF)^−1 RF * H_B(k−1)[SPACE,u].
ZRole(K)=sum_u GLOBALfirst(u)*H_F(K)[START,u]. Use scaledpositiveharmonics as
E1131 to avoid underflow. PRole(line|K)=rawcausalrolelineprobability/ZRole(K).
Allwordlengths/glyphs/spaces/firstword remain predicted. Internal queriedK is
an outcomecharged by the SAME oldsharedcountlaw, never a freeoracle tooveralllaw.

NewfullgroupLP=oldSHAREDfullLP + sum_lines(rawRoleLP−logZRole(K))
 − oldconditional_character_LP. Verify oldbaseline spelling exactly from old
GLOBALkernel/rowproducts; countdensityunchanged andcancelsONLYincontrasts.
No selectionmass loophole: oldWORDlaw generatesK>=3; eachconditionalspellingsum1.
No raw-continuous count/eligibility comparison substituted for strongestbaseline.

Primaryequalphysicalgroupmean gainbits peroriginalglyph: require>.01 andfixed
2000pairedwhole-group bootstraplower2.5%>0 BOTHviews. PCG64seeds1140000+vi,
sortedgroups/shape(2000,n),linearquantiles; reportpooled/negativegroups/allcases/
allpaired draws. Pass CAUSAL_ONSET_PREDICTIVE_ADVANTAGE, elseONSET_CRITERION_NOT_MET.
Decompose rawFIRSTeventgain+rawBODYeventgain−countnormalizerdifference=total,
includingcommoninitialfactoridentity. Componentsdescriptive, no rescuedprimary.
No generator/recurrenceadequacy/physicalunit/meaning claim from scorealone.

## Scientific correctness, bounded cost and independent audit

Before native: causalFIRST/BODYeventtiming/firstSPACEhandoff; splitcounts sum
oldGLOBAL; fittingfoldisolation/unchangedinitial&backoff; exactrow/validSPACE
normalization/positiveEOS; finiteinventedline countmasses and independentbounded
forward/Neumann sums; equal-role collapse toGLOBAL for ALLtinyK/strings; proper
conditionalwordmass/telescoping; opposedpredictivefixtures/fullgroup/countcancel/
componentaccounting/negativecases/bootstrap weighting andstrictdecision.

Sourcefreecostgate before codefreeze/native: TENproductionandTENaudit two-role
kernels on fixed25glyphpositiveinventedrows/maxK64, plus2000inventedcomplete
40glyph/8wordlines scored perimplementation; phaseforecast1.5*(tenkernel_seconds
+score_seconds*2257/2000)<=750s each/outputforecast<=32MiB. Same implementation,
no nativepilot/cheaperauditor/role/dimensioncap rescue afterfailure. NativeK<=64
(alllinesmustmeetcap, no dropping), hard900s/phase/32MiBnewoutputs. Perline/fold/
group checkpoints; preserve any originalpartial, no restart/backfill/tolerance/
source/model/seed repair. Nativefit only aftertests/qualifiedcost/codefreeze.

Auditor independently recounts originalfittingstreams/roles, exactFractionglobal
lowerorderbackoff/roleprobabilities, checks allnewcountsnapshots/sourceidentities/
initials; reconstructs wordharmonics with original-row Neumann iteration, not
productionlinear solve. Fixed10000iterations, contractiontail<=1e−14*rhsmax,
scaledpositivity, countlogagreement1e−9nats; allcurrentevent/finaldensity/group
andcomponentaccounting (1e−9line/1e−8group), gain/bootstrap1e−10. Conditionalmass
qualified via tinyenumeration/tails, no changeofthreshold onnativefailure.
Everynewfullgroup/countidentity/4000pairedresamples independentlychecked.
Sharedsources/math/libraries remain, not externalpaleographic review.

## Inputs, protections and continuation

Only E1122sealedderivedTRAINoriginals, E1124snapshots/evaluations, E1128kernel/
E1129group-baseline metadata/results and qualified E1131sampler/CountOracle/
Neumann instruments, completedpositional/strategyreports. No rawE030/private/
protectedVAL/FINAL/providerTEST/STA/image/retrieval/E1135VALinputs orfeaturedesign.
No E1139qualifier/launcher, no reset/shape/count/cache/prefix/conditionalgrid rescue.

ExpectedlocalCPUminutes/storage<32MiB, notify/checkactualusage beforelongphase,
observeexistinghandle not rerunontimeout. Allartifacts/TEMPinside repo; no installs/
GPU/cloud/push/contact/publication/reset/redemption/wait/schedule. Afteraudit,
plain-language report/seal/records/state/session/localcommit, selectnextjustified
science whileallowanceremains. Atmosttwo prep-onlyblocks thenexecuteorpark.

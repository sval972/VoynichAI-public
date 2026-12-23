# E1139 — Recurrence given total glyph and word amounts, not content

31October2026 cycle8block5, before newcode/cohorts. One CONT law givenN,K,
NOTfree completegeneration. Alloriginal682ZL/1575ITderivedTRAIN lines/43/45groups/
fivefolds retained, witnesses separate. Prior reports in boundeddecision.

## Exact law and new scientific decision

Supply only N=len(original unspaced glyphstream), K=1+originalcutcount. Generate
ALLletters, firstglyph, completewordlengths/spellings andcutpositions using the
originalE1124CONTlaw conditional on these TWOtotals. Actual glyphs, inventory,
firstword, individual lengths, templates and Gorder NOT samplerinputs. No newfit,
alphabet/context/smoothing/countprior/wordmemory. E1132Kgiven law with Nalsoheld,
so original independent/sharedamount priors cancel. This cannot repairfree models.

Let a range (<START>,SPACE,glyphs), b,u range glyphalphabet A. Frozenp(u|a,b),
pSpace(a,b), pEOS(a,b), afterSpace(u|b)=p(u|b,SPACE). For remaining r glyphs and
q spaces after an already emitted glyph, F[0,0,a,b]=pEOS(a,b), F[0,q>0]=0.

F[r,q,a,b]=sum_u p(u|a,b)*F[r−1,q,b,u]
 + 1(q>0)*pSpace(a,b)*sum_u afterSpace(u|b)*F[r−1,q−1,SPACE,u].

F=0 for impossible q>r. Firstglyph has weights originalfirst(u)*
F[N−1,K−1,<START>,u]; their sum Z(N,K)=P_CONT(N,K). Drawfirstglyph then each
next combined event DIRECTglyphs in originalalphabetorder followed by
SPACE+glyphs in thatorder, with the above continuationweights. No earlyEOS,
terminalEOS forced only after r=q=0 and remains charged in probability.
q/K/Nexact, nonemptywords guaranteed. Traceconditionaldensity MUSTmatch direct
originalCONTline logprobability−logZ within1e−9nats.

Producer uses dense (r,q,a,b)float64 tensors and contractions from qualified
FrozenRows. Independent oracle reconstructs originalcontextdictionary rows with
different contextindexorder and separate percontext vector reductions, then
direct original-row density checks and independent RNG/string/cohort replay.
Nonnegative sums/no cancellation; all legallypositive continuationmasses and
samplingbranches positivefinite, impossible counts exactly0. Nonfinite/zero
legalmass or transitionnormalization residual>1e−10/density>1e−9=>originalpartial,
no clipping/logfloor/redistribution/seed/model/tolerance repair.

## Qualification and frozen resource bounds

Before native, exhaustive tiny allN/K string enumeration includingEOS/SPACE,
normalizer sums/conditionalprobability, independenttensor/context recursions,
firstglyph/forcedcounts/rarepositivecases, exactN/K/render/count/glyphamount
conservation, targetcontent noninput, trace/directdensity, opposedcollision
fixtures/sourceidentity/splitguards. Sourcefree costs: TENkernelbuilds per
implementation at fixedN256/K64 using invented25glyphpositivevalidspacerows;
2000draws each implementation atN45/K8 (4000total), forecastperphase
1.5*(tenbuilds_seconds+draw_seconds*88023/2000)<=750s. Outputforecast<=128MiB.
Failureparks nativev1ABSENT, no fasterimplementation/nativepilot rescue.

NativeallowedN<=256/K<=64 and N+K−1<=4096; everyline mustmeetthesequalified
dimensions or ENTIREscopeUNASSESSABLE, no exclusions/expansion. Precomputeeach
fold only up tomaxsuppliedN,K inthatfold, no targetlettersused forDPdimensions.
Hard900sproduction/900saudit/128MiBnewoutputs; checkpoint everycohort/fold.
Freeze allsampler/auditor/tests/sourcebindings afterqualification BEFOREnative.
Budget/dimension/numericalfailure preserves originalpartial, no restart/backfill.

## Frozen sampling and outcome

39completecohorts/view, originalsource_indexorder withinfold0..4. Pythonrandom
seed1139000+1000000vi+1000fold+rep, vi0ZL/1IT, rep0..38. ExactlyONErandom() per
emittedglyph includingfirst/forcedsteps. Float64weights/cumulative sum, choose
first CDF greaterthan u*total; never redraw. Stateorderproducerasabove, auditor
different indexorder muststilluse same alphabet/eventorder/randomconsumption.
Emitcomplete spacedline/firstglyph/N,Kgivens/density/trace/mass/sourcebindings/
terminalRNGstate. 88023lines/390checkpoints ifcomplete.

Primary E1126equalgroupC over42ZL44ITmultilinegroups; singleton1each Cundefined
retained. Everygroup lines/words/totalglyphs/allpairs EXACTobserved eachcohort.
Same39cohort2.5/97.5envelopes and .001observed−medianmargin flags UNDER/OVER/
NOT_FLAGGED_BY_THIS_CHECK; sameUNDER/OVERbothviews namedSAME_DIRECTION_MISMATCH.
Allcohorts/groups/negativecases/descriptiveRretained, no secondaryendpoint/
pooled/threshold/firstword/individualwordlength rescue. IfstillUNDER, BOTHamount
calibration alone cannot explain this frozen spellingfailure; not allamount/
local/copying/language rejection. Ifnotflagged, limited conditionalcompatibility,
not acceptedgenerator/physicalwords/decipherment/causalmechanism. AdaptiveTRAIN/
relatedviews/priorart remain; no certifiedbreakthrough fromthisdiagnosticalone.

## Sources, audit and continuation

Only checksum-bound E1122derivedTRAINidentities/counts forN,K andobservedC,
E1124excluded-foldmodels, E1126observedcollision/qualifiedoracle, completed
E1132/E1136/E1137/E1138reports forpremise. No raw/private/protectedVAL/FINAL/
providerTEST/STA/images/retrieval/E1135VALinputs orfeaturedesign. Qualified
originals preserved; no E1120v1launcher, oldsourcebudget orclosedgrid reopening.

Independent auditreplays allnorms/sourcecounts/masks/strings/densities/RNGstates,
directoriginalrowprobabilities, allcohort/groupconstraints andoutcomeflags;
scientific independence limited bycommon source/math/library definitions.
Notifyexpectedruntime/storage/stopplan/checkactualusage beforelongstage, never
restartonobserver timeout. AllTEMP/artifactsinside repo, localCPU/no installs/
GPU/cloud/push/contact/publication/reset/redemption/wait/schedule. Finishreport/
seal/records/state/session/localcommit then cycle8block6strategyreview; review
is not a stopcondition, continue justifiedresearch whileallowanceremains.

# E1136 — Wholeword recurrence conditional on original glyphs and counts

31October2026 cycle8block2. Prospective before newmask-sampling code/native draws.
This is explicitly conditional on BOTH unspaced glyphstring G and original word
count K. It does NOTgenerate text freely, predict G/K, repair E1131/E1132, certify
wordboundaries or read meanings. No protected/source/image access or newfit.

## Exact rivals, controls and scientific decision

CONT_CUT: unchanged E1124continuouscharacter/SPACE/EOSmasklaw givenG,K.
GAP4_CUT: unchanged E1122GAP4_FREE independentgraphicgaplaw givenG,K.
Same derived TRAINoriginal G and K_i=1+len(cuts), all actual internalcuts are
targets only. K/G are SUPPLIED. Both sample ONLYcutpositions, yielding nonempty
words, originalcounts and exactconcatenatedglyphstrings. No observedwordlength,
firstword, literalwordtemplate, cachedtypeinventory or targetcutposition to sampler.
Same original682ZL/1575IT/43/45physicalgroups/fivefolds; witnesses separate.

All CONT2x2logpotentials/terminallogs from E1124stored predictions byhash; first
glyph factor cancels in conditionalG/K. All GAP4gap probabilities from E1122
original predictionrecord, positivefinitesupport, copied into identical-rowbinary
graph(log(1−p),log(p)), terminal0. Actualcontext/BOS/EOS/tying/parametercomplexity
still differ; do not attribute outcomes solely to cutcoupling. No newmarginal
projection/context/weight/strength/wordprior or refit. Old score/grids remainclosed.

E1132missedC even with Kgiven. Here matchingC undergivenG/K would limit the
interpretation of that miss: supplyingcontent can remove a generator's failure,
without identifying historicalboundaries. If both stillmiss, these cutlaws fail
this additional conditionalconstraint. Differentflags can prioritize one boundary
version for this check; they do not overturn old masklikelihood/complexityresults.
No conditionalmatching result is a complete writing explanation orbreakthrough.

## Frozen sampler, mathematical checks and source scope

For ngaps n, required q=K−1, binary previouscutstate a(start1), logpotentials M_i
and terminalt, compute backward B(n,a,0)=t[a], B(n,a,c>0)=−inf;
B(i,a,c)=logsumexp_b[M_i[a,b]+B(i+1,b,c−b)], omitting impossiblecounts.
At eachposition draw b proportional to the two terms, subtractb fromremaining,
carryb forward. qexact, no rejection/redraw, all C(n,q)masks remain supported.
Firstfactor omittedonlyascommonconstant. Traceconditional logdensity must equal
sumselectedpotentials+terminal−B(0,1,q) within1e−9nats, no clamps/modelrepair.

Pythonrandom.Random seeds1136000+1000000vi+100000mi+1000fold+rep,
vi0ZL/1IT, mi0GAP4_CUT/1CONT_CUT, rep0..38. Originalsource_indexorder withinfold.
Consume one random() per gap evenif forced. Category0 ifu<p0, else1; evaluate
positivepaths using float64 stablelogs. Hard lineevents<=4096(glyphs+spaces),
shape/support/normalization/density failure => originalpartial/UNASSESSABLE,
no redraw/drop/seed/cap/tolerance/source change. Percohort checkpoints780total.

Independent oracle: originalE1124exactrows/contextdictionary with remainingcut
count recursion for CONT (not productionbinarygraphDP); GAP4uses separate scalar
suffix-polynomialrecursion on frozenp values. It consumes sameuniform stream
forward and reconstructs everymask/string/density/RNGstate. Direct original-row
line products supply a secondCONTconditionaldensity check; independent previous-
line paircounting for all statistics. Recursionlimit10000frozen for bounded4096
events, no postnative extension. Sharedruntime/definition/source limits explicit.

Only E1122derivedTRAIN prediction/evaluation records/manifest for G/K/identity/
GAP4, E1124prediction/model snapshots/manifest for CONT, E1126observedcollision
records/manifest and qualifiedcollisionoracle. E1131/E1132completedTRAINreports
forpremise, not their generatedwordoutputs as templates. E1135VALoutcomes/counts
NOTread, modelinputs or futurefeatures; its sourcebudget0/CLOSED. No rawE030,
protectedVAL/FINAL/providerTEST/STA/image/retrieval/old privatepipeline.

Sourcefree qualification before codefreeze/native: exhaustive tinyweightedmasks
for EVERYallowedq and conditionalnormalization; empty/allforced/rarelog/support
cases; exactcutcount/nonempty/render inversion; sampletracedensity and independent
originalcontext replay; sameG/K targetcuts-noninput; positive/negativecollision
fixtures/original countdenominator and glyphconservation guards. Reuse existing
prefix/count/collision/sourcechecks, no generic cipher benchmark.

## Fixed observable and interpretation

39complete cohorts/model/view on SAMEoriginallineopportunities. Primary C exactly
E1126: withinoriginalphysicalgroup equalwordpairs acrossdifferentlines / allsuch
wordpairs, equalgroupmean over42ZL/44IT>=2linegroups. Singleton1each Cundefined
retained allsecondarycounts. Everygroup word/glyphtotals/lineopportunities/pair
denominators MUSTequalobserved in EVERYcohort; wordtypes/segmentation/Rmaychange.
Preserve all lineG,K/source identities, allcohorts and negativegroups.

Per model/view: observedabove39cohort97.5%envelope ANDobserved−median>.001 =>UNDER;
symmetric below2.5% andmedian−observed>.001 =>OVER; elseNOT_FLAGGED_BY_THIS_CHECK.
SameUNDER/OVERbothwitnesses => named SAME_DIRECTION_MISMATCH_direction; otherwise
NO_SAME_DIRECTION_MISMATCH. Report fullfourflags/envelopes; no bestmodel/secondary
orpooledrescue. Notflagged is limited compatibility, NOTequivalence/acceptance.
Margin is to median, notdistance beyondenvelope. Report secondaryR/word/glyph
counts and allgroupcounts, never another untunedendpoint to reverseprimary.

If bothnotflagged, givencontent+localcuts can suffice for thischeck, not recover
wordmeanings or physicalboundaries. Ifonlyonemodelnotflaggedbothviews andother
same-directionmiss, reportthatspecificcontrast andgivens. Mixedflags remainmixed,
no causal/semantic conclusion. AdaptiveTRAIN and relatedwitnesses, uncertainunits/
spacing and prior generalrecurrence literature prevent a certifiedbreakthrough.

## Runtime, audit and continuation

LocalCPUexpected<3minproduction/<4minaudit, hard900s/phase/128MiBnewoutputs.
Sourcefree same-dimensional cost gate: 2257synthetic45gap/q8plan builds and
2000draws/model, forecast1.5*(measuredbuilds+sampletime*176046/4000); must<=750s,
outputforecast<=128MiB. Failure parks originalv1/nativedirABSENT, no fasternative
pilot/implementationrescue. Alltests/frozenmodel/input bindings beforefirstnative.
Notifybeforelongstage; observeoriginalhandle/checkpoint, neverrestarttimeout.

Plain-language report/records/seal/exposure-nonuse/state/session/localcommit then
nextjustifiedresearch whileallowanceremains. Atmosttwo prep-onlyblocks then
executeorpark. Allartifacts/TEMPinside repository, no install/GPU/network/cloud/
push/contact/publication/reset/wait/schedule. No protectedauthority or oldclosure
relaxation from this protocol; E1120v1failedlauncher remains forbidden.

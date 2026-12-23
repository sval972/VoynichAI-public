_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1540 — repeat capacity after arbitrary glyph-budget selection

6November2026,cycle95block1 preparation thennativeifqualified. Decision and priors
in RESEARCH_CYCLE94_SYNTHESIS_20261106.md. No E1539result/criterion/closedpass repair.

## Plain-language question and explicit mechanisms

Can choosing the amount of writing on a line explain the shortfall of repeated
words, without word-identity memory? The fixed independent spelling profiles can
be conditioned on Nretainedwords and Gtotaltypedglyphs. This changes word-length
selection and breaks E1539's stationarity-GIVENNpremise. It is an explicitly
different unexcluded family, not another boundary-strength/copying parameter.

BUDGET_ONLY: choose classz and any distribution of N,Gbudgets, then draw words
with density productB_z(w_i)/Z_z,N(G) on exactlyN/G. Same pre-existing other-fold
productive Bprofiles. Permit arbitrary class-specific budget laws and even
arbitrary posterior class weights for each line. Thus the maximum component
conditional expectation is a valid family ceiling without estimating a budget
or selecting weights. This is a deliberately enlarged rival, not a claimed
predictive historical budget model or unchanged conditional word marginals.

WORD_IDENTITY_MEMORYcan exceed this ceiling at the SAME N,G: in an owned finite
example with allwordsof thesamelength and marginalB, chooseonewordfromB and
repeatitNtimes. This normalized explicit control retains single-word marginals
and N,G but changes pair dependence. It supplies different predictions, not a
new fitted nativecopyingcandidate or acceptance of earlier failed versions.

## Exact finite conditional law

N=len(original noninitial tail),G=sum(original literal word lengths). Word1
decoded UNUSED; not a physical width, phonetic length, semantic word or given
complete glyphstream. No actual perwordlengthvector/wordbag supplied to the
conditional model; onlyN,G. Observedwords supply measured repeats, never fitting.

For eachclassz define A_z(l)=sum_(|w|=l)B_z(w), C_z(l)=sum_(|w|=l)B_z(w)^2.
Let Z_z,n(g)=[x^g]A_z(x)^n, Z_0(0)=1 andZ_0(g!=0)=0. For N>=2,G>=N,

 r_z(N,G)=sum_(l=1..floor(G/2)) C_z(l) Z_z,N-2(G-2l) / Z_z,N(G).

This is the repeated-pair probability for ANYunorderedpair by exchangeability.
Conditional expectedrepeatcount=P_N*r_z. Universal BUDGET_ONLYupper is
P_N*max_z r_z, allowing arbitrary posterior class weights. Do NOT fit/choose
class or budget from targetlexical identities. Denominators positive under the
stoppedlaw; numericalfailure =>UNASSESSABLE, no classdropping/replacement.

Compute ordinary/squared stopped-path mass separately at EACHfinite wordlength
up toGmax, using exactrational rowprobabilities and outwardarithmetic E1539.
No infinite tail is discarded/renormalized: length>Gcannot contribute to these
coefficients. Generate coefficientarrays by positive convolution, producer
forward/batchedpowers versus auditor separate scalar/recursive positive sums.
Enclose numerator and denominator, ratios/maximum conservatively outward, cap
probability at1only using its valid event upperbound. Record widths/small masses.

## Prior distinction and limitations

E1163count/earlywordlength association motivates extent dependence but does not
establish a stopping cause. E1128chargedNBword/glyphbudgets favorsWORDunderCONT;
E1358conditionalcounts unresolved. E1229supplies ENTIREletterstream/ADJACENT
repeats, E188pageinventory/length/roles uses anotherreference and strictZLnonpass,
E1382one-edit families and E1380word-lengthscoreattribution do not settle this
conditional complete-word repeat capacity. Reuse them, no novelty claim for
budgetconditioning or coefficientalgebra. E1493wordexceptions/grid remainclosed.

A ceiling below observed repetition constrains these FIXEDwordprofiles plus
arbitrarybudgetselection, not all wordmarginals/languages/latentclasses. A weak
ceiling merely leaves this rival unexcluded. Even matching repeats cannot repair
q/yordering, predictN/G, establish a budgetlaw/physicalextent or validatefree
generation. No Ftable/λ/strengthfit, newcohort, proposedmeaning or languagescore.

## Sources and frozen native target, only after readiness

Same exactsixNEWderived/ownedTRAINinputpasses as E1539, underNEWregistration:
E1165/v1/ZL_EVA and IT_EVA/frame.json.gz SHAs
5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c and
420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b;
phaseE1533fitmetadata producerSHAf4838aebabd043cf5d78c6cb1a416a0ec4fd92ffc0ffb55204e2b96e00a527dd,
auditorSHAbe40453f921a91e0b88b296a877140d9694106b23d662913f98a365cd35cd815.
One new producer+auditor peroriginalframe, phase-matchedownedcontainer once.
Onlyfitgroups/prior/count/class digests fromE1533; others decodedUNUSED.
No oldworker/verifier/framepass reopening; newroutineTRAINauthorization applies.
No raw/image/metadataframe/F/protected/external input; E1538incidentalbodies
quarantined and unused. Known history/manual E1539/E1165lineage, notfirstuse.

All2257lines,17676tailwords,43/45groups, originalN/G/identities/repeats preserved.
Verify every original other-fold count/class digest. No query annotation,
cohort subset, source replacement or N/Gwindow selection. Gcap256/Ncap63;
ANYactualexcess =>UNASSESSABLE_GEOMETRY, not drop/expand. AllGmaxdetermined only
after native freeze. No protected transport registered by this study.

## Frozen decision, preparation and execution

Same conservative group residual asE1539: observedrepeats minuscomponentmax
upperexpected, dividedbyactualP_N, per1000pairs; equalphysicalgroup mean.
Bothviewmeans>2 =>COHORT_BUDGET_ONLY_REPEAT_OBSTRUCTION; ifbothdescriptive95lower
also>2 =>GROUP_SENSITIVITY_ROBUST_BUDGET_OBSTRUCTION. Otherwise keepCOHORT_ONLY.
Meansnotjoint>2 =>BUDGET_BOUND_UNRESOLVED, never budgetadequacy/equivalence or
memory identified. Exactinteger/fraction2000group resamples seeds1540000/1550000.
Expectedmomentadequacy, NOTa stochasticpvalue/zerochance. Allnegativegroups stay.

Owned controls before sources: exhaustive finite wordlists and allN/Gevents,
normalization and numerator/denominator identities includingN2/oddG, effects
raising/loweringrepeatbylengthselection, sameN/Gmemorypositivecontrol, arbitrary
classmixture upperbound, impossible/zerogeometry refusal, squaredpathmassvs
ordinarylengthmass, independent coefficientalgorithms and outwardFraction
enclosures, fitting/role/schema/group isolation and fullJSON/group summary.
Commitcodebeforechecks; frozen bindings/checks/HEAD beforenative.

One full-size OWNEDcostpass/phase,20classkernels/2257inventedlinegeometry and
Gup to256/N2..63, full coefficient/bound/group/bootstrap/report path. Forecast
1.25*ownedelapsed+10<=240s EACHphase, result<=32MiB; nativehard300s/1GiB,
64MiBdecoded/input/32MiBresult/16MiBprogress. Coefficientworkbuffers<=64MiB,
no fullword enumeration or modelcohort sampling. Two preparation-onlyblocks
maximum then CONTINUE/PARK; costfailure no optimization/retiming/reducedfixture/
N/G/source/cap/margin rescue. Preserve failures/partials and retire unusedpasses.

After result audit, interpret, plain-language report, exposureclose, state/session/
registry/localcommit, then nextjustifiedaction. No breakthrough claim solely
from structural probability, software agreement or conditional fit.

## Prospective output/cost clarification before full-size cost or native access

Retain per-length ordinary/collision intervals and each needed N/G numerator,
denominator and conditionalprobability enclosures; fullZtable is a derived work
buffer, not a missing original. Its shape is recorded, without comparing hashes
of independently rounded numeric intervals as if they were identical raw data.
Exact structural zero terms remain zero; no epsilon noise at impossible repeat
geometry. Conservative group/fraction/bootstrap arithmetic and numeric-bound

Owned cost rebuilds fits from2257inventedlines/43+45groups with tailN2..63 and
Gmax256 in EACHview. These are invented counts, never source/held-out statistics.
Both one-time phases include all20productive kernels/finitecoefficients/targets/
bootstrap/JSON and checkpoints, unchanged forecast1.25*seconds+10<=240. No further
preparation after admission; any failedcost parks without retime/rescue.

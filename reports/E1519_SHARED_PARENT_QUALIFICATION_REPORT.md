# E1519 — matched productive dependence comparison is ready

## Plain-language account

**Question.** Can a fair comparison separate words sharing one hidden parent
from a sequence of edits, without giving one explanation better individual
words or neighboring pairs? **Approach.** Prove their local probabilities match,
check complete invented systems, and measure the cost of integrating every
possible parent rather than choosing one. **Finding.** Exact checks pass and
both owned cost estimates admit the real test. **Limits.** No manuscript/model
payload was read; this is readiness, not a discovery. Cost scaling is an
estimate. **Next.** Freeze and execute E1520 on the known TRAIN sources, keeping
unfamiliar full words and recurrence failures visible.

## Exact argument and owned checks

For any normalized productive B and B-reversible K, H=(freshB+K)/2 is reversible.
STARneighborjoint=sum_u B(u)H(u,a)H(u,b)=B(a)sum_u H(a,u)H(u,b)=B(a)H^2(a,b),
exactly CHAIN's stationaryneighborlaw. Both marginalize to B. Shared latent
spellingprofiles with identical priors preserve these equalities after mixture.
STARallpairs share this joint; CHAINdistance2 uses H^4 and generally differs.
Triples also differ. These are mathematical mechanisms, not historical claims.

With r(u,w)=K(u,w)/B(w), STAR/prodB=2^-N[1+sum_u B(u)(prod_i(1+r(u,w_i))−1)].
Only parents in the union of closed one-substitution neighborhoods contribute.
This positive finite correction integrates the entire infinite vocabulary;
it is not a selected-parent likelihood or truncated dictionary. Auditor instead
sums direct Hproducts within the union and the analytic remaining baseline
mass outside. K^2/B uses finite intersection sums. No observedparent is supplied.

Sixword ab length1/2 exactrational system verifies36neighborjoint identities,
all1554complete tails throughN4 normalize under STAR/CHAIN/PROFILE, and explicit
triple/distant differences exist. Stable logfinitecorrection/directintegral and
intersection/matrix serialdensities agree throughN3. Two distinctBprofiles add
72pair and6mixturemarginal checks with prior3/10. Firstprefixidentity passes.
No novelty claim for elementary identities or software/prior research.

## Frozen owned cost and limitations

Freeze e4a6c2f7bf for initial qualification,367a0fd637 for cost-stagecode/protocol.
One50tail×8word fixture, seed1519000,25letter installedsoftwarealphabet, lengths
2..10, twoexisting ProfileLaws with invented counts. Original source/read budgets0.
Producer3.414s/auditor3.928s, scoringforecasts154.12/177.30s for2257lines, both
below300s admission. Parentcache55991perprofile, peakworking sets72.57/76.40MB.
Fullprefixdensities agree<=2.84e-14. InputfixtureSHA
04f96bc8c233da56dc82f5d7b81867331557da370599faad4d165b5d2ffd9a98.
All timings/linecheckpoints preserved; oneproducer/auditorcostpass each CLOSED.

Prospective memory correction before anycostpass replaced an unrealistic combined
32MiBmemory/result sentence with1GiBprocess/32MiBresult. Originalprotocol preserved,
stage amended/committed before measuredoutcomes;120s/300sforecast andsinglepass
unchanged. No cost-driven retry, optimization, changedfixture or nativepilot.
Finiteproof/sourcefreecost only; caches reused within onecostphase, no native
runtime/coverage or independentmanuscript corroboration claimed.

Cycle91block1 preparation succeeded and enables E1520. Atmostone further
readinessblock before explicit CONTINUE/PARK. Exactold failures/closures remain.
No raw/image/annotation/protected/network/sourcebody/modelpayload access. Known
boundary-current inadequacy stays: these reversible componentmodels cannot be
advertised as complete manuscript generators even if wordrelations improve.

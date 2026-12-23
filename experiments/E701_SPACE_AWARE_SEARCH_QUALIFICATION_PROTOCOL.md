_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E701 — Source-free bounded search with missing-space likelihood

E700 localteacher preferences motivate a prospective unanchored control, not a
claim of global model adequacy. First qualify search/independentchecking without
actualsource/native text. Preserve allpriorcode/grids/negativeoutcomes.

Use fixed order2/alpha1/10 SPACE-containing priors, explicit nonspaceletteralphabet,
observedinjective mappings with unusedletter values retained, no keyanchors/
dictionary/target. Reuse E696 qualified observed-key representation, frequency
initialization, swap/unusedreplacement moves, seededrandomrestarts and always-
consumed acceptancecoin. RNGseed=seed+1000003*restart, temperature5→0.05,
1e-10zero/improvementpolicy. Score EACH proposed fullstring with E698V3 normalized
log marginal over missing spaces. No deltafactor approximation or model tuning.
Retain initial and floatingimprovement keys; no exhaustive-search claim.

Verify every retained distinctkey's WORDSPACE mass with fixed256bit E699bounds.
Find maximum lowerendpoint among retainedkeys; retain everykey whose upper
endpoint is notbelow it. These are POSSIBLE_BEST_RETAINED, not proven ties.
One remainingkey proves best among retainedkeys only. Multiplekeys mean
UNRESOLVED_RETAINED_ORDER; never call overlapping intervals equal. No precision
increase or fullsearchuniqueness claim. Duplicate keyvisits do notinflate scope.

Independent evaluator represents missing-space marginal as a two-state matrix
product. State0 afterc_i means previousletter/c_i context, state1 SPACE/c_i.
Nextletter transition rows have no-gap P(c|context) and gap
P(SPACE|context)*P(c|previousletter,SPACE). Start with firstletter fromBOS/BOS,
normalize positive stateweights eachstep, accumulate logs withmath.fsum, terminate
with EOS vector. No producer boundaryDP/prior imports. Qualify this representation
on all1024E698finitecases against exact sums, tolerance1e-10, and fixeduniform
length64/4096 formulas. Independent replay recomputes every proposed candidate
via matrixevaluation, checks RNG/moves/acceptance/retention and exact finite
marginal scores. Fixeddelta/replayagreement1e-9; no silent tolerance change.

units, unusedletterchoices, deterministicreplay, no padding, invalidmodels/
parameters and singletonalphabet. New512seed701cases: alphabet2..4, observed
1..min(3,A), unitsincludeallobserved plus0..6repeatedpositions. Synthetic training
0..6strings of1..5randomwords length1..5 joinedSPACE. For everyinjectivekey,
independently enumerate everyinternalgap subset, save exactmarginal. Run each
case3restarts×120steps, replay everyproposal and candidate score, verify interval
frontier includes all exact bestretainedkeys and any proved singlewinner iscorrect.
Compare foundretainedbest with exhaustive full-key optimum; retainallmisses,
no predictedsuccessrate. Freezeinputs/code/output; independent savedaudit.

Two fixed tiny-model timing probes: 100fullscore calls on synthetic cyclic
strings length256/1024; retain onlylocaltimes and checksum/model specification.
No performancebenchmark/general scalingclaim. Timings mayguide a separately
registered prospective actual budget; never tune source outcomes.

Plain report/state/localcommit. No actualsource/private/native/protected text,
trainingcorpuschanges, newdata/GPU/Azure/image/contact/publication/reset.
STOP physicalDisk154/NTFS140. Actualtransfer requires separate registration.

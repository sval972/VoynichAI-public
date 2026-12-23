# E1495 — Complete source structure versus productive spelling

5 November2026, cycle84block5. Second and final preparation block before execute/park.

## Question, rivals and changed evidence

E1490's partial ordering did not separate the models. E1494 now supplies the
complete acyclic structural NormalWord rules, a different observable constraint.
Does their complete word admissibility improve whole-word prediction and
generation beyond the existing productive spelling profile? Compare BASE
(E1480 shared profile), GRAMMAR (same profile with grammar-conditioned component
laws and learned escape), and GIID (independent draws from GRAMMAR's one-word
marginal). No published frequencies or exception words enter the models.

This is a conditional structural model from an externally manuscript-fitted
prior, not Stolfi's original stochastic distribution, a historical process,
independent discovery or translation. Related adaptive TRAIN remains adaptive.

## Stage COMPILE — bounded owned structure qualification

Read E1494's owned normal_structure.json once, exact hash frozen in registration.
No source-page/raw/cached body or native corpus. Unfold acyclic rules into a
Thompson epsilon-NFA, determinize over literal characters, excluding only empty
words at the later word-law interface. No production weighting or exception
list. Deduplicate all accepting surface paths through determinization rather
than assuming unambiguous parsing. Caps:100000NFAstates/20000DFAstates,
120seconds,32MiBoutput. No cap rescue or extra source.

Qualify on exhaustive finite toy languages, including ambiguous duplicate
derivations, epsilon, multi-character terminals and repeated nonterminal use.
Compare independent direct expansion with every string through the toy maximum
length, and weighted acceptance mass against exact enumeration. Verify finite
DFA acyclicity, min/max lengths and distinct accepted-word count. Compare this
count with source derivation count only as a structural ambiguity check, not a
manuscript discovery. Preserve failure and complete/partial counters honestly.

## Stage TRAIN — frozen native model comparison

After successful qualification, commit complete code, DFA, registrations and
checks before the six native passes.
Two owned configuration reads of the committed DFA, one per phase, are separate
from the six native corpus/annotation passes. No original rule-body reread.
One producer/auditor each on the same E1165ZL/ITTRAINframes and E1142derived
annotation frame. No raw/image/VAL/FINAL/
providerTEST/source body or old native phase. Same E1480 source hashes, exact
role/page/group/fold/alphabet/join validation, fitting support and NOVEL gate.
Hide first word/query label, supply tail count, predict complete spellings and
lengths. Every original tail word remains in denominators; no uncovered deletion.

For each fold fit unchanged B_A/B_B, pooled lower-order/class-specific order2
rows and exact group-count priorpi. Let A be the deterministic grammar's
nonempty accepted language and Z_z=sum_(w in A)B_z(w). Calculate Z_z exactly
by intersecting the finite DFA with the order2 word law, including EOS.
Producer backward recursion and independent forward accumulation must agree
within1e-10 absolute and relative. Require0<Z_z<1; otherwise stop numerical/
degeneracy outcome before scores. All row normalizers and source states retained.

For fitting class-token count n_z and rejected count u_z, set
e_z=min(1,(u_z+(1-Z_z))/((n_z+1)*(1-Z_z))). This maximizes the coverage
mixture likelihood with one independent-base expected pseudo-observation.
No strength search; e_z>0. Uncertain-label words remain in pooled fits/vocabulary,
never imputed to class counts. Store n,u,Z,e and finite state/count certificates.

C_z(w)=B_z(w)[e_z+(1-e_z)1_A(w)/Z_z]. This is normalized, finite, positive
on every baseline word, and uses no actual query length/coverage to choose a
parameter. BASE shares one B_z per tail, GRAMMAR shares one C_z per tail,
GIID independently mixes C_z with the same prior. Complete prefix densities
integrate the class; do not cancel mismatched one-word marginals.

Sample C_z by choosing base with probabilitye_z, otherwise exact DFA-conditioned
B_z using backward continuation mass, including final EOS. No rejection or
resampled cohort. BASE word cap128; conditioned word length<=source maximum48.
Generate39cohorts/law/view, seed1495000+10000viewindex+1000fold+draw; share
line-class uniforms and word seeds where applicable. Keep every complete cohort
hash, integer counts, fitting counts/identities/digests and progress.

## Outcomes, controls and finite stopping

Primary score contrasts GRAMMAR−BASE, GRAMMAR−GIID, BASE−GIID, equal-group
bits/original tail word, ALL and NOVEL. 2000paired fixed-fit group resamples,
seeds1495000/1505000. A winner must beat both others with mean>.01 and positive
lower95%endpoint in both strata/views; otherwise UNRESOLVED. Related witnesses
and fixed/adaptive estimates are not independent confirmation.

Generation checks unordered literal repeats and equal-length one-sign variants
per1000original tail pairs, plus grammar acceptance per1000generated words.
Equal-group means, all39cohorts. Joint pass requires observed rates within
every corresponding min/max envelope and within2events for pair rates and10
for acceptance. A score winner is SUPPORTED only with that joint generation
pass; otherwise PREDICTIVE_ONLY. No model adequacy/language/meaning claim from
score alone. No favorable subgroup, pooling, threshold, source rule or escape grid.

Scientific checks cover ambiguous grammar deduplication, epsilon/nonempty
interface, exact finite weighted mass, independent forward/back agreement,
conditioned probability normalization/sampling, e_z coverage optimum at interior
and boundary, independent prefix products and full result agreement<=1e-10.
Source-only compile once and six native input passes maximum,600s/nativephase,
64MiBresult+16MiBprogress. Guard committed bytes/currentHEAD and exclusive
started markers before native reads. On failure preserve partials and retire
unconsumed phase passes; no rerun/backfill/cap increase.

After this block execute the qualified study or explicitly park with exact
failure. Do not create a third preparation/source-tool block. Verify/interpret,
update/commit and review cycle84 at block6, then continue the justified loop.

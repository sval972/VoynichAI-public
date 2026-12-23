# E1498 — Word transition information beyond identical full length-sequence law

5 November2026, cycle85blocks3–4. Prospective adaptively reused TRAIN comparison.

## Plain-language question and rivals

Does knowing the preceding full word improve the next complete spelling beyond
shared spelling style and word-length persistence? WORD applies a fresh/identity/
single-substitution transition repeatedly along each tail. LENGTH has exactly
the same probabilities for every length sequence, with no spelling memory
within a length. BASE draws words independently within the same shared profile.
Prediction concerns typed manuscript sequences, not proven physical chronology,
meaning, copying intent, language or a complete historical generator.

## Inputs, fits and supplied observation

One new producer/auditor each on the unchanged E1165ZL/ITTRAINframes and E1142
derived annotation frame; six native passes total. Same E1480 role/group/fold/
alphabet/identity joins and support (800novel/25groups, each class five fitting
groups/three folds/100words). Uncertain-label fitting groups stay in pooled
lower-order counts/vocabulary but never acquire invented class labels.
No teacher/raw/image/STA/VAL/FINAL/providerTEST/source/cached-body/old native phase.

Use other four folds only. Hide actual first manuscript word/query class label,
supply remaining tail count, predict all complete tail spellings and lengths.
First tail word is an ordinary unobserved B_z draw. No actual length is supplied
to WORD/LENGTH in advance. Original tail positions/identities are unchanged;
NOVEL is absence from the fitting tail vocabulary, assessed after its forecast.
All original words, failures and negative groups remain. Related adaptive TRAIN
is neither fresh nor independent confirmation.

Fit unchanged E1480 B_A/B_B and exact group-count priorpi. For each fitting
class collect all adjacent pairs WITHIN its other-fold tails; no line/page/
group/witness bridge. Require100pairs/class/fold in both views before weight
fitting or scores. Preserve original words/counts/groups and pair digests.

## Stationary kernels and fixed estimator

Use E1479's exact identity I and Metropolis kernelK_B: uniformly choose one
literal character position and one other alphabet character, accept replacement
with min(1,B(v)/B(w)), otherwise stay. It preserves length and is reversible
with invariant complete-word law B, including its EOS. No insertion/deletion,
proposal/strength/parent-location menu, or source-native exception inventory.

WORD transition T_B(w,v)=a0 B(v)+a1 I(w,v)+a2 K_B(w,v).
Fit three simplex weights separately for each class using its fitting adjacent
pairs. Reuse unchanged E1479 fit_weights on two-word lists: its pair likelihood
ratio is exactly the transition ratio, with one fixed independence pseudo-pair
(Dirichlet(2,1,1) penalty). Max1000coordinate updates/55bisections,
concave optimum certificate<=1.01e-7. Preserve failure, no extra iteration or
concentration rescue. a0 stays positive; all complete transitions are proper.

For length mass Z_B(l), LENGTH transition is
a0 B(v)+(a1+a2)1[len(v)=len(w)] B(v)/Z_B(len(w)).
It uses WORD's SAME frozen weights, not a separately fitted length strength.
Identity/K preserve length, so both transition laws induce exactly
a0 Z_B(l)+(1-a0)1[l=len(w)] at every class. With the same initial B and prior,
they have identical full length-vector laws and identical one-word marginals.
Their proper full-tail score ratio is therefore also their conditional spelling
ratio given the entire length vector. The latent class is integrated once per
tail, not selected using the actual target or supplied query label.
That equality concerns the complete tail contrast. Per-word/NOVEL partial
scores still forecast lengths and can include different class-length inference
from earlier spellings; do not label them length-supplied spelling scores.

Use qualified E1482/E1490 length masses/conditional sampler through128characters,
forward/backward agreement1e-10relative. The word cap128 is an operational failure,
not a silent truncation/renormalization. BASE's length-marginal law is different;
the WORD−LENGTH contrast supplies the exact matched control.

## Scientific checks, forecasts and generation

Exact finite controls verify transition row sums, detailed balance/stationary
word marginals, complete line normalization, equality of ALL joint length-vector
masses after class integration, direct/sequential prefix scores and optimizer
certificate versus an independent finite simplex grid. Reuse qualified pure
kernel/fit/length helpers; no old native entry point or verifier. Independent
auditor uses separate local-law probabilities, direct prefix products, kernel
factors and complete measurements. Strict full-result agreement<=1e-10.

Primary contrasts WORD−LENGTH, WORD−BASE, LENGTH−BASE, equal physical-group
bits/original tail word, ALL/NOVEL.2000paired fixed-fit group resamples,
seeds1498000/1508000. WORD winner requires means>.01 and positive lower95%
endpoint against BOTH controls in both strata/views. BASE/LENGTH winners use
their corresponding two opposite/direct contrasts with the same requirements;
otherwise UNRESOLVED. No favorable subgroup or pooled rescue.

Generate39cohorts/law/view, seed1498000+10000viewindex+1000fold+draw. Share class
draw and per-position64bit seeds. WORD/LENGTH use the same per-transition fresh
event uniform; on fresh events draw the exact same B word, otherwise preserve
the previous length in both. Assert their complete generated length vectors
match pathwise. WORD applies identity/MH; LENGTH samples B at that length.
Keep all complete hashes and integer group statistics, no redraw/replacement.

Frozen joint generation endpoints, equal-group rates:
literal repeats and equal-length one-sign variants per1000unordered tail pairs;
tails with at least TWO adjacent equal/one-sign pairs per1000tails; and adjacent
y-final/q-initial covariance per1000junctions. For group counts n,ny,nq,nyq the
last is1000[nyq/n−(ny/n)(nq/n)], defined for every original group. This is an
established cue constraint in a different TRAIN population, not new confirmation
of E128 or a sound assignment. Match all observed min/max39cohort envelopes and
practical gaps<=2/2/10/5 respectively. A forecast winner is SUPPORTED only with
this joint pass, otherwise PREDICTIVE_ONLY. Preserve prior positional/layout
limitations; matching selected diagnostics is not historical model acceptance.

Commit code/registration/checks before native access; currentHEAD/committed-byte
guards and exclusive started/journals.600seconds/phase,64MiBresult+16MiBprogress,
localCPU. On failure retain original partials and retire unconsumed phase passes;
no rerun/backfill/cap increase. At the second preparation block execute or park.
Verify/interpret, update/commit and choose the next justified action while actual
allowance permits; no automatic source, hidden-state, locality or strength grid.

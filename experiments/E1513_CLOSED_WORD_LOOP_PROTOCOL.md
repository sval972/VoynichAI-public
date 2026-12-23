_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1513 — canonical closed-word-loop orientation

Prospective cycle89block5 mechanism test. All previous scopes/results unchanged.
The question extends E1501's unresolved arbitrary-start limitation, not its model.

## New inputs, projection and exposure

One new corresponding results/E1504/{producer,auditor}.json.gz read perphase,
SHAa53e78e0ac2555ac21fd8c67f484cafe2f6b63617d7c756acfc2976e6a7d0de4 /
35669f09db17fb6e8ba3af6de14d651e60c826009bd94c71920c08741942a53e;
plus one SAME results/E1505/producer.json.gz perphase,
SHA6c90e4254171e4a5e674878bf21326eecfec304ca65958431e924328c3a4294d.
Four new OWNED inputpasses, bothviews inside each. Whole containers JSONparsed;
old reference/seed/cohort/summary fields unused. Project E1504row identities,
wordIDs/lengths/digests/features; E1505only matching rowlog_word_class_weights and
frozen per-fold F. Verify exact row/feature/state/length/worddigest match, no
unmatched repair. E1504primarygeometry AUDIT_PASS. E1505original signcount audit
FAILED and remains so; its fixed numeric Dconfiguration has same disclosure as
E1506. New calculation never produces an oldreplacement audit receipt.

Histories UNKNOWN plus manual known E1165/E1487/E1504/E1505/E1506 lineage. No
firstuse/independentdataset/pristine claim. Validate all2257rows17676tailwords
against TRAINsplit/folds, page/group/locus identities, unique worddigests,
positive lengths and q/yflags; sourcehashes preserve original uncertainty. No
literal manuscriptframe/annotation/raw/protected/image/sourcepage/external read.
No actualfirstword added, no word/char/space reinterpretation or witness merge.

## Canonical loops and exact null

For each original tail, choose the wordID with maximal count>=2, ties smallest
recorded wordSHA256. If none, noanchor. Consecutive occurrences of this ONEanchor
bound disjoint closed segments. Keep segments with>=3actualjunctions, minimum
span for nonzero antisymmetric cycle current; retain shorter-segment dispositions.
No alternateanchor/distance/word/position selection. Entire linewordbag fixes
anchor choice; reversing any selected interior does not move anchor positions,
so selection is invariant and reversals commute even when endpoints are shared.

Loop C=sum_actualedges(y(prev)*q(next)-q(prev)*y(next)). Its first/last WHOLEword
is identical, so no algebraic addedchord or invented physicalwrap. Reversal
negates C. Distinct words sharing only q/yflags do NOT define closedwordloops.
Reversals preserve wholelinebag, count, endpointwords/outsidewordorder; ordered
interior length/fineendpoint vectors may change and are NOT claimed controlled.

Null line density sum_z pi_z mu_z(w0) product_i T_z(w_i,w_(i+1)) lambda_z(wlast),
homogeneous T_z reversible with positive measure rho_z. mu/lambda arbitrary,
wordcountconditioning/latentmixtures and invariant composition-dependent nuisance
allowed. Detailed balance telescopes around each actual closedwordpath, so each
term and mixture is unchanged when its interior reverses. Initial/terminal laws
and all outsidecontext cancel. This covers stationaryR and arbitrary-boundary
versions of the same reversible kernels; not position-dependent transitions,
higher-order word memory or every nonsemantic process.

Reverse allselectedloops of one physicalgroup as its involution. Distinctgroup
involutions commute. Conditional on the finite orbit, nullsymmetry gives the
same statistic distribution as independent fair signs on integer groupcurrents.
No statistical independence of wordpairs or extra witness independence asserted.

## Support, exact reference, primary result

Support before scientific rates/tails/forecast means:>=10loops with C!=0 and
loop/group witnesses is permitted; no selected nonzero subset is scored. All
zero/negative/palindromic/unlooped rows/groups remain. Gate is reversal-invariant.
Failure UNASSESSABLE_LOOP_SUPPORT, preserve all identities/loops/currents and
retire tail/forecast phases, no coarsenedanchor/nextanchor/span/gate rescue.

Let S=sum_group C_g and J=allACTUALjunctions in selected>=3edge loops (including
C0). Primary pooled rate1000*S/J; this additive closedpath statistic is pooled,
not an equalgroup rate. Exact groupflip counts: start{0:1}, convolve±C_g forALL
originalgroups; integer mass2^G. Producer Counterconvolution; auditor independent
offsetpolynomial with absoluteweights. Keep complete distribution and exact
inclusive upper/lower tail fractions. Zero currents double multiplicities,
correctly preserving the finitegroup-action pushforward. Max100000states, no
MonteCarlo/normalapproximation/clipping. Sourcebounds imply smaller support.

REVERSIBLE_CLOSED_LOOP_CONSTRAINT iff rate>5 and exactUPPERtail<=1/100 BOTHviews.
Mirrored rate<-5/lower<=1/100=>REVERSE_CLOSED_LOOP_CONSTRAINT. OtherwiseUNRESOLVED.
No zero/small absence claim, no poolingviews, sign/anchor/threshold/reference
rescue. Exact reference is conditional on the stated null and selected orbit;
heavily adaptive TRAIN is not independent confirmatory error control or novelty.

## Fixed directed secondary forecast

E1505stored W_z=prior_z product B_z(allwords), and frozen q/yF_z.
For fulloriginalrow logclassdensity A_z=logW_z+sum_edges logF_z(y_prev,q_next).
For one selectedclosedloop, d_z=log(F11F00/(F10F01)); reversed density=A_z-d_z*C.
This identity follows by cancellation of row/column terms around a closedcycle.
Producer uses that identity; auditor independently reverses actualwordIDs and
recomputes all fullrow factors. Normalize integrated classdensities over2distinct
arrangements,1if wordsequencepalindromic. Reversible family predicts1/2or1.
Record every logprobability, D-minus-null proper binary gain and pooled mean
bits/selectedloop, coefficientsigns/min/max. Secondary descriptive ONLY, no new
winner/fit/calibration or replacement for primary. A directed score failure stays
visible even if the nullconstraint qualifies. No fullgenerator/meaning inference.

## Sourcefree proof checks and execution

Finite reversible wordchains with deliberately nonstationary initial law and
arbitrary terminalweights: exhaustive shortstrings verify closedloop reversal
likelihood equality, selection/involution/commutation/current sign, all count/
endpoint/outsideword invariants, zero and short/palindromic cases. Positive
nonreversible finiteword law: verify d*C ratio, mixture/twoarrangement normalizer
and directvsanalytic forecasts. Exact groupflip DP vs exhaustive signpatterns,
inclusive ties/negative/zerogroups, mass2^G. Role/source/featurejoin corruption
refusal, result archive roundtrip. Float comparison<=1e-9; identities/integers/
fractions/referencecounts EXACT. No old native/verifier import/call.

Commit qualification/code/registration before newinput; exactHEAD/committedbytes,
exclusive started/journals,120s/phase localCPU,8MiBdecoded/source,32MiBresult+
16MiBprogress. Checkpoint processedrows/views, preserve failures/partials and
retire passes on failure, no rerun/backfill. Auditor one bounded newproducer
result read, no original reread. Verify/report/interpret/close/update/localcommit,
then cycle89six-block review and continue justified research above allowance
reserve. No source/protected access, reset/credit/purchase/schedule/contact/push.

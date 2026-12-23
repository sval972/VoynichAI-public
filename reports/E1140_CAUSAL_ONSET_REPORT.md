# E1140 — This first-word state does not improve the stronger joint model

31October2026 cycle9block1. COMPLETE/ONSET_CRITERION_NOT_MET;
independent role-count/factor/count-mass/full-group/bootstrap audit PASS.

## Plain-language account

**Question.** Does a spelling model need to remember that it is still in the
first word of a line, beyond remembering the last two transcription symbols?

**Approach.** Fit one version that keeps a FIRST state until its first emitted
space and then switches to BODY. Keep the original lower-order spelling
backoff, initial-letter distribution and smoothing fixed. Compare complete text
probabilities on other training leaves. Both rivals pay exactly the same shared
word-count probability, and predict all letters, word lengths, spaces and ends.

**Finding.** This version predicts the text worse in both transcriptions. Its
mean gains are negative, −.010020ZL and −.003533IT bits per original glyph, with
both fixed resampling ranges below zero. It fails the registered positive-margin
criterion. The independent audit verified every fitted count and scored factor.

**Why it matters.** Keeping first-word status is an explicit, testable production
rule, but this particular fit does not earn a predictive improvement over the
stronger baseline. The known first-word length difference therefore cannot, by
itself, justify adopting this extra state. A small gain on first-word factors
does not pay the costs elsewhere and in conditional count normalization.

**Limitations.** This rejects neither every positional rule nor a historical
layout or writing mechanism. Splitting counts changes effective data support
and model capacity; the result does not identify why this version loses.
Transcription words and line proxies remain uncertain, TRAIN has been used
adaptively, and the two witnesses are related. No sounds, language, physical
units, meanings or certified intermediate breakthrough are established.

**Next step.** Close the onset-state version without first-only/body-pooled or
strength variants. Check whether the unchanged stronger generator itself
produces the known first-versus-interior word-length asymmetry, compared with
exchangeable word placement. That is a different positional adequacy question,
not a rescue of these scores or of the generator's earlier recurrence failure.
Review prior positional/generation tests before selecting and registering it.

## Complete predictive results

Equal original physical-group mean gain, bits/originalglyph; positive favors
ONSET. The shared Gamma WORDcount density is EXACTLY the same in both laws.
Ranges are paired2000draw whole-group fixed TRAIN resampling ranges, not
independent-source confidence intervals. Allgroups/negativecases retained.

|Witness|Mean gain|2.5%–97.5% range|Pooled|Negativegroups|
|---|---:|---|---:|---:|
|ZL|−.010020|[−.018077,−.003270]|−.003370|29/43|
|IT|−.003533|[−.006567,−.000549]|−.000974|25/45|

Both fail>.01 and lower>0. The predeclared accounting, equal-group bits/glyph:

|Witness|RawFIRST gain|RawBODY gain|Count-normalizer cost|Total|
|---|---:|---:|---:|---:|
|ZL|+.002380|−.007084|+.005316|−.010020|
|IT|+.004783|−.003524|+.004792|−.003533|

Total=FIRST+BODY−countcost. The common initialglyph contributeszero contrast.
Components cannot rescue the failed primary or authorize a FIRST-only variant.
Original2257lines/88groups/29673ZL+72532ITglyphs remain in the denominators.

## Proper probability and fitted capacity

FIRSTincludes the firstSPACE event; the nextglyph already usesBODY. Only fitting
order2 event counts are split. Their sum exactly reconstructs every original
GLOBALorder2cell, and originalorder0/1backoff/20strength/initial remain unchanged.
Role membership uses emittedpast only, no futurewordlength or end-position flag.

After normalizing the causal spelling law givenK, compose it with EXACTold
E1129SHAREDgroupcount law. K is an outcome paid by that common law, rather than
free targetslots. The old complete-group baseline is verified before replacing
only its conditional spelling component. No raw-continuous stopping comparison
or uncharged eligibility/count adjustment is substituted for this stronger model.

FIRSThas119–127ZL/149–163IT nonempty fittingorder2rows, BODY200–216/243–257.
FIRSTfit event ranges3042–3874/6680–8796, BODY19989–26787/49313–65809 across folds.
These overlapping fits are not independent data. Same backoff does not imply
equal capacity; evaluation excludes whole originalphysicalgroups.

## Verification and runtime

Six source-free checks passed before native, including causal timing, exact
snapshot/count reconstruction, row/initial identities, analytic word-count
teacher and independent Neumann masses, finite-string/tail checks, equal-role
collapse to GLOBAL, component/count cancellation and strict paired weighting.
An initial test-helper used the wrong existing method name; its original code
and failed log are preserved. Correcting that call happened before cost
qualification/codefreeze/native; no scientific formula or gate changed.

The producer reuses the qualified E1131absorption solve; the auditor independently
recounts first-separator roles, exactFractionbackoff and context emissions, then
uses Neumann wordharmonics rather than the producer's linear solves. All10other-
fold rolefits/2257target identities/119881event factors/88propergroup scores/
4000pairedresamples independentlychecked. Maximum event residual0 at reported
floatingprecision, countlog4.441e−15nats, groupaccounting1.144e−12. Neumann
iterations<=108; a zero final floating increment is not exact-arithmetic proof.
Common sources/math/libraries remain, not independent manuscript reading.

Source-free phaseforecasts20.710sproduction/6.555saudit passed750sgates. Actual
production34.324s(log52.45 includingfinalhashing), audit22.239s,7,981,786output
bytes beforefinalmetadata. Extra source/I/O/fit overhead doesnotchange900s/phase/
32MiBcaps. Everyline/fold/group checkpoint retained; no nativepartial/censor,
droppedcase, restart, backfill, source/model/seed/tolerance repair.

## Provenance and exact closure

Protocol experiments/E1140_CAUSAL_ONSET_PROTOCOL.md, original registration and
pre-nativecodefreeze, sealed results/audit underresults/E1140. Only existing
derivedTRAIN E1122originals, E1124fitting snapshots/evaluations, E1128kernel/
E1129group baselines and qualified probability/source instruments. No raw/private/
protectedVAL/FINAL/providerTEST/STA/image/retrieval/E1135VALfeature inputs.

Exact FIRST/BODYstate/order2split/20strength/unchangedinitial/backoff/commoncount
comparison CLOSED. No first-only, body-pooled, alternativeprefix/role/merge/
context/strength/countlaw/generation/secondarycomponent rescue. Earlier GLOBAL
recurrence failures and E1138prefix negative unchanged; E1139cost route stays
PARKED/nativeABSENT, no originalqualifier/launcher or fasterimplementation.
All protected and physicalsource budgets/partials/uncertainty remain unchanged.

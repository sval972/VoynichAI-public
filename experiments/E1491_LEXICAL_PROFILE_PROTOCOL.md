# E1491 — Known-word class gates versus productive spelling profiles at common Q

5 November2026. Cycle83block5 qualification/block6 execution.

## Plain-language question and rivals

Does the shared spelling-profile benefit require information inside unfamiliar
words, or can known whole-word class associations explain it? Compare GLYPH,
LEXICAL and IID with exactly the same complete single-word law Q and A/B prior.
The first two select one class per line tail. This is a predictive mechanism
comparison, not an identification of topics, languages, meanings or writers.

## Scope and observation

New producer/auditor pass each on the exact E1165 ZL_EVA/IT_EVA literal TRAIN
frames and E1142 annotation frame, same hashes and source role checks as E1480.
Six total new derived passes. Read split/fold metadata; validate joins exactly.
Keep original groups, witnesses, every row/tail word, original source indexes,
and uncertainty. Hide the first word, supply tail word count only, predict all
tail spellings and lengths. Other-fold A/B labels are fitting inputs; query
labels are absent. No current/future spelling helps select its own latent class.

Use unchanged E1480 fit eligibility and 800 novel words/25groups support gate,
both views before scoring/generation. NOVEL means absent from the other-fold
tail vocabulary, determined after its forecast. Adaptive TRAIN reuse and known
class history are explicit, never pristine confirmation. Old scopes remain
closed. No raw/image/STA/VAL/FINAL/providerTEST/external source/old native phase.

## Exact proper laws and lexical calibration

For every fold use unchanged E1480 components B_A,B_B and fitting group-count
prior pi. Q(w)=pi B_A(w)+(1-pi)B_B(w). IID draws words independently from Q.
GLYPH draws one class with prior pi per tail, then all words from that B_z.

For each fitting word w with counts n_A(w),n_B(w), set odds
o(w)=(n_A(w)+1/2)/(n_B(w)+1/2). An unseen word has odds1. No tuning.
Define r_b(w)=logistic(log(o(w))+b). Find the unique scalar b such that
sum_w Q(w) r_b(w)=pi. Compute the sum exactly as a finite sum over the fitting
vocabulary plus its remaining Q mass times logistic(b). This calibration
preserves the latent prior, not just the one-word marginal. No target counts.

Use bisection in [-128,128], at most200 iterations, requiring absolute prior
residual<1e-12. If remaining Q mass is outside[0,1] by more than1e-12, a row is
nonpositive, or calibration fails, stop UNASSESSABLE_NUMERICAL without changing
the interval, smoothing or residual. Tiny roundoff negative remainder within
1e-12 may be recorded and clamped only to0, never silently repaired.

C_A(w)=Q(w) r_b(w)/pi and C_B(w)=Q(w)(1-r_b(w))/(1-pi).
They are individually normalized and pi C_A+(1-pi)C_B=Q pointwise.
LEXICAL draws the same-prior single latent class per tail, then words from C_z.
Every unseen spelling has identical class gate logistic(b): it can alter the
mass assigned to all unfamiliar forms, but cannot discriminate among them.
GLYPH can discriminate their internal sign patterns. Gate odds are fitted
from raw class-token counts; this is a fixed procedure, not a complexity-
matched estimator or a likelihood-optimized lexical grammar.

Score complete words sequentially by integrating the class across the prefix.
Each model's prefix density is the sum of its two prior-weighted component
products. Store per-word GLYPH−LEXICAL, GLYPH−IID and LEXICAL−IID bits.
Compute all effects with proper full densities, not unnormalized correlations.
First-word forecast marginals are exactly equal and zero contrast is checked.

## Generation and mathematical checks

Generate39cohorts/law/view from the original tail counts. Seed1491000+10000*
viewindex+1000*fold+draw. For each line draw one prior uniform, then per-word
64-bit seeds. GLYPH and LEXICAL share the selected class and word seeds;
IID uses Q with those word seeds. LEXICAL proposes Q words and accepts with
r_b(w) for A or1-r_b(w) for B. Expected acceptance is respectively pi/1-pi.
Use at most10000 proposals per word and128glyphs per Q word; on failure
preserve every completed cohort/progress and stop, never redraw or replace.
All C_z/Q densities remain proper; the operational cap is an execution failure,
not truncation in a claimed word law. Save acceptance/proposal counts and
every complete cohort hash, group counts, original word/density digests and fits.

Qualify finite known/unseen vocabularies by independent enumeration: both
normalizers, exact common marginal, prior calibration, sequential prefix versus
direct joint products, and unfamiliar gate constancy. Include a label-asymmetric
positive example and an identity-blind negative example; swapping A/B and pi
must leave complete mixture predictions unchanged. Audit calibration via
independent summation and monotone root calculation, within1e-10 for every
stored float; no inherited looser comparator can satisfy this by itself.
Use independent lexical gate, prefix calculations and prior probability fits.
Verify all native component normalizers, unchanged Q, cohort counts/hashes,
rejection decisions and generated repetition/one-sign-variant measurements.

## Frozen decision and limits

Equal physical-group mean bits per original tail word; report ALL and NOVEL.
2,000 fixed paired group resamples, seed1491000/1501000 per view, same known
bootstrap interpretation as E1480. A GLYPH winner must beat LEXICAL and IID
with means>.01 and positive lower95% endpoints in both strata/views. LEXICAL
winner uses its opposite GLYPH contrast and positive IID contrast under the
same rule. Otherwise UNRESOLVED; no subgroup, pooling or threshold rescue.

Generated endpoints are unordered literal repeats and equal-length one-sign
variants per1000original tail pairs, equal-group means. A law passes generation
only if both observed rates lie in its39cohort min/max envelope and within2
events of its means, in both views. A predictive winner is SUPPORTED only with
that joint generation pass, otherwise PREDICTIVE_ONLY. No model acceptance or
semantic/historical conclusion from a better score. Keep every negative group.

Register and commit code/controls/bindings before source passes. Verify current
HEAD and committed bytes before every phase. Exclusive started markers,
600seconds/phase,64MiBoutput+16MiBprogress cap. Preserve original failure and
retire remaining phase passes; no rerun/backfill. LocalCPU only. Verify,
interpret, update/commit and review cycle83 after the completed comparison.

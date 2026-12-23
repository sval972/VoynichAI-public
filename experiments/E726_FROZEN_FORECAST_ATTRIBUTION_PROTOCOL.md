# E726 — Frozen E725 error attribution without refitting

16 October 2026. Register AFTER E725 failed forecasts, BEFORE new diagnostic
counts. Retrospective failure analysis, not a new forecasting test or model
selection. All original code/data/predictions/gates remain unchanged.

Use ALL356targets×3models and six frozen E725fits. Do not focus only on32
changes or five wrong rewrites; retain all target strata and frozen group
exclusions. Source/QA/oracle limitations carry over. No native/protected text.

For each target, reconstruct all in-policy core decompositions exactly as
registered E725: inputlength>=3, coreinput[1:-1], prefix/suffix0..3codepoints.
Short inputs permit identity only. Keep all ambiguous decompositions; do not
choose a target-friendly training alignment or update fitting counts.

For each model/edge, reconstruct ACTUAL selected emission support:
ID/shortinputs have the singleton input output; otherwise END_GLOBAL uses
its fitting global emission cell or identity edge fallback. END_CONTEXT uses
its frozen context cell at total>=2, otherwise the same global/fallback path.
Candidate target support means existence of an allowed prefix/suffix pair
producing the known target with unchanged core. This is a reference-aware
oracle support ceiling, NOT an additional prediction or achieved accuracy.

Save all required target decompositions and prefix/suffix membership in global,
raw context and selected supports, plus original predicted output/tier/counts.
Report current output choice separately from mere availability. Context
support below2can be recorded as sparse source support but MUST NOT be used
to lower the cutoff, generate a counterfactual forecast or revise a gate.
Global support removed by an active context cell is a descriptive narrowing
fact, not permission to change backoff after seeing the target.

Mutually exclusive diagnostic buckets, fixed priority:
1 CORRECT_FROZEN_OUTPUT;
2 ID_POLICY_MISS for ID errors;
3 SHORT_INPUT_POLICY_MISS;
4 NO_CORE_DECOMPOSITION;
5 MISSING_SELECTED_EMISSION_SUPPORT;
6 AVAILABLE_BUT_NOT_CHOSEN.
Representability, own target-decomposition ambiguity, global support, selected
support, raw-context support and low-context support remain separate axes.
Incorrect but available outputs indicate a decision problem; unavailable
outputs indicate this model's structural/support limit, not absence of a
linguistically correct analysis or native language evidence.

Count all buckets/axes by model, changed/unchanged and seen/unseen strata and
source group; conserve1068rows/356targetspermodel/32changes permodel. A primary
diagnostic question: do missing selected emissions explain ALLchanged-context
errors? Any NO_CORE/SHORT/AVAILABLE_BUT_NOT_CHOSEN case prevents that single-
cause account. No broader causal inference or post-hoc performance claim.

Correctness fixtures compare target-membership-by-decomposition with explicit
prefix×suffix products on small finite cases; cover repeated cores, empty
emissions, identity/short policies, missing cells, exact2cutoff, global/context
narrowing, sparse support, correct/incorrectbucketpriority and immutablefits.
Independent audit must not import newdiagnosticmodule: rebuild every target
support via explicit output products from original frozen fits, every bucket,
all membership predicates/strata/conservation and unchanged E725artifacts.

Freeze code/output/audit stages, guardedCPU seconds,600sphase/64MiBoutputs;
seal afterguardsclose. No refit, changed prediction, extra model, radius/context/
threshold rescue, native/protected/source/image/GPU/Azure/install/reset/contact/
publication. Report non-expert question/approach/findings/limits/nextstep.
Close after this diagnostic, then seek distinct evidence/mechanism question.
User stopping target remains roughly1%allowance; no milestone-only stopping.

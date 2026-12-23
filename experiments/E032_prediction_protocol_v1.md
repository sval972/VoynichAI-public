# E032: normalized prediction of original final-r/m variants

Frozen before new prediction outcomes, 2026-09-20. Implements the preserved E032 brief; E031 supports feasibility, not a fitted effect. All outcomes are adaptive development evidence.

## Plain-language explanation

Can line position help predict which of two original signs is written, after learning the preceding letters from other folios? We preserve both signs and charge the model for choosing between them. We compare five fixed models, keep failures, and do not identify sounds, language or meaning.

## Inputs and scope

Use preserved E030 records/membership and the existing E005 five physical-folio development folds within main train. Primary cohorts: ZL|strict-v1|witness_matched and IT|strict-v1|witness_matched. Sensitivities: ZL|uncertain-split-v1|spacing_matched and ZL|uncertain-join-v1|spacing_matched. IT spacing policies were identical in E030 and are not duplicated. No native-only cohort, new source, image, corpus change or main validation/test text. Two intervention panels per cohort: ALL_EVA and STA_STANDALONE. Eight configurations, five folds, five models; correlated witnesses/configurations are not independent replications.

Use every token of each eligible E030 locus for M2P fitting and original-string evaluation. Its externally supplied token lengths and line roles remain covariates. Final-character redistribution is allowed only for length>=2, interior/last token positions. In STA_STANDALONE, require that hypothetical base+r and base+m have identical preceding canonical STA units and both end in the single-codepoint standalone r/m unit under the source-specific E008 map. This mask depends on the prefix and covariates, never on the realized final character. All other tokens and characters retain M2P probabilities. Save each exclusion reason, including overlapping reasons; do not confuse an unaffected non-r/m realization with an excluded string.

Never use E031 variable-context membership or all-training base counts to select evaluation. Fit all counts, base vocabularies and support only on four fitting folds; evaluate every token in the fifth fold. No per-folio fitted parameter. Source loci, physical groups and fit/evaluation IDs saved.

## Frozen models

M2P: unchanged E006 JointModels character component. Fixed alphabet abcdefghijklmnopqrstuvxyz (25 symbols), unigram pseudocount 0.5 per symbol and backoff strength 20 at M1, M1P and M2P. Previous two characters and coarse within-token position; no lexical mixture. Unsupported character or invalid split fails closed.

Choice models use only fitting occurrences that meet the panel/length/role rule and actually end r or m. Global q=(n_m+0.5)/(n_r+n_m+1). For base b, q_b=(n_bm+20*q)/(n_b+20). For base b and binary covariate z, q_bz=(n_bzm+20*q_b)/(n_bz+20). The five models are M2P, GLOBAL, BASE, LINE, MARKER. GLOBAL uses q; BASE q_b; LINE q_bz with z=interior/last; MARKER q_bz with z=paragraph-end-marked/unmarked-unknown. The paragraph flag describes the locus containing the token; absence is not verified paragraph interior. No global covariate pooling: an unseen base backs off to global q, so LINE and MARKER equal BASE on unseen bases. This deliberate conservative test asks whether base-specific positional choices recur across folios; transfer of a line rule to novel bases is outside this version. Unseen base/covariate combinations back off to q_b. No smoothing search or added model after results.

At the final character, baseline pair mass s=p(r)+p(m) is preserved; replace p(r)=s*(1-q_model), p(m)=s*q_model; leave other symbols and preceding character probabilities unchanged. M2P is unchanged. Save complete baseline character probabilities, final baseline distribution, q values, original token losses, fit snapshots, compatibility decisions and fit-only base visibility.

Parameter accounting: common M2P context-row bound plus choice row counts. GLOBAL one Bernoulli row, BASE one plus number of observed fitting bases, LINE/MARKER one plus bases plus observed base/covariate cells; binary theoretical bound one+3*base_count for either conditional alternative. Realized rows may differ because covariate support differs. These are capacity diagnostics, not marginal likelihood or MDL penalties. Out-of-fold original-string log score is the predictive criterion.

## Normalization

For every fixed prefix/layout context, modified probabilities sum to 1 because their pair sum remains s, all other probabilities are unchanged, and 0<q<1. The eligibility mask is determined before observing the last character. Earlier transitions are normalized M2P. Induction over externally supplied positive length therefore sums the probability of all original strings of that length to 1. Compatibility may vary with prefix without invalidating this argument. This is not a distribution over lengths, spaces, stopping or meaning; summing across lengths is not claimed.

## Evaluation and decision

Primary metric: equal-physical-folio mean bits/character across all original tokens (lower is better). Report token/character-weighted bits/character too, per-folio and all five per-fold scores, and gain BASE-minus-LINE, M2P-minus-LINE and MARKER-minus-LINE. Fold means are equal-folio means within the fold. Report eligible r/m-event losses/gains, seen/unseen base counts, line/paragraph cells, all exclusions and all negative folds. No selected easy-example score as primary, no hypothesis p-value or confidence interval.

A bounded development signal requires in BOTH primary ALL_EVA witnesses: positive mean-folio gain LINE versus BASE and M2P, positive LINE-versus-BASE mean-folio gain in at least four of five folds, and positive overall LINE-versus-MARKER mean-folio gain. Standalone and spacing outcomes are reported separately as robustness, not winner-selected. Failure is retained and does not trigger a parameter search. Passing motivates mechanism/image adjudication; it cannot establish allograph identity, phonetic value, Hebrew or botanical reading. The criteria are practical predictive criteria, not calibrated evidence thresholds. E031's paragraph-stratified support failure is not erased by fitting a marker predictor.

## Verification, preservation and resources

Before native fitting: exact pair/other-probability preservation tests, exhaustive small-alphabet fixed-length normalization (including prefix-dependent mask), hand-calculated smoothing/backoff fixtures, synthetic balanced null and strong line-positive examples with negative marker comparison, and evaluation-token mutation isolation. Independent verifier rebuilds fitting counts and every baseline/modified probability and loss without calling the new scorer, checks source membership/folds, compatibility via independent E008 conversion, all aggregates and prior seals. Save failures; new run directory only. Freeze execution code hashes at start. No old code/report changes.

Expected local CPU under five minutes and under 50 MB including audit rows, no GPU/Azure. Run synchronously with progress; each cohort/fold snapshot preserved and failure traceback saved. No unattended long job. Report includes plain-language explanation and limitations. Seal final evidence and update live project indexes, preserving their preceding state.

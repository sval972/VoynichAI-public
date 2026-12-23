# E036 v1 — Pooled layout probabilities versus base-specific endings

2026-09-21. Prospective bounded development experiment after E032/E035. Freeze before added model outcomes. No main validation/test computation or new images. Reused development folds are adaptive research, not independent confirmation.

## Question and hypotheses

Does general line position transfer an r/m spelling preference across preceding-letter sequences (bases)? After that shared preference is available, does a separate base-by-position rate help? A positive pooled effect supports a transferable predictive layout association. A positive incremental base effect supports additional lexical/context specificity within this fixed hierarchy. Negative effects falsify those predictive expectations for these models, not every conceivable linguistic mechanism. No result establishes common sounds, abbreviation, allography, a language or translation.

## Frozen data and intervention

Reuse all four E032 cohorts, both ALL_EVA/STA_STANDALONE masks, five existing training-physical-folio development folds and original EVA token strings. Fit only on the other four development folds. Native main split stays 47/28/26; no main holdouts enter. Use sealed E032 fit counts and score rows, independently rebuild eligible fitting counts from E030 records/STA rule inventory. Reuse sealed M2P character probabilities (whose complete independent audit is E032), alphabet abcdefghijklmnopqrstuvxyz, original supplied token lengths/layout and existing old five model losses unchanged.

Eligibility is length>=2 and interior/last token; STA requires both hypothetical r/m endings to have compatible standalone units, regardless of observed ending. Use E032 eligibility for every token, including non-r/m endings. Replace only final r/m probabilities preserving their sum and every other probability. Whole original-string loss includes all tokens/characters, including unaffected cases. No r/m folding or letter identity assertion.

## Four additional models, no tuning

Let global fitting counts be N_m,N_r and q=(N_m+0.5)/(N_m+N_r+1). For a covariate z, let counts sum across all eligible r/m bases. Let b be token excluding final character.

- POOL_LINE: q_z=(N_zm+20q)/(N_zr+N_zm+20), z=interior/last.
- POOL_MARKER: identical formula, z=marked_end/unmarked_unknown.
- POOL_LINE_BASE: q_bz=(N_bzm+20q_z)/(N_bzr+N_bzm+20).
- POOL_MARKER_BASE: identical hierarchy for paragraph marker.

Empty cells inherit their parent. Unseen bases inherit q_z, allowing shared layout transfer unlike E032 LINE. Marked/unknown is not a known paragraph-end/non-end distinction. No alternate strengths, depths, baselines, cohorts or feature search. Save global, pooled and cell counts; realized binary probability rows are 1+observed pooled roles, plus observed base-role cells for refined models. All share the existing baseline. Row counts are descriptive capacity, not a code-length penalty or formal model selection.

## Outputs and criteria

Save all 20 fold files, every token-panel score and fitting snapshot, and eight configuration summaries. Report all nine models, equal-folio mean bits/character (primary), character-weighted mean, all folios and folds, negative contrasts, token/character denominators, and affected seen/unseen-base summed saved bits. Positive A-to-B gain means loss(A)-loss(B).

Registered contrasts: M2P/BASE/LINE/POOL_MARKER to POOL_LINE; POOL_LINE to POOL_LINE_BASE; POOL_MARKER to POOL_MARKER_BASE; POOL_MARKER_BASE to POOL_LINE_BASE. Each is retained independently.

Primary pooled-transfer criterion: POOL_LINE beats M2P, BASE, LINE and POOL_MARKER in equal-folio mean in both strict ALL_EVA witnesses, with >=4/5 positive folds for LINE-to-POOL_LINE and POOL_MARKER-to-POOL_LINE in each witness. Incremental-base criterion is separate: POOL_LINE_BASE beats POOL_LINE in both primary means and >=4/5 folds per witness. No significance/novelty claim. All other panels are sensitivities; failure does not trigger another model.

Fixed E035 union-locus omission (f85r1.12) is score-only descriptive sensitivity, no changed fit. Retain denominators and complete summaries, no causal attribution to raised writing. Also report fitting pooled q rates by fold/panel to show how large the generic preference is.

## Verification and stop rules

Before native outcomes test positive normalization/pair preservation, unseen-base transfer, balanced-null symmetry, paragraph alternative, empty-context backoff, non-r/m and ineligible identity, and fit isolation. Independently reconstruct source events/masks/fit counts; independently calculate all four added probabilities and losses, summaries and criteria. Reuse baseline validation via exact hashes, clearly distinguish this from newly refitting M2P. Verify all prior seals before/after. Preserve failures with fresh version for outcome-changing repairs. Short CPU run expected; no GPU/Azure. Stop expanding this family after this registered comparison; choose the next scientific question after results.

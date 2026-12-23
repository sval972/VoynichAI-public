# E016: reference-conditioning scope on fixed observed pairs, v1

Frozen 2026-09-19 after E015 commit b2f311b and before new scope outcomes. Motivated by E015's observed reference sensitivity; exploratory follow-up. Earlier draft remains unchanged.

## Plain-language explanation

Keep every E015 sampled word, written unit and real neighboring pair fixed. Compare the existing small-window shuffle with shuffles allowed within the original source segment, within its source group, or across all sampled pairs. This isolates how the chosen reference changes the result. It does not decide which reference is historically correct.

## Fixed observations and four scopes

Reuse all 16 E015 source/unit configurations, both budgets, all 32 samples and exact candidate indices. All original pair counts and raw MI must exactly reproduce E015. No new source, selection, boundary, unit definition, normalization, model fitting or holdout use.

Flatten the three adjacent pairs of each selected four-word window in their saved source order. Group these existing edge indices by:

- WINDOW: each sampled four-word window. Reuse E015's exact 100 references and summaries as a frozen identity control; do not generate replacement seeds.
- SEGMENT: original E015 source segment, keyed by (source group ID, source segment ID). Native segment is a source locus; historical segment is an E013 conservative run. Combining reference groups does not add any observed pair across windows.
- GROUP: original source group ID. Native physical folio and historical page-event occurrence remain different grouping units; do not equate them as independent manuscripts.
- POOLED: all observed sample edge indices in a single group.

Groups occur in first-edge encounter order, with indices ascending inside each. Preserve actual grouping IDs, complete memberships and size summaries. Equal printed historical page labels do not merge distinct source-event IDs. No support filtering or scope selection is added: the samples already passed E015 support, and scope size itself is part of this diagnostic.

For each new scope use exactly 100 references, seeds seeded('E016-right-edge-v1', scope, budget, sample index, reference index). For each group in encounter order, shuffle its right endpoints with Fisher-Yates while preserving the fixed left endpoint list and all group marginals. Paired units/historical levels have identical index permutations; pooled equal-budget samples also share indices across sources. No full-token reshuffling here; this is explicitly an endpoint-pair reference, unlike E014.

## Fixed endpoints and summaries

Save every raw MI (unchanged), reference mean/SD/mean-MC-SE, raw-minus-reference contrast and all 100 values/table hashes with reproducible seeds. Negative contrasts are permitted and are not negative mutual information. The scope contrast against WINDOW changes only the reference mean; verify that identity algebraically.

Keep means/min/max/linearly interpolated 2.5/97.5 sample percentiles for every source/unit/budget/scope. Retain per-sample new-scope-minus-WINDOW contrasts, paired historical expanded-minus-abbreviated contrasts at each unit/scope, and every native-minus-historical comparison at matched nominal budget/sample index. No cross-source content pairing or causal interpretation. No p-values, winner selection, multiple-testing inference or historical confidence intervals. The scopes preserve different forms of heterogeneity and positional structure; none automatically yields unbiased MI or a true alphabet-independent association ranking.

Prospective decision: if the native/historical contrast keeps direction across all registered scopes, call it robust only within this bounded reference family. If a sign changes, retain the sensitivity and avoid a universal ordering claim. Use the outcome to decide whether a predictive measure or a specific mechanism control is more informative next, rather than automatically expanding a model.

## Verification and execution

Tests cover deterministic grouping order, repeated segment labels in different source groups, no added observed adjacency, exact within-group marginal preservation, immutable singleton groups, pooled/group equivalence in synthetic cases, shared paired index permutations, MI relabeling and the reference-difference identity. Independently rebuild source samples/units, group membership and all new indexed shuffles using separate entropy arithmetic. Verify every E015 raw/window endpoint and all prior seals. Preserve any failed run before changing its outputs.

Expected local CPU approximately 5–10 minutes plus independent replay, under roughly 100 MB of compact outputs. Checkpoint completed configurations; never overwrite a partial directory. Notify before launching, then leave no background process at completion. No GPU, Azure, download or package needed. Finish accessible report, inspected figure, seal, state and local commit before another experiment/budget stop.

# E107 adjacent versus second-neighbor q-event prediction protocol v1

2026-09-30. Adaptive development follow-up to E106. Freeze before extracting lag features or fitting these models. No language, sound, causality or main-holdout claim.

## Fixed data and target identity

Strict IT/ZL, EVA/STA, the same80 E017 budget512 draws/source. Reconstruct strict train-only loci with unchanged policy, four-word windows, ordering and unit mapping. Require E015 pool fingerprints/content hashes, E017 folds/draws, original full three-boundary model snapshots and evaluation examples to match. Save derived pools with provenance. Stream-filter split=train before policy/feature work; no main validation/test text enters computation or reports. Archive an exposure record.

Use only target word indices j=2,3 (zero-based) within each four-word window. Thus both previous word j-1 and second previous word j-2 exist without crossing a locus. Each512 fitting windows yields1,024 training outcomes; each64 evaluation windows yields128 outcomes. No subsampling by symbol. Every competing predictor uses these identical outcomes and the same context c=(min(3,len(word[j-1])),min(3,len(word[j])),j-1). The second-previous word length is not included. Both capped lengths and the position refer to the adjacent boundary, even for the remote predictor. This fixed context permits a matched prediction contrast but is not a complete adjustment for other word features.

## Models

CTX uses E017 alpha1/2 and strength20 with vocabulary fitted on these1,024 outcomes only, plus UNK. The target q and ending y are literal labels or unique E008 STA spellings. Let a=[word[j-1] ends y], r=[word[j-2] ends y]. Fit three q-event models A(a,c), R(r,c), AR((a,r),c). Each directly backs off to the same CTX q probability p with strength20: z=(number of q outcomes in cell+20p)/(cell N+20). Assign probability z to fitted q, and (1-z)*P_CTX(t)/(1-p) to every other outcome. AR backs off to CTX, not to A or R; this avoids choosing a privileged hierarchical direction. No model has access to the current word's ending or any later word. Absent fitted q means all three equal CTX; unknown never becomes q.

Training cells use only fitting groups. Every unseen cell backs off to CTX. Record support, q absences, known/unknown targets, full probability normalization for every evaluated context/flag state and the exact q-event factor identity. Preserve full fitted cell counts, target probabilities, original selections and complete scores.

## Predictions and reports

Primary prediction: overall CTX-minus-A gain positive and A better than R (R-minus-A loss positive) in all four configurations. Secondary descriptive contrasts: CTX-minus-R, CTX-minus-AR, A-minus-AR and R-minus-AR. No prediction that remote gain or joint increment must be zero/positive. Report all-target and occurrence-weighted known-only means, every fold and individual-draw sign, and outcomes that disagree with the prediction. Do not treat overlapping draws or witnesses as independent trials.

No significance threshold or permutation family, no longer-lag search, no feature or smoothing tuning. An AR loss does not establish conditional independence because its cells are sparser; a remote benefit does not establish syntax, semantics or nonlocal causation. A localized gain is compatible with multiple writing/copying/segmentation mechanisms. Direct numeric comparisons to E106's1,536/192 budgets are not matched effects.

## Verification and execution

Tests cover exact lag indexing, four-word/nonempty validation, unchanged targets/contexts across models, no access to future units, proper probabilities with UNK, absent-q/unseen-cell fallback, equal A/R under identical flags, a synthetic lag-two-only coupling control, and rational fixture. Independent verification reconstructs source windows/selected indices, every fitting count and rational probability, summaries and source-group separation. Preserve prior artifacts and failures.

Short local CPU experiment, expected under five minutes and <40MB additional output. No GPU, Azure or download. Plain-language report, state update and local commit. If results clarify localization, stop this pair's predictor tuning and choose a different evidential gate rather than extending the lag grid.
